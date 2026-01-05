"""
Title generation using Pydantic AI.

This module exposes a single function `generate_title(body: str) -> str` that uses
Pydantic AI as the LLM interface to produce a concise, high‑quality blog post
title from the given body text.

Requirements:
- `pydantic-ai` and an LLM provider supported by it (e.g. Google Gemini via
  `GOOGLE_API_KEY`).

Example:
    from rally_ai.gen_title import generate_title

    body = (
        "In this post we explore practical tips for improving Python performance, "
        "including profiling hotspots, leveraging vectorized operations with NumPy, "
        "and using async for I/O-bound tasks."
    )
    print(generate_title(body))
"""
from __future__ import annotations

import re

from pydantic_ai import Agent
from pydantic_ai.models.google import GoogleModel
from pydantic_ai.providers.google import GoogleProvider
from .settings import get_settings


def _clean_title(text: str, max_len: int) -> str:
    """Post-process the raw LLM output into a neat single-line title.

    - Strips quotes and surrounding whitespace
    - Collapses internal whitespace
    - Removes trailing period
    - Enforces `max_len` with a soft word-boundary trim (adds ellipsis only if
      absolutely necessary)
    """
    t = text.strip()
    # Remove surrounding quotes/backticks if present
    if (t.startswith(("'", '"', "`")) and t.endswith(("'", '"', "`"))) and len(t) >= 2:
        t = t[1:-1].strip()
    # Collapse whitespace and replace newlines
    t = re.sub(r"\s+", " ", t)
    # Remove a trailing period (not exclamation or question mark)
    if t.endswith("."):
        t = t[:-1]

    if len(t) <= max_len:
        return t

    # Soft trim at the last space before max_len; fall back to hard cut
    cut = t.rfind(" ", 0, max_len)
    if cut == -1:
        cut = max_len
    trimmed = t[:cut].rstrip()
    # Only add ellipsis if we actually dropped content
    return (trimmed + "…") if len(trimmed) < len(t) else trimmed


def gen_title(body: str, *, model: str | None = None, max_len: int = 80) -> str:
    """Generate a concise, compelling blog post title from `body` using Pydantic AI.

    Configuration is read from `rally_ai.settings.Settings` (via `get_settings()`),
    which loads from environment variables and an optional `.env` file.

    Parameters:
        body: The full text of the blog post.
        model: Optional override for the LLM model identifier. If not provided,
               the value from settings is used (defaults to "gemini-2.5-flash").
        max_len: Maximum character length target for the title (default: 80).

    Returns:
        A single-line title string.

    Notes:
        - Set `RALLY_GOOGLE_API_KEY` (or `GOOGLE_API_KEY`) in your environment or
          `.env` file so the Google provider can authenticate.
        - You can set `RALLY_MODEL` in `.env` to change the default model.
    """
    system_prompt = (
        "You are an expert blog editor. Given a post's body, you craft a single, "
        "clear, non-clickbait title that accurately reflects the content. "
        "Prefer specific, informative phrasing over hype. Use Title Case except "
        "for short articles and prepositions. Keep it within the requested "
        "character limit. Output only the title with no quotes."
    )

    user_prompt = (
        f"Write a compelling, accurate blog post title in <= {max_len} characters.\n"
        "Constraints:\n"
        "- One line only, no surrounding quotes.\n"
        "- Avoid clickbait and overly vague phrasing.\n"
        "- Prefer clarity and specificity.\n\n"
        "Body:\n"
        f"{body}\n\n"
        "Return only the title."
    )

    model_name = model or settings.model
    provider = GoogleProvider(api_key=settings.google_api_key)
    model_obj = GoogleModel(model_name, provider=provider)
    agent = Agent(model_obj, system_prompt=system_prompt)
    result = agent.run_sync(user_prompt=user_prompt, output_type=str)
    raw_title = result.output
    return _clean_title(raw_title, max_len)
