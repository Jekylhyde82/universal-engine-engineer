"""Load administrator-provided, pinned STARWIRE and GitHub reference snapshots.

Feeds are local data, never executed. They cannot assert install eligibility,
rights clearance, or Universal Signature reconstruction.
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

FEED_KINDS = {"starwire", "github"}
MAX_FEED_BYTES = 2_000_000
SHA1 = re.compile(r"[a-f0-9]{40}\Z")
KINDS = {"application", "model", "agent", "tool", "api", "framework", "dataset",
         "workflow", "document", "service", "credit", "hardware", "other"}


def reference_identity(uri: str, rev: str) -> tuple[str, str]:
    return uri, rev.removeprefix("git-object:")


def read_reference_feed(path: Path, provider: str) -> list[dict]:
    if provider not in FEED_KINDS:
        raise ValueError("Unknown Store feed")
    with path.open("rb") as handle:
        raw = handle.read(MAX_FEED_BYTES + 1)
    if len(raw) > MAX_FEED_BYTES:
        raise ValueError("Store feed exceeds size limit")
    data = json.loads(raw)
    if not isinstance(data, list):
        raise ValueError("Store feed must be an array")
    out = []
    for item in data:
        if not isinstance(item, dict) or not isinstance(item.get("source"), dict):
            raise ValueError("Store feed record is missing source provenance")
        source = item["source"]
        name, uri, version, kind = (item.get("name"), source.get("uri"),
                                    source.get("version"), item.get("kind"))
        if not isinstance(name, str) or not name.strip() or len(name) > 200 or kind not in KINDS:
            raise ValueError("Invalid Store feed name or kind")
        if not isinstance(uri, str) or len(uri) > 2048 or any(ord(c) < 33 for c in uri):
            raise ValueError("Invalid Store feed source URL")
        parts = urlsplit(uri)
        if parts.scheme != "https" or not parts.hostname or parts.username or parts.password or parts.fragment or parts.query:
            raise ValueError("Source must be an uncredentialed HTTPS provenance link")
        if not isinstance(version, str) or not SHA1.fullmatch(version):
            raise ValueError("Source revision must be a pinned, full Git SHA")
        if provider == "github":
            path_parts = parts.path.split("/")
            if parts.netloc != "github.com" or len(path_parts) < 5 or path_parts[3] not in {"blob", "tree"} or path_parts[4] != version:
                raise ValueError("GitHub source URL must identify the pinned revision")
        identity = reference_identity(uri, version)
        suffix = hashlib.sha256("\n".join(identity).encode()).hexdigest()[:20].upper()
        out.append({
            "asset_id": "UEA-FEED-" + suffix,
            "name": name,
            "kind": kind,
            "source": {"uri": uri, "version": version, "free_use_status": "unknown",
                       "transformation_permitted": False},
            "capabilities": ["Indexed source reference. Licence, functionality and provider terms are unverified."],
            "universalized": False, "lifecycle_state": "REFERENCE_ONLY", "store_visibility": "not_listed",
            "discovery_feed": provider,
        })
    return out


def merge_references(catalogue: list[dict], sources: list[list[dict]]) -> list[dict]:
    merged = list(catalogue)
    seen = {reference_identity(row.get("source", {}).get("uri", ""), row.get("source", {}).get("version", ""))
            for row in catalogue}
    for source in sources:
        for row in source:
            key = reference_identity(row["source"]["uri"], row["source"]["version"])
            if key not in seen:
                merged.append(row)
                seen.add(key)
    return merged
