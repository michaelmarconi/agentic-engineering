#!/usr/bin/env python3
"""Save a Claude Design canvas into a design's folder, and make a new canvas from it again.

`/design` keeps each design as a complete saved copy of the canvas it was made on, in
docs/designs/<subject>.design/, so it shows with no network and nothing in the repository points
back to the canvas (docs/adrs/0073). Claude does the connector calls, since a script can't reach
the connector; this script does everything that must be exact. It uses no network.

Commands:

- `save <design folder> --from <download folder> [--title <title>]`: the download folder holds
  what Claude downloaded from the canvas: its `project/` files and the type's
  `artifact-type/dc-runtime.js`, as the connector's read_file saves them, and each image a frame
  addresses as `/_blob/<id>`, saved as `<id>.<extension>` at the folder's top. It rewrites the
  design's `canvas/` whole: every project file, the page script as `support.js`, and each image
  under `assets/`, named by its content's hash, with every `/_blob/<id>` rewritten to it. It
  writes `design.md`: a new one, from --title, as `Draft 📝`; or, for one already there, it keeps
  everything but its status, date and Frames table, sets `Draft 📝` with today's date, and keeps
  the Shows words of each frame still there. Frames follow the canvas's order, each named
  `<subject>/<its title in lowercase words joined by hyphens>`. On the first save in a repository
  it writes docs/designs/.gitattributes, so GitHub folds the saved canvases away in pull requests.
  It refuses, changing nothing, when an image is missing, when two titles give one frame name, when
  a new design has no title, or when the folder is not docs/designs/<subject>.design/ named by the
  rule the status hook applies.
- `fonts <design folder> --from <font folder>`: saves the Google Fonts the frames link to. It
  lists each file still to download, as `Download <address> to <font folder>/<name>`: first each
  stylesheet, then each font file the stylesheets name. Run it again once they are downloaded.
  When none is missing, it copies them into `canvas/fonts/`, drops any font an earlier save left
  there that no stylesheet names now, points each stylesheet at the saved font files and each
  frame's link at the saved stylesheet, keeping the original address in `data-source-href` for
  `rebuild`.
- `offline <design folder>`: lists every address in the saved canvas that would load from the
  network (a `src`, `srcset` or `poster`, a stylesheet or icon `<link>`, a CSS `url()` or
  `@import`, from another site or from the root of the one serving the page; a link to a web
  page, and a `preconnect` or `dns-prefetch` hint, load nothing), every font a frame names first that no saved `@font-face` provides, and
  every font list that names no font at all, leaving the look to the device.
- `rebuild <design folder> --to <folder>`: writes the files a new canvas needs under
  `<folder>/project/`, with the original Google Fonts links back and the page script as
  `./support.js`, and prints each image to upload.
- `pointers <folder> --map <file>`: after uploading, writes each image's new address in. The map
  file is JSON, `{"<image name>": "/_blob/<id>"}`.

Exit codes: 0 done; 1 `offline` found something that loads from the network or a font left to
the device; 2 refused, with the reason on stdout; 3 `fonts` still has files to download.
"""

import argparse
import datetime
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
import unicodedata

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "scripts"))
import status_check  # noqa: E402

BLOB = re.compile(r"/_blob/([A-Za-z0-9_-]+)")
TEXT = (".html", ".htm", ".css", ".json", ".js", ".svg", ".md", ".txt")
SUPPORT = re.compile(r'(<script\s+src=")(?:\./|(?:\.\./)+)?support\.js(")')
# What the save adds, apart from the canvas's own files: each image named by its content's hash,
# and each Google font file and stylesheet `fonts` saves, named by its address's hash.
SAVED_IMAGE = re.compile(r"^[0-9a-f]{16}\.[A-Za-z0-9]+$")
SAVED_FONT = re.compile(r"^[0-9a-f]{12}\.(?:css|woff2|woff|ttf|otf)$")
ASSET_REF = re.compile(r"(?:\.\./)*assets/([0-9a-f]{16}\.[A-Za-z0-9]+)")
LINK_TAG = re.compile(r"<link\b[^>]*>", re.I)
FONT_REF = re.compile(r"fonts/([0-9a-f]{12}\.(?:css|woff2|woff|ttf|otf))")
ATTR = r'\s{0}\s*=\s*"([^"]*)"'
GOOGLE_CSS = "https://fonts.googleapis.com/"
CSS_URL = re.compile(r"url\(\s*(['\"]?)([^'\")]+)\1\s*\)")
GENERIC = {"serif", "sans-serif", "monospace", "cursive", "fantasy", "system-ui", "ui-serif",
           "ui-sans-serif", "ui-monospace", "ui-rounded", "emoji", "math", "fangsong", "-apple-system",
           "blinkmacsystemfont", "inherit", "initial", "unset", "revert"}
ROW = re.compile(r"^\|\s*`([^`]+)`([^|]*)\|[^|]*\|(.*)\|\s*$")
ATTRIBUTES = "*/canvas/** linguist-generated\n"
# Said above every Frames table, so a reader new to designs knows what a row is.
FRAMES_INTRO = "Each frame is one screen in one state, saved as a page under `canvas/` that opens in a browser."


class Refused(Exception):
    """The command can't do what was asked; the reason says why."""


def today():
    """Today's date on this machine, as YYYY-MM-DD."""
    return datetime.date.today().isoformat()


def slug(words):
    """Lowercase words of letters and digits joined by hyphens, accents dropped."""
    plain = unicodedata.normalize("NFKD", words)
    plain = "".join(c for c in plain if not unicodedata.combining(c)).lower()
    return "-".join(word for word in re.split(r"[\W_]+", plain) if word)


def read_text(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def write_text(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def depth_prefix(relative):
    """`../` once for each folder a file sits in below the canvas's top."""
    return "../" * relative.replace(os.sep, "/").count("/")


def files_under(top):
    """Every file under top, as paths relative to it, in a stable order."""
    found = []
    for folder, dirs, names in os.walk(top):
        dirs.sort()
        for name in sorted(names):
            found.append(os.path.relpath(os.path.join(folder, name), top))
    return found


def frames_of(index, subject):
    """[(frame name, file)] in the canvas's order; Refused when two titles give one name."""
    boards = index.get("boards") or {}
    order = [path for path in index.get("order") or [] if path in boards]
    order += [path for path in boards if path not in order]
    frames, seen = [], {}
    for path in order:
        base = os.path.basename(path)
        title = (boards[path] or {}).get("title") or (base[:-len(".dc.html")] if base.endswith(".dc.html")
                                                     else os.path.splitext(base)[0])
        if not slug(title):
            raise Refused(f"The frame {path} is titled {title!r}, which gives no words to name it by. "
                          "Retitle it on the canvas in words, then save again.")
        name = f"{subject}/{slug(title)}"
        if name in seen:
            raise Refused(f"The frames {seen[name]} and {path} both give the name {name}. Retitle one on the "
                          "canvas, then save again.")
        seen[name] = path
        frames.append((name, path))
    return frames


def check_folder(folder, title_text):
    """Refused unless the folder is docs/designs/<subject>.design/ and named by the rule."""
    path = os.path.join(os.path.abspath(folder), "design.md")
    if not status_check.is_design(path):
        raise Refused(f"{folder} is not a design's folder: a design is kept in docs/designs/<subject>.design/.")
    problem = status_check.name_problem(path, "design", title_text, new=title_text is not None)
    if problem:
        raise Refused(problem)


def new_design_md(title, frames):
    return (
        "---\n"
        "# Change status only through the agentic plugin's skills, which check each change; a change made by hand is not checked.\n"
        f"type: Design\nstatus: {status_check.DRAFT}\ndate: {today()}\n---\n\n# {title}\n\n"
        f"## Frames\n\n{FRAMES_INTRO}\n\n{frames_table(frames, {})}\n## Open questions\n\nNone.\n"
    )


def frames_table(frames, shows, notes=None):
    notes = notes or {}
    rows = "".join(f"| `{name}`{notes.get(name, ' ')}| `canvas/{path}` | {shows.get(name, '')} |\n"
                   for name, path in frames)
    return "| Frame | File | Shows |\n|---|---|---|\n" + rows


def headings(lines):
    """{index: heading line} for each heading outside a code fence."""
    found, fence = {}, None
    for i, line in enumerate(lines):
        mark = re.match(r"^\s*(```|~~~)", line)
        if mark:
            fence = None if fence == mark.group(1) else (fence or mark.group(1))
        elif fence is None and line.startswith("#"):
            found[i] = line.strip()
    return found


def frontmatter_set(text, key, value):
    """Set `key: value` in the frontmatter block alone, adding the line before its end if missing."""
    lines = text.splitlines(keepends=True)
    if not lines or lines[0].strip() != "---":
        return text
    end = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), None)
    if end is None:
        return text
    for i in range(1, end):
        if re.match(rf"^{key}\s*:", lines[i]):
            lines[i] = f"{key}: {value}\n"
            return "".join(lines)
    lines.insert(end, f"{key}: {value}\n")
    return "".join(lines)


def updated_design_md(text, frames):
    shows, notes = {}, {}
    for line in status_check.section(text, "Frames") or []:
        row = ROW.match(line)
        if row:
            notes[row.group(1).strip()] = row.group(2) if row.group(2).strip() else " "
            shows[row.group(1).strip()] = row.group(3).strip()
    text = frontmatter_set(text, "status", status_check.DRAFT)
    text = frontmatter_set(text, "date", today())
    lines = text.splitlines(keepends=True)
    marks = headings(lines)
    start = next((i for i, line in marks.items() if line.lower() == "## frames"), None)
    table = f"## Frames\n\n{FRAMES_INTRO}\n\n{frames_table(frames, shows, notes)}\n"
    if start is None:
        end_at = next((i for i, line in marks.items() if line.lower() == "## open questions"), len(lines))
        return "".join(lines[:end_at]) + table + "".join(lines[end_at:])
    end = next((i for i in sorted(marks) if i > start and re.match(r"^#{1,2} ", marks[i])), len(lines))
    return "".join(lines[:start]) + table + "".join(lines[end:])


def save(folder, download, title):
    """Save the downloaded canvas into the design's folder; see the module docstring."""
    folder = os.path.abspath(folder)
    design_md = os.path.join(folder, "design.md")
    existing = read_text(design_md) if os.path.exists(design_md) else None
    if existing is None and not title:
        raise Refused("A new design needs a title: give --title.")
    check_folder(folder, None if existing is not None else f"# {title}\n")
    project = os.path.join(download, "project")
    runtime = os.path.join(download, "artifact-type", "dc-runtime.js")
    index_path = os.path.join(project, "canvas.json")
    if not os.path.isfile(index_path) or not os.path.isfile(runtime):
        raise Refused(f"{download} must hold project/canvas.json and artifact-type/dc-runtime.js, as read_file saves them.")
    index = json.loads(read_text(index_path))
    subject = os.path.basename(folder)[:-len(".design")]
    frames = frames_of(index, subject)
    images = {}
    for name in os.listdir(download):
        stem, ext = os.path.splitext(name)
        if os.path.isfile(os.path.join(download, name)) and ext:
            images[stem] = os.path.join(download, name)
    sources = files_under(project)
    wanted = set()
    for relative in sources:
        if relative.endswith(TEXT):
            wanted.update(BLOB.findall(read_text(os.path.join(project, relative))))
    missing = sorted(blob for blob in wanted if blob not in images)
    if missing:
        raise Refused("These images are addressed by the canvas but not downloaded; read each with read_asset "
                      f"into {download}, then save again: " + ", ".join(f"/_blob/{blob}" for blob in missing))
    os.makedirs(os.path.dirname(folder), exist_ok=True)
    staging = tempfile.mkdtemp(prefix=".canvas-", dir=os.path.dirname(folder))
    try:
        saved = {}
        for blob in sorted(wanted):
            with open(images[blob], "rb") as f:
                content = f.read()
            name = hashlib.sha256(content).hexdigest()[:16] + os.path.splitext(images[blob])[1].lower()
            os.makedirs(os.path.join(staging, "assets"), exist_ok=True)
            with open(os.path.join(staging, "assets", name), "wb") as f:
                f.write(content)
            saved[blob] = name
        for relative in sources:
            source, target = os.path.join(project, relative), os.path.join(staging, relative)
            if not relative.endswith(TEXT):
                os.makedirs(os.path.dirname(target), exist_ok=True)
                shutil.copyfile(source, target)
                continue
            up = depth_prefix(relative)
            text = BLOB.sub(lambda m: f"{up}assets/{saved[m.group(1)]}", read_text(source))
            if relative.endswith((".html", ".htm")):
                text = SUPPORT.sub(lambda m: f"{m.group(1)}{up or './'}support.js{m.group(2)}", text)
            write_text(target, text)
        shutil.copyfile(runtime, os.path.join(staging, "support.js"))
        canvas_dir = os.path.join(folder, "canvas")
        old_fonts = os.path.join(canvas_dir, "fonts")
        if os.path.isdir(old_fonts):
            # Fonts saved by `fonts` are kept; the canvas's own fonts, just copied, win.
            for relative in files_under(old_fonts):
                target = os.path.join(staging, "fonts", relative)
                if not os.path.exists(target):
                    os.makedirs(os.path.dirname(target), exist_ok=True)
                    shutil.copyfile(os.path.join(old_fonts, relative), target)
        if os.path.isdir(canvas_dir):
            shutil.rmtree(canvas_dir)
        os.makedirs(folder, exist_ok=True)
        os.replace(staging, canvas_dir)
    finally:
        if os.path.isdir(staging):
            shutil.rmtree(staging)
    write_text(design_md, updated_design_md(existing, frames) if existing is not None else new_design_md(title, frames))
    attributes = os.path.join(os.path.dirname(folder), ".gitattributes")
    if not os.path.exists(attributes):
        write_text(attributes, ATTRIBUTES)
    return frames


def frame_files(canvas_dir):
    return [relative for relative in files_under(canvas_dir) if relative.endswith((".html", ".htm"))
            and not relative.startswith(("fonts" + os.sep, "assets" + os.sep))]


def attr(tag, name):
    found = re.search(ATTR.format(re.escape(name)), tag, re.I)
    return found.group(1) if found else None


def unescape(value):
    return value.replace("&amp;", "&")


def short_name(url, ext):
    return hashlib.sha256(url.encode("utf-8")).hexdigest()[:12] + ext


def font_ext(url):
    ext = os.path.splitext(url.split("?", 1)[0])[1].lower()
    return ext if ext in (".woff2", ".woff", ".ttf", ".otf") else ".woff2"


def saved_canvas(canvas_dir):
    """Refuse a design folder that holds no saved canvas, so a mistyped folder never passes."""
    if not os.path.isfile(os.path.join(canvas_dir, "canvas.json")):
        raise Refused(f"{os.path.dirname(canvas_dir)} holds no saved canvas: save one there first, "
                      "or give the design's own folder, docs/designs/<subject>.design.")


def fonts(folder, download):
    """[(address, name)] still to download into `download`; [] once every font is saved."""
    canvas_dir = os.path.join(os.path.abspath(folder), "canvas")
    saved_canvas(canvas_dir)
    stylesheets = []
    for relative in frame_files(canvas_dir):
        for tag in LINK_TAG.findall(read_text(os.path.join(canvas_dir, relative))):
            href = attr(tag, "href")
            if href and unescape(href).startswith(GOOGLE_CSS):
                stylesheets.append(unescape(href))
    stylesheets = list(dict.fromkeys(stylesheets))
    wanted = [(url, short_name(url, ".css")) for url in stylesheets]
    missing = [(url, name) for url, name in wanted if not os.path.isfile(os.path.join(download, name))]
    if missing:
        return missing
    font_files = []
    for _, name in wanted:
        for _, url in CSS_URL.findall(read_text(os.path.join(download, name))):
            if url.startswith(("http://", "https://")):
                font_files.append(url)
    font_files = list(dict.fromkeys(font_files))
    missing = [(url, short_name(url, font_ext(url))) for url in font_files
               if not os.path.isfile(os.path.join(download, short_name(url, font_ext(url))))]
    if missing:
        return missing
    target = os.path.join(canvas_dir, "fonts")
    os.makedirs(target, exist_ok=True)
    for url in font_files:
        name = short_name(url, font_ext(url))
        shutil.copyfile(os.path.join(download, name), os.path.join(target, name))
    for url, name in wanted:
        css = CSS_URL.sub(lambda m: f"url({short_name(m.group(2), font_ext(m.group(2)))})"
                          if m.group(2).startswith(("http://", "https://")) else m.group(0),
                          read_text(os.path.join(download, name)))
        write_text(os.path.join(target, name), css)
    for relative in frame_files(canvas_dir):
        path = os.path.join(canvas_dir, relative)
        up = depth_prefix(relative)

        def local(m):
            tag = m.group(0)
            href = attr(tag, "href")
            if not href or not unescape(href).startswith(GOOGLE_CSS):
                return tag
            name = short_name(unescape(href), ".css")
            tag = re.sub(ATTR.format("href"), f' href="{up}fonts/{name}"', tag, count=1, flags=re.I)
            return tag[:-1].rstrip("/").rstrip() + f' data-source-href="{href}">'
        write_text(path, LINK_TAG.sub(local, read_text(path)))
    drop_unused_fonts(canvas_dir)
    return []


def drop_unused_fonts(canvas_dir):
    """Remove each font an earlier save left in fonts/ that nothing in the frames reaches now."""
    target = os.path.join(canvas_dir, "fonts")
    used = set()
    for relative in frame_files(canvas_dir):
        used.update(FONT_REF.findall(read_text(os.path.join(canvas_dir, relative))))
    for name in [name for name in used if name.endswith(".css")]:
        if os.path.isfile(os.path.join(target, name)):
            used.update(os.path.basename(url) for _, url in CSS_URL.findall(read_text(os.path.join(target, name))))
    for name in os.listdir(target):
        if SAVED_FONT.match(name) and name not in used:
            os.remove(os.path.join(target, name))


# Attributes whose address a browser loads, in any quoting, and `<link>` kinds that load nothing.
LOADING_ATTR = re.compile(r"""\s(src|srcset|imagesrcset|poster|data)\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>"']+))""", re.I)
NOT_LOADED = ("canonical", "alternate", "preconnect", "dns-prefetch")


def srcset(value):
    return [part.strip().split()[0] for part in value.split(",") if part.strip()]


def loads(url):
    """True for an address that needs the network: another site, or the root of the one serving
    the page, which a saved file opened with no network does not have."""
    url = url.strip()
    if url.lower().startswith("data:") or url.startswith("#") or not url:
        return False
    return bool(re.match(r"(?:[a-z][a-z0-9+.-]*:)?//", url, re.I)) or url.startswith("/")


def families(value):
    names = []
    for part in value.split(","):
        name = part.strip().strip("'\"").strip()
        if name:
            names.append(name)
    return names


def offline(folder):
    """Each thing in the saved canvas that would load from the network, or leaves the font to the
    device, as a line naming its file."""
    canvas_dir = os.path.join(os.path.abspath(folder), "canvas")
    saved_canvas(canvas_dir)
    found, faces, declarations = [], set(), []
    for relative in files_under(canvas_dir):
        if not relative.endswith((".html", ".htm", ".css")):
            continue
        text = read_text(os.path.join(canvas_dir, relative))
        shown = relative.replace(os.sep, "/")
        if relative.endswith((".html", ".htm")):
            for name, quoted, single, bare in LOADING_ATTR.findall(text):
                value = quoted or single or bare
                for address in (srcset(value) if name.lower() in ("srcset", "imagesrcset") else [value]):
                    if loads(address):
                        found.append(f"{shown}: loads {address}")
            for tag in LINK_TAG.findall(text):
                href, rel = attr(tag, "href"), (attr(tag, "rel") or "").lower()
                if href and loads(href) and rel not in NOT_LOADED:
                    found.append(f"{shown}: loads {unescape(href)}")
        for block in re.findall(r"@font-face\s*{([^}]*)}", text, re.I):
            family = re.search(r"font-family\s*:\s*([^;]+)", block, re.I)
            if family:
                faces.update(name.lower() for name in families(family.group(1)))
        without_faces = re.sub(r"@font-face\s*{[^}]*}", "", text, flags=re.I)
        for _, url in CSS_URL.findall(without_faces):
            if loads(url):
                found.append(f"{shown}: loads {url}")
        for _, url in CSS_URL.findall(" ".join(re.findall(r"@font-face\s*{([^}]*)}", text, re.I))):
            if loads(url):
                found.append(f"{shown}: loads {url}")
        for url in re.findall(r"@import\s+(?:url\()?\s*['\"]?([^'\");\s]+)", text, re.I):
            if loads(url):
                found.append(f"{shown}: loads {url}")
        for value in re.findall(r"(?<![-\w])font-family\s*:\s*([^;\"}]+)", without_faces, re.I):
            declarations.append((shown, value.strip()))
    for shown, value in declarations:
        named = [name for name in families(value) if name.lower() not in GENERIC]
        if "{{" in value or "var(" in value.lower():
            continue
        if not named:
            found.append(f"{shown}: `font-family: {value}` names no font, so each device shows its own; "
                         "name a font and save it")
        elif named[0].lower() not in faces:
            found.append(f"{shown}: names the font {named[0]}, which is not saved in fonts/")
    return list(dict.fromkeys(found))


def rebuild(folder, out):
    """Write the files a new canvas needs under out/project/; return the images to upload."""
    canvas_dir = os.path.join(os.path.abspath(folder), "canvas")
    saved_canvas(canvas_dir)
    project = os.path.join(out, "project")
    if os.path.isdir(project):
        shutil.rmtree(project)
    uploads = set()
    for relative in files_under(canvas_dir):
        top, _, rest = relative.partition(os.sep)
        if relative == "support.js" or (top == "assets" and SAVED_IMAGE.match(rest)) \
                or (top == "fonts" and SAVED_FONT.match(rest)):
            continue
        source, target = os.path.join(canvas_dir, relative), os.path.join(project, relative)
        if not relative.endswith(TEXT):
            os.makedirs(os.path.dirname(target), exist_ok=True)
            shutil.copyfile(source, target)
            continue
        text = read_text(source)
        uploads.update(ASSET_REF.findall(text))
        if relative.endswith((".html", ".htm")):
            text = SUPPORT.sub(lambda m: f"{m.group(1)}./support.js{m.group(2)}", text)

            def original(m):
                tag = m.group(0)
                source_href = attr(tag, "data-source-href")
                if source_href is None:
                    return tag
                tag = re.sub(r'\sdata-source-href\s*=\s*"[^"]*"', "", tag, flags=re.I)
                return re.sub(ATTR.format("href"), f' href="{source_href}"', tag, count=1, flags=re.I)
            text = LINK_TAG.sub(original, text)
        write_text(target, text)
    return [os.path.join(canvas_dir, "assets", name) for name in sorted(uploads)]


def pointers(out, addresses):
    """Write each uploaded image's address over its saved name in out/project/."""
    project = os.path.join(out, "project")
    left = set()
    for relative in files_under(project):
        if not relative.endswith(TEXT):
            continue
        path = os.path.join(project, relative)

        def address(m):
            if m.group(1) in addresses:
                return addresses[m.group(1)]
            left.add(m.group(1))
            return m.group(0)
        write_text(path, ASSET_REF.sub(address, read_text(path)))
    if left:
        raise Refused("These images have no uploaded address yet; upload each and add it to the map: "
                      + ", ".join(sorted(left)))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                     epilog=__doc__.split("\n\n", 1)[1],
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    epilog = __doc__[__doc__.index("Exit codes"):]

    def command(name, help_text):
        return commands.add_parser(name, help=help_text, description=help_text, epilog=epilog,
                                   formatter_class=argparse.RawDescriptionHelpFormatter)
    one = command("save", "Save a downloaded canvas into a design's folder and write its design.md.")
    one.add_argument("folder", help="the design's folder, docs/designs/<subject>.design")
    one.add_argument("--from", dest="download", required=True, help="the folder Claude downloaded the canvas into")
    one.add_argument("--title", help="the design's title; needed for a new design")
    one = command("fonts", "Save the Google Fonts the frames link to, listing each file still to download.")
    one.add_argument("folder", help="the design's folder")
    one.add_argument("--from", dest="download", required=True, help="the folder the font files are downloaded into")
    one = command("offline", "List everything in a saved canvas that loads from the network or leaves the font to the device.")
    one.add_argument("folder", help="the design's folder")
    one = command("rebuild", "Write the files a new canvas needs, and list the images to upload.")
    one.add_argument("folder", help="the design's folder")
    one.add_argument("--to", dest="out", required=True, help="the folder to write them into")
    one = command("pointers", "Write each uploaded image's address into the rebuilt files.")
    one.add_argument("out", help="the folder rebuild wrote into")
    one.add_argument("--map", dest="map_file", required=True, help='a JSON file {"<image name>": "/_blob/<id>"}')
    args = parser.parse_args(argv)
    try:
        if args.command == "save":
            frames = save(args.folder, args.download, args.title)
            print(f"Saved {len(frames)} frames: " + ", ".join(name for name, _ in frames))
        elif args.command == "fonts":
            missing = fonts(args.folder, args.download)
            for url, name in missing:
                print(f"Download {url} to {os.path.join(args.download, name)}")
            if missing:
                return 3
            print("Every font the frames link to is saved.")
        elif args.command == "offline":
            found = offline(args.folder)
            for line in found:
                print(line)
            if found:
                return 1
            print("Nothing in the saved canvas loads from the network, and every font is saved.")
        elif args.command == "rebuild":
            for path in rebuild(args.folder, args.out):
                print(path)
        else:
            pointers(args.out, json.loads(read_text(args.map_file)))
            print("Every image's address is written in.")
    except Refused as reason:
        print(reason)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
