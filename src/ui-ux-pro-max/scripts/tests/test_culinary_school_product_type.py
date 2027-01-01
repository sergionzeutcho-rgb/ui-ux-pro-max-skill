"""Cooking schools route to the culinary school product type, not to a recipe app."""

from pathlib import Path
import sys
import unittest

SCRIPTS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SCRIPTS))
from core import detect_domain, search  # noqa: E402
from design_system import DesignSystemGenerator  # noqa: E402

SCHOOL = "Premium Culinary School"

PRODUCT_QUERIES = (
    "culinary school",
    "cooking school",
    "luxury culinary school online masterclass",
    "premium pastry school",
    "online cooking classes",
    "online cooking course",
    "pastry workshop",
)

# Neighbouring product types must keep their own queries.
NEIGHBOUR_QUERIES = {
    "recipe app": "Recipe & Cooking App",
    "cooking": "Recipe & Cooking App",
    "cooking app": "Recipe & Cooking App",
    "ingredient": "Recipe & Cooking App",
    "photography": "Photography Studio",
    "online course": "Online Course/E-learning",
    "online course platform": "Online Course/E-learning",
    "educational app": "Educational App",
    "lms": "LMS (Learning Management System)",
    "luxury brand": "Luxury/Premium Brand",
    "premium brand": "Luxury/Premium Brand",
    "restaurant menu": "Restaurant/Food Service",
    "bakery": "Bakery/Cafe",
}


class TestCulinarySchoolProductType(unittest.TestCase):
    def test_culinary_school_queries_route_to_the_school(self):
        for query in PRODUCT_QUERIES:
            with self.subTest(query=query):
                result = search(query, domain="product", max_results=3)
                self.assertEqual(SCHOOL, result["results"][0]["Product Type"])
                self.assertEqual("product", detect_domain(query))

    def test_neighbour_queries_keep_their_product_type(self):
        for query, product in NEIGHBOUR_QUERIES.items():
            with self.subTest(query=query):
                result = search(query, domain="product", max_results=3)
                self.assertEqual(product, result["results"][0]["Product Type"])

    def test_design_system_is_editorial_and_uses_its_own_palette(self):
        system = DesignSystemGenerator().generate("luxury culinary school online masterclass")
        self.assertEqual(SCHOOL, system["category"])
        self.assertEqual("Editorial Grid / Magazine", system["style"]["name"])
        self.assertEqual("Scroll-Triggered Storytelling", system["pattern"]["name"])
        self.assertEqual("#6B1E2B", system["colors"]["primary"])
        self.assertIn("Claymorphism", system["anti_patterns"])


if __name__ == "__main__":
    unittest.main()
