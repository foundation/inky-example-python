from __future__ import annotations

import html
import logging
from pathlib import Path
from typing import Any

import inky
from inky import BuildResult

logger = logging.getLogger(__name__)


class EmailRenderer:
    """Builds the emails of the app. One instance for the whole app."""

    def __init__(
        self,
        emails_dir: str | Path,
        variables: dict[str, str] | None = None,
    ) -> None:
        """
        emails_dir: the folder with the .inky files (emails/src/emails)
        variables:  theme values from your settings, such as a brand color
        """
        self._emails_dir = Path(emails_dir)
        self._variables = dict(variables or {})

    def render(self, name: str, data: dict[str, Any] | None = None) -> BuildResult:
        """An email that is a file: render("receipt", {...}) builds receipt.inky."""
        file = self._emails_dir / f"{name}.inky"
        if not file.is_file():
            raise ValueError(f"There is no email named '{name}'.")

        return self._build(file.read_text(encoding="utf-8"), data)

    def render_body(
        self,
        body: str,
        title: str,
        data: dict[str, Any] | None = None,
    ) -> BuildResult:
        """An email whose body is a string, such as text from your database."""
        # The title goes into an attribute, so escape it.
        layout = '<layout src="../layouts/default.html" title="{}">'.format(
            html.escape(title)
        )

        return self._build(layout + "\n" + body, data)

    def _build(self, source: str, data: dict[str, Any] | None) -> BuildResult:
        result = inky.build(
            source,
            str(self._emails_dir),
            data=data or {},
            variables=self._variables,
            plain_text=True,
        )

        for warning in result.warnings:
            logger.warning("Inky: %s", warning)

        return result
