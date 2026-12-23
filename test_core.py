import unittest
from core.classifier import suggest_category
from core.engine import CivicEngine

class CoreTests(unittest.TestCase):
    def test_category(self):
        self.assertEqual(suggest_category("garbage near the school"), "Garbage")
        self.assertEqual(suggest_category("streetlight broken"), "Streetlight")
    def test_similarity(self):
        e = CivicEngine()
        self.assertGreater(e.similarity("garbage near school gate", "garbage piled near school gate"), 20)
    def test_priority_range(self):
        e = CivicEngine()
        self.assertTrue(0 <= e.priority("Drainage", "flooding danger", 4) <= 100)

if __name__ == "__main__":
    unittest.main()
