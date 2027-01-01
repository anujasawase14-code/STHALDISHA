"""Build the dashboard and its evidence snapshots for GitHub Pages."""

from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from backend import main


def build() -> None:
    output = ROOT / "site"
    output.mkdir(exist_ok=True)
    routes = {
        "api/health": main.health,
        "api/datasets": main.datasets,
        "api/assessment/summary": main.assessment_summary,
        "api/assessment/readiness": main.assessment_readiness,
        "api/datasets/spatial-validation": main.dataset_spatial_validation,
        "api/ratnagiri/landslide-history": main.ratnagiri_landslide_history,
    }
    for route, handler in routes.items():
        target = output / (route + ".json")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(handler(), ensure_ascii=False, indent=2), encoding="utf-8")

    html = (ROOT / "frontend/index.html").read_text(encoding="utf-8")
    html = html.replace("fetch(", "dashboardFetch(")
    html = html.replace(
        "const $=id=>document.getElementById(id);",
        "const dashboardFetch = path => fetch(new URL('.' + path + '.json', document.baseURI));\n"
        "const $=id=>document.getElementById(id);",
    )
    html = html.replace(
        '<div class="banner">',
        '<div class="banner">GitHub Pages · Evidence status is a snapshot from the latest deployment.</div>\n'
        '<div class="banner">',
        1,
    )
    (output / "index.html").write_text(html, encoding="utf-8")
    (output / ".nojekyll").touch()
    print(f"Dashboard written to {output}")


if __name__ == "__main__":
    build()
