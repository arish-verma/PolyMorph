"""Core free/local utilities for PolyMorph."""
from __future__ import annotations
import json, re, requests
from typing import Any

OLLAMA_URL = "http://localhost:11434/api/generate"

def word_count(text: str) -> int:
    return len(re.findall(r"\b[\w'-]+\b", text))

def split_sentences(text: str) -> list[str]:
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s.strip()]

def extractive_summary(text: str, max_words: int = 140) -> str:
    """TF-IDF sentence ranking, with a simple frequency fallback."""
    sentences = split_sentences(text)
    if not sentences: return ""
    if len(sentences) <= 2: return text.strip()
    try:
        from sklearn.feature_extraction.text import TfidfVectorizer
        import numpy as np
        matrix = TfidfVectorizer(stop_words="english").fit_transform(sentences)
        scores = np.asarray(matrix.sum(axis=1)).ravel()
    except Exception:
        words = re.findall(r"[a-zA-Z]{3,}", text.lower())
        freq = {}
        for w in words: freq[w] = freq.get(w, 0) + 1
        scores = [sum(freq.get(w, 0) for w in re.findall(r"[a-zA-Z]{3,}", s.lower())) for s in sentences]
    order = sorted(range(len(sentences)), key=lambda i: float(scores[i]), reverse=True)
    selected, total = [], 0
    for i in order:
        n = word_count(sentences[i])
        if selected and total + n > max_words: continue
        selected.append(i); total += n
        if total >= max_words: break
    return " ".join(sentences[i] for i in sorted(selected))

FORMATS = {
 "Executive Summary": {"words":"120–160 words", "structure":"Title and 1–2 concise paragraphs", "tone":"neutral, concise"},
 "Briefing Note": {"words":"250–350 words", "structure":"Title; Issue; Key Findings; Implications; Recommended Actions", "tone":"formal, decision-oriented"},
 "Slide Outline": {"words":"5 slides, 3–5 bullets each", "structure":"Exactly 5 slides, each with title and 3–5 bullets; add a suggested visual", "tone":"clear, presentation-ready"},
 "Email Draft": {"words":"120–200 words", "structure":"Subject; greeting; body; closing", "tone":"professional, approachable"},
}

PROMPT = '''You are a careful document transformation assistant. Use ONLY facts in the source text. Do not invent details, dates, names, statistics, causes, implications or recommendations. If the source lacks information, say it is not specified. Follow all format requirements precisely. Return only the requested output.\n\nFORMAT: {format}\nLENGTH: {words}\nSTRUCTURE: {structure}\nTONE: {tone}\n\nSOURCE DOCUMENT:\n{source}\n'''

def ollama_generate(source: str, fmt: str, model: str, temperature: float=0.2) -> str:
    spec=FORMATS[fmt]
    prompt=PROMPT.format(format=fmt, words=spec['words'], structure=spec['structure'], tone=spec['tone'], source=source)
    r=requests.post(OLLAMA_URL, json={"model":model,"prompt":prompt,"stream":False,"options":{"temperature":temperature}}, timeout=600)
    r.raise_for_status()
    return r.json().get("response", "").strip()

def ollama_verify(source: str, output: str, model: str) -> dict[str, Any]:
    prompt=f'''Check factual support only. Compare the output against the source. Identify factual claims that are unsupported or contradicted. Do not judge stylistic claims. Return valid JSON with keys: supported_claims (array of brief claims), unsupported_claims (array), contradicted_claims (array), explanation (short string). Do not treat source omissions as support.\n\nSOURCE:\n{source}\n\nOUTPUT:\n{output}\n'''
    r=requests.post(OLLAMA_URL,json={"model":model,"prompt":prompt,"stream":False,"format":"json","options":{"temperature":0}},timeout=600)
    r.raise_for_status()
    raw=r.json().get("response", "{}")
    try: return json.loads(raw)
    except json.JSONDecodeError: return {"supported_claims":[],"unsupported_claims":[],"contradicted_claims":[],"explanation":"Verifier response could not be parsed."}

def deterministic_checks(text: str, fmt: str) -> list[dict]:
    checks=[]
    wc=word_count(text)
    bounds={"Executive Summary":(120,160),"Briefing Note":(250,350),"Email Draft":(120,200)}
    if fmt in bounds:
        lo,hi=bounds[fmt]; checks.append({"name":"Word count","passed":lo<=wc<=hi,"detail":f"{wc} words; target {lo}–{hi}"})
    if fmt=="Slide Outline":
        slides=re.split(r"(?im)^\s*(?:slide\s*)?(?:\d+|[1-5])\s*[:.)-]\s*", text)
        # Robustly detect headings with Slide 1 etc.
        headers=re.findall(r"(?im)^\s*slide\s*\d+\s*[:.-]?.*$",text)
        checks.append({"name":"Five slide headings","passed":len(headers)==5,"detail":f"Detected {len(headers)} headings (expected 5). Use headings like 'Slide 1: ...'"})
        bullet_counts=[]
        chunks=re.split(r"(?im)^\s*slide\s*\d+\s*[:.-]?.*$",text)[1:]
        for c in chunks[:5]: bullet_counts.append(len(re.findall(r"(?m)^\s*[-*•]\s+",c)))
        valid=len(bullet_counts)==5 and all(3<=n<=5 for n in bullet_counts)
        checks.append({"name":"Bullets per slide","passed":valid,"detail":f"Bullet counts: {bullet_counts}; expected 3–5 per slide"})
    required={"Briefing Note":["issue","key findings","implications","recommended actions"],"Email Draft":["subject"]}
    for h in required.get(fmt,[]):
        passed=h.lower() in text.lower()
        checks.append({"name":f"Required section: {h}","passed":passed,"detail":"Found" if passed else "Missing"})
    return checks

def constraint_rate(records: list[dict]) -> float:
    total=sum(len(r.get("checks",[])) for r in records)
    passed=sum(bool(c.get("passed")) for r in records for c in r.get("checks",[]))
    return 100*passed/total if total else 0.0
