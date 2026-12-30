"""Local invariants. These results never count as model quality measurements."""

import copy
import datetime as dt
import math
import unittest

from backend.app.vee.guide_v1 import (
    Catalog,
    ensure_vector,
    normalize,
    parse_selection,
    split_documents,
)
from scripts.vee_v1.data import load_catalog, read_questions


class CatalogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = load_catalog()
        cls.data = cls.catalog.data

    def test_invalid_source_is_not_indexed(self):
        src = copy.deepcopy(self.data)
        src["sources"]["VCB"]["url"] = "http://127.0.0.1/"
        with self.assertRaises(ValueError):
            Catalog(src)

    def test_expired_or_denied(self):
        self.assertFalse(self.catalog.available("otp", {"VCB"}))
        self.assertFalse(self.catalog.available("otp", set(), dt.date(2100, 1, 1)))
        self.assertFalse(self.catalog.available("unknown", set()))

    def test_permission_after_selection(self):
        self.assertIsNone(self.catalog.render("otp", {"VCB"}))
        self.assertIsNotNone(self.catalog.render("otp", set(), dt.date(2026, 12, 27)))

    def test_chunks_never_cross_topics(self):
        for method in ("topic", "section", "sentence"):
            parts = split_documents(self.catalog, method)
            self.assertEqual(
                set(self.catalog.cards), {key for seg in parts for key in seg.ids}
            )
            for seg in parts:
                topics = {self.catalog.cards[key]["topic"] for key in seg.ids}
                self.assertEqual(len(topics), 1)
                self.assertLessEqual(len(seg.text), 1800)
                self.assertNotIn("https://", seg.text)

    def test_no_duplicate_questions_or_negative_labels(self):
        rows = read_questions()
        self.assertEqual(len(rows), len({normalize(q["text"]) for q in rows}))
        self.assertTrue(all(set(q["gold"]) <= self.catalog.cards.keys() for q in rows))
        for split in ("dev", "challenge"):
            self.assertTrue(any(q["split"] == split and not q["gold"] for q in rows))

    def test_vector_validation(self):
        for vector in (
            [1],
            [0] * 768,
            [math.nan] * 768,
            [True] * 768,
            [math.inf] * 768,
        ):
            with self.assertRaises(ValueError):
                ensure_vector(vector)
        self.assertAlmostEqual(math.hypot(*ensure_vector([0.1] * 768)), 1.0)

    def test_selection_is_closed(self):
        self.assertEqual(parse_selection('{"choice":1}', 2), 1)
        self.assertEqual(parse_selection('{"choice":0}', 2), 0)
        for raw in (
            '{"choice": 3}',
            '{"choice": true}',
            '{"choice": -1}',
            "{}",
            '{"choice":1,"choice":1}',
            '{"choice":1,"text":"x"}',
            None,
            "[]",
        ):
            self.assertIsNone(parse_selection(raw, 2))

    def test_vietnamese_variants(self):
        self.assertEqual(normalize("ĐÃ Chuyển!"), normalize("da chuyen"))
        self.assertNotEqual(normalize("chưa cài"), normalize("đã cài"))
