import unittest
from signals import build_signals

class SignalsTests(unittest.TestCase):
    def test_baseline_and_incomplete(self):
        self.assertEqual(build_signals("s", None, {"a":"1"}, complete=True), [])
        self.assertEqual(build_signals("s", {"a":"1"}, {}, complete=False), [])
    def test_changes(self):
        a = {"a":"1","b":"2","d":"4"}
        b = {"a":"3","c":"5","d":"4"}
        events = build_signals("s", a, b, complete=True)
        self.assertEqual([x["kind"] for x in events], ["page_changed","page_removed","page_added"])
        self.assertEqual(events, build_signals("s", a, b, complete=True))
        self.assertEqual(len({x["event_id"] for x in events}), 3)
    def test_no_change(self):
        self.assertEqual(build_signals("s", {"a":"1"}, {"a":"1"}, complete=True), [])
