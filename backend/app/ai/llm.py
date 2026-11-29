"""LLM adapter for interview question generation + answer evaluation.
Honors LLM_API_KEY/LLM_PROVIDER env vars; falls back to a deterministic mock
so the system runs offline with no API key.
"""
from __future__ import annotations

import hashlib
import json
import re
from typing import Dict, List

import httpx

from app.core.config import settings


def _mock_questions(title: str, required_skills: List[str], n: int) -> List[Dict]:
    """Deterministic mock questions when LLM is unavailable."""
    pal = [
        f"Walk me through a project you've built related to {title}.",
        "Describe a tough technical problem you solved recently and your approach.",
        f"How do you ensure quality when working with {(required_skills or ['modern tools'])[0]}?",
        "Tell me about a time you disagreed with a teammate. How did you resolve it?",
        "What recent trend in software engineering are you most excited about? Why?",
        f"How would you architect a service related to {title}?",
        "Explain a concept you recently taught someone else.",
    ]
    seen = set()
    qs = []
    seed = hashlib.md5((title + ",".join(required_skills or [])).encode()).hexdigest()
    for i in range(len(pal)):
        idx = (int(seed[i * 2 : i * 2 + 2], 16)) % len(pal)
        qtext = pal[idx]
        if qtext in seen:
            continue
        seen.add(qtext)
        qs.append({
            "index": len(qs),
            "question": qtext,
            "skill_target": required_skills[i % max(1, len(required_skills))] if required_skills else "general",
            "rubric": ["clarity", "depth", "relevance", "specificity"],
        })
        if len(qs) >= n:
            break
    return qs


def _mock_eval(question: str, answer: str, rubric: List[str]) -> Dict:
    """Length- and keyword-aware deterministic evaluator."""
    txt = (answer or "").strip()
    wc = max(1, len(txt.split()))
    scores = {}
    for r in rubric:
        if r == "clarity":
            scores[r] = min(1.0, wc / 80)
        elif r == "depth":
            scores[r] = min(1.0, wc / 120)
        elif r == "relevance":
            q_words = {w.lower() for w in re.findall(r"[a-zA-Z]{3,}", question)}
            a_words = {w.lower() for w in re.findall(r"[a-zA-Z]{3,}", txt)}
            overlap = len(q_words & a_words) / max(1, len(q_words))
            scores[r] = min(1.0, overlap)
        elif r == "specificity":
            scores[r] = min(1.0, txt.count(",") + txt.count(".") * 0.05) if txt else 0.0
        else:
            scores[r] = 0.5
    return {"scores": scores, "overall": round(sum(scores.values()) / max(1, len(scores)), 4)}


async def generate_interview(title: str, required_skills: List[str], n: int) -> List[Dict]:
    """Generate interview questions via LLM or mock."""
    if settings.llm_provider == "mock" or not settings.llm_api_key:
        return _mock_questions(title, required_skills, n)

    if settings.llm_provider == "openai":
        prompt = (
            f"Generate {n} interview questions for the role '{title}'. "
            f"Required skills: {', '.join(required_skills or ['general'])}. "
            "Return strict JSON: "
            '[{"index":0,"question":"...","skill_target":"...","rubric":["clarity","depth"]}]'
        )
        headers = {"Authorization": f"Bearer {settings.llm_api_key}"}
        body = {
            "model": settings.llm_model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.5,
            "response_format": {"type": "json_object"},
        }
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                r = await client.post("https://api.openai.com/v1/chat/completions",
                                      headers=headers, json=body)
                r.raise_for_status()
                content = r.json()["choices"][0]["message"]["content"]
                data = json.loads(content)
                if isinstance(data, dict) and "questions" in data:
                    data = data["questions"]
                return data[:n]
        except Exception:  # noqa: BLE001
            return _mock_questions(title, required_skills, n)

    return _mock_questions(title, required_skills, n)


async def evaluate_answer(question: str, answer: str, rubric: List[str]) -> Dict:
    """Evaluate a candidate's interview answer."""
    if settings.llm_provider == "mock" or not settings.llm_api_key:
        return _mock_eval(question, answer, rubric)

    if settings.llm_provider == "openai":
        prompt = (
            f"Evaluate this interview answer.\nQuestion: {question}\nAnswer: {answer}\n"
            f"Score each rubric item in 0..1: {rubric}. "
            'Return strict JSON: {"scores":{"clarity":0.8,...},"overall":0.7,"feedback":"..."}'
        )
        headers = {"Authorization": f"Bearer {settings.llm_api_key}"}
        body = {
            "model": settings.llm_model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.2,
            "response_format": {"type": "json_object"},
        }
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                r = await client.post("https://api.openai.com/v1/chat/completions",
                                      headers=headers, json=body)
                r.raise_for_status()
                data = json.loads(r.json()["choices"][0]["message"]["content"])
                return data
        except Exception:  # noqa: BLE001
            return _mock_eval(question, answer, rubric)

    return _mock_eval(question, answer, rubric)
