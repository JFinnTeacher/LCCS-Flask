#!/usr/bin/env python3
"""Check a coursework submission against the filing rules in the SEC brief.

Usage:
    python check_submission.py my_project.zip
    python check_submission.py path/to/extracted_folder

What it checks (rules taken from the 2024 brief, so confirm them against this year's brief):
  - exactly two subfolders, named Artefact and Report
  - Report/index.html exists and every local link and image in it resolves
  - the report does not depend on the internet (it must be a local website, not an online one)
  - a video is included, is no bigger than 1 GB, and (if ffprobe is installed) no longer than 5 minutes
  - the report is within 2500 words
  - the Artefact folder has no junk (virtual environments, caches) and is not reliant on the internet
  - reminders about GDPR for any data files

It cannot check everything. The brief says to unzip on a DIFFERENT computer, disconnect it from the
internet, and open everything. Do that as well.
"""
import shutil
import subprocess
import sys
import tempfile
import zipfile
from html.parser import HTMLParser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import word_count

MAX_VIDEO_BYTES = 1_000_000_000            # 1 GB, rounded down to be safe
MAX_VIDEO_SECONDS = 300
VIDEO_EXT = {".mp4", ".webm", ".mov", ".m4v", ".avi", ".mkv"}
DATA_EXT = {".db", ".sqlite", ".sqlite3", ".csv", ".json", ".xlsx"}
JUNK = {"__pycache__", ".venv", "venv", "node_modules", ".git", ".pytest_cache", ".idea", ".vscode"}
EMBED_TAGS = {"script": "src", "link": "href", "img": "src", "video": "src", "audio": "src",
              "source": "src", "iframe": "src", "embed": "src", "object": "data"}


class Refs(HTMLParser):
    """Collect resource references (and link targets) from an HTML file."""
    def __init__(self):
        super().__init__()
        self.resources = []    # things the page LOADS: scripts, styles, images, video
        self.links = []        # <a href> targets

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in EMBED_TAGS and a.get(EMBED_TAGS[tag]):
            self.resources.append(a[EMBED_TAGS[tag]])
        if tag == "a" and a.get("href"):
            self.links.append(a["href"])
        if tag == "video" and a.get("poster"):
            self.resources.append(a["poster"])


def is_external(ref):
    r = ref.strip().lower()
    return r.startswith(("http://", "https://", "//", "ftp://"))


def refs_of(path):
    parser = Refs()
    parser.feed(path.read_text(encoding="utf-8", errors="replace"))
    return parser


def safe_extract(zip_path, dest):
    with zipfile.ZipFile(zip_path) as z:
        for name in z.namelist():
            target = (Path(dest) / name).resolve()
            if not str(target).startswith(str(Path(dest).resolve())):
                raise ValueError(f"unsafe path in zip: {name}")
        z.extractall(dest)


def find_root(base):
    """The zip should extract to ONE folder holding Artefact and Report."""
    base = Path(base)
    items = [p for p in base.iterdir() if not p.name.startswith(".")]
    if {p.name for p in items} & {"Artefact", "Report"}:
        return base
    dirs = [p for p in items if p.is_dir()]
    if len(dirs) == 1 and len(items) == 1:
        return dirs[0]
    return base


def video_seconds(path):
    if not shutil.which("ffprobe"):
        return None
    try:
        out = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
            capture_output=True, text=True, timeout=30)
        return float(out.stdout.strip())
    except (ValueError, subprocess.SubprocessError):
        return None


def check(root):
    results = []
    add = lambda status, msg: results.append((status, msg))
    root = Path(root)

    # 1. structure
    dirs = sorted(p.name for p in root.iterdir() if p.is_dir())
    files = sorted(p.name for p in root.iterdir() if p.is_file())
    if dirs == ["Artefact", "Report"]:
        add("PASS", "top level has exactly two folders: Artefact and Report")
    else:
        add("FAIL", f"expected exactly the folders Artefact and Report, found {dirs}")
    if files:
        add("WARN", f"loose files at the top level (only the two folders should be there): {files}")

    report, artefact = root / "Report", root / "Artefact"

    # 2. report
    index = report / "index.html"
    if not index.is_file():
        add("FAIL", "Report/index.html is missing")
    else:
        add("PASS", "Report/index.html found")
        sections, total = word_count.analyse(index.read_text(encoding="utf-8", errors="replace"))
        if not sections:
            add("WARN", 'no <section id="..."> in index.html, so words could not be counted by section')
        for status, msg in word_count.judge(sections, total):
            if msg.startswith("total") or status != "PASS":
                add(status, "words: " + msg)

    if report.is_dir():
        for html in sorted(report.rglob("*.html")):
            refs = refs_of(html)
            rel = html.relative_to(root)
            for ref in refs.resources:
                if is_external(ref):
                    add("FAIL", f"{rel} loads {ref}, which needs the internet. Save a local copy instead")
            for ref in refs.resources + refs.links:
                if is_external(ref) or ref.startswith(("#", "mailto:", "data:", "javascript:")):
                    continue
                if ref.startswith("/"):
                    add("FAIL", f"{rel} uses the absolute path {ref}, which breaks when opened from a file")
                    continue
                target = (html.parent / ref.split("#")[0].split("?")[0])
                if not target.exists():
                    add("FAIL", f"{rel} links to {ref}, which does not exist")

        # 3. video
        videos = [p for p in report.rglob("*") if p.suffix.lower() in VIDEO_EXT]
        if not videos:
            add("FAIL", "no video file found inside Report (it must be inside the folder, not hosted online)")
        for v in videos:
            size = v.stat().st_size
            mb = size / 1_000_000
            add("FAIL" if size > MAX_VIDEO_BYTES else "PASS", f"video {v.name}: {mb:.1f} MB (limit 1000 MB)")
            secs = video_seconds(v)
            if secs is None:
                add("WARN", f"could not measure the length of {v.name}. Check by hand: 5 minutes maximum")
            else:
                add("FAIL" if secs > MAX_VIDEO_SECONDS else "PASS",
                    f"video {v.name}: {secs / 60:.1f} minutes (limit 5)")

    # 4. artefact
    if not artefact.is_dir():
        add("FAIL", "Artefact folder is missing")
    else:
        all_files = [p for p in artefact.rglob("*") if p.is_file()]
        if not all_files:
            add("FAIL", "Artefact folder is empty")
        junk = sorted({part for p in artefact.rglob("*") for part in p.relative_to(artefact).parts if part in JUNK})
        if junk:
            add("WARN", f"remove clutter from Artefact: {junk}")
        online = 0
        for html in artefact.rglob("*.html"):
            for ref in refs_of(html).resources:
                if is_external(ref):
                    online += 1
                    add("WARN", f"{html.relative_to(root)} loads {ref}. Examiners may be offline, so keep a local copy")
        if not online:
            add("PASS", "no HTML in Artefact depends on an external web address")
        data = sorted(p.relative_to(root).as_posix() for p in all_files if p.suffix.lower() in DATA_EXT)
        if data:
            add("WARN", f"GDPR reminder: check these data files are anonymised: {data[:6]}")
        add("PASS", f"Artefact contains {len(all_files)} files. Is the main program named in your report?")
    return results


def main(argv):
    if len(argv) != 1:
        print(__doc__)
        return 2
    target = Path(argv[0])
    tmp = None
    try:
        if target.suffix.lower() == ".zip":
            tmp = tempfile.mkdtemp(prefix="submission_check_")
            safe_extract(target, tmp)
            root = find_root(tmp)
            print(f"Checked zip: {target.name} ({target.stat().st_size / 1_000_000:.1f} MB)\n")
        elif target.is_dir():
            root = find_root(target)
        else:
            print("Give me a .zip file or a folder.")
            return 2
        results = check(root)
    finally:
        if tmp:
            shutil.rmtree(tmp, ignore_errors=True)
    for status, msg in results:
        print(f"[{status}] {msg}")
    fails = sum(1 for s, _ in results if s == "FAIL")
    warns = sum(1 for s, _ in results if s == "WARN")
    print(f"\n{fails} problem(s), {warns} warning(s).")
    print("Now do the manual check from the brief: unzip on a different computer, disconnect it from the "
          "internet, and open the report, the video and the artefact.")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
