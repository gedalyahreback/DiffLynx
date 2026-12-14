import unittest
from intelligence.store import connect, add_company, add_target, record_signals

class StoreTests(unittest.TestCase):
    def setUp(self):
        self.db=connect(":memory:")
        self.company=add_company(self.db,"Example")
        self.target=add_target(self.db,self.company,"https://example.com/docs","docs")
    def tearDown(self):
        self.db.close()
    def test_baseline(self):
        self.assertEqual(record_signals(self.db,self.target,{},{"a":"1"}),0)
    def test_partial_scan(self):
        self.assertEqual(record_signals(self.db,self.target,{"a":"1","b":"2"},{"a":"3","c":"4"}),2)
        self.assertEqual(record_signals(self.db,self.target,{"a":"1","b":"2"},{"a":"3","c":"4"}),0)
        self.assertEqual(self.db.execute("SELECT count(*) FROM signals WHERE kind='removed'").fetchone()[0],0)
    def test_complete_scan(self):
        self.assertEqual(record_signals(self.db,self.target,{"a":"1"},{},complete=True),1)

if __name__ == "__main__":
    unittest.main()
