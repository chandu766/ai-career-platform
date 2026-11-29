"""Recommendation helper: rank jobs for a given resume."""
from __future__ import annotations

from typing import Dict, List


def rank_jobs(results: List[Dict]) -> List[Dict]:
    return sorted(results, key=lambda r: r["score"], reverse=True)
