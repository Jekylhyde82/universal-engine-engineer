import unittest

from asset_intake.placement_engine import score_candidate, rank_placements


class PlacementTests(unittest.TestCase):
    def test_native_capability_is_placed_by_function_not_source_security_metadata(self):
        asset = {
            "universalized": True,
            "native_capabilities": ["speech", "transcription"],
            "source_security_status": "unreviewed",
            "source_dependencies": ["third-party-runtime"],
        }
        candidate = {
            "target_id": "UE-VOICE",
            "capabilities": ["speech", "transcription"],
        }

        result = score_candidate(asset, candidate)

        assert result["recommendation"] == "PLACE"
        assert result["blockers"] == []
        assert "security" not in result["components"]
        assert "dependencies" not in result["components"]


    def test_asset_must_be_universalized_before_placement(self):
        asset = {"capabilities": ["search"]}
        candidate = {"target_id": "UE-SEARCH", "capabilities": ["search"]}

        result = score_candidate(asset, candidate)

        assert result["recommendation"] == "UNIVERSALIZATION_REQUIRED"
        assert "asset has not completed Universal Signature universalization" in result["blockers"]


    def test_no_matching_owner_produces_candidate_recommendation(self):
        asset = {"universalized": True, "native_capabilities": ["image-generation"]}
        registry = [
            {"target_id": "UE-AUDIO", "capabilities": ["speech"]},
            {"target_id": "UE-TEXT", "capabilities": ["writing"]},
        ]

        results = rank_placements(asset, registry)

        assert all(row["recommendation"] == "NEW_OWNER_OR_CANDIDATE" for row in results)
        assert results[0]["score"] >= results[1]["score"]
