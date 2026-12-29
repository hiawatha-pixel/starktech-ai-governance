from dataclasses import replace
from datetime import datetime, timedelta, timezone
import unittest
from stark_governance import Proposal, Review, evaluate, fingerprint

class PolicyTests(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 1, 1, tzinfo=timezone.utc)
        self.p = Proposal("example-1", "author", "high", {"x": 1})
        self.r = Review("reviewer", "reviewer", fingerprint(self.p), True, self.now)
        self.h = Review("operator", "human", fingerprint(self.p), True, self.now)

    def check(self, reviews, p=None):
        return evaluate(p or self.p, reviews, now=self.now)

    def test_high_risk_approved(self):
        self.assertTrue(self.check([self.r, self.h]).allowed)

    def test_no_review(self):
        self.assertFalse(self.check([]).allowed)

    def test_high_risk_needs_human(self):
        self.assertFalse(self.check([self.r]).allowed)

    def test_self_review(self):
        self.assertEqual(self.check([replace(self.r, actor="author")]).reason, "not_independent")

    def test_duplicate_identity(self):
        self.assertEqual(self.check([self.r, replace(self.h, actor=self.r.actor)]).reason, "duplicate_reviewer")

    def test_modified_payload(self):
        self.assertEqual(self.check([self.r, self.h], replace(self.p, payload={"x": 2})).reason, "action_changed")

    def test_expired(self):
        old = replace(self.r, reviewed_at=self.now - timedelta(hours=1))
        self.assertEqual(self.check([old]).reason, "review_expired_or_future")

    def test_future(self):
        future = replace(self.r, reviewed_at=self.now + timedelta(seconds=1))
        self.assertEqual(self.check([future]).reason, "review_expired_or_future")

    def test_rejection(self):
        self.assertEqual(self.check([replace(self.r, approve=False), self.h]).reason, "review_rejected")

    def test_invalid_role(self):
        self.assertEqual(self.check([replace(self.r, role="admin")]).reason, "invalid_role")

    def test_low_risk_independent_review(self):
        p = replace(self.p, risk="low")
        self.assertTrue(self.check([replace(self.r, action_hash=fingerprint(p))], p).allowed)

    def test_canonical_order(self):
        p = replace(self.p, payload={"a": 1, "b": 2})
        self.assertEqual(fingerprint(p), fingerprint(replace(p, payload={"b": 2, "a": 1})))

    def test_invalid_payload(self):
        p = replace(self.p, payload={"x": float("nan")})
        self.assertEqual(self.check([], p).reason, "invalid_payload")

    def test_invalid_risk(self):
        self.assertEqual(self.check([], replace(self.p, risk="unknown")).reason, "invalid_risk")

    def test_human_alone_not_enough(self):
        self.assertFalse(self.check([self.h]).allowed)

if __name__ == "__main__":
    unittest.main()
