from pathlib import Path
import pytest
from rally_ai.doc_extract import extract_markdown_and_images


def test_extract_docx_with_image_saving(tmp_path):

    project_root = Path(__file__).resolve().parents[1]
    docx_path = project_root / "tests" / "test_files" / "test.docx"
    assert docx_path.exists(), f"Missing test file: {docx_path}"

    out_dir = tmp_path / "out"
    out_dir.mkdir(parents=True, exist_ok=True)

    result = extract_markdown_and_images(str(docx_path), image_output_dir=out_dir)

    assert isinstance(result, dict)
    assert isinstance(result.get("markdown"), str)

    images = result.get("images")
    assert isinstance(images, list)
    # If images are present, verify they were saved and bytes match
    for img in images:
        assert "name" in img and isinstance(img["name"], str)
        assert isinstance(img.get("bytes"), (bytes, bytearray))
        assert "path" in img  # because we requested saving
        saved = Path(img["path"]) if isinstance(img.get("path"), str) else None
        assert saved is not None
        assert saved.exists()
        assert saved.read_bytes() == img["bytes"]


def test_extract_pdf_without_saving():

    project_root = Path(__file__).resolve().parents[1]
    pdf_path = project_root / "tests" / "test_files" / "test.pdf"
    assert pdf_path.exists(), f"Missing test file: {pdf_path}"

    result = extract_markdown_and_images(str(pdf_path))

    assert isinstance(result, dict)
    assert isinstance(result.get("markdown"), str)
    images = result.get("images")
    assert isinstance(images, list)
    # When not saving, ensure no 'path' key is present in any image entry
    for img in images:
        assert "path" not in img


def test_extract_with_bytes_no_saving():

    project_root = Path(__file__).resolve().parents[1]
    docx_path = project_root / "tests" / "test_files" / "test.docx"
    data = docx_path.read_bytes()

    result = extract_markdown_and_images(data)

    assert isinstance(result.get("markdown"), str)
    images = result.get("images")
    assert isinstance(images, list)
    for img in images:
        assert "path" not in img  # not saved


def test_extract_file_not_found_raises():

    with pytest.raises(FileNotFoundError):
        extract_markdown_and_images("/nonexistent/surely_does_not_exist.xyz")
