"""
A small production-shaped wrapper around inky.build: one theme, one
template directory, optional shell caching.

The theme is linked per-render by splicing a `<link rel="stylesheet">`
into the raw template source before it goes to inky.build -- see
_inject_theme_link() for why that has to branch on the template's shape
(layout-based vs. full-document vs. bare fragment).

This is the class you'd adapt inside a CMS or app -- see examples 09
(transactional set) and 10 (Jinja2 integration) for usage.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import sys
from typing import Any, Optional

# Make `import inky` work when this module is imported without
# bootstrap.py having run first. bootstrap.py is in the repo root, one
# folder up. It decides where the `inky` package comes from: the installed
# `inky-email` package, or a local checkout when INKY_LOCAL=1.
_ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

import bootstrap  # noqa: E402,F401
import inky  # noqa: E402


class EmailRenderer:
    def __init__(self, template_dir: str, theme_path: str, cache_dir: Optional[str] = None):
        self.template_dir = template_dir
        self.theme_path = theme_path
        self.cache_dir = cache_dir

    def render(
        self,
        template: str,
        data: Optional[dict[str, Any]] = None,
        options: Optional[dict[str, Any]] = None,
    ) -> "inky.BuildResult":
        """
        Build one template. `data` is merged into the template (MiniJinja,
        Jinja2/Twig-compatible syntax). The build always gets `data`, also
        when it is empty, so a {{ }} tag never stays in the email as text.
        Warnings go to stderr; failures raise inky.InkyBuildError
        (warnings attached).

        Note: a cache HIT below returns early with an empty warnings list
        -- it never re-runs inky.build(), so it has nothing to report.
        Warnings are only ever surfaced on the build that originally
        produced the cached entry; a warm run reporting zero warnings is
        not itself evidence that the template is warning-clean.
        """
        path = os.path.join(self.template_dir, template)
        with open(path, "r", encoding="utf-8") as f:
            source = f.read()

        href = self._relative_theme_href()
        source = self._inject_theme_link(source, href)

        merged_options: dict[str, Any] = {"plain_text": True}
        merged_options.update(options or {})
        # Inky fills in the {{ }} tags only when the options have `data`.
        # An empty dict counts as data, so always pass one.
        merged_options["data"] = data or {}

        cache_path = None
        if self.cache_dir is not None:
            with open(self.theme_path, "r", encoding="utf-8") as f:
                theme_source = f.read()
            key_material = source + "|" + theme_source + "|" + json.dumps(merged_options, sort_keys=True)
            key = hashlib.sha256(key_material.encode("utf-8")).hexdigest()
            cache_path = os.path.join(self.cache_dir, f"{key}.json")
            if os.path.isfile(cache_path):
                with open(cache_path, "r", encoding="utf-8") as f:
                    hit = json.load(f)
                return inky.BuildResult(html=hit["html"], text=hit["text"], warnings=[])

        result = inky.build(source, self.template_dir, **merged_options)
        for warning in result.warnings:
            print(f"warning: {warning}", file=sys.stderr)

        if cache_path is not None:
            os.makedirs(self.cache_dir, exist_ok=True)
            with open(cache_path, "w", encoding="utf-8") as f:
                json.dump({"html": result.html, "text": result.text}, f)

        return result

    def _inject_theme_link(self, source: str, href: str) -> str:
        """
        Splice a `<link rel="stylesheet" href="...">` for the renderer's theme
        into the raw template source, before it is handed to inky.build.

        This has to branch on the *shape* of the incoming template, because
        a naive `source.replace("</head>", ...)` -- the naive first attempt
        -- silently does nothing on the most common shape in this suite: a
        layout-based template.

        Background: every real template here starts with
        `<layout src="...">` (see shared/layout.html and examples 09/10).
        inky-core's `process_layout` (crates/inky-core/src/include.rs) finds
        that opening tag and keeps only the content AFTER it -- anything
        textually before the tag in the source string is simply discarded,
        never making it into the resolved document. The `</head>` tag itself
        lives inside the *layout file*, not in the child template we're
        given here, so a child-template-only replace("</head>", ...) never
        finds a match: no error, no warning, just a compiled page with no
        theme. That's the bug this method exists to fix.

        The fix relies on two things confirmed empirically against
        inky-core: (1) content placed immediately after the `<layout ...>`
        tag is exactly what flows into the layout's `<yield>` slot, so a
        `<link>` inserted there ends up in the final document; and (2)
        inky-core's SCSS extractor (`extract_scss_sources` in
        crates/inky-core/src/scss.rs) scans the *entire* layout-resolved
        document for `<link href="*.scss">` -- the tag does NOT need to be
        inside `<head>` to be found, compiled, and stripped. So inserting
        right after the layout tag is both sufficient and safe.

        Three cases, in priority order:

        1. Layout-based template (`<layout ...>` as the opening tag): insert
           the link immediately after that tag's closing `>`. This is the
           fixed case above.
        2. Full-document template (no `<layout>`, but has a literal
           `</head>`): insert the link just before `</head>`. This was the
           old (and still correct, for this shape) behavior.
        3. Bare fragment (neither of the above): prepend the link to the
           source. The SCSS extractor finds and strips a leading `<link>`
           just as well as one embedded deeper in the document.
        """
        link = f'<link rel="stylesheet" href="{href}">'

        match = re.search(r"<layout\s[^>]*>", source, re.IGNORECASE)
        if match:
            insert_at = match.end()
            return source[:insert_at] + f"\n{link}" + source[insert_at:]

        if "</head>" in source:
            return source.replace("</head>", f"{link}\n</head>")

        return f"{link}\n{source}"

    def _relative_theme_href(self) -> str:
        # Themes live outside templateDir; compute the href base_path resolves.
        # (Verified in Task 1: the pipeline resolves hrefs relative to base_path.)
        theme_real = os.path.realpath(self.theme_path)
        dir_real = os.path.realpath(self.template_dir)
        if theme_real.startswith(dir_real + "/"):
            return theme_real[len(dir_real) + 1 :]
        # Fall back to a relative traversal computed from the two paths.
        return self._relative_path(dir_real, theme_real)

    @staticmethod
    def _relative_path(from_dir: str, to_path: str) -> str:
        from_parts = [p for p in from_dir.rstrip("/").split("/") if p != ""]
        to_parts = [p for p in to_path.split("/") if p != ""]
        while from_parts and to_parts and from_parts[0] == to_parts[0]:
            from_parts.pop(0)
            to_parts.pop(0)
        return "../" * len(from_parts) + "/".join(to_parts)
