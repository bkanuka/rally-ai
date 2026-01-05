import fitz  # PyMuPDF
import base64
import markdown
from pathlib import Path


def convert_pdf_to_html_embedded(pdf_path, output_html_path=None):
    """
    Converts a PDF to Markdown (with base64 images), then to HTML (with base64 images).

    Args:
        pdf_path (str): Path to the source PDF.
        output_html_path (str, optional): Path to save the final HTML file.

    Returns:
        tuple: (markdown_string, html_string)
    """

    if not Path(pdf_path).exists():
        raise FileNotFoundError(f"The file {pdf_path} was not found.")

    doc = fitz.open(pdf_path)
    md_content = []

    # Iterate through pages
    for page_num, page in enumerate(doc):
        # get_text("dict") extracts organized blocks of text and images
        blocks = page.get_text("dict")["blocks"]

        for block in blocks:
            # Type 0 = Text
            if block["type"] == 0:
                block_text = ""
                for line in block["lines"]:
                    for span in line["spans"]:
                        block_text += span["text"] + " "
                    block_text += "\n"
                md_content.append(block_text)

            # Type 1 = Image
            elif block["type"] == 1:
                image_bytes = block["image"]
                ext = block.get("ext", "png")

                # Convert raw bytes to base64 string
                b64_str = base64.b64encode(image_bytes).decode("utf-8")

                # Create Markdown image tag: ![Alt](data:image/ext;base64,...)
                img_md = f"\n![Image-Page{page_num + 1}](data:image/{ext};base64,{b64_str})\n"
                md_content.append(img_md)

    # Join all blocks to form the full Markdown string
    full_markdown = "\n".join(md_content)

    # Convert Markdown to HTML
    # We treat the base64 images as standard text content, which the library handles naturally
    html_body = markdown.markdown(full_markdown)

    # Wrap in a basic HTML structure for valid display
    full_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <title>Converted PDF</title>
        <style>
            body {{ font-family: sans-serif; max-width: 800px; margin: 0 auto; padding: 20px; }}
            img {{ max-width: 100%; height: auto; }}
            pre {{ background: #f4f4f4; padding: 10px; }}
        </style>
    </head>
    <body>
        {html_body}
    </body>
    </html>
    """

    # Save to file if path provided
    if output_html_path:
        with open(output_html_path, "w", encoding="utf-8") as f:
            f.write(full_html)

    return full_markdown, full_html


# --- Usage Example ---
if __name__ == "__main__":
    # Replace with your actual PDF file
    input_pdf = "../tests/test_files/test.pdf"

    try:
        md, html = convert_pdf_to_html_embedded(input_pdf, "output.html")
        print(f"Conversion complete. HTML saved to 'output.html'.")
        print(f"Markdown length: {len(md)} characters.")

    except Exception as e:
        print(f"Error: {e}")