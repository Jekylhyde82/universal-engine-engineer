"""Safe, provider-neutral STARWIRE ingestion and SYPHON extraction primitives."""
from __future__ import annotations
import csv, hashlib, http.client, ipaddress, json, math, socket, sqlite3, ssl, time, urllib.parse
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from typing import Any
import xml.etree.ElementTree as ET

CRAWLER_CAPABILITIES = (
    "universal_web", "repository", "technology", "opportunity", "ai_model",
    "infrastructure", "research", "source_discovery", "change_monitoring",
)
IMPORTER_CAPABILITIES = (
    "api_payload", "repository_metadata", "json", "xml_rss_atom", "csv",
    "research_metadata", "opportunity_listing", "database_catalogue", "universal_structured",
)
SYPHON_CAPABILITIES = (
    "source_acquisition", "web_extraction", "document_text", "structured_data",
    "semantic_terms", "repository_metadata", "multimedia_metadata",
    "provenance_validation", "adaptive_format",
)

MAX_IMPORT_BYTES = 2 * 1024 * 1024
MAX_TEXT_CHARS = 250_000

@dataclass(frozen=True)
class Candidate:
    title: str
    source_url: str
    source_type: str
    summary: str = ""
    observed_at: str = ""
    content_sha256: str = ""
    eligibility: str = "unknown"
    restrictions: tuple[str, ...] = ()
    status: str = "discovered_unverified"

    def validated(self) -> "Candidate":
        title = self.title.strip()
        if not title or len(title) > 500:
            raise ValueError("title must contain 1..500 characters")
        if len(self.summary) > MAX_TEXT_CHARS:
            raise ValueError("summary exceeds limit")
        if self.status != "discovered_unverified":
            raise ValueError("STARWIRE cannot assign approval or verification states")
        parsed = urllib.parse.urlsplit(self.source_url)
        if parsed.scheme not in ("https", "http") or not parsed.hostname or parsed.username or parsed.password:
            raise ValueError("source_url must be an absolute HTTP(S) URL without credentials")
        observed = self.observed_at or datetime.now(timezone.utc).isoformat()
        digest = self.content_sha256 or hashlib.sha256(self.summary.encode("utf-8")).hexdigest()
        return Candidate(title, self.source_url, self.source_type, self.summary, observed,
                         digest, self.eligibility, tuple(self.restrictions), "discovered_unverified")

class CandidateStore:
    """SQLite store preserving each observation and its provenance."""
    def __init__(self, path: str = "starwire.db"):
        self.db = sqlite3.connect(path)
        self.db.execute("""CREATE TABLE IF NOT EXISTS observations(
            id INTEGER PRIMARY KEY, title TEXT NOT NULL, source_url TEXT NOT NULL,
            source_type TEXT NOT NULL, summary TEXT NOT NULL, observed_at TEXT NOT NULL,
            content_sha256 TEXT NOT NULL, eligibility TEXT NOT NULL,
            restrictions_json TEXT NOT NULL, status TEXT NOT NULL,
            canonical_key TEXT NOT NULL, UNIQUE(canonical_key, content_sha256))""")
        self.db.commit()

    def add(self, candidate: Candidate) -> bool:
        c = candidate.validated()
        key = hashlib.sha256((c.source_url.split("#",1)[0].rstrip("/")).encode()).hexdigest()
        cur = self.db.execute("""INSERT OR IGNORE INTO observations
          (title,source_url,source_type,summary,observed_at,content_sha256,eligibility,
           restrictions_json,status,canonical_key) VALUES(?,?,?,?,?,?,?,?,?,?)""",
          (c.title,c.source_url,c.source_type,c.summary,c.observed_at,c.content_sha256,
           c.eligibility,json.dumps(c.restrictions),c.status,key))
        self.db.commit()
        return cur.rowcount == 1

    def report(self) -> dict[str, int]:
        rows = self.db.execute("SELECT status, COUNT(*) FROM observations GROUP BY status").fetchall()
        return {str(k): int(v) for k,v in rows}

    def close(self) -> None:
        self.db.close()

def _bounded_bytes(data: bytes) -> str:
    if len(data) > MAX_IMPORT_BYTES:
        raise ValueError("input exceeds 2 MiB limit")
    return data.decode("utf-8-sig")

def import_json(data: bytes, source_url: str) -> list[Candidate]:
    obj = json.loads(_bounded_bytes(data))
    records = obj if isinstance(obj, list) else [obj]
    if len(records) > 500: raise ValueError("maximum 500 records per import")
    result=[]
    for row in records:
        if not isinstance(row, dict): raise ValueError("each JSON record must be an object")
        result.append(Candidate(str(row.get("title","")), source_url, "json",
            str(row.get("summary", row.get("description",""))),
            eligibility=str(row.get("eligibility","unknown")),
            restrictions=tuple(map(str,row.get("restrictions",[])))).validated())
    return result

def import_csv(data: bytes, source_url: str) -> list[Candidate]:
    reader=csv.DictReader(_bounded_bytes(data).splitlines())
    if not reader.fieldnames or "title" not in reader.fieldnames: raise ValueError("CSV requires a title column")
    rows=[]
    for row in reader:
        if len(rows)>=500: raise ValueError("maximum 500 records per import")
        rows.append(Candidate((row.get("title") or ""),source_url,"csv",
            (row.get("summary") or row.get("description") or "")).validated())
    return rows

def import_xml(data: bytes, source_url: str) -> list[Candidate]:
    root=ET.fromstring(_bounded_bytes(data))
    out=[]
    for item in root.iter():
        if item.tag.rsplit("}",1)[-1].lower() in ("item","entry"):
            fields={child.tag.rsplit("}",1)[-1].lower():(child.text or "") for child in item}
            title=fields.get("title","").strip()
            link=fields.get("link","").strip()
            if link.startswith("http://") or link.startswith("https://"): url=link
            else: url=source_url
            if title: out.append(Candidate(title,url,"xml_rss_atom",fields.get("description",fields.get("summary",""))).validated())
            if len(out)>500: raise ValueError("maximum 500 records per import")
    return out

class _TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True); self.parts=[]; self.hidden=0
    def handle_starttag(self, tag, attrs):
        if tag in ("script","style","noscript","svg"): self.hidden+=1
    def handle_endtag(self, tag):
        if tag in ("script","style","noscript","svg") and self.hidden: self.hidden-=1
    def handle_data(self, data):
        if not self.hidden and data.strip(): self.parts.append(data.strip())

def extract_html(html: str) -> str:
    parser=_TextExtractor(); parser.feed(html[:MAX_TEXT_CHARS]); return " ".join(parser.parts)[:MAX_TEXT_CHARS]

def extract_semantic_terms(text: str) -> list[str]:
    """Conservative keyword extraction; not a claim of semantic understanding."""
    import re
    words=re.findall(r"[A-Za-z][A-Za-z0-9+._-]{2,}", text.lower())
    stop={"the","and","for","with","from","this","that","are","was","were","you","your","into"}
    counts={}
    for word in words:
        if word not in stop: counts[word]=counts.get(word,0)+1
    return [w for w,_ in sorted(counts.items(),key=lambda x:(-x[1],x[0]))[:30]]

def _resolve_public_addresses(host: str) -> tuple[str, ...]:
    """Resolve once and reject the hostname if any answer is not globally routable."""
    try:
        literal = ipaddress.ip_address(host)
        addresses = (str(literal),)
    except ValueError:
        try:
            records = socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)
        except OSError as exc:
            raise ValueError("host could not be resolved") from exc
        addresses = tuple(sorted({
            record[4][0].split("%", 1)[0]
            for record in records
            if record and len(record) > 4 and record[4]
        }))

    if not addresses:
        raise ValueError("host has no usable address records")
    for address in addresses:
        try:
            parsed = ipaddress.ip_address(address)
        except ValueError as exc:
            raise ValueError("host resolved to an invalid address") from exc
        if not parsed.is_global:
            raise ValueError("host resolves to a non-public address")
    return addresses


def _validated_crawl_target(url: str, allowed_hosts: set[str]) -> tuple[str, tuple[str, ...]]:
    if not isinstance(url, str) or not url:
        raise ValueError("crawler URL must be a non-empty string")
    try:
        parsed = urllib.parse.urlsplit(url)
        port = parsed.port
    except ValueError as exc:
        raise ValueError("crawler URL is malformed") from exc

    if parsed.scheme.lower() != "https" or not parsed.hostname or parsed.username or parsed.password or port not in (None, 443):
        raise ValueError("crawler accepts HTTPS URLs on standard port only")

    host = parsed.hostname.rstrip(".").lower()
    try:
        host = host.encode("idna").decode("ascii")
    except UnicodeError as exc:
        raise ValueError("crawler hostname is invalid") from exc

    normalised_allowlist = {
        item.strip().rstrip(".").encode("idna").decode("ascii").lower()
        for item in allowed_hosts
        if isinstance(item, str) and item.strip()
    }
    if host not in normalised_allowlist:
        raise ValueError("host is not explicitly allowlisted")

    addresses = _resolve_public_addresses(host)
    netloc = f"[{host}]" if ":" in host else host
    safe_url = urllib.parse.urlunsplit(("https", netloc, parsed.path or "/", parsed.query, ""))
    return safe_url, addresses


def validate_crawl_url(url: str, allowed_hosts: set[str]) -> str:
    """Validate an allowlisted HTTPS target and reject private/mixed DNS answers."""
    return _validated_crawl_target(url, allowed_hosts)[0]


class _PinnedHTTPSConnection(http.client.HTTPSConnection):
    """HTTPS connection pinned to a previously validated IP while retaining TLS SNI."""

    def __init__(self, host: str, address: str, timeout: float, context=None):
        super().__init__(host=host, port=443, timeout=timeout, context=context or ssl.create_default_context())
        self._pinned_address = address

    def connect(self):
        raw_socket = socket.create_connection(
            (self._pinned_address, self.port),
            self.timeout,
            self.source_address,
        )
        try:
            self.sock = self._context.wrap_socket(raw_socket, server_hostname=self.host)
        except Exception:
            raw_socket.close()
            raise


class SafeCrawler:
    """Bounded HTTPS fetcher with allowlisting and DNS-pinned connections.

    Production use still requires network-level egress restrictions.
    """

    def __init__(self, allowed_hosts: set[str], max_bytes: int = 512_000, timeout: float = 8.0, delay: float = 2.0):
        if not allowed_hosts:
            raise ValueError("at least one explicit host allowlist entry is required")
        if isinstance(max_bytes, bool) or not isinstance(max_bytes, int) or max_bytes < 1:
            raise ValueError("max_bytes must be a positive integer")
        if isinstance(timeout, bool) or not isinstance(timeout, (int, float)) or not math.isfinite(timeout) or timeout <= 0:
            raise ValueError("timeout must be a finite positive number")
        if isinstance(delay, bool) or not isinstance(delay, (int, float)) or not math.isfinite(delay) or delay < 0:
            raise ValueError("delay must be a finite non-negative number")
        self.allowed_hosts = set(allowed_hosts)
        self.max_bytes = min(max_bytes, 2_000_000)
        self.timeout = min(float(timeout), 15.0)
        self.delay = max(float(delay), 1.0)
        self._last = {}

    def fetch(self, url: str) -> tuple[str, str]:
        safe, addresses = _validated_crawl_target(url, self.allowed_hosts)
        parsed = urllib.parse.urlsplit(safe)
        host = parsed.hostname
        wait = self.delay - (time.monotonic() - self._last.get(host, 0))
        if wait > 0:
            time.sleep(wait)

        target = urllib.parse.urlunsplit(("", "", parsed.path or "/", parsed.query, ""))
        headers = {
            "User-Agent": "STARWIRE-ResearchBot/0.1 (+contact required)",
            "Accept": "text/html,application/json,text/plain",
            "Connection": "close",
        }
        self._last[host] = time.monotonic()
        raw = None
        last_error = None

        for address in addresses:
            connection = _PinnedHTTPSConnection(host, address, timeout=self.timeout)
            try:
                connection.request("GET", target, headers=headers)
                response = connection.getresponse()
                if response.status != 200:
                    raise ValueError(f"only HTTP 200 responses are accepted; received {response.status}")
                content_type = response.headers.get_content_type()
                if content_type not in ("text/html", "text/plain", "application/json", "application/xml", "text/xml"):
                    raise ValueError("unsupported response content type")
                raw = response.read(self.max_bytes + 1)
                break
            except (OSError, ssl.SSLError, http.client.HTTPException) as exc:
                last_error = exc
            finally:
                connection.close()

        if raw is None:
            raise ValueError("unable to connect to any validated public address") from last_error
        if len(raw) > self.max_bytes:
            raise ValueError("response exceeds configured byte limit")
        return safe, raw.decode("utf-8", errors="replace")

def classify_format(name: str, content_type: str="") -> str:
    ext=Path(name).suffix.lower()
    if ext in (".json",) or "json" in content_type: return "json"
    if ext in (".xml",".rss") or "xml" in content_type or "rss" in content_type: return "xml"
    if ext==".csv" or "csv" in content_type: return "csv"
    if ext in (".html",".htm") or "html" in content_type: return "html"
    if ext==".pdf" or "pdf" in content_type: return "pdf_metadata_only"
    return "unknown"

def candidate_from_extraction(title: str, source_url: str, source_type: str, text: str) -> Candidate:
    summary=text[:MAX_TEXT_CHARS]
    return Candidate(title,source_url,source_type,summary).validated()
