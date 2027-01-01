#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Regression tests for French search aliases.

Verifies that common French product queries resolve with and without accents,
that words with another meaning in English are left alone, and that no alias
rewrites the English data the search index is built from.

Run with:
    python3 -m unittest discover -s src/ui-ux-pro-max/scripts/tests -v
"""

import csv
import re
import sys
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = SCRIPTS_DIR.parent / "data"
sys.path.insert(0, str(SCRIPTS_DIR))

from core import _SYNONYMS, _normalize, _synonym_rule, detect_domain, search  # noqa: E402

PRODUCT_QUERIES = {
    "boutique en ligne": "E-commerce",
    "commerce électronique": "E-commerce",
    "analyse de données": "Analytics Dashboard",
    "finances personnelles": "Personal Finance Tracker",
    "clinique médicale": "Medical Clinic",
    "cabinet dentaire": "Dental Practice",
    "clinique vétérinaire": "Veterinary Clinic",
    "pharmacie": "Pharmacy/Drug Store",
    "cabinet d'avocats": "Legal Services",
    "compagnie d'assurance": "Insurance Platform",
    "agence immobilière": "Real Estate/Property",
    "agence de voyages": "Travel/Tourism Agency",
    "chambre d'hôtes": "Hotel/Hospitality",
    "boulangerie": "Bakery/Cafe",
    "salle de sport": "Fitness/Gym App",
    "institut de beauté": "Beauty/Spa/Wellness Service",
    "formation en ligne": "Online Course/E-learning",
    "intelligence artificielle": "AI/Chatbot Platform",
    "réseau social": "Social Media App",
    "logiciel de facturation": "Invoice & Billing Tool",
    "gestion de stock": "Inventory & Stock Management",
    "recettes de cuisine": "Recipe & Cooking App",
    "école de cuisine": "Premium Culinary School",
    "cours de pâtisserie en ligne": "Premium Culinary School",
}


def _top_product(query):
    result = search(query, domain="product", max_results=3)
    return result["results"][0]["Product Type"] if result["count"] else None


def _french_keys():
    """Alias keys from the French block of _SYNONYMS (between the Japanese and Portuguese ones)."""
    keys = list(_SYNONYMS)
    return keys[keys.index("boutique en ligne"):keys.index("loja virtual")]


class TestFrenchProductSearchAliases(unittest.TestCase):
    def test_french_product_queries_find_the_matching_product(self):
        for query, expected in PRODUCT_QUERIES.items():
            with self.subTest(query=query):
                self.assertEqual(_top_product(query), expected)

    def test_unaccented_spelling_matches_the_accented_one(self):
        for accented, plain in [
            ("commerce électronique", "commerce electronique"),
            ("clinique vétérinaire", "clinique veterinaire"),
            ("agence immobilière", "agence immobiliere"),
            ("école de cuisine", "ecole de cuisine"),
            ("réseau social", "reseau social"),
        ]:
            with self.subTest(query=plain):
                self.assertEqual(_top_product(plain), PRODUCT_QUERIES[accented])

    def test_every_accented_alias_has_an_unaccented_twin(self):
        # Left out on purpose: without its accent the word is already English.
        english = {"hôtel"}
        table = str.maketrans("àâçéèêëîïôûùü", "aaceeeeiiouuu")
        for key in _french_keys():
            plain = key.translate(table)
            if plain != key and key not in english:
                with self.subTest(alias=key):
                    self.assertEqual(_SYNONYMS.get(plain), _SYNONYMS[key])

    def test_curly_apostrophes_match_straight_ones(self):
        for query in ("cabinet d'avocats", "chambre d'hôtes", "offres d'emploi"):
            for spelling in (query, query.replace("'", "\u2019")):
                with self.subTest(query=spelling):
                    self.assertEqual(_normalize(spelling), _SYNONYMS[query])

    def test_food_words_keep_their_recipe_meaning(self):
        for query in ("recette", "recette d'avocat", "recettes à l'avocat", "recette de pâtisserie"):
            with self.subTest(query=query):
                self.assertEqual(_top_product(query), "Recipe & Cooking App")

    def test_full_sentences_and_auto_domain_routing(self):
        self.assertEqual(_top_product("école de cuisine en ligne haut de gamme"), "Premium Culinary School")
        self.assertEqual(_top_product("site pour une boulangerie"), "Bakery/Cafe")
        self.assertEqual(_top_product("boutique en ligne de vêtements"), "E-commerce")
        for query in PRODUCT_QUERIES:
            with self.subTest(query=query):
                self.assertEqual(detect_domain(query), "product")

    def test_words_with_another_meaning_in_english_are_not_rewritten(self):
        for word in ("boutique", "assurance", "formation", "mode", "voyage", "hotel", "reservation", "education", "cuisine"):
            with self.subTest(word=word):
                self.assertEqual(_normalize(word), word)

    def test_unrelated_french_query_abstains(self):
        self.assertEqual(search("prévisions météo", domain="product", max_results=3)["count"], 0)

    def test_aliases_never_rewrite_the_english_data(self):
        patterns = [re.compile(_synonym_rule(key, "")[0], re.IGNORECASE) for key in _french_keys()]
        for path in sorted(DATA_DIR.rglob("*.csv")):
            with path.open(encoding="utf-8", newline="") as handle:
                text = " ".join(" ".join(row) for row in csv.reader(handle)).lower()
            for pattern in patterns:
                with self.subTest(file=path.name, alias=pattern.pattern):
                    self.assertIsNone(pattern.search(text))


if __name__ == "__main__":
    unittest.main(verbosity=2)
