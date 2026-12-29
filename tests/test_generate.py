import os
import unittest

from pydantic import ValidationError

from app.generate import Claim, VideoPackage, mark_unverified_claims


def sample_package():
    return {
        "date": "2026-12-29",
        "topic": "Why is the sky blue?",
        "audience": "General Indian viewers",
        "long_title": "Why the Sky Looks Blue",
        "long_description": "A simple science explainer.",
        "long_script": "Sunlight scatters in the atmosphere.",
        "long_claims": [{"claim": "Blue light scatters more strongly.", "source_urls": []}],
        "shorts": [
            {
                "title": f"Sky fact {i}",
                "hook": "Have you wondered why?",
                "narration": "Here is the simple explanation.",
                "estimated_seconds": 40,
                "claims": [],
            }
            for i in range(3)
        ],
        "fact_check_notes": [],
        "thumbnail_idea": "Blue sky with sunlight",
        "visual_direction": ["Use original atmospheric visuals"],
    }


class PackageValidationTests(unittest.TestCase):
    def setUp(self):
        os.environ["SHORTS_PER_DAY"] = "3"

    def test_valid_package_and_unverified_claim_flag(self):
        package = VideoPackage.model_validate(sample_package())
        mark_unverified_claims(package)
        self.assertEqual(len(package.shorts), 3)
        self.assertEqual(package.long_claims[0].verification_status, "needs_review")

    def test_rejects_wrong_shorts_count(self):
        data = sample_package()
        data["shorts"] = data["shorts"][:2]
        with self.assertRaises(ValidationError):
            VideoPackage.model_validate(data)

    def test_rejects_invalid_source_url(self):
        with self.assertRaises(ValidationError):
            Claim(claim="Example claim", source_urls=["not-a-url"])

    def test_rejects_short_outside_duration_range(self):
        data = sample_package()
        data["shorts"][0]["estimated_seconds"] = 90
        with self.assertRaises(ValidationError):
            VideoPackage.model_validate(data)


if __name__ == "__main__":
    unittest.main()
