"""Place Universal Signature-native assets in Universal Engine Engineer.

This module ranks architecture destinations. CLEAN, COMPATIBLE, SAFE are
intrinsic construction requirements of the universalization/build pipeline,
not post-import third-party screening gates.
"""
from __future__ import annotations

from typing import Any, Dict, Iterable, List, Set

WEIGHTS = {
    "function": 60,
    "complementarity": 20,
    "role_alignment": 10,
    "resource_fit": 10,
}

UNIVERSAL_SIGNATURE = ("CLEAN", "COMPATIBLE", "SAFE")


def _set(value: Any) -> Set[str]:
    if value is None:
        return set()
    if isinstance(value, str):
        return {value.casefold()}
    return {str(item).casefold() for item in value}


def _ratio(left: Set[str], right: Set[str]) -> float:
    if not left:
        return 0.0
    return len(left & right) / len(left)


def score_candidate(native_asset: Dict[str, Any],
                    candidate: Dict[str, Any]) -> Dict[str, Any]:
    """Rank an already universalized asset by functional architecture ownership."""
    asset_caps = _set(native_asset.get("native_capabilities",
                       native_asset.get("capabilities")))
    target_caps = _set(candidate.get("capabilities"))
    function = _ratio(asset_caps, target_caps)

    asset_complements = _set(native_asset.get("complements"))
    complementarity = _ratio(asset_complements, target_caps)

    asset_roles = _set(native_asset.get("roles"))
    target_roles = _set(candidate.get("roles"))
    role_alignment = _ratio(asset_roles, target_roles)

    resource_fit = 1.0 if candidate.get("resource_fit", True) else 0.0
    parts = {
        "function": function,
        "complementarity": complementarity,
        "role_alignment": role_alignment,
        "resource_fit": resource_fit,
    }
    score = round(sum(WEIGHTS[key] * value for key, value in parts.items()), 2)

    blockers: List[str] = []
    if not native_asset.get("universalized", False):
        blockers.append("asset has not completed Universal Signature universalization")
    if not asset_caps:
        blockers.append("native capability declaration is missing")

    return {
        "target_id": candidate.get("target_id", "UNASSIGNED"),
        "score": score,
        "components": {key: round(value * 100, 2)
                       for key, value in parts.items()},
        "build_standard": list(UNIVERSAL_SIGNATURE),
        "blockers": blockers,
        "recommendation": "UNIVERSALIZATION_REQUIRED" if blockers else (
            "PLACE" if score >= 60 else "NEW_OWNER_OR_CANDIDATE"
        ),
    }


def rank_placements(native_asset: Dict[str, Any],
                    registry: Iterable[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Rank architecture destinations for a Universal Signature-native asset."""
    results = [score_candidate(native_asset, candidate) for candidate in registry]
    return sorted(results, key=lambda row: row["score"], reverse=True)
