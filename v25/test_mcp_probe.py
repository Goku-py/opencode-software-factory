import unittest
from unittest.mock import patch
import urllib.error
from mcp_probe import probe


class ProbeTests(unittest.TestCase):
    def test_missing_and_unresolved_never_connect(self):
        entry = {"type": "remote", "url": "https://example.invalid/mcp",
                 "headers": {"Authorization": "Bearer {env:GITHUB_TOKEN}"}}
        with patch("urllib.request.build_opener") as opener:
            self.assertEqual(probe(entry, {}), "missing key")
            opener.assert_not_called()

    def test_authentication_failure_is_redacted(self):
        entry = {"type": "remote", "url": "https://example.invalid/mcp",
                 "headers": {"Authorization": "Bearer {env:GITHUB_TOKEN}"}}
        with patch("urllib.request.build_opener") as opener:
            opener.return_value.open.side_effect = urllib.error.HTTPError(
                entry["url"], 401, "unauthorized", {}, None)
            self.assertEqual(probe(entry, {"GITHUB_TOKEN": "fake"}), "authentication failed")
