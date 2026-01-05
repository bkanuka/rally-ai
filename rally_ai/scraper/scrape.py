import logging
from rally_ai.settings import settings

def scape_posts(
        group_url: str = None,
        group_id: int = None,
        num_posts: int = 20,
        headless: bool = False,
):
    """Handles the Facebook scraping process for a specific group.

    Args:
        group_url: URL of the Facebook group (either URL or ID must be provided)
        group_id: ID of an existing group (either URL or ID must be provided)
        num_posts: Number of posts to scrape (default: 20)
        headless: Run browser in headless mode (default: False)
    """
    if not group_url and not group_id:
        logging.error("Either --group-url or --group-id must be provided")
        return

    logging.info(f"Running scrape command (fetching {num_posts} posts). Headless: {headless}")

    from selenium import webdriver
    from selenium.webdriver.chrome.service import Service
    from webdriver_manager.chrome import ChromeDriverManager
    from facebook_scraper import login_to_facebook, scrape_authenticated_group

    driver = None
    try:

        logging.info("Initializing Selenium WebDriver...")
        options = webdriver.ChromeOptions()
        if headless:
            #options.add_argument('--headless')
            options.add_argument('--no-sandbox')
            options.add_argument('--disable-dev-shm-usage')
            options.add_argument('--window-size=1920,1080')

        options.add_argument(
            "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36")

        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=options)
        logging.info("WebDriver initialized.")

        print(str(settings.fb_password))
        login_success = login_to_facebook(driver, str(settings.fb_email), str(settings.fb_password))

        if login_success:
            logging.info("Facebook login successful.")

            scraped_posts_generator = scrape_authenticated_group(
                driver,
                group_url or f"ID:{group_id}",
                num_posts,
            )
            added_count = 0
            scraped_count = 0
            for post in scraped_posts_generator:
                scraped_count += 1

                print(post)

            if scraped_count > 0:
                logging.info(
                    f"Scraped {scraped_count} posts. Successfully added {added_count} new posts (and their comments) to the database.")
            else:
                logging.info("No posts were scraped.")

        else:
            logging.error("Facebook login failed. Cannot proceed with scraping.")

    except Exception as e:
        logging.error(f"An error occurred during the scraping process: {e}", exc_info=True)
    finally:
        if driver:
            driver.quit()
            logging.info("WebDriver closed.")


if __name__ == "__main__":
    scape_posts(
        group_url="https://www.facebook.com/swccouncilottawa/",
        num_posts=10,
        headless=True,
    )