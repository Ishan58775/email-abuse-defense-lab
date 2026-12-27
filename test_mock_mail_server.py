import unittest

import mock_mail_server as server


class RateLimitTests(unittest.TestCase):
    def setUp(self):
        server._windows.clear()
        with server._lock:
            server._stats.update({"accepted": 0, "rejected": 0, "total": 0})

    def test_accepts_up_to_limit(self):
        for _ in range(server.MAX_SENDS):
            self.assertTrue(server.allow_send("test-source"))

    def test_rejects_after_limit(self):
        for _ in range(server.MAX_SENDS):
            server.allow_send("test-source")
        self.assertFalse(server.allow_send("test-source"))

    def test_sources_are_isolated(self):
        for _ in range(server.MAX_SENDS):
            server.allow_send("source-a")
        self.assertTrue(server.allow_send("source-b"))

    def test_stats_count_requests(self):
        for _ in range(server.MAX_SENDS + 2):
            server.allow_send("stats-source")
        with server._lock:
            self.assertEqual(server._stats["accepted"], server.MAX_SENDS)
            self.assertEqual(server._stats["rejected"], 2)
            self.assertEqual(server._stats["total"], server.MAX_SENDS + 2)


if __name__ == "__main__":
    unittest.main()
