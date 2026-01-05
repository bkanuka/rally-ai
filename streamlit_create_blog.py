import os
from pathlib import Path
from datetime import datetime

import streamlit as st

from rally_ai.rally_blog import add_blog_from_md


def _get_tmp_dir() -> Path:
    # Use a project-local tmp directory so uploaded files don't clutter system tmp
    tmp_dir = Path(__file__).resolve().parent / "tmp"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    return tmp_dir


def main() -> None:
    st.set_page_config(page_title="Create Blog Post", page_icon="📝", layout="centered")
    st.title("📝 Create a New Blog Post")

    st.caption(
        "Enter your post content below. Use Markdown for rich text (bold, italics, headings, bullets, etc.)."
    )

    # Inputs
    title_input = st.text_input("Title (optional)", placeholder="Leave blank to auto-generate")
    content = st.text_area(
        "Content",
        placeholder=(
            "Write your post in Markdown...\n\n"
            "Examples:\n"
            "- **Bold text**\n"
            "- *Italic text*\n"
            "- Bullet list:\n  - item 1\n  - item 2\n"
            "- Headings: # H1, ## H2, ### H3\n"
        ),
        height=320,
    )

    uploaded_image = st.file_uploader(
        "Cover image (optional)",
        type=["png", "jpg", "jpeg", "gif", "webp"],
        accept_multiple_files=False,
        help="Drag & drop or click to select a file.",
    )

    # Optional live preview
    with st.expander("Preview", expanded=False):
        st.markdown(content or "_Your Markdown preview will appear here._")
        if uploaded_image is not None:
            st.image(uploaded_image, caption="Selected cover image", use_column_width=True)

    create = st.button("Create Post", type="primary")

    if create:
        if not (content and content.strip()):
            st.error("Content is required to create a post.")
            st.stop()

        # Normalize title: pass None to trigger auto-generation if left blank
        title_arg = title_input.strip() or None

        image_path_str: str | None = None
        if uploaded_image is not None:
            try:
                tmp_dir = _get_tmp_dir()
                timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
                safe_name = uploaded_image.name.replace(os.sep, "_")
                image_path = tmp_dir / f"{timestamp}_{safe_name}"
                # Persist uploaded image to tmp directory
                image_path.write_bytes(uploaded_image.getbuffer())
                image_path_str = str(image_path)
            except Exception as e:
                st.error(f"Failed to store uploaded image: {e}")
                st.stop()

        with st.spinner("Creating post... This may take a moment."):
            try:
                add_blog_from_md(body=content, image=image_path_str, title=title_arg)
            except Exception as e:
                st.error(f"Failed to create post: {e}")
            else:
                st.success("Post created successfully!")


if __name__ == "__main__":
    main()
