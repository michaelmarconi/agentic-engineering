"""Tests for models.py, the exact model versions a release supports (docs/adrs/0075, 0077), and
that every place naming a model names one of them."""

import os
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import models  # noqa: E402

PLUGIN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRODUCT_TESTERS = ("verifier", "verify-checker")  # the two agents ADR 0040 runs on Opus


def read(*parts):
    with open(os.path.join(PLUGIN, *parts), encoding="utf-8") as handle:
        return handle.read()


class Same(unittest.TestCase):
    def test_exact_version(self):
        self.assertTrue(models.same("claude-opus-5-6", "claude-opus-5-6"))

    def test_other_spellings_of_the_same_version(self):
        for name in ("claude-opus-5-6[1m]", "us.anthropic.claude-opus-5-6", "claude-opus-5-6-20261201",
                     "us.anthropic.claude-opus-5-6-v1:0", "claude-opus-5-6@20261201"):
            self.assertTrue(models.same(name, "claude-opus-5-6"), name)

    def test_other_versions_and_families(self):
        for name in ("claude-opus-5-5", "claude-opus-5-60", "claude-opus-5", "claude-opus-15-6",
                     "claude-sonnet-5-6", "claude-opus-6", ""):
            self.assertFalse(models.same(name, "claude-opus-5-6"), name)

    def test_an_alias_matches_any_version_of_its_family(self):
        self.assertTrue(models.same("claude-haiku-5-5", "haiku"))
        self.assertFalse(models.same("claude-sonnet-5-6", "haiku"))

    def test_plain_name(self):
        self.assertEqual(models.plain("claude-opus-5-6"), "Opus 5.6")
        self.assertEqual(models.plain("claude-sonnet-5"), "Sonnet 5")
        self.assertEqual(models.plain("haiku"), "Haiku")


class EveryPlaceNamesTheSupportedVersions(unittest.TestCase):
    def test_agents(self):
        for file in sorted(os.listdir(os.path.join(PLUGIN, "agents"))):
            name = file[:-len(".md")]
            expected = models.OPUS if name in PRODUCT_TESTERS else models.SONNET
            self.assertEqual(models.agent_model(os.path.join(PLUGIN, "agents"), name), expected, file)

    def test_readme(self):
        text = read("README.md")
        for model in (models.OPUS, models.SONNET):
            self.assertIn(models.plain(model), text)
        named = set(re.findall(r"\b(?:Opus|Sonnet|Haiku) \d+(?:\.\d+)?", text))
        self.assertEqual(named, {models.plain(models.OPUS), models.plain(models.SONNET)})

    def test_eval_commands(self):
        for parts in (("AGENTS.md",), ("scripts", "failed_check_evals.py")):
            text = read(*parts)
            runs = re.findall(r"--model (\S+)", text)
            judges = re.findall(r"--judge-model (\S+)", text)
            self.assertTrue(runs and judges, parts)
            self.assertEqual(set(runs), {models.OPUS}, parts)
            self.assertEqual(set(judges), {models.SONNET}, parts)

    def test_no_skill_picks_a_model_for_an_agent(self):
        # The Agent tool's model parameter overrides the definition, and takes only an alias.
        named = re.compile(r"\b(opus|sonnet|haiku|fable)\b|(?<!domain )\bmodel`?\s*[:=]|`model`", re.I)
        found = []
        for folder, _, files in os.walk(os.path.join(PLUGIN, "skills")):
            for file in files:
                if file.endswith(".md"):
                    path = os.path.join(folder, file)
                    with open(path, encoding="utf-8") as handle:
                        found += [f"{os.path.relpath(path, PLUGIN)}:{n}" for n, line in enumerate(handle, 1)
                                  if named.search(line)]
        self.assertEqual(found, [])


if __name__ == "__main__":
    unittest.main()
