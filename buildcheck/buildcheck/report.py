"""Render a report dict to HTML (Jinja2) and optionally PDF (headless Chromium via Node Playwright)."""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

from . import presentation

TEMPLATES = Path(__file__).parent / "templates"
PDF_SCRIPT = Path(__file__).parent / "html_to_pdf.cjs"

_env = Environment(loader=FileSystemLoader(TEMPLATES), autoescape=select_autoescape(["html", "j2"]))


def render_html(report: dict) -> str:
    """Customer report: four core pages plus a technical appendix, built by the presentation layer."""
    return _env.get_template("report.html.j2").render(view=presentation.build(report))


def write_outputs(report: dict, out_dir: Path, stem: str, pdf: bool = False) -> dict[str, Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = {"json": out_dir / f"{stem}.json", "html": out_dir / f"{stem}.html"}
    paths["json"].write_text(json.dumps(report, indent=1, default=str))
    paths["html"].write_text(render_html(report))
    if pdf:
        if not shutil.which("node"):
            raise RuntimeError("PDF output needs Node.js with Playwright")
        paths["pdf"] = out_dir / f"{stem}.pdf"
        subprocess.run(["node", str(PDF_SCRIPT), str(paths["html"].resolve()), str(paths["pdf"].resolve())],
                       check=True, timeout=120)
    return paths
