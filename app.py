import json
import os
import re
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

CORPUS_PATH = Path(__file__).parent / "corpus.json"
LAST_UPDATED = "2026-12-05"

PII_PATTERNS = [
    r"\b[A-Z]{5}[0-9]{4}[A-Z]\b",  # PAN
    r"\b\d{4}\s?\d{4}\s?\d{4}\b",  # Aadhaar
    r"\b[6-9]\d{9}\b",  # Indian phone
    r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b",  # Email
]

ADVICE_KEYWORDS = [
    "should i buy",
    "should i sell",
    "should i invest",
    "recommend",
    "best fund",
    "better than",
    "which is better",
    "good to invest",
    "returns comparison",
    "compare returns",
    "future return",
    "expected return",
]


@st.cache_data
def load_corpus():
    with open(CORPUS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def contains_pii(text: str) -> bool:
    return any(re.search(pat, text) for pat in PII_PATTERNS)


def is_advice_or_performance_query(text: str) -> bool:
    lowered = text.lower()
    return any(kw in lowered for kw in ADVICE_KEYWORDS)


STOP_WORDS = {
    "a", "an", "the", "is", "are", "was", "were", "what", "which", "who", "whom",
    "how", "why", "when", "where", "do", "does", "did", "can", "could", "would",
    "should", "i", "me", "my", "you", "your", "of", "in", "on", "for", "to", "and",
    "or", "with", "about", "tell", "give", "please",
}


def classify_query_with_ai(query: str, api_key: str) -> str:
    """Use Gemini as a guardrail to classify intent before retrieval."""
    if contains_pii(query):
        return "PII_DETECTED"
    prompt = (
        "Classify the user's query into exactly one category:\n"
        "- FACTUAL_IN_SCOPE: factual question about mutual fund schemes (expense ratio, exit load, "
        "minimum SIP, ELSS lock-in, riskometer, benchmark, or downloading statements on Groww).\n"
        "- ADVICE_OR_PERFORMANCE: asking for investment advice, buy/sell recommendations, or return comparisons.\n"
        "- OUT_OF_SCOPE: anything else.\n"
        'Return JSON: {"category": "<CATEGORY>"}\n\n'
        f"Query: {query}"
    )
    try:
        client = genai.Client(api_key=api_key)
        res = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                temperature=0.0,
            ),
        )
        return json.loads(res.text).get("category", "OUT_OF_SCOPE")
    except Exception:
        if is_advice_or_performance_query(query):
            return "ADVICE_OR_PERFORMANCE"
        return "FACTUAL_IN_SCOPE"


def retrieve_top_docs(query: str, corpus: list[dict], top_k: int = 3) -> list[dict]:
    query_tokens = set(re.findall(r"\w+", query.lower())) - STOP_WORDS
    if not query_tokens:
        return []
    scored = []
    for doc in corpus:
        doc_text = f"{doc['title']} {doc['category']} {doc['content']}".lower()
        doc_tokens = set(re.findall(r"\w+", doc_text)) - STOP_WORDS
        overlap = len(query_tokens & doc_tokens)
        scored.append((overlap, doc))
    scored.sort(key=lambda x: x[0], reverse=True)
    if not scored or scored[0][0] == 0:
        return []
    return [doc for score, doc in scored[:top_k] if score > 0]


def answer_query(query: str, docs: list[dict], api_key: str) -> str:
    context = "\n\n".join(
        f"Title: {d['title']}\nURL: {d['url']}\nFact: {d['content']}" for d in docs
    )
    system_instruction = (
        "You are a facts-only Mutual Fund FAQ assistant for Groww (Parag Parikh Mutual Fund schemes). "
        "Rules:\n"
        "1. Answer ONLY using the provided context. If the fact is not in the context, say so.\n"
        "2. Keep the answer to at most 3 concise sentences.\n"
        "3. Include exactly ONE source link from the provided context in markdown format: [Source](URL).\n"
        "4. End with: 'Last updated from sources: " + LAST_UPDATED + "'\n"
        "5. Never give investment advice, recommendations, or return predictions."
    )
    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=f"Context:\n{context}\n\nQuestion: {query}",
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=0.1,
            ),
        )
        return response.text
    except Exception:
        top = docs[0]
        return f"{top['content']} [Source]({top['url']})\n\nLast updated from sources: {LAST_UPDATED}"


st.set_page_config(page_title="Groww MF Facts-Only FAQ", page_icon="🟢", layout="centered")
st.markdown(
    """
    <style>
    .stApp { background-color: #FFFFFF; color: #1F2937; font-family: 'Inter', -apple-system, sans-serif; }
    .stApp p, .stApp span, .stApp li, .stApp label, .stMarkdown { color: #1F2937 !important; }
    .groww-nav { display: flex; align-items: center; justify-content: space-between; padding: 12px 0; border-bottom: 1px solid #ECEDEF; margin-bottom: 18px; }
    .groww-logo { font-size: 22px; font-weight: 700; color: #44475B; display: flex; align-items: center; gap: 8px; }
    .groww-dot { width: 14px; height: 14px; background: #00D09C; border-radius: 50%; display: inline-block; }
    .groww-badge { background: #E5FAF5; color: #00B386; font-size: 12px; font-weight: 600; padding: 4px 10px; border-radius: 999px; }
    .stButton > button { background-color: #FFFFFF; color: #44475B; border: 1px solid #E0E2E5; border-radius: 20px; font-size: 13px; font-weight: 500; padding: 6px 14px; }
    .stButton > button:hover { border-color: #00D09C; color: #00B386; background-color: #F4FBF9; }
    </style>
    <div class="groww-nav">
      <div class="groww-logo"><span class="groww-dot"></span> Groww <span style="font-weight:400;color:#7C7E8C;font-size:16px;">| Mutual Funds FAQ</span></div>
      <div class="groww-badge">Facts-only • No investment advice</div>
    </div>
    """,
    unsafe_allow_html=True,
)
st.caption("Scope: Parag Parikh Mutual Fund (Flexi Cap, ELSS Tax Saver, Liquid, Conservative Hybrid)")

api_key = os.getenv("GEMINI_API_KEY") or st.sidebar.text_input("Gemini API Key", type="password")

st.markdown("**Try an example question:**")
col1, col2, col3 = st.columns(3)
example_q = None
if col1.button("Expense ratio of Flexi Cap?"):
    example_q = "What is the expense ratio and exit load of Parag Parikh Flexi Cap Fund?"
if col2.button("ELSS lock-in period?"):
    example_q = "What is the lock-in period and minimum SIP for Parag Parikh ELSS Tax Saver Fund?"
if col3.button("Download capital gains?"):
    example_q = "How do I download my capital gains statement on Groww?"

user_query = st.chat_input("Ask a factual question about PPFAS schemes on Groww...")
query = example_q or user_query

if query:
    st.chat_message("user").write(query)
    with st.chat_message("assistant"):
        if not api_key or api_key == "your_gemini_api_key_here":
            st.error("Please set your `GEMINI_API_KEY` in `.env` or the sidebar.")
        else:
            category = classify_query_with_ai(query, api_key)
            if category == "PII_DETECTED":
                st.warning(
                    "Please do not share personal information (PAN, Aadhaar, phone, or email). "
                    "I can only answer general factual questions about mutual fund schemes."
                )
            elif category == "ADVICE_OR_PERFORMANCE":
                st.info(
                    "I provide facts-only information and cannot offer investment advice, buy/sell "
                    "recommendations, or return comparisons. You can review official scheme disclosures "
                    "in the [PPFAS Official Factsheet](https://amc.ppfas.com/downloads/factsheet/).\n\n"
                    f"Last updated from sources: {LAST_UPDATED}"
                )
            elif category == "OUT_OF_SCOPE":
                st.info(
                    "I only provide fact-based information about Parag Parikh Mutual Fund schemes on Groww "
                    "(expense ratio, exit load, minimum SIP, ELSS lock-in, riskometer, benchmark, and statements). "
                    f"You can also check the [PPFAS Official Factsheet](https://amc.ppfas.com/downloads/factsheet/).\n\n"
                    f"Last updated from sources: {LAST_UPDATED}"
                )
            else:
                corpus = load_corpus()
                top_docs = retrieve_top_docs(query, corpus, top_k=3)
                if not top_docs:
                    st.info(
                        "I only provide fact-based information about Parag Parikh Mutual Fund schemes on Groww "
                        "(expense ratio, exit load, minimum SIP, ELSS lock-in, riskometer, benchmark, and statements). "
                        f"You can also check the [PPFAS Official Factsheet](https://amc.ppfas.com/downloads/factsheet/).\n\n"
                        f"Last updated from sources: {LAST_UPDATED}"
                    )
                else:
                    with st.spinner("Checking official sources..."):
                        reply = answer_query(query, top_docs, api_key)
                    st.markdown(reply)
