"""Tests for design.py, run on canvases downloaded into temporary folders. No test uses the network
or the clock: today's date is fixed (AGENTS.md rule 5)."""

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "design.py")
sys.path.insert(0, HERE)
import design  # noqa: E402

TODAY = "2026-12-21"
BLOB = "2396de7b7fcc369c2f3684fba5089156"
PNG = b"\x89PNG\r\n\x1a\nlogo"
FONT_CSS = "https://fonts.googleapis.com/css2?family=Inter:wght@400;600&display=swap"
FONT_FILE = "https://fonts.gstatic.com/s/inter/v13/UcC73FwrK3iLTeHuS_fvQtMwCp50KnMa1ZL7.woff2"


def frame(title, body="", head="", font="font-family: Inter, sans-serif; "):
    return (
        '<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
        f'<title>{title}</title>\n<script src="./support.js"></script>\n</head>\n<body>\n<x-dc>\n<helmet>\n'
        f"{head}<style>body{{margin:0}}</style>\n</helmet>\n"
        f'<div style="width: 390px; {font}color: #141413">\n'
        f'<img src="/_blob/{BLOB}" alt="Shop logo">\n<h1>{title}</h1>\n{body}</div>\n</x-dc>\n'
        '<script type="text/x-dc" data-dc-script data-props=\'{}\'>\n'
        "class Component extends DCLogic { renderVals() { return {}; } }\n</script>\n</body>\n</html>\n"
    )


def canvas(boards, notes=None):
    return json.dumps({
        "v": 3, "title": "Checkout", "launch": {"view": "canvas"}, "pages": [],
        "boards": {path: {"x": 0, "y": 0, "w": 390, "h": 844, **({"title": title} if title else {})}
                   for path, title in boards},
        "order": [path for path, _ in boards], "notes": notes or {}, "designSystems": [],
    })


class Folders(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(subprocess.run, ["rm", "-rf", self.tmp])
        today = mock.patch.object(design, "today", return_value=TODAY)
        today.start()
        self.addCleanup(today.stop)
        self.repo = os.path.join(self.tmp, "repo")
        os.makedirs(self.repo)
        subprocess.run(["git", "init", "-q", self.repo], check=True)
        self.folder = os.path.join(self.repo, "docs", "designs", "checkout-flow.design")
        self.download = os.path.join(self.tmp, "download")

    def put(self, path, content):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb" if isinstance(content, bytes) else "w", encoding=None if isinstance(content, bytes) else "utf-8") as f:
            f.write(content)

    def read(self, *parts):
        with open(os.path.join(*parts), encoding="utf-8") as f:
            return f.read()

    def downloaded(self, boards=(("Main.dc.html", "Order summary"), ("Empty.dc.html", "Order summary, empty")),
                   frames=None, notes=None, blobs=True):
        self.put(os.path.join(self.download, "project", "canvas.json"), canvas(boards, notes))
        for path, title in boards:
            text = (frames or {}).get(path) or frame(title or path)
            self.put(os.path.join(self.download, "project", path), text)
        self.put(os.path.join(self.download, "artifact-type", "dc-runtime.js"), "window.DC = 1;\n")
        if blobs:
            self.put(os.path.join(self.download, f"{BLOB}.png"), PNG)

    def save(self, title="Checkout flow"):
        return design.save(self.folder, self.download, title)


class Save(Folders):
    def test_saving_again_keeps_fonts_the_canvas_holds_itself(self):
        self.downloaded()
        self.put(os.path.join(self.download, "project", "fonts", "inter.woff2"), b"wOF2own")
        self.save()
        self.put(os.path.join(self.folder, "canvas", "fonts", "abc123def456.woff2"), b"wOF2google")
        self.save()
        fonts = os.path.join(self.folder, "canvas", "fonts")
        self.assertEqual(sorted(os.listdir(fonts)), ["abc123def456.woff2", "inter.woff2"])

    def test_a_title_giving_no_words_stops_the_save(self):
        self.downloaded(boards=(("Main.dc.html", "\U0001F6D2"),))
        with self.assertRaises(design.Refused) as refused:
            self.save()
        self.assertIn("Main.dc.html", str(refused.exception))

    def test_a_board_file_without_the_usual_ending_keeps_its_whole_name(self):
        self.downloaded(boards=(("Basket.html", None),))
        self.assertEqual(self.save(), [("checkout-flow/basket", "Basket.html")])

    def test_saving_again_adds_a_missing_date_to_the_frontmatter_only(self):
        self.downloaded()
        self.save()
        path = os.path.join(self.folder, "design.md")
        text = self.read(path).replace("date: 2026-12-21\n", "")
        text = text.replace("## Open questions\n\nNone.\n", "## Open questions\n\nstatus: kept as typed\n")
        self.put(path, text)
        self.save()
        saved = self.read(path)
        self.assertIn("\ndate: 2026-12-21\n---", saved)
        self.assertIn("status: kept as typed", saved)

    def test_saving_again_keeps_a_note_beside_a_frame_name(self):
        self.downloaded()
        self.save()
        path = os.path.join(self.folder, "design.md")
        self.put(path, self.read(path).replace("| `checkout-flow/order-summary` |", "| `checkout-flow/order-summary` (three items) |"))
        self.save()
        self.assertIn("| `checkout-flow/order-summary` (three items) | `canvas/Main.dc.html` |", self.read(path))

    def test_saves_every_frame_the_index_and_the_page_script(self):
        self.downloaded()
        self.save()
        canvas_dir = os.path.join(self.folder, "canvas")
        self.assertEqual(sorted(os.listdir(canvas_dir)),
                         ["Empty.dc.html", "Main.dc.html", "assets", "canvas.json", "support.js"])
        self.assertEqual(self.read(canvas_dir, "support.js"), "window.DC = 1;\n")
        self.assertIn('<script src="./support.js"></script>', self.read(canvas_dir, "Main.dc.html"))

    def test_keeps_notes_left_on_the_canvas(self):
        notes = {"n1": {"x": 0, "y": -300, "text": "Use the brand blue"}}
        self.downloaded(notes=notes)
        self.save()
        saved = json.loads(self.read(self.folder, "canvas", "canvas.json"))
        self.assertEqual(saved["notes"], notes)

    def test_saves_each_image_by_its_content_and_points_frames_at_it(self):
        self.downloaded()
        self.save()
        name = hashlib.sha256(PNG).hexdigest()[:16] + ".png"
        with open(os.path.join(self.folder, "canvas", "assets", name), "rb") as f:
            self.assertEqual(f.read(), PNG)
        text = self.read(self.folder, "canvas", "Main.dc.html")
        self.assertIn(f'src="assets/{name}"', text)
        self.assertNotIn("/_blob/", text)

    def test_a_frame_in_a_subfolder_points_up_to_the_assets_and_the_script(self):
        self.downloaded(boards=(("Main.dc.html", "Order summary"), ("flows/Pay.dc.html", "Payment")))
        self.save()
        text = self.read(self.folder, "canvas", "flows", "Pay.dc.html")
        self.assertIn('src="../assets/', text)
        self.assertIn('<script src="../support.js"></script>', text)

    def test_a_missing_image_stops_the_save_and_changes_nothing(self):
        self.downloaded(blobs=False)
        with self.assertRaises(design.Refused) as refused:
            self.save()
        self.assertIn(BLOB, str(refused.exception))
        self.assertFalse(os.path.exists(self.folder))

    def test_writes_a_new_design_md_as_a_draft_listing_its_frames(self):
        self.downloaded()
        self.save()
        text = self.read(self.folder, "design.md")
        self.assertIn("type: Design\nstatus: Draft 📝\ndate: 2026-12-21\n", text)
        self.assertIn("# Checkout flow\n", text)
        self.assertIn("| `checkout-flow/order-summary` | `canvas/Main.dc.html` |  |", text)
        self.assertIn("| `checkout-flow/order-summary-empty` | `canvas/Empty.dc.html` |  |", text)
        self.assertIn("## Open questions\n\nNone.\n", text)

    def test_frames_section_says_what_a_frame_is_and_keeps_saying_it(self):
        self.downloaded()
        self.save()
        self.save()
        text = self.read(self.folder, "design.md")
        self.assertEqual(text.count(design.FRAMES_INTRO), 1)
        self.assertIn("## Frames\n\n" + design.FRAMES_INTRO + "\n\n| Frame |", text)

    def test_frames_follow_the_canvas_order(self):
        self.downloaded(boards=(("Empty.dc.html", "Order summary, empty"), ("Main.dc.html", "Order summary")))
        self.save()
        text = self.read(self.folder, "design.md")
        self.assertLess(text.index("order-summary-empty"), text.index("`checkout-flow/order-summary`"))

    def test_a_frame_without_a_title_is_named_for_its_file(self):
        self.downloaded(boards=(("Main.dc.html", None),))
        self.save()
        self.assertIn("`checkout-flow/main`", self.read(self.folder, "design.md"))

    def test_saving_again_keeps_the_words_and_says_of_frames_already_there(self):
        self.downloaded()
        self.save()
        path = os.path.join(self.folder, "design.md")
        text = self.read(path).replace("| `canvas/Main.dc.html` |  |", "| `canvas/Main.dc.html` | The basket with three items |")
        text = text.replace("status: Draft 📝\ndate: 2026-12-21", "status: Accepted 👍\ndate: 2026-12-20")
        text = text.replace("## Frames", "A note the person wrote.\n\n## Frames")
        self.put(path, text)
        subprocess.run(["rm", "-rf", self.download], check=True)
        self.downloaded(boards=(("Main.dc.html", "Order summary"), ("Full.dc.html", "Order summary, full")))
        self.save(title=None)
        text = self.read(path)
        self.assertIn("status: Draft 📝\ndate: 2026-12-21", text)
        self.assertIn("A note the person wrote.", text)
        self.assertIn("| `checkout-flow/order-summary` | `canvas/Main.dc.html` | The basket with three items |", text)
        self.assertIn("`checkout-flow/order-summary-full`", text)
        self.assertNotIn("order-summary-empty", text)
        self.assertFalse(os.path.exists(os.path.join(self.folder, "canvas", "Empty.dc.html")))

    def test_two_titles_giving_one_name_stop_the_save(self):
        self.downloaded(boards=(("Main.dc.html", "Order summary"), ("Other.dc.html", "Order Summary!")))
        with self.assertRaises(design.Refused) as refused:
            self.save()
        self.assertIn("checkout-flow/order-summary", str(refused.exception))
        self.assertFalse(os.path.exists(self.folder))

    def test_a_new_design_needs_a_title(self):
        self.downloaded()
        with self.assertRaises(design.Refused):
            self.save(title=None)

    def test_a_folder_breaking_the_naming_rule_stops_the_save(self):
        self.downloaded()
        self.folder = os.path.join(self.repo, "docs", "designs", "payments.design")
        with self.assertRaises(design.Refused) as refused:
            self.save()
        self.assertIn("two to five", str(refused.exception))

    def test_a_folder_outside_docs_designs_stops_the_save(self):
        self.downloaded()
        self.folder = os.path.join(self.repo, "docs", "checkout-flow.design")
        with self.assertRaises(design.Refused):
            self.save()

    def test_marks_saved_canvases_as_generated_once(self):
        self.downloaded()
        self.save()
        attributes = os.path.join(self.repo, "docs", "designs", ".gitattributes")
        self.assertEqual(self.read(attributes), "*/canvas/** linguist-generated\n")
        self.put(attributes, "*/canvas/** linguist-generated\n# mine\n")
        self.save(title=None)
        self.assertIn("# mine", self.read(attributes))


class Fonts(Folders):
    def setUp(self):
        super().setUp()
        head = f'<link rel="stylesheet" href="{FONT_CSS.replace("&", "&amp;")}">\n'
        self.downloaded(frames={"Main.dc.html": frame("Order summary", head=head)},
                        boards=(("Main.dc.html", "Order summary"),))
        self.save()
        self.fonts = os.path.join(self.tmp, "fonts")
        os.makedirs(self.fonts)

    def test_lists_each_stylesheet_to_download_first(self):
        wanted = design.fonts(self.folder, self.fonts)
        self.assertEqual([url for url, _ in wanted], [FONT_CSS])

    def test_then_lists_each_font_file_the_stylesheet_names(self):
        name = design.fonts(self.folder, self.fonts)[0][1]
        self.put(os.path.join(self.fonts, name), f"@font-face {{ font-family: 'Inter'; src: url({FONT_FILE}) format('woff2'); }}\n")
        wanted = design.fonts(self.folder, self.fonts)
        self.assertEqual([url for url, _ in wanted], [FONT_FILE])

    def test_once_all_are_downloaded_points_the_frame_at_the_saved_fonts(self):
        name = design.fonts(self.folder, self.fonts)[0][1]
        self.put(os.path.join(self.fonts, name), f"@font-face {{ font-family: 'Inter'; src: url({FONT_FILE}) format('woff2'); }}\n")
        font_name = design.fonts(self.folder, self.fonts)[0][1]
        self.put(os.path.join(self.fonts, font_name), b"wOF2font")
        self.assertEqual(design.fonts(self.folder, self.fonts), [])
        text = self.read(self.folder, "canvas", "Main.dc.html")
        self.assertIn(f'href="fonts/{name}"', text)
        self.assertIn(f'data-source-href="{FONT_CSS.replace("&", "&amp;")}"', text)
        css = self.read(self.folder, "canvas", "fonts", name)
        self.assertIn(f"url({font_name})", css)
        self.assertNotIn("https://", css)
        self.assertEqual(design.offline(self.folder), [])

    def test_once_all_are_saved_drops_saved_fonts_no_stylesheet_names(self):
        name = design.fonts(self.folder, self.fonts)[0][1]
        self.put(os.path.join(self.fonts, name), f"@font-face {{ font-family: 'Inter'; src: url({FONT_FILE}) format('woff2'); }}\n")
        font_name = design.fonts(self.folder, self.fonts)[0][1]
        self.put(os.path.join(self.fonts, font_name), b"wOF2font")
        saved = os.path.join(self.folder, "canvas", "fonts")
        self.put(os.path.join(saved, "0123456789ab.woff2"), b"wOF2old")
        self.put(os.path.join(saved, "inter.woff2"), b"wOF2own")
        self.assertEqual(design.fonts(self.folder, self.fonts), [])
        self.assertEqual(sorted(os.listdir(saved)), sorted([name, font_name, "inter.woff2"]))

    def test_running_again_once_saved_keeps_every_font(self):
        name = design.fonts(self.folder, self.fonts)[0][1]
        self.put(os.path.join(self.fonts, name), f"@font-face {{ font-family: 'Inter'; src: url({FONT_FILE}) format('woff2'); }}\n")
        font_name = design.fonts(self.folder, self.fonts)[0][1]
        self.put(os.path.join(self.fonts, font_name), b"wOF2font")
        self.assertEqual(design.fonts(self.folder, self.fonts), [])
        self.assertEqual(design.fonts(self.folder, self.fonts), [])
        saved = os.path.join(self.folder, "canvas", "fonts")
        self.assertEqual(sorted(os.listdir(saved)), sorted([name, font_name]))
        self.assertEqual(design.offline(self.folder), [])


class Offline(Folders):
    def offline_of(self, body="", head="", font="font-family: Inter, sans-serif; "):
        face = "<style>@font-face{font-family:Inter;src:url(fonts/i.woff2)}</style>\n"
        self.downloaded(frames={"Main.dc.html": frame("Order summary", body, head=face + head, font=font)},
                        boards=(("Main.dc.html", "Order summary"),))
        self.save()
        return design.offline(self.folder)

    def test_connection_hints_load_nothing(self):
        head = ('<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
                '<link rel="dns-prefetch" href="https://fonts.googleapis.com">\n')
        self.assertEqual(self.offline_of(head=head), [])

    def test_a_font_given_through_a_variable_is_not_judged(self):
        head = "<style>:root{--font-body: Inter, sans-serif; --font-family: Lato}</style>\n"
        self.assertEqual(self.offline_of(head=head, font="font-family: var(--font-body); "), [])

    def test_addresses_in_single_quotes_srcset_and_poster_are_listed(self):
        body = ("<img src='https://cdn.example.com/a.png' alt=''>\n"
                '<img srcset="https://cdn.example.com/b.png 2x" alt="">\n'
                '<video poster="https://cdn.example.com/c.jpg"></video>\n')
        found = " ".join(self.offline_of(body))
        for name in ("a.png", "b.png", "c.jpg"):
            self.assertIn(name, found)

    def test_an_address_from_the_site_root_is_listed(self):
        found = self.offline_of('<img src="/favicon.ico" alt="">\n')
        self.assertTrue(any("/favicon.ico" in line for line in found), found)

    def test_a_folder_with_no_saved_canvas_is_refused(self):
        for command in (design.offline, design.fonts, design.rebuild):
            with self.subTest(command=command.__name__):
                with self.assertRaises(design.Refused) as refused:
                    command(self.folder, *(() if command is design.offline else (self.download,)))
                self.assertIn("no saved canvas", str(refused.exception))

    def test_a_saved_design_with_saved_fonts_loads_nothing(self):
        css = "@font-face { font-family: 'Inter'; src: url(inter.woff2); }"
        head = '<link rel="stylesheet" href="fonts/inter.css">\n'
        self.downloaded(frames={"Main.dc.html": frame("Order summary", head=head)}, boards=(("Main.dc.html", "Order summary"),))
        self.save()
        self.put(os.path.join(self.folder, "canvas", "fonts", "inter.css"), css)
        self.assertEqual(design.offline(self.folder), [])

    def test_an_image_from_the_web_is_listed(self):
        body = '<img src="https://example.com/hero.jpg" alt="">\n'
        self.downloaded(frames={"Main.dc.html": frame("Order summary", body=body)}, boards=(("Main.dc.html", "Order summary"),))
        self.save()
        found = design.offline(self.folder)
        self.assertTrue(any("https://example.com/hero.jpg" in line for line in found), found)

    def test_a_link_to_a_web_page_is_not_listed(self):
        body = '<a href="https://example.com/help">Help</a>\n'
        css = "@font-face { font-family: 'Inter'; src: url(inter.woff2); }"
        head = '<link rel="stylesheet" href="fonts/inter.css">\n'
        self.downloaded(frames={"Main.dc.html": frame("Order summary", body=body, head=head)},
                        boards=(("Main.dc.html", "Order summary"),))
        self.save()
        self.put(os.path.join(self.folder, "canvas", "fonts", "inter.css"), css)
        self.assertEqual(design.offline(self.folder), [])

    def test_an_unsaved_web_font_is_listed(self):
        head = f'<link rel="stylesheet" href="{FONT_CSS}">\n'
        self.downloaded(frames={"Main.dc.html": frame("Order summary", head=head)}, boards=(("Main.dc.html", "Order summary"),))
        self.save()
        self.assertTrue(any("fonts.googleapis.com" in line for line in design.offline(self.folder)))

    def test_a_named_font_that_is_not_saved_is_listed(self):
        self.downloaded(boards=(("Main.dc.html", "Order summary"),))
        self.save()
        found = design.offline(self.folder)
        self.assertTrue(any("Inter" in line for line in found), found)

    def test_a_frame_leaving_its_font_to_the_device_is_listed(self):
        frames = {"Main.dc.html": frame("Order summary", font="font-family: system-ui, sans-serif; ")}
        self.downloaded(frames=frames, boards=(("Main.dc.html", "Order summary"),))
        self.save()
        found = design.offline(self.folder)
        self.assertTrue(any("device" in line for line in found), found)


class Rebuild(Folders):
    def test_keeps_fonts_and_images_the_canvas_holds_itself(self):
        self.downloaded()
        self.put(os.path.join(self.download, "project", "fonts", "inter.woff2"), b"wOF2own")
        self.put(os.path.join(self.download, "project", "assets", "logo.svg"), "<svg/>")
        self.save()
        self.put(os.path.join(self.folder, "canvas", "fonts", "abc123def456.woff2"), b"wOF2google")
        out = os.path.join(self.tmp, "rebuild")
        design.rebuild(self.folder, out)
        self.assertEqual(os.listdir(os.path.join(out, "project", "fonts")), ["inter.woff2"])
        self.assertEqual(os.listdir(os.path.join(out, "project", "assets")), ["logo.svg"])

    def test_writes_the_canvas_files_and_lists_the_images_to_upload(self):
        self.downloaded()
        self.save()
        out = os.path.join(self.tmp, "rebuild")
        uploads = design.rebuild(self.folder, out)
        name = hashlib.sha256(PNG).hexdigest()[:16] + ".png"
        self.assertEqual(uploads, [os.path.join(self.folder, "canvas", "assets", name)])
        self.assertEqual(sorted(os.listdir(os.path.join(out, "project"))), ["Empty.dc.html", "Main.dc.html", "canvas.json"])

    def test_restores_the_web_fonts_the_canvas_loads(self):
        head = f'<link rel="stylesheet" href="fonts/a.css" data-source-href="{FONT_CSS.replace("&", "&amp;")}">\n'
        self.downloaded(frames={"Main.dc.html": frame("Order summary", head=head)}, boards=(("Main.dc.html", "Order summary"),))
        self.save()
        out = os.path.join(self.tmp, "rebuild")
        design.rebuild(self.folder, out)
        text = self.read(out, "project", "Main.dc.html")
        self.assertIn(f'<link rel="stylesheet" href="{FONT_CSS.replace("&", "&amp;")}">', text)

    def test_pointers_write_each_uploaded_address_in(self):
        self.downloaded(boards=(("Main.dc.html", "Order summary"), ("flows/Pay.dc.html", "Payment")))
        self.save()
        out = os.path.join(self.tmp, "rebuild")
        uploads = design.rebuild(self.folder, out)
        design.pointers(out, {os.path.basename(uploads[0]): "/_blob/new1"})
        self.assertIn('src="/_blob/new1"', self.read(out, "project", "Main.dc.html"))
        self.assertIn('src="/_blob/new1"', self.read(out, "project", "flows", "Pay.dc.html"))
        self.assertIn('<script src="./support.js"></script>', self.read(out, "project", "flows", "Pay.dc.html"))

    def test_pointers_refuse_an_image_left_without_an_address(self):
        self.downloaded()
        self.save()
        out = os.path.join(self.tmp, "rebuild")
        design.rebuild(self.folder, out)
        with self.assertRaises(design.Refused):
            design.pointers(out, {})


class Command(Folders):
    def run_script(self, *args):
        return subprocess.run([sys.executable, SCRIPT, *args], capture_output=True, text=True)

    def test_every_command_has_help(self):
        for command in ("save", "fonts", "offline", "rebuild", "pointers"):
            done = self.run_script(command, "--help")
            self.assertEqual(done.returncode, 0, command)
            self.assertIn("Exit codes", done.stdout, command)

    def test_offline_exits_non_zero_while_something_loads(self):
        body = '<img src="https://example.com/hero.jpg" alt="">\n'
        self.downloaded(frames={"Main.dc.html": frame("Order summary", body=body)}, boards=(("Main.dc.html", "Order summary"),))
        self.save()
        done = self.run_script("offline", self.folder)
        self.assertEqual(done.returncode, 1)
        self.assertIn("https://example.com/hero.jpg", done.stdout)

    def test_a_refused_save_exits_two_and_says_why(self):
        self.downloaded(blobs=False)
        done = self.run_script("save", self.folder, "--from", self.download, "--title", "Checkout flow")
        self.assertEqual(done.returncode, 2)
        self.assertIn(BLOB, done.stdout)


if __name__ == "__main__":
    unittest.main()
