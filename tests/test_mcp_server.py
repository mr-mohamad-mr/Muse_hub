"""The MCP server speaks JSON-RPC over stdio with typed, read-only tools."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SERVER = ROOT / "tools" / "mcp_server.py"


def session(messages, env=None):
    """Run one stdio session and return the replies keyed by id."""
    payload = "".join(json.dumps(m) + "\n" for m in messages).encode("utf-8")
    result = subprocess.run([sys.executable, "-B", str(SERVER)], input=payload, capture_output=True,
                            timeout=120, env=env or os.environ.copy())
    assert result.returncode == 0, result.stderr.decode("utf-8", "replace")
    replies = [json.loads(line) for line in result.stdout.decode("utf-8").splitlines() if line.strip()]
    return {r.get("id"): r for r in replies}, replies


def call(id_, name, arguments=None):
    params = {"name": name}
    if arguments is not None:
        params["arguments"] = arguments
    return {"jsonrpc": "2.0", "id": id_, "method": "tools/call", "params": params}


class McpServerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        index = Path(cls.temp.name) / "index.json"
        index.write_text(json.dumps([{"name": "mcp-builder", "description": "Build MCP servers.", "category": "Development",
                                      "source": "anthropics/skills", "source_url": "https://github.com/anthropics/skills",
                                      "installs": 5}]), encoding="utf-8")
        env = dict(os.environ, MUSE_SKILLS_INDEX=str(index))
        cls.by_id, cls.replies = session([
            {"jsonrpc": "2.0", "id": 1, "method": "initialize",
             "params": {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "test", "version": "0"}}},
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
            call(3, "hub_search", {"query": "dotnet minimal apis", "kind": "skill", "limit": 3}),
            call(4, "hub_get_skill", {"skill_id": "dotnet-core-expert", "max_chars": 500}),
            call(5, "hub_get_skill", {"skill_id": "../../LICENSE"}),
            call(6, "hub_get_skill", {"skill_id": "no-such-skill-xyz"}),
            call(7, "hub_search", {"query": "sql", "unexpected": 1}),
            call(8, "hub_list_specialists"),
            call(9, "hub_catalog_overview", {}),
            call(10, "personal_skills_search", {"query": "mcp servers"}),
            call(11, "core_rules"),
            {"jsonrpc": "2.0", "id": 12, "method": "does/not/exist"},
            {"jsonrpc": "2.0", "id": 13, "method": "ping"},
        ], env=env)

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def test_initialize_negotiates_protocol_and_notification_gets_no_reply(self):
        result = self.by_id[1]["result"]
        self.assertEqual(result["protocolVersion"], "2025-06-18")
        self.assertIn("tools", result["capabilities"])
        self.assertEqual(len(self.replies), 13)

    def test_every_tool_is_typed_closed_and_read_only(self):
        tools = self.by_id[2]["result"]["tools"]
        self.assertEqual({t["name"] for t in tools}, {"hub_search", "hub_get_skill", "hub_list_specialists",
                                                      "hub_catalog_overview", "personal_skills_search", "core_rules"})
        for tool in tools:
            with self.subTest(tool=tool["name"]):
                schema = tool["inputSchema"]
                self.assertEqual(schema["type"], "object")
                self.assertIs(schema["additionalProperties"], False)
                self.assertTrue(tool["annotations"]["readOnlyHint"])
                self.assertFalse(tool["annotations"]["destructiveHint"])
                self.assertTrue(tool["description"])

    def test_search_returns_structured_results_with_next_file(self):
        result = self.by_id[3]["result"]
        self.assertFalse(result["isError"])
        data = result["structuredContent"]
        self.assertEqual(json.loads(result["content"][0]["text"]), data)
        self.assertEqual(data["results"][0]["id"], "dotnet-core-expert")
        self.assertTrue((ROOT / data["results"][0]["read"]).is_file())
        self.assertLessEqual(len(data["results"]), 3)

    def test_get_skill_truncates_and_refuses_traversal(self):
        data = self.by_id[4]["result"]["structuredContent"]
        self.assertTrue(data["truncated"])
        self.assertEqual(len(data["text"]), 500)
        self.assertEqual(self.by_id[5]["error"]["code"], -32602)
        missing = self.by_id[6]["result"]
        self.assertTrue(missing["isError"])
        self.assertIn("hub_search", missing["content"][0]["text"])

    def test_unknown_arguments_and_methods_are_protocol_errors(self):
        self.assertEqual(self.by_id[7]["error"]["code"], -32602)
        self.assertIn("unexpected", self.by_id[7]["error"]["message"])
        self.assertEqual(self.by_id[12]["error"]["code"], -32601)
        self.assertEqual(self.by_id[13]["result"], {})

    def test_specialists_overview_rules_and_personal_index(self):
        self.assertEqual(self.by_id[8]["result"]["structuredContent"]["count"], 15)
        overview = self.by_id[9]["result"]["structuredContent"]
        self.assertEqual(overview["counts"]["specialist"], 15)
        self.assertIn("Security", overview["categories"])
        personal = self.by_id[10]["result"]["structuredContent"]
        self.assertEqual(personal["results"][0]["name"], "mcp-builder")
        self.assertIn("Five anti-slop tests", self.by_id[11]["result"]["structuredContent"]["text"])

    def test_personal_index_without_data_says_needs_data(self):
        with tempfile.TemporaryDirectory() as cache:
            env = dict(os.environ, XDG_CACHE_HOME=cache)
            env.pop("MUSE_SKILLS_INDEX", None)
            by_id, _ = session([call(1, "personal_skills_search", {"query": "anything"})], env=env)
        self.assertTrue(by_id[1]["result"]["isError"])
        self.assertIn("[needs data]", by_id[1]["result"]["content"][0]["text"])

    def test_malformed_json_is_a_parse_error(self):
        result = subprocess.run([sys.executable, "-B", str(SERVER)], input=b"{not json}\n",
                                capture_output=True, timeout=60)
        self.assertEqual(json.loads(result.stdout)["error"]["code"], -32700)


class CatalogIndexTests(unittest.TestCase):
    def test_generated_catalog_is_current(self):
        result = subprocess.run([sys.executable, "-B", str(ROOT / "tools" / "catalog_index.py"), "--check"],
                                capture_output=True, text=True, timeout=120)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
