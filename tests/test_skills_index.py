"""The personal skills index is read on demand, validated strictly and never vendored."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import skills_index  # noqa: E402

RECORDS = [
    {"name": "mcp-builder", "description": "Guide for creating MCP servers with typed tools.",
     "category": "Development", "source": "anthropics/skills", "source_url": "https://github.com/anthropics/skills", "installs": 136037},
    {"name": "tdd", "description": "Test-driven development: red, green, refactor.",
     "category": "Testing", "source": "mattpocock/skills", "source_url": "https://github.com/mattpocock/skills", "installs": 1189561},
    {"name": "python-testing-patterns", "description": "Pytest fixtures, mocking and MCP server tests.",
     "category": "Testing", "source": "wshobson/agents", "source_url": "https://github.com/wshobson/agents", "installs": 39132},
    {"name": "dotnet-core-expert", "description": "Build .NET 8 services.",
     "category": "Development", "source": "example/skills", "source_url": "https://github.com/example/skills", "installs": 10},
]


class SkillsIndexTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "index.json"
        self.path.write_text(json.dumps(RECORDS), encoding="utf-8")

    def tearDown(self):
        self.temp.cleanup()

    def test_name_matches_outrank_description_matches(self):
        records = skills_index.load(str(self.path))
        names = [r["name"] for r in skills_index.search(records, "mcp server")]
        self.assertEqual(names[0], "mcp-builder")
        self.assertIn("python-testing-patterns", names)
        self.assertNotIn("tdd", names)

    def test_installs_break_ties_and_category_filters(self):
        records = skills_index.load(str(self.path))
        names = [r["name"] for r in skills_index.search(records, "testing", category="testing")]
        self.assertEqual(names, ["python-testing-patterns", "tdd"])
        self.assertEqual(skills_index.search(records, "the and of"), [])

    def test_malformed_index_is_rejected_not_partly_read(self):
        for bad in ({"nope": 1}, [{"name": ""}], [{"name": "x", "installs": -1}], [{"name": "x", "installs": True}]):
            with self.subTest(bad=bad):
                self.path.write_text(json.dumps(bad), encoding="utf-8")
                with self.assertRaises(skills_index.IndexError_):
                    skills_index.load(str(self.path))

    def test_plain_http_sources_are_refused(self):
        with self.assertRaises(skills_index.IndexError_):
            skills_index.load("http://example.com/index.json")

    def test_missing_cache_explains_how_to_get_data(self):
        env = dict(os.environ, XDG_CACHE_HOME=self.temp.name)
        env.pop(skills_index.ENV_VAR, None)
        result = subprocess.run([sys.executable, "-B", str(ROOT / "tools/skills_index.py"), "stats"],
                                env=env, capture_output=True, text=True, timeout=60)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(json.loads(result.stdout)["status"], "UNAVAILABLE")
        self.assertIn("--refresh", result.stdout)

    def test_cli_search_with_environment_source(self):
        env = dict(os.environ, **{skills_index.ENV_VAR: str(self.path)})
        result = subprocess.run([sys.executable, "-B", str(ROOT / "tools/skills_index.py"), "search", "tdd", "--limit", "1"],
                                env=env, capture_output=True, text=True, timeout=60)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual([r["name"] for r in json.loads(result.stdout)["results"]], ["tdd"])

    def test_overlap_reports_shared_library_names(self):
        records = skills_index.load(str(self.path))
        report = skills_index.overlap(records, {"dotnet-core-expert", "only-in-hub"})
        self.assertEqual(report["shared_names"], 1)
        self.assertEqual(report["examples"], [{"hub_id": "dotnet-core-expert", "index_sources": ["example/skills"]}])

    def test_index_is_not_vendored_into_the_repository(self):
        self.assertFalse(list(ROOT.glob("**/skills-index.json")))


if __name__ == "__main__":
    unittest.main()
