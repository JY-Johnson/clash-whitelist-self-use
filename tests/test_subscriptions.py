import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from ruamel.yaml import YAML

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import build_overlay
from merge_subscription import merge


class SubscriptionTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.source = self.root / "subscription.yaml"
        self.output = self.root / "out.yaml"
        self.private = self.root / "local.txt"
        overrides = patch.multiple(
            build_overlay, PRIVATE_RULES_FILE=self.private, DIST_FILE=self.root / "public.yaml"
        )
        overrides.start()
        self.addCleanup(overrides.stop)

    def merged(self, text):
        self.source.write_text(text, encoding="utf-8-sig")
        merge(self.source, self.output, "https://example.org/rules/")
        return YAML(typ="safe").load(self.output)

    def test_first_key_inline_nodes_and_unrelated_settings(self):
        config = self.merged("""proxies:
  - {type: socks5, name: "Lab: A #1", password: "0123", server: localhost, port: 1080}
  - type: socks5
    name: 'on'
    server: localhost
    port: 1081
rules: [old]
dns: {enable: true}
proxy-groups: []
rule-providers: {local: {type: file, path: test.yaml}}
ipv6: false
""")
        self.assertEqual(config["proxy-groups"][2]["proxies"], ["Lab: A #1", "on"])
        self.assertEqual(config["proxies"][0]["password"], "0123")
        self.assertTrue(config["dns"]["enable"])
        self.assertFalse(config["ipv6"])
        self.assertIn("local", config["rule-providers"])
        self.assertEqual(config["rule-providers"]["apple"]["url"], "https://example.org/rules/apple.txt")
        self.assertNotIn("old", config["rules"])
        self.assertEqual(config["rules"][-1], "MATCH,节点选择")

    def test_provider_only_and_mixed_subscriptions(self):
        provider = "proxy-providers: {local: {type: file, path: nodes.yaml}}\n"
        for nodes in ("", "proxies: [{name: example, type: socks5}]\n"):
            with self.subTest(nodes=nodes):
                config = self.merged(provider + nodes)
                _, select, fallback = config["proxy-groups"]
                self.assertEqual(select["use"], ["local"])
                self.assertEqual(fallback["use"], ["local"])
                self.assertEqual(fallback.get("proxies", []), ["example"] if nodes else [])

    def test_failure_preserves_output_and_does_not_echo_input(self):
        self.output.write_text("keep", encoding="utf-8")
        for invalid in ("proxies: []", "proxies: [{type: socks5}]", "proxies: [{name: DIRECT}]",
                        "proxies: [{name: a}, {name: a}]", "proxies: [\npassword: sensitive",
                        "proxies: []\nproxies: [{name: sensitive}]"):
            with self.subTest(invalid=invalid), self.assertRaises(SystemExit) as error:
                self.merged(invalid)
            self.assertNotIn("sensitive", str(error.exception))
            self.assertEqual(self.output.read_text(encoding="utf-8"), "keep")

    def test_cannot_overwrite_input(self):
        self.source.write_text("proxies: [{name: first}]", encoding="utf-8")
        with self.assertRaises(SystemExit):
            merge(self.source, self.source, "https://example.org")
        self.assertEqual(self.source.read_text(encoding="utf-8"), "proxies: [{name: first}]")

    def test_private_rules_never_enter_public_overlay(self):
        rule = "DOMAIN,private.example,DIRECT"
        self.private.write_text(rule, encoding="utf-8")
        build_overlay.build()
        public = (self.root / "public.yaml").read_bytes()
        self.assertNotIn(rule, public.decode("utf-8"))
        self.assertEqual(public, (ROOT / "dist/whitelist-overlay.yaml").read_bytes())
        build_overlay.build(include_private=True)
        self.assertEqual(public, (self.root / "public.yaml").read_bytes())
        private = YAML(typ="safe").load(self.root / "whitelist-overlay.private.yaml")
        self.assertIn(rule, private["rules"])
        config = self.merged((ROOT / "example/base-subscription.yaml").read_text(encoding="utf-8"))
        self.assertEqual(config["rules"], private["rules"])
        self.assertEqual(config["proxy-groups"][2]["proxies"], ["Example-Proxy"])
