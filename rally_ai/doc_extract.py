"""
Utilities to extract content from documents and return as text, HTML, or Markdown.

This module provides a thin wrapper around the `markitdown` library to extract
Markdown text and any embedded images from a variety of document types
(
    e.g., PDF, PowerPoint, Word, HTML, images with OCR when the appropriate extras are installed
).

Requirements:
- Install with extras for best coverage: `pip install "markitdown[all]>=0.1.3"`

Public API:
- `extract_markdown_and_images` — Convert a document to Markdown and collect images.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Iterable, Mapping, Optional


def _normalize_images(images_obj: Any) -> list[dict[str, Any]]:
    """Normalize various `images` result shapes from MarkItDown into a list.

    Each item: {"name": str, "bytes": bytes}

    Known shapes handled:
    - dict[str, bytes]
    - list[tuple[str, bytes]]
    - list[dict{name, bytes|data}]
    - None or empty
    """
    if not images_obj:
        return []

    normalized: list[dict[str, Any]] = []

    # Case: mapping of name -> bytes
    if isinstance(images_obj, Mapping):
        for k, v in images_obj.items():
            if isinstance(v, bytes):
                normalized.append({"name": str(k), "bytes": v})
            else:
                # v might be base64 string or memoryview; try to coerce if possible
                try:
                    if isinstance(v, memoryview):
                        normalized.append({"name": str(k), "bytes": v.tobytes()})
                    elif isinstance(v, str):
                        # If it's a base64 string, best-effort decode; otherwise skip
                        import base64

                        try:
                            normalized.append({"name": str(k), "bytes": base64.b64decode(v)})
                        except Exception:
                            continue
                    else:
                        # Unknown type — skip safely
                        continue
                except Exception:
                    continue
        return normalized

    # Case: iterable of image-like entries
    if isinstance(images_obj, Iterable):
        import base64

        for idx, item in enumerate(images_obj):
            if item is None:
                continue
            # tuple (name, bytes)
            if isinstance(item, tuple) and len(item) == 2:
                name, data = item
                if isinstance(data, memoryview):
                    data = data.tobytes()
                if isinstance(data, str):
                    # try base64
                    try:
                        data = base64.b64decode(data)
                    except Exception:
                        continue
                if isinstance(data, (bytes, bytearray)):
                    normalized.append({"name": str(name), "bytes": bytes(data)})
                continue

            # dict with possible keys
            if isinstance(item, Mapping):
                name = item.get("name") or item.get("filename") or f"image_{idx}"
                data = item.get("bytes") or item.get("data")
                if isinstance(data, memoryview):
                    data = data.tobytes()
                if isinstance(data, str):
                    try:
                        data = base64.b64decode(data)
                    except Exception:
                        continue
                if isinstance(data, (bytes, bytearray)):
                    normalized.append({"name": str(name), "bytes": bytes(data)})
        return normalized

    # Unknown shape
    return []


def extract_markdown_and_images(
    source: str | Path | bytes,
    image_output_dir: Optional[str | Path] = None,
) -> dict:
    """Convert a document to Markdown and gather images using MarkItDown.

    Parameters
    - source: Path to a file or raw bytes.
    - image_output_dir: Optional directory where extracted images will be saved.
      If provided, images will be written to disk and the returned image entries
      will include a "path" key with the saved location.

    Returns
    A dict with:
    - "markdown": str — the extracted Markdown text.
    - "images": list[dict] — each item has keys:
        - "name": str — suggested filename
        - "bytes": bytes — raw image bytes
        - "path": str (optional) — path where the image was saved (if requested)

    Raises
    - ImportError if `markitdown` is not installed.
    - FileNotFoundError if `source` is a path that does not exist.
    """

    try:
        from markitdown import MarkItDown  # type: ignore
    except Exception as exc:  # pragma: no cover - environment dependent
        raise ImportError(
            "markitdown is required. Install with: pip install \"markitdown[all]>=0.1.3\""
        ) from exc

    # Prepare input for MarkItDown
    md = MarkItDown()
    input_for_md: Any
    if isinstance(source, (bytes, bytearray)):
        input_for_md = bytes(source)
    else:
        p = Path(source)
        if not p.exists():
            raise FileNotFoundError(f"File not found: {p}")
        input_for_md = str(p)

    result = md.convert(input_for_md, keep_inline_images_in=True)

    print(result)

    # Extract markdown text across possible result shapes
    markdown_text: Optional[str] = None
    if hasattr(result, "markdown"):
        markdown_text = getattr(result, "markdown")
    elif isinstance(result, Mapping) and "markdown" in result:
        markdown_text = result["markdown"]
    elif hasattr(result, "text"):
        markdown_text = getattr(result, "text")
    elif isinstance(result, Mapping) and "text" in result:
        markdown_text = result["text"]

    if not isinstance(markdown_text, str):
        markdown_text = ""

    # Extract images
    images_obj: Any = None
    if hasattr(result, "images"):
        images_obj = getattr(result, "images")
    elif isinstance(result, Mapping) and "images" in result:
        images_obj = result["images"]

    images_list = _normalize_images(images_obj)

    # Optionally save images to disk
    if image_output_dir and images_list:
        out_dir = Path(image_output_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        used_names: set[str] = set()
        for idx, img in enumerate(images_list):
            name = img.get("name") or f"image_{idx}"
            # Avoid overwriting by ensuring unique names
            base = Path(name).name  # strip any directory
            stem = Path(base).stem
            suffix = Path(base).suffix or ".png"
            candidate = base
            attempt = 1
            while candidate in used_names or (out_dir / candidate).exists():
                candidate = f"{stem}_{attempt}{suffix}"
                attempt += 1
            used_names.add(candidate)
            out_path = out_dir / candidate
            with open(out_path, "wb") as f:
                f.write(img["bytes"])  # type: ignore[index]
            img["path"] = str(out_path)

    return {"markdown": markdown_text, "images": images_list}

if __name__ == "__main__":
    # create temp directory
    import tempfile

    temp_dir = tempfile.TemporaryDirectory()
    temp_dir_path = Path(temp_dir.name)
    result = extract_markdown_and_images("../tests/test_files/test.pdf", image_output_dir=temp_dir_path)

    print(result['markdown'])
    print(result['images'])
    print(temp_dir_path)