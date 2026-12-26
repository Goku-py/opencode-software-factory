import unittest
from mcp_runtime_check import status_of


class RuntimeStatusTests(unittest.TestCase):
    def test_nested_and_flat_status(self):
        self.assertEqual(status_of({"status": {"status": "connected"}}), "connected")
        self.assertEqual(status_of({"status": "pending"}), "pending")
        self.assertIsNone(status_of({}))
