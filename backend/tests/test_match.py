"""AI layer unit tests — no DB required."""
import pytest

from app.ai.matcher import embed_pair
from app.ai.skill_gap import composite_score, detect_skill_gap, learning_suggestions


def test_skill_gap_detection():
    gap = detect_skill_gap(["python", "react", "aws"], ["python", "kubernetes", "docker", "react"])
    assert "python" in gap["matched_skills"]
    assert "react" in gap["matched_skills"]
    assert "kubernetes" in gap["missing_skills"]
    assert "docker" in gap["missing_skills"]
    assert gap["coverage"] == 0.5


def test_composite_score_normalized():
    comp = composite_score(cosine=1.0, coverage=1.0, exp_years=5.0, min_years=3)
    assert 0.0 <= comp["score"] <= 1.0
    assert comp["components"]["cosine_normalized"] == 1.0


def test_learning_suggestions_present():
    sugs = learning_suggestions(["kubernetes", "graphql"])
    assert any(s["skill"] == "kubernetes" for s in sugs)


def test_embed_pair_returns_float():
    score, _ = embed_pair("python developer with fastapi experience", "senior python fastapi developer")
    assert isinstance(score, float)
    assert -1.0 <= score <= 1.0


def test_embed_pair_empty_inputs():
    score, _ = embed_pair("", "hello world")
    assert score == 0.0
