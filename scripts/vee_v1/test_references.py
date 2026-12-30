"""Access check data does not create new permissions or change past decisions."""

import datetime as dt
import unittest

from scripts.vee_v1.serve import Guides, Reading


class ReferenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.guides = Guides(set)
        cls.reading = Reading(cls.guides.catalog)

    def test_primary_and_additional_reading(self):
        for k, card in self.guides.catalog.cards.items():
            with self.subTest(key=k):
                data = self.guides.request("/guide", {"id": k})
                decorated = self.reading.attach(data, set())
                self.assertEqual(decorated["answer"]["steps"], card["steps"])
                links = decorated["answer"]["sources"]
                self.assertTrue(links[0]["accessible"])
                self.assertEqual(
                    sum(link["primary"] for link in links), len(card["refs"])
                )
                self.assertEqual(len(links), len({link["url"] for link in links}))

    def test_adding_an_alternative_does_not_unlock_a_source(self):
        before = self.guides.request("/guide", {"id": "samechat"})
        self.assertEqual(
            self.reading.attach(before, {"CHECK"}), {"status": "UNAVAILABLE"}
        )
        extra_gone = self.reading.attach(before, {"VERIFYVN"})
        self.assertEqual(len(extra_gone["answer"]["sources"]), 3)
        self.assertTrue(all(s["primary"] for s in extra_gone["answer"]["sources"]))
        self.assertEqual(
            self.reading.attach(before, set(), dt.date(2027, 3, 27)),
            {"status": "UNAVAILABLE"},
        )

    def test_current_and_past_releases(self):
        for row in self.guides.listing()["samples"]:
            original = self.guides.request("/sample", {"id": row["id"]})
            annotated = self.reading.attach(original, set())
            self.assertEqual(annotated["trial"], original["trial"])
            self.assertEqual(
                annotated.get("answer", {}).get("id"),
                original.get("answer", {}).get("id"),
            )
            self.assertEqual(
                annotated.get("answer", {}).get("release"),
                original.get("answer", {}).get("release"),
            )

    def test_unknown_url_or_denied_does_not_render(self):
        entry = self.guides.request("/guide", {"id": "recover"})
        entry["answer"]["sources"][0]["url"] = "https://wrong.invalid/"
        self.assertEqual(self.reading.attach(entry, set()), {"status": "UNAVAILABLE"})
