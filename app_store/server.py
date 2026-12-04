"""Local-first Universal App Store service (Python standard library only)."""
from __future__ import annotations
import json, os, re, uuid
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Lock
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError
from urllib.parse import urlsplit

from .source_feeds import merge_references, read_reference_feed

ROOT = Path(__file__).resolve().parent
WEB = ROOT / "web"
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)
CATALOG = DATA / "assets.json"
CATALOG_LOCK = Lock()
MAX_BODY = 256_000
KINDS = {"application","model","agent","tool","api","framework","dataset","workflow","document","service","credit","hardware","other"}
FREE = {"verified_free","free_tier","restricted","unknown"}

def read_catalog():
    if not CATALOG.exists():
        return []
    return json.loads(CATALOG.read_text(encoding="utf-8"))

def write_catalog(rows):
    temp = CATALOG.with_suffix(".tmp")
    temp.write_text(json.dumps(rows, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    temp.replace(CATALOG)

class Handler(BaseHTTPRequestHandler):
    server_version = "UniversalAppStore/0.1"
    def log_message(self, fmt, *args):
        if os.getenv("UE_STORE_ACCESS_LOG", "0") == "1":
            super().log_message(fmt, *args)
    def send_json(self, status, payload):
        raw = json.dumps(payload, ensure_ascii=False).encode()
        self.send_response(status); self.send_header("Content-Type","application/json; charset=utf-8")
        self.send_header("Content-Length",str(len(raw))); self.send_header("Cache-Control","no-store")
        self.end_headers(); self.wfile.write(raw)
    def body(self):
        n = int(self.headers.get("Content-Length","0"))
        if n < 1 or n > MAX_BODY: raise ValueError("Request body missing or too large.")
        data = json.loads(self.rfile.read(n))
        if not isinstance(data, dict):
            raise ValueError("Expected a JSON object.")
        return data
    def route(self):
        path = urlsplit(self.path).path
        return path.removeprefix("/store") or "/" if path == "/store" or path.startswith("/store/") else path
    def do_GET(self):
        route = self.route()
        if route == "/api/health":
            return self.send_json(200, {"ok":True,"service":"Universal App Store","chat_configured":bool(os.getenv("UNIVERSAL_ENGINE_CHAT_URL"))})
        if route == "/api/catalog":
            rows = read_catalog()
            snapshots, warnings = [], []
            for provider in ("starwire", "github"):
                path = os.getenv(f"UE_STORE_{provider.upper()}_SNAPSHOT", "").strip()
                if path:
                    try:
                        snapshots.append(read_reference_feed(Path(path), provider))
                    except (OSError, ValueError, TypeError):
                        warnings.append(f"{provider} snapshot unavailable or invalid")
            rows = merge_references(rows, snapshots)
            return self.send_json(200, {"assets":rows,"count":len(rows),"feed_warnings":warnings})
        if route in ("/","/index.html") or route.startswith("/assets/"):
            rel = "index.html" if route in ("/","/index.html") else route.lstrip("/")
            target = (WEB / rel).resolve()
            if WEB.resolve() not in target.parents and target != WEB.resolve():
                return self.send_json(403,{"error":"Forbidden"})
            if not target.is_file(): return self.send_json(404,{"error":"Not found"})
            data=target.read_bytes(); typ="text/html; charset=utf-8" if target.suffix==".html" else "text/plain; charset=utf-8"
            self.send_response(200); self.send_header("Content-Type",typ); self.send_header("Content-Length",str(len(data))); self.end_headers(); self.wfile.write(data); return
        return self.send_json(404,{"error":"Not found"})
    def do_POST(self):
        try:
            data=self.body()
            route = self.route()
            if route == "/api/intake": return self.intake(data)
            if route == "/api/chat": return self.chat(data)
            return self.send_json(404,{"error":"Not found"})
        except (ValueError, json.JSONDecodeError) as exc:
            return self.send_json(400,{"error":str(exc)})
    def intake(self, data):
        name=str(data.get("name","")).strip()
        uri=str(data.get("uri","")).strip()
        kind=str(data.get("kind","other")).strip()
        capability=str(data.get("capability","")).strip()
        free=str(data.get("free_use_status","unknown"))
        if not name or len(name)>120: return self.send_json(400,{"error":"Name is required (maximum 120 characters)."})
        if not re.match(r"^https?://",uri) or len(uri)>2048: return self.send_json(400,{"error":"A valid http/https source URL is required."})
        if kind not in KINDS or free not in FREE: return self.send_json(400,{"error":"Invalid asset type or free-use status."})
        if not capability or len(capability)>2000: return self.send_json(400,{"error":"Describe the capability to extract (maximum 2,000 characters)."})
        permitted = data.get("transformation_permitted", False)
        attribution = data.get("attribution_required", False)
        if not isinstance(permitted, bool) or not isinstance(attribution, bool):
            return self.send_json(400, {"error": "Rights declarations must be true or false."})
        rights_confirmed=free=="verified_free" and permitted
        now=datetime.now(timezone.utc).isoformat()
        row={
          "asset_id":"UEA-"+uuid.uuid4().hex[:12].upper(),"name":name,"kind":kind,
          "source":{"uri":uri,"retrieved_at":now,"free_use_status":free,"licence":str(data.get("licence","Unknown"))[:160],"attribution_required":attribution,"transformation_permitted":permitted},
          "capabilities":[capability],"native_capabilities":[],"native_interfaces":[],"native_dependencies":[],
          "universalized":False,"transformation":{"method":"not_available","source_to_native_mapping":[],"evidence":[]},
          "lifecycle_state":"SOURCE_ELIGIBILITY_CONFIRMED" if rights_confirmed else "DISCOVERED",
          "evidence":["Submitted through Universal App Store intake; source not automatically downloaded or executed."],
          "decision_log":[{"at":now,"event":"INTAKE_CREATED","rights_confirmed":rights_confirmed}],
          "store_visibility":"not_listed"
        }
        with CATALOG_LOCK:
            rows = read_catalog()
            rows.append(row)
            write_catalog(rows)
        return self.send_json(201,{"asset":row,"message":"Intake recorded. This is a candidate, not yet a native build or install."})
    def chat(self,data):
        endpoint=os.getenv("UNIVERSAL_ENGINE_CHAT_URL","").strip()
        if not endpoint: return self.send_json(503,{"error":"Assistant connection is not configured. Set UNIVERSAL_ENGINE_CHAT_URL to the authorised Universal Engine chat endpoint."})
        payload=json.dumps({"message":str(data.get("message",""))[:8000],"source":"universal-app-store"}).encode()
        req=Request(endpoint,data=payload,headers={"Content-Type":"application/json"},method="POST")
        try:
            with urlopen(req,timeout=30) as res:
                result=json.loads(res.read(128_000).decode())
            return self.send_json(200,{"reply":str(result.get("reply",result.get("message","")))[:8000]})
        except (HTTPError,URLError,TimeoutError,ValueError) as exc:
            return self.send_json(502,{"error":"Assistant endpoint request failed: "+str(exc)[:300]})
def main():
    host=os.getenv("UE_STORE_HOST","127.0.0.1"); port=int(os.getenv("UE_STORE_PORT","8765"))
    print(f"Universal App Store: http://{host}:{port}")
    ThreadingHTTPServer((host,port),Handler).serve_forever()
if __name__=="__main__": main()
