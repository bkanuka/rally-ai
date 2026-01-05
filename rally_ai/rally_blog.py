from .gen_title import gen_title
from .doc_extract import extract_markdown_and_images
from .settings import settings

from playwright.sync_api import Playwright, sync_playwright, expect

def add_blog_from_md(body: str,
                     image: str|None = None,
                     title: str|None = None) -> None:
    if title is None:
        title = gen_title(body)

    with sync_playwright() as playwright:
        _add_blog_from_md(playwright, title, body, image)

def _add_blog_from_md(playwright: Playwright, title: str, body: str, image: str|None) -> None:
    browser = playwright.chromium.launch(headless=False)
    context = browser.new_context()
    page = context.new_page()
    page.goto("https://sirwinstonchurchillsc.schoolsites.ca/rally/login")
    page.get_by_role("link", name="Sign in with Microsoft").click()
    page.get_by_role("textbox", name="Enter your email, phone, or").fill(settings.rally_username)
    page.get_by_role("button", name="Next").click()
    page.get_by_role("textbox", name="Enter the password for sc-").fill(settings.rally_password)
    page.get_by_role("button", name="Sign in").click()
    page.get_by_role("link", name="Blogs").click()
    page.get_by_role("link", name="Add Post").click()
    page.locator("input[name=\"title\"]").fill(title)
    page.locator("iframe[title=\"Rich Text Area\"]").content_frame.get_by_role("paragraph").click()
    page.locator("iframe[title=\"Rich Text Area\"]").content_frame.get_by_label("Rich Text Area. Press ALT-0").fill(body)

    if image:
        page.get_by_role("button", name="Choose File").click()
        page.get_by_role("button", name="Choose File").set_input_files(image)
        page.get_by_role("button", name="Save", exact=True).click()
        page.locator("input[name=\"image_alt_text\"]").click()
        page.locator("input[name=\"image_alt_text\"]").fill(title + " cover image")

    page.get_by_role("button", name="Save", exact=True).click()
    expect(page.locator("tbody")).to_contain_text(title)
    expect(page.locator("body")).to_contain_text("Post has been successfully saved.")

    # ---------------------
    context.close()
    browser.close()

def add_blog_from_pdf(path: str,
                      title: str|None = None,
                      ):
    """
    Add a blog post from a PDF file.
    """

    extracted_data = extract_markdown_and_images(path, image_output_dir=None)