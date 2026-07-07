#!/usr/bin/env python3
"""
NORTHSTAR brand book PDF builder.

Renders shared/templates/brand-book.html.j2 with a context assembled from a
kit option's contract JSONs, then prints to PDF.

Usage:
  python3 shared/scripts/build_pdf.py \
      --project projects/{slug}-{date} \
      --option 1 \
      --out projects/{slug}-{date}/04-kit-options/option-1/brand-book.pdf

Renderer: WeasyPrint (pip install weasyprint jinja2). Fallback: headless
chromium --print-to-pdf if WeasyPrint is unavailable.

The pdf-producer agent prepares `option-{N}/book-context.json` (see
agents/pdf-producer.md); this script only validates, renders, and reports.
It NEVER invents content — missing required context keys are a hard error.
"""
import argparse, json, os, shutil, subprocess, sys, tempfile

REQUIRED_KEYS = [
    "brand", "meta", "toc", "palette", "typography", "foundation",
    "logos", "logo_rules", "colors", "color_notes", "type_samples",
    "type_scale", "imagery", "voice", "applied", "strategy",
]


def fail(msg: str) -> None:
    print(f"BUILD FAILED: {msg}", file=sys.stderr)
    sys.exit(1)


def load_context(project: str, option: int) -> dict:
    path = os.path.join(project, "04-kit-options", f"option-{option}", "book-context.json")
    if not os.path.exists(path):
        fail(f"missing {path} — pdf-producer must assemble it first")
    with open(path, encoding="utf-8") as f:
        ctx = json.load(f)
    missing = [k for k in REQUIRED_KEYS if k not in ctx]
    if missing:
        fail(f"book-context.json missing keys: {missing}")
    # Resolve image paths to absolute; every referenced image must exist.
    broken = []
    def resolve(entry: dict, key: str = "file") -> None:
        if key in entry and entry[key]:
            p = entry[key] if os.path.isabs(entry[key]) else os.path.join(project, entry[key])
            if os.path.exists(p):
                entry[key] = "file://" + os.path.abspath(p).replace(os.sep, "/")
            else:
                broken.append(entry[key])
    for logo in ctx["logos"]:
        resolve(logo)
    for img in ctx["imagery"].get("images", []):
        resolve(img)
    for app in ctx["applied"]:
        resolve(app)
    if ctx["brand"].get("logo_primary"):
        holder = {"file": ctx["brand"]["logo_primary"]}
        resolve(holder)
        ctx["brand"]["logo_primary"] = holder["file"] if not broken or holder["file"].startswith("file://") else ""
    if broken:
        fail(f"referenced images missing on disk: {broken}")
    return ctx


def render_html(ctx: dict) -> str:
    try:
        from jinja2 import Environment, FileSystemLoader, StrictUndefined
    except ImportError:
        fail("jinja2 not installed: pip install jinja2")
    tpl_dir = os.path.join(os.path.dirname(__file__), "..", "templates")
    env = Environment(loader=FileSystemLoader(tpl_dir), undefined=StrictUndefined)
    try:
        return env.get_template("brand-book.html.j2").render(**ctx)
    except Exception as e:  # undefined template variable means incomplete context
        fail(f"template render error (incomplete context?): {e}")


def find_chromium() -> str | None:
    names = ["chromium", "chromium-browser", "google-chrome", "chrome", "msedge"]
    for name in names:
        found = shutil.which(name)
        if found:
            return found
    if sys.platform.startswith("win"):
        candidates = [
            os.path.join(os.environ.get("PROGRAMFILES", r"C:\Program Files"), "Google", "Chrome", "Application", "chrome.exe"),
            os.path.join(os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)"), "Google", "Chrome", "Application", "chrome.exe"),
            os.path.join(os.environ.get("LOCALAPPDATA", ""), "Google", "Chrome", "Application", "chrome.exe"),
            os.path.join(os.environ.get("PROGRAMFILES", r"C:\Program Files"), "Microsoft", "Edge", "Application", "msedge.exe"),
            os.path.join(os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)"), "Microsoft", "Edge", "Application", "msedge.exe"),
            os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "Edge", "Application", "msedge.exe"),
        ]
        for candidate in candidates:
            if candidate and os.path.exists(candidate):
                return candidate
    return None


def to_pdf(html: str, out_path: str) -> str:
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    chrome = find_chromium()
    prefer_browser = sys.platform.startswith("win") and chrome and os.environ.get("NORTHSTAR_PREFER_WEASYPRINT") != "1"
    if not prefer_browser:
        try:
            from weasyprint import HTML  # type: ignore
            HTML(string=html, base_url=".").write_pdf(out_path)
            return "weasyprint"
        except ImportError:
            pass
        except Exception as e:
            print(f"weasyprint failed ({e}); trying chromium fallback", file=sys.stderr)
    if not chrome:
        fail("no PDF renderer: pip install weasyprint, or install chromium")
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as f:
        f.write(html)
        tmp = f.name
    r = subprocess.run(
        [chrome, "--headless", "--disable-gpu", "--no-sandbox",
         f"--print-to-pdf={out_path}", "--no-pdf-header-footer", "file://" + tmp],
        capture_output=True, timeout=120,
    )
    os.unlink(tmp)
    if r.returncode != 0 or not os.path.exists(out_path):
        fail(f"chromium print failed: {r.stderr.decode()[:300]}")
    return "chromium"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--option", type=int, required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    ctx = load_context(args.project, args.option)
    html = render_html(ctx)
    engine = to_pdf(html, args.out)
    size_kb = os.path.getsize(args.out) // 1024
    print(json.dumps({"status": "ok", "engine": engine, "pdf": args.out, "size_kb": size_kb}))


if __name__ == "__main__":
    main()
