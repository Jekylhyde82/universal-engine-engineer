import json
import os
import tempfile
import unittest
from pathlib import Path
from threading import Thread
from urllib.request import urlopen
from unittest.mock import patch

from app_store import server

from app_store.source_feeds import merge_references, read_reference_feed

SHA = "a" * 40
URI = "https://github.com/owner/repo/blob/" + SHA + "/README.md"


class FeedTests(unittest.TestCase):
    def read(self, record, provider="github"):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "feed.json"
            path.write_text(json.dumps([record]))
            return read_reference_feed(path, provider)

    def item(self, uri=URI):
        return {"name": "Example", "kind": "tool", "source": {"uri": uri, "version": SHA}}

    def test_feed_cannot_claim_native_or_free(self):
        item = self.item()
        item["universalized"] = True
        item["lifecycle_state"] = "AVAILABLE_IN_APP_STORE"
        item["source"]["free_use_status"] = "verified_free"
        row = self.read(item)[0]
        self.assertFalse(row["universalized"])
        self.assertEqual(row["lifecycle_state"], "REFERENCE_ONLY")
        self.assertEqual(row["source"]["free_use_status"], "unknown")
        self.assertFalse(row["source"]["transformation_permitted"])

    def test_rejects_unpinned_or_credentialed_urls(self):
        for uri in ("https://github.com/owner/repo/blob/main/README.md",
                    "https://secret@github.com/owner/repo/blob/" + SHA,
                    URI + "?token=secret", "file:///etc/hosts"):
            with self.subTest(uri=uri), self.assertRaises(ValueError):
                self.read(self.item(uri))

    def test_preserves_original_and_deduplicates_across_sources(self):
        old = self.item()
        new = self.read(self.item(), "starwire")
        self.assertEqual(merge_references([old], [new]), [old])
        self.assertEqual(len(merge_references([], [new, self.read(self.item())])), 1)

    def test_http_catalog_serves_reference_without_writing_original(self):
        with tempfile.TemporaryDirectory() as tmp:
            catalog = Path(tmp) / "catalog.json"
            catalog.write_text("[]")
            feed = Path(tmp) / "github.json"
            feed.write_text(json.dumps([self.item()]))
            with patch.object(server, "CATALOG", catalog), patch.dict(os.environ, {
                "UE_STORE_GITHUB_SNAPSHOT": str(feed),
                "UE_STORE_STARWIRE_SNAPSHOT": str(Path(tmp) / "missing"),
            }):
                with server.ThreadingHTTPServer(("127.0.0.1", 0), server.Handler) as httpd:
                    worker = Thread(target=httpd.serve_forever, daemon=True)
                    worker.start()
                    try:
                        origin = f"http://127.0.0.1:{httpd.server_port}"
                        with urlopen(origin + "/store", timeout=2) as response:
                            self.assertIn(b"Universal App Store", response.read())
                        with urlopen(origin + "/store/api/health", timeout=2) as response:
                            self.assertTrue(json.load(response)["ok"])
                        with urlopen(origin + "/store/api/catalog", timeout=2) as response:
                            payload = json.load(response)
                        with urlopen(origin + "/api/catalog", timeout=2) as response:
                            self.assertEqual(json.load(response), payload)
                    finally:
                        httpd.shutdown()
                        worker.join(timeout=2)
            self.assertEqual(payload["count"], 1)
            self.assertEqual(payload["assets"][0]["lifecycle_state"], "REFERENCE_ONLY")
            self.assertEqual(payload["feed_warnings"], ["starwire snapshot unavailable or invalid"])
            self.assertEqual(catalog.read_text(), "[]")
