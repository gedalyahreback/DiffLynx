import tempfile
import unittest
from pathlib import Path
from intelligence.app import create_app

class AppTests(unittest.TestCase):
    def test_company_flow(self):
        with tempfile.TemporaryDirectory() as d:
            client=create_app(Path(d)/"test.sqlite3").test_client()
            base="http://localhost:5050"
            self.assertEqual(client.get("/",base_url=base).status_code,200)
            with client.session_transaction() as s:
                token=s["csrf"]
            self.assertEqual(client.post("/companies",base_url=base,data={"name":"Example"}).status_code,403)
            r=client.post("/companies",base_url=base,data={"name":"Example","csrf":token},follow_redirects=True)
            self.assertEqual(r.status_code,200)
            self.assertIn(b"Example",r.data)
            self.assertEqual(client.get("/",base_url="http://example.org").status_code,403)
