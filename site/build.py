#!/usr/bin/env python3
"""Builds the GitHub Pages site into a folder (default: site/_site).

  site/build.py                  # uses GH_TOKEN or GITHUB_TOKEN when set, anonymous API otherwise
  site/build.py _site --require-releases-api

What it does:
- Copies the pages from site/src and fills in {{placeholders}}.
- Copies the logo from where it already lives (Assets/), so the site never holds its own drifting copy.
  The font lives in src/fonts since GroceryTracker, where it came from, left (decision 0019).
- <!-- if:key --> ... <!-- else --> ... <!-- end --> blocks show a part only when a value is set.

With --mirror-installers it also publishes the newest LaunchHeim Windows setups under downloads/,
because the Microsoft Store needs an installer URL that doesn't redirect (mirror_windows_setups).
LaunchHeim moved to CodeIsNotEvil/LaunchHeim on 2026-11-06 and its site mirrors its new releases; this
one keeps mirroring the releases made here, so Store submissions that point here keep working.

The workflow .github/workflows/site.yml runs this on every change to the site and whenever a release
is published (for the mirrored setups).

Placeholders: {{ key }} is escaped text, {{{ key }}} is HTML that build.py generated itself.
"""
import argparse
import hashlib
import html
import json
import os
import re
import shutil
import sys
import urllib.request
from datetime import datetime
from pathlib import Path

REPO = "CodeIsNotEvil/MyMonoRepo"
ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "site" / "src"

# Files the site shows, taken from their real homes.
ASSETS = {
  "img/c-logo.svg": ROOT / "Assets/c-logo/C-logo.svg",
}

# The name ending of a LaunchHeim Windows setup, for mirror_windows_setups.
LAUNCHHEIM_WINDOWS_SETUP = "-win-x64-setup.exe"


def fetch_releases(require: bool) -> list[dict]:
  token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
  request = urllib.request.Request(
    f"https://api.github.com/repos/{REPO}/releases?per_page=100",
    headers={"Accept": "application/vnd.github+json", "User-Agent": "CodeIsNotEvil-site-build"},
  )
  if token:
    request.add_header("Authorization", f"Bearer {token}")
  try:
    with urllib.request.urlopen(request, timeout=30) as response:
      return json.load(response)
  except Exception as error:  # noqa: BLE001 - any failure means "no release data"
    if require:
      raise SystemExit(f"Could not read the releases from GitHub: {error}")
    print(f"warning: no release data ({error}); the download page shows build instructions", file=sys.stderr)
    return []


# How many LaunchHeim releases keep their Windows setup on the site (see mirror_windows_setups).
MIRRORED_SETUPS = 3


def mirror_windows_setups(releases: list[dict], output: Path) -> list[str]:
  """Copies the Windows setup of the newest LaunchHeim releases onto the site.

  The Microsoft Store takes an EXE installer by URL and refuses one that redirects, and GitHub's release
  download links always redirect (to a short-lived signed address on another host). GitHub Pages serves
  files directly, so the setups are published at downloads/launchheim/<version>/<file>: versioned, so a
  URL handed to the Store never changes its file. The last few are kept rather than only the newest, so
  a submission still in review keeps working when the next release deploys the site. Each download is
  checked against the SHA-256 GitHub stores for it. Returns the published paths.
  """
  published = []
  launchheim = [r for r in releases if r["tag_name"].startswith("launchheim-v") and not r["draft"] and not r["prerelease"]]
  for release in launchheim[:MIRRORED_SETUPS]:
    asset = next((a for a in release["assets"] if a["name"].endswith(LAUNCHHEIM_WINDOWS_SETUP)), None)
    if asset is None:
      continue
    version = release["tag_name"].removeprefix("launchheim-v")
    relative = Path("downloads", "launchheim", version, asset["name"])
    target = output / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    request = urllib.request.Request(asset["browser_download_url"], headers={"User-Agent": "CodeIsNotEvil-site-build"})
    digest = hashlib.sha256()
    with urllib.request.urlopen(request, timeout=300) as response, target.open("wb") as file:
      while chunk := response.read(1024 * 1024):
        digest.update(chunk)
        file.write(chunk)
    algorithm, _, expected = (asset.get("digest") or "").partition(":")
    if algorithm == "sha256" and expected and digest.hexdigest() != expected:
      raise SystemExit(f"{asset['name']} does not match the SHA-256 GitHub stores for it.")
    published.append(relative.as_posix())
  return published


# A block whose body holds no other "if", so nested blocks resolve innermost first, one level per pass.
_BODY = r"((?:(?!<!-- if:).)*?)"
CONDITIONAL = re.compile(r"<!-- if:(\w+) -->" + _BODY + r"(?:<!-- else -->" + _BODY + r")?<!-- end -->", re.S)
PLACEHOLDER = re.compile(r"\{\{\s*(\w+)\s*\}\}")
RAW_PLACEHOLDER = re.compile(r"\{\{\{\s*(\w+)\s*\}\}\}")


def render(text: str, values: dict[str, str]) -> str:
  while True:
    resolved = CONDITIONAL.sub(lambda m: m.group(2) if values.get(m.group(1)) else (m.group(3) or ""), text)
    if resolved == text:
      break
    text = resolved
  if "<!-- if:" in text or "<!-- end -->" in text:
    raise SystemExit("Unbalanced <!-- if --> / <!-- end --> in a page.")

  def fill(match: re.Match) -> str:
    key = match.group(1)
    if key not in values:
      raise SystemExit(f"{{{{{key}}}}} has no value. Wrap it in <!-- if:... --> or add it to build.py.")
    return html.escape(values[key])

  def fill_raw(match: re.Match) -> str:
    key = match.group(1)
    if key not in values:
      raise SystemExit(f"{{{{{{{key}}}}}}} has no value. Add it to build.py.")
    return values[key]

  # Raw first, or {{ }} would match inside {{{ }}}.
  return PLACEHOLDER.sub(fill, RAW_PLACEHOLDER.sub(fill_raw, text))


ANCHOR_LINK = re.compile(r'href="#([^"]+)"')
ELEMENT_ID = re.compile(r'\bid="([^"]+)"')


def check(name: str, page: str) -> None:
  """Fails the build on a page that lost part of itself.

  A deleted stretch of template can leave the <!-- if --> markers balanced and still render. That
  happened to download.html on 2026-10-01: GroceryTracker's install steps and LaunchHeim's header were
  cut out, and the page went live mixing the two apps. Every in-page link still needs its target, and
  every section its end, so such a cut stops here.
  """
  ids = set(ELEMENT_ID.findall(page))
  missing = sorted(set(ANCHOR_LINK.findall(page)) - ids)
  if missing:
    raise SystemExit(f"{name}: links to #{', #'.join(missing)}, which the page doesn't have.")
  if page.count("<section") != page.count("</section>"):
    raise SystemExit(f"{name}: {page.count('<section')} <section> but {page.count('</section>')} </section>.")


def main() -> None:
  parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
  parser.add_argument("output", nargs="?", type=Path, default=ROOT / "site" / "_site")
  parser.add_argument("--require-releases-api", action="store_true", help="fail instead of falling back when GitHub can't be reached")
  parser.add_argument("--releases-json", type=Path, help="read releases from this file (the API's format) instead, to preview the page")
  parser.add_argument("--mirror-installers", action="store_true",
                      help=f"publish the Windows setups of the {MIRRORED_SETUPS} newest LaunchHeim releases under downloads/ (for the Microsoft Store)")
  args = parser.parse_args()

  releases = json.loads(args.releases_json.read_text()) if args.releases_json else fetch_releases(args.require_releases_api)
  values = {
    "repo_url": f"https://github.com/{REPO}",
    "year": str(datetime.now().year),
  }

  if args.output.exists():
    shutil.rmtree(args.output)
  for path in SOURCE.rglob("*"):
    target = args.output / path.relative_to(SOURCE)
    if path.is_dir():
      continue
    target.parent.mkdir(parents=True, exist_ok=True)
    if path.suffix == ".html":
      page = render(path.read_text(encoding="utf-8"), values)
      check(path.name, page)
      target.write_text(page, encoding="utf-8")
    else:
      shutil.copy2(path, target)
  for name, source in ASSETS.items():
    target = args.output / name
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, target)
  # Served as-is: no Jekyll processing of the output.
  (args.output / ".nojekyll").touch()

  if args.mirror_installers:
    for path in mirror_windows_setups(releases, args.output):
      print(f"Mirrored https://codeisnotevil.github.io/MyMonoRepo/{path}")

  print(f"Built {args.output}")


if __name__ == "__main__":
  main()
