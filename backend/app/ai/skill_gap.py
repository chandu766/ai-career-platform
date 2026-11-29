"""Skill gap detection + composite ranking."""
from __future__ import annotations

from typing import Dict, List


def detect_skill_gap(resume_skills: List[str], required_skills: List[str]) -> Dict:
    rs = {s.lower() for s in resume_skills}
    rq = {s.lower() for s in required_skills}
    matched = sorted(rs & rq)
    missing = sorted(rq - rs)
    extras = sorted(rs - rq)
    coverage = len(matched) / max(1, len(rq))
    return {
        "matched_skills": matched,
        "missing_skills": missing,
        "extra_skills": extras,
        "coverage": round(coverage, 4),
    }


_LEARNING_MAP = {
    "kubernetes": ["learn kubectl basics", "try minikube", "complete a CKA prep course"],
    "k8s": ["learn kubectl basics", "try minikube", "complete a CKA prep course"],
    "aws": ["AWS Cloud Practitioner cert", "build a static-site with S3+CloudFront"],
    "react": ["modern react tutorial", "build a small SPA"],
    "fastapi": ["fastapi tutorial", "build a CRUD API"],
    "docker": ["docker getting-started", "containerize a sample app"],
    "graphql": ["graphql tutorial", "build a small graph api"],
}


def learning_suggestions(missing: List[str]) -> List[Dict]:
    out = []
    for skill in missing:
        plans = _LEARNING_MAP.get(skill.lower(), [f"Find a beginner course on {skill}", f"Build a mini project using {skill}"])
        out.append({"skill": skill, "plan": plans})
    return out


def composite_score(
    cosine: float,
    coverage: float,
    exp_years: float,
    min_years: int,
) -> Dict:
    """Final ranking 0..1: 0.5 cosine + 0.35 coverage + 0.15 experience-fit."""
    cosine_norm = max(0.0, min(1.0, (cosine + 1) / 2))  # map -1..1 -> 0..1
    exp_norm = min(1.0, exp_years / max(1, min_years or exp_years + 1))
    final = 0.5 * cosine_norm + 0.35 * coverage + 0.15 * exp_norm
    return {
        "score": round(final, 4),
        "components": {
            "cosine_similarity": round(cosine, 4),
            "cosine_normalized": round(cosine_norm, 4),
            "skill_coverage": round(coverage, 4),
            "experience_fit": round(exp_norm, 4),
        },
    }
