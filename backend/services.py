import re
import requests
from pathlib import Path
from typing import List, Dict, Optional

import torch
from transformers import AutoModel, AutoTokenizer, GPT2LMHeadModel, GPT2TokenizerFast

_MODEL_CACHE = {}


def _load_distilbert() -> None:
    if "distilbert" not in _MODEL_CACHE:
        _MODEL_CACHE["distilbert_tokenizer"] = AutoTokenizer.from_pretrained("distilbert-base-uncased")
        _MODEL_CACHE["distilbert_model"] = AutoModel.from_pretrained("distilbert-base-uncased")
    return _MODEL_CACHE["distilbert_tokenizer"], _MODEL_CACHE["distilbert_model"]


def _load_gpt2() -> None:
    if "gpt2" not in _MODEL_CACHE:
        tokenizer = GPT2TokenizerFast.from_pretrained("gpt2")
        model = GPT2LMHeadModel.from_pretrained("gpt2")
        tokenizer.pad_token = tokenizer.eos_token
        model.eval()
        _MODEL_CACHE["gpt2_tokenizer"] = tokenizer
        _MODEL_CACHE["gpt2_model"] = model
    return _MODEL_CACHE["gpt2_tokenizer"], _MODEL_CACHE["gpt2_model"]


def extract_themes(description: str, interests: Optional[List[str]] = None, max_themes: int = 5) -> List[str]:
    interests = interests or []
    _load_distilbert()

    raw_tokens = re.findall(r"\b[A-Za-z][A-Za-z0-9&+\-]{2,}\b", description)
    raw_tokens += interests

    cleaned: List[str] = []
    for token in raw_tokens:
        phrase = token.strip()
        if not phrase:
            continue
        if phrase.lower() in {"and", "or", "the", "for", "with", "from", "about"}:
            continue
        normalized = phrase.title() if phrase.islower() else phrase
        if normalized.lower() not in {t.lower() for t in cleaned}:
            cleaned.append(normalized)

    if interests:
        for interest in interests:
            normalized = interest.strip().title()
            if normalized and normalized.lower() not in {t.lower() for t in cleaned}:
                cleaned.insert(0, normalized)

    if "Ai" in cleaned:
        cleaned = ["AI" if item == "Ai" else item for item in cleaned]

    return cleaned[:max_themes]


def _parse_generated_text(prompt: str, text: str, desired_count: int) -> List[str]:
    result = text[len(prompt) :].strip()
    lines = [line.strip(". \t") for line in result.replace("\r", "").split("\n") if line.strip()]
    suggestions = []
    for line in lines:
        match = re.match(r"^\d+[\).\-]?\s*(.*)$", line)
        item = match.group(1) if match else line
        if item and item.lower() not in {s.lower() for s in suggestions}:
            suggestions.append(item)
        if len(suggestions) >= desired_count:
            break
    return suggestions


def generate_starters(description: str, interests: Optional[List[str]] = None, num_starters: int = 3) -> List[str]:
    interests = interests or []
    tokenizer, model = _load_gpt2()

    prompt = (
        "Generate professional networking conversation starters based on the event description and user interests.\n"
        f"Event description: {description}\n"
        f"Interests: {', '.join(interests) if interests else 'general networking'}\n"
        "Conversation starters:\n1."
    )

    inputs = tokenizer(prompt, return_tensors="pt")
    output = model.generate(
        **inputs,
        max_new_tokens=120,
        do_sample=True,
        top_p=0.92,
        temperature=0.85,
        pad_token_id=tokenizer.eos_token_id,
    )
    text = tokenizer.decode(output[0], skip_special_tokens=True)
    starters = _parse_generated_text(prompt, text, num_starters)

    if len(starters) < num_starters:
        fallback = []
        base_interest = interests[0] if interests else "professional development"
        for idx in range(num_starters - len(starters)):
            fallback.append(
                f"Ask how the event's focus on {description.lower()} connects with {base_interest}."
            )
        starters.extend(fallback)

    return starters[:num_starters]


def fact_check(query: str) -> Dict[str, str]:
    search_url = "https://en.wikipedia.org/w/api.php"
    params = {
        "action": "query",
        "list": "search",
        "srsearch": query,
        "format": "json",
        "srlimit": 1,
    }

    response = requests.get(search_url, params=params, timeout=10)
    response.raise_for_status()
    results = response.json().get("query", {}).get("search", [])
    if not results:
        return {
            "query": query,
            "title": "No results found",
            "summary": "Wikipedia did not return a matching article for this query.",
            "source_url": "",
        }

    pageid = results[0]["pageid"]
    title = results[0]["title"]
    extract_params = {
        "action": "query",
        "pageids": pageid,
        "prop": "extracts|info",
        "exintro": True,
        "explaintext": True,
        "inprop": "url",
        "format": "json",
    }
    extract_resp = requests.get(search_url, params=extract_params, timeout=10)
    extract_resp.raise_for_status()
    page_data = extract_resp.json().get("query", {}).get("pages", {}).get(str(pageid), {})
    summary = page_data.get("extract", "No summary available.")
    source_url = page_data.get("fullurl", "https://en.wikipedia.org")

    return {
        "query": query,
        "title": title,
        "summary": summary,
        "source_url": source_url,
    }
