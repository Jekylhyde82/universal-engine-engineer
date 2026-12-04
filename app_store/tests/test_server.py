import json, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from app_store import server

class IntakeTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.catalog=Path(self.tmp.name)/"assets.json"
        self.patcher=patch.object(server,"CATALOG",self.catalog); self.patcher.start()
    def tearDown(self):
        self.patcher.stop(); self.tmp.cleanup()
    def test_intake_creates_candidate_not_install(self):
        data={"name":"Example","kind":"tool","uri":"https://example.org/tool","capability":"Parses structured data","free_use_status":"verified_free","transformation_permitted":True}
        rows=[]
        with patch.object(server,"read_catalog",return_value=rows), patch.object(server,"write_catalog") as save:
            class Fake:
                def send_json(self,status,payload): self.status=status; self.payload=payload
            h=Fake()
            server.Handler.intake(h,data)
        self.assertEqual(h.status,201)
        self.assertFalse(h.payload["asset"]["universalized"])
        self.assertEqual(h.payload["asset"]["lifecycle_state"],"SOURCE_ELIGIBILITY_CONFIRMED")
        self.assertEqual(h.payload["asset"]["store_visibility"],"not_listed")
    def test_unknown_rights_do_not_confirm(self):
        data={"name":"Example","kind":"tool","uri":"https://example.org","capability":"Does a thing","free_use_status":"unknown","transformation_permitted":True}
        with patch.object(server,"read_catalog",return_value=[]), patch.object(server,"write_catalog"):
            class Fake:
                def send_json(self,status,payload): self.status=status; self.payload=payload
            h=Fake(); server.Handler.intake(h,data)
        self.assertEqual(h.payload["asset"]["lifecycle_state"],"DISCOVERED")
    def test_bad_url_rejected(self):
        data={"name":"Example","kind":"tool","uri":"file:///etc/passwd","capability":"Does a thing","free_use_status":"unknown"}
        with patch.object(server,"read_catalog",return_value=[]):
            class Fake:
                def send_json(self,status,payload): self.status=status; self.payload=payload
            h=Fake(); server.Handler.intake(h,data)
        self.assertEqual(h.status,400)

if __name__=="__main__": unittest.main()
