import json
import os
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "reference_check.py")
sys.path.insert(0, HERE)

import reference_check  # noqa: E402


class Workspace(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.project = os.path.join(self.tmp.name, "repo")
        os.makedirs(self.project)
        patcher = mock.patch.dict(os.environ, {"CLAUDE_PROJECT_DIR": self.project})
        patcher.start()
        self.addCleanup(patcher.stop)
        self.brief = self.at("docs/brief.md")
        self.spec = self.at("docs/specs/login.spec.md")
        self.adr = self.at("docs/adrs/0001-database.md")

    def at(self, relative):
        return os.path.join(self.project, *relative.split("/"))

    def put(self, path, text="x"):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)

    def write(self, text, path=None):
        return reference_check.check(
            {"tool_name": "Write", "tool_input": {"file_path": path or self.brief, "content": text}}
        )


class AllowedReferences(Workspace):
    def test_a_web_link_passes(self):
        self.assertIsNone(self.write("See [the standard](https://www.rfc-editor.org/rfc/rfc9110).\n"))

    def test_a_plain_http_link_and_a_mail_link_pass(self):
        self.assertIsNone(self.write("[a](http://example.com) [b](mailto:team@example.com)\n"))

    def test_a_reference_definition_to_the_web_passes(self):
        self.assertIsNone(self.write("[std]: https://example.com/std\n"))

    def test_a_reference_to_another_lifecycle_document_is_left_to_the_reviewer(self):
        self.put(self.at("docs/adrs/0002-cache.md"))
        self.put(self.at("docs/plans/2026-11-05-login.md"))
        self.put(self.at("docs/spikes/2026-11-05-speed.md"))
        text = "[a](0002-cache.md) [b](../plans/2026-11-05-login.md) [c](../spikes/2026-11-05-speed.md)\n"
        self.assertIsNone(self.write(text, self.adr))

    def test_a_protocol_relative_web_link_passes(self):
        self.assertIsNone(self.write("[RFC](//www.rfc-editor.org/rfc/rfc9110)\n"))

    def test_a_heading_in_the_same_document_passes(self):
        self.assertIsNone(self.write("See [goals](#goals).\n"))

    def test_links_in_code_spans_and_fences_are_ignored(self):
        text = "Write `[x](/tmp/prd.md)` like this.\n\n```\n[y](~/prd.md)\n```\n"
        self.assertIsNone(self.write(text))

    def test_other_files_are_left_alone(self):
        self.assertIsNone(self.write("[prd](/Users/me/prd.pdf)\n", self.at("README.md")))
        self.assertIsNone(self.write("[prd](/Users/me/prd.pdf)\n", self.at("docs/plans/old/x.md")))
        self.assertIsNone(self.write("[prd](/Users/me/prd.pdf)\n", self.at("docs/specs/notes.md")))


class RefusedReferences(Workspace):
    def assertRefused(self, reason, target):
        self.assertIsNotNone(reason)
        self.assertIn(target, reason)
        self.assertIn("own words", reason)

    def test_an_absolute_path_is_refused(self):
        self.assertRefused(self.write("From [the PRD](/Users/me/Downloads/prd.pdf).\n"),
                           "/Users/me/Downloads/prd.pdf")

    def test_a_home_path_is_refused(self):
        self.assertRefused(self.write("From [the PRD](~/prd.md).\n"), "~/prd.md")

    def test_a_file_scheme_is_refused(self):
        self.assertRefused(self.write("From [the PRD](file:///tmp/prd.md).\n"), "file:///tmp/prd.md")

    def test_a_windows_path_is_refused(self):
        self.assertRefused(self.write("From [the PRD](C:/Users/me/prd.docx).\n"), "C:/Users/me/prd.docx")

    def test_a_path_that_leaves_the_repository_is_refused(self):
        self.assertRefused(self.write("From [the PRD](../../prd.md).\n"), "../../prd.md")

    def test_any_file_in_the_repository_that_is_not_a_lifecycle_document_is_refused(self):
        self.put(self.at("docs/prd.md"))
        self.assertRefused(self.write("From [the PRD](prd.md).\n"), "prd.md")
        self.assertRefused(self.write("From [notes](notes/kickoff.pdf).\n", self.brief), "notes/kickoff.pdf")
        self.assertRefused(self.write("See [it](../../docs/adrs/sketch.txt).\n", self.spec),
                           "../../docs/adrs/sketch.txt")
        self.assertRefused(self.write("See [the guide](../README.md).\n"), "../README.md")

    def test_the_domain_model_is_checked(self):
        domain = self.at("docs/domain.md")
        self.assertRefused(self.write("From [notes](notes/kickoff.pdf).\n", domain), "notes/kickoff.pdf")
        self.assertIsNone(self.write("See [UML](https://www.uml.org).\n", domain))

    def test_a_link_to_the_domain_model_is_refused(self):
        # Specs copy its words instead, so they stay as accepted when the model changes.
        self.put(self.at("docs/domain.md"))
        for source, link in ((self.spec, "../domain.md"), (self.brief, "domain.md"),
                             (self.adr, "../domain.md")):
            reason = self.write(f"[the model]({link})\n", source)
            self.assertIsNotNone(reason, source)
            self.assertIn(link, reason, source)
            self.assertIn("in its own words", reason, source)

    def test_the_domain_model_links_to_no_other_lifecycle_document(self):
        # It names the product's concepts in its own words, so a spec's change never changes it.
        domain = self.at("docs/domain.md")
        self.put(self.spec)
        reason = self.write("As [the spec](specs/x.spec.md) says.\n".replace("specs/x.spec.md",
                            os.path.relpath(self.spec, os.path.dirname(domain))), domain)
        self.assertIsNotNone(reason)
        self.assertIn("domain model links to no other", reason)

    def test_a_link_to_code_is_refused(self):
        self.put(self.at("src/app.py"))
        self.assertRefused(self.write("Checked in [app.py](../../src/app.py).\n", self.adr), "../../src/app.py")
        self.assertRefused(self.write("Lives in [the app](../../src/app.py#L3).\n", self.spec), "../../src/app.py#L3")

    def test_a_link_to_a_folder_is_refused(self):
        os.makedirs(self.at("docs/plans"))
        os.makedirs(self.at("src"))
        reason = self.write("See [the plans](../plans/), [here](./) and [code](../../src).\n", self.adr)
        for target in ("../plans/", "./", "../../src"):
            self.assertRefused(reason, target)

    def test_the_refusal_says_why_and_how_to_name_a_file(self):
        reason = self.write("Checked in [app.py](../../src/app.py).\n", self.adr)
        self.assertIn("links only to other lifecycle documents and to the web", reason)
        self.assertIn("without the ADR being edited", reason)
        self.assertIn("plain text", reason)
        self.assertNotIn("is a file under docs/", reason)

    def test_a_reference_definition_is_checked(self):
        self.assertRefused(self.write("[prd]: /tmp/prd.md\n"), "/tmp/prd.md")

    def test_specs_and_adrs_are_checked(self):
        self.assertRefused(self.write("[prd](/tmp/prd.md)\n", self.spec), "/tmp/prd.md")
        self.assertRefused(self.write("[prd](/tmp/prd.md)\n", self.adr), "/tmp/prd.md")
        self.assertRefused(self.write("[prd](/tmp/prd.md)\n", self.at("docs/specs/a/b.spec.md")), "/tmp/prd.md")

    def test_plans_and_spike_records_are_checked(self):
        plan = self.at("docs/plans/2026-11-05-x.md")
        spike = self.at("docs/spikes/2026-11-05-y.md")
        self.assertRefused(self.write("[prd](/tmp/prd.md)\n", plan), "/tmp/prd.md")
        self.assertRefused(self.write("[prd](/tmp/prd.md)\n", spike), "/tmp/prd.md")
        self.assertIn("The plan stands", self.write("[prd](/tmp/prd.md)\n", plan))
        self.assertIn("The spike record stands", self.write("[prd](/tmp/prd.md)\n", spike))

    def test_a_plan_may_refer_to_specs_and_adrs_but_not_code(self):
        plan = self.at("docs/plans/2026-11-05-x.md")
        self.assertIsNone(self.write(
            "[Login](../specs/login.spec.md) [ADR 1](../adrs/0001-database.md) and `src/app.py`\n",
            plan))
        self.assertRefused(self.write("[code](../../src/app.py)\n", plan), "../../src/app.py")

    def test_the_brief_is_checked_whatever_the_folders_case(self):
        self.assertRefused(self.write("[prd](/tmp/prd.md)\n", self.at("Docs/Brief.md")), "/tmp/prd.md")

    def test_every_refused_reference_is_named(self):
        reason = self.write("[a](/tmp/a.md) [b](~/b.md) [ok](https://example.com)\n")
        self.assertIn("/tmp/a.md", reason)
        self.assertIn("~/b.md", reason)
        self.assertNotIn("https://example.com", reason)

    def test_an_edit_that_leaves_an_old_reference_in_place_is_allowed(self):
        self.put(self.brief, "# Brief\n\nFrom [the PRD](/tmp/prd.md).\n\nGoal: one.\n")
        reason = reference_check.check({
            "tool_name": "Edit",
            "tool_input": {"file_path": self.brief, "old_string": "Goal: one.", "new_string": "Goal: two."},
        })
        self.assertIsNone(reason)

    def test_an_edit_that_adds_a_reference_beside_an_old_one_names_only_the_new_one(self):
        self.put(self.brief, "# Brief\n\nFrom [the PRD](/tmp/prd.md).\n\nGoal: one.\n")
        reason = reference_check.check({
            "tool_name": "Edit",
            "tool_input": {"file_path": self.brief, "old_string": "Goal: one.",
                           "new_string": "Goal: [two](~/notes.md)."},
        })
        self.assertRefused(reason, "~/notes.md")
        self.assertNotIn("/tmp/prd.md", reason)

    def test_a_decided_adr_holding_an_old_reference_can_still_be_superseded(self):
        self.put(self.adr, "---\nstatus: Accepted 👍\n---\n\n# X\n\nSee [notes](../research/n.md).\n")
        reason = reference_check.check({
            "tool_name": "Edit",
            "tool_input": {"file_path": self.adr, "old_string": "status: Accepted 👍",
                           "new_string": "status: Superseded ↪️\nsuperseded-by: 0002"},
        })
        self.assertIsNone(reason)

    def test_a_write_is_checked_even_when_the_old_file_cannot_be_read(self):
        os.makedirs(os.path.dirname(self.brief), exist_ok=True)
        with open(self.brief, "wb") as f:
            f.write(b"caf\xe9\n")
        self.assertRefused(self.write("[prd](/tmp/prd.md)\n"), "/tmp/prd.md")

    def test_angle_bracket_targets_are_read_without_their_brackets(self):
        self.assertRefused(self.write("[prd](</Users/me/My Docs/prd.pdf>)\n"), "/Users/me/My Docs/prd.pdf")
        self.assertIsNone(self.write("[a](<https://example.com/a b>) [b](<specs/login.spec.md>)\n"))

    def test_autolinks_and_html_links_are_checked(self):
        self.assertRefused(self.write("See <file:///tmp/prd.md>.\n"), "file:///tmp/prd.md")
        self.assertRefused(self.write('See <a href="/tmp/prd.md">it</a>.\n'), "/tmp/prd.md")
        self.assertRefused(self.write("<img src='~/shot.png'>\n"), "~/shot.png")
        self.assertIsNone(self.write("See <https://example.com> and <a href=\"https://x.org\">x</a>.\n"))

    def test_an_edit_that_removes_the_reference_is_allowed(self):
        self.put(self.brief, "# Brief\n\nFrom [the PRD](/tmp/prd.md).\n")
        reason = reference_check.check({
            "tool_name": "MultiEdit",
            "tool_input": {"file_path": self.brief, "edits": [
                {"old_string": "From [the PRD](/tmp/prd.md).", "new_string": "Teams lose a day a week."}]},
        })
        self.assertIsNone(reason)


class MissingADRs(Workspace):
    def assertMissing(self, reason, target):
        self.assertIsNotNone(reason)
        self.assertIn(target, reason)
        self.assertIn("does not exist", reason)
        self.assertNotIn("own words", reason)

    def test_a_link_to_an_adr_that_does_not_exist_is_refused(self):
        self.assertMissing(self.write("Builds on [ADR 0002](0002-cache.md).\n", self.adr), "0002-cache.md")

    def test_a_link_to_an_adr_that_exists_passes(self):
        self.put(self.at("docs/adrs/0002-cache.md"))
        self.assertIsNone(self.write("Builds on [ADR 0002](0002-cache.md#decision).\n", self.adr))

    def test_a_link_to_an_adr_by_the_wrong_name_is_refused(self):
        self.put(self.at("docs/adrs/0002-cache.md"))
        self.assertMissing(self.write("Builds on [ADR 0002](0002-caching.md).\n", self.adr), "0002-caching.md")

    def test_only_an_adr_is_checked_for_missing_adrs(self):
        # A spec or the brief may not refer to an ADR at all; that is the reviewer's to catch.
        self.assertIsNone(self.write("[ADR 0002](../adrs/0002-cache.md)\n", self.spec))
        self.assertIsNone(self.write("[ADR 0002](adrs/0002-cache.md)\n", self.brief))

    def test_a_link_must_match_the_file_name_exactly(self):
        self.put(self.at("docs/adrs/0002-cache.md"))
        self.assertMissing(self.write("Builds on [ADR 0002](0002-Cache.md).\n", self.adr), "0002-Cache.md")

    def test_a_missing_adr_and_outside_material_are_both_named(self):
        reason = self.write("[ADR 0002](0002-cache.md) from [the PRD](/tmp/prd.md).\n", self.adr)
        self.assertIn("0002-cache.md", reason)
        self.assertIn("does not exist", reason)
        self.assertIn("/tmp/prd.md", reason)
        self.assertIn("own words", reason)

    def test_an_old_link_to_a_missing_adr_does_not_block_an_edit(self):
        self.put(self.adr, "# X\n\nBuilds on [ADR 0002](0002-cache.md).\n\nGoal: one.\n")
        reason = reference_check.check({
            "tool_name": "Edit",
            "tool_input": {"file_path": self.adr, "old_string": "Goal: one.", "new_string": "Goal: two."},
        })
        self.assertIsNone(reason)

    def test_a_missing_file_outside_docs_adrs_is_not_called_a_missing_adr(self):
        reason = self.write("Checked in [app.py](../../src/app.py).\n", self.adr)
        self.assertIsNotNone(reason)
        self.assertNotIn(reference_check.MISSING_ADR, reason)


class Robustness(Workspace):
    def test_an_edit_that_cannot_be_matched_is_left_to_the_status_check(self):
        self.put(self.brief, "# Brief\n")
        reason = reference_check.check({
            "tool_name": "Edit",
            "tool_input": {"file_path": self.brief, "old_string": "absent", "new_string": "[p](/tmp/p.md)"},
        })
        self.assertIsNone(reason)

    def test_a_payload_without_a_path_is_allowed(self):
        self.assertIsNone(reference_check.check({"tool_name": "Write", "tool_input": {}}))


class CommandLine(Workspace):
    def run_script(self, text):
        return subprocess.run([sys.executable, SCRIPT], input=text, capture_output=True, text=True,
                              env={**os.environ, "CLAUDE_PROJECT_DIR": self.project})

    def test_refuses_with_exit_code_2(self):
        payload = {"tool_name": "Write", "tool_input": {"file_path": self.brief, "content": "[p](/tmp/p.md)\n"}}
        result = self.run_script(json.dumps(payload))
        self.assertEqual(result.returncode, 2)
        self.assertIn("/tmp/p.md", result.stderr)

    def test_allows_with_exit_code_0(self):
        payload = {"tool_name": "Write", "tool_input": {"file_path": self.brief, "content": "# Brief\n"}}
        result = self.run_script(json.dumps(payload))
        self.assertEqual((result.returncode, result.stderr), (0, ""))

    def test_input_that_is_not_json_is_allowed(self):
        self.assertEqual(self.run_script("not json").returncode, 0)

    def test_has_help(self):
        result = subprocess.run([sys.executable, SCRIPT, "--help"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0)
        self.assertIn("Exit codes", result.stdout)


class InSubfolder:
    """Runs a test class with the session folder above the repository, as in a Claude project
    thread: the session folder holds `repo/`, a git repository (ADR 0032)."""

    def setUp(self):
        super().setUp()
        subprocess.run(["git", "init", "-q", self.project], check=True)
        patcher = mock.patch.dict(os.environ, {"CLAUDE_PROJECT_DIR": self.tmp.name})
        patcher.start()
        self.addCleanup(patcher.stop)


class AllowedReferencesInSubfolder(InSubfolder, AllowedReferences):
    pass


class RefusedReferencesInSubfolder(InSubfolder, RefusedReferences):
    pass


class MissingADRsInSubfolder(InSubfolder, MissingADRs):
    pass


class AnotherRepository(InSubfolder, Workspace):
    def test_a_link_into_another_repository_beside_it_leaves_the_repository(self):
        other = os.path.join(self.tmp.name, "other")
        subprocess.run(["git", "init", "-q", other], check=True)
        self.put(os.path.join(other, "docs", "brief.md"))
        refusal = self.write("[b](../../other/docs/brief.md)\n")
        self.assertIn("outside the repository", refusal)


class Designs(Workspace):
    """A design links nowhere, not even to the web, and other documents may link to it (ADR 0073)."""

    def setUp(self):
        super().setUp()
        self.design = self.at("docs/designs/checkout-flow.design/design.md")

    def test_a_link_to_a_design_passes(self):
        self.put(self.design)
        text = "- [Checkout flow](../designs/checkout-flow.design/design.md)\n"
        self.assertIsNone(self.write(text, self.at("docs/plans/2026-11-05-login.md")))

    def test_a_link_into_a_designs_canvas_is_refused(self):
        self.put(self.at("docs/designs/checkout-flow.design/canvas/Main.dc.html"))
        text = "[frame](../designs/checkout-flow.design/canvas/Main.dc.html)\n"
        reason = self.write(text, self.at("docs/plans/2026-11-05-login.md"))
        self.assertIn("not a lifecycle document", reason)

    def test_a_design_may_not_link_to_the_web(self):
        reason = self.write("Made on [the canvas](https://claude.ai/artifact/abc).\n", self.design)
        self.assertIn("https://claude.ai/artifact/abc", reason)
        self.assertIn("links to nothing", reason)

    def test_a_design_may_not_link_into_its_canvas(self):
        self.put(self.at("docs/designs/checkout-flow.design/canvas/Main.dc.html"))
        reason = self.write("[frame](canvas/Main.dc.html)\n", self.design)
        self.assertIn("canvas/Main.dc.html", reason)

    def test_a_design_may_not_link_to_another_document(self):
        self.put(self.spec)
        reason = self.write("[login](../../specs/login.spec.md)\n", self.design)
        self.assertIn("../../specs/login.spec.md", reason)

    def test_a_design_may_not_link_within_itself(self):
        self.assertIn("#frames", self.write("See [the frames](#frames).\n", self.design))

    def test_refusals_name_the_designs_folder(self):
        reason = self.write("[x](https://example.com)\n", self.design)
        self.assertTrue(reason.startswith("checkout-flow.design:"), reason)

    def test_a_design_naming_its_files_as_plain_text_passes(self):
        self.assertIsNone(self.write("| `checkout-flow/x` | `canvas/Main.dc.html` | The basket |\n", self.design))

    def test_a_link_the_design_already_held_is_not_refused_again(self):
        self.put(self.design, "[old](https://example.com)\n")
        self.assertIsNone(self.write("[old](https://example.com)\n\nMore.\n", self.design))


if __name__ == "__main__":
    unittest.main()
