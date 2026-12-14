import os
from dotenv import load_dotenv

load_dotenv()

## GCP

PROJECT_ID = os.getenv("PROJECT_ID")
LOCATION = os.getenv("LOCATION")  # Vertex AI region — used by hr_assistant/llm.py
# REGION (Cloud Run deploy region) is a gcloud/commands.md concern only; no
# Python here reads it, so it is deliberately not mirrored into config.

## ENV VAR / SECRETS

JINA_API_KEY = os.getenv("JINA_API_KEY")
QDRANT_URL = os.getenv("QDRANT_URL")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")

## CLOUD STORAGE

GCS_BUCKET_NAME = os.getenv("GCS_BUCKET_NAME")

# Raw zone — original files, untouched, in whatever format they arrived.
# The clean HR path reads only GCS_PREFIX; the reliability path also reads
# NOISE_GCS_PREFIX.
GCS_PREFIX = "raw/hr-policies/"
NOISE_GCS_PREFIX = "raw/other-data/"  # non-HR noise: Finance/Sales/Operations/Business

# Processed zone — one JSON record per raw file (parsed plain text +
# metadata), written by hr_assistant/processor.py. The ingestion pipeline
# (hr_assistant/ingestion.py) reads ONLY from here, so PDFs/DOCX/PPTX are
# parsed once, not on every rebuild.
PROCESSED_HR_PREFIX = "processed/hr-policies/"
PROCESSED_NOISE_PREFIX = "processed/other-data/"

## QDRANT

QDRANT_COLLECTION_NAME = os.getenv("QDRANT_COLLECTION_NAME", "hr_policies")

# Reliability path: a separate collection holding HR docs + non-HR noise
# together, so retrieval is tested against real cross-domain noise instead
# of the clean single-domain collection above.
QDRANT_NOISY_COLLECTION_NAME = os.getenv("QDRANT_NOISY_COLLECTION_NAME", "hr_policies_noisy_demo")

## GOOGLE OAUTH — verified employees only (see app.py)
ALLOWED_EMPLOYEE_EMAILS = {
    e.strip() for e in os.getenv("ALLOWED_EMPLOYEE_EMAILS", "").split(",") if e.strip()
}

## MODELS
# All four are env-overridable so a model swap needs no code change — set
# the variable in .env (local) or the Cloud Run service config (deployed).

# gemini-2.5-flash is GA but scheduled for retirement ~2026-10-20 (verified
# Sept 2026). Migrate to a Gemini 3.x Flash model before then — just set
# LLM_MODEL_NAME (no code change; hr_assistant/llm.py prefixes it with
# "vertex_ai/"). Current IDs:
# https://docs.cloud.google.com/vertex-ai/generative-ai/docs/learn/model-versions
LLM_MODEL_NAME = os.getenv("LLM_MODEL_NAME", "gemini-2.5-flash")

# Fallback model — served by Groq if the Vertex Gemini call errors (see
# hr_assistant/llm.py's LiteLLM Router). llm.py prefixes this with "groq/".
# Needs GROQ_API_KEY set; without it the primary still works, the fallback
# just can't fire.
FALLBACK_MODEL_NAME = os.getenv("FALLBACK_MODEL_NAME", "openai/gpt-oss-20b")

# jina-embeddings-v2-base-en: 768-dim, English. This is what the existing
# Qdrant collections were built with — changing it changes the vector
# dimension, so it also needs `python ingest.py --force` to rebuild both
# collections. (jina-embeddings-v3 / v5 are newer.)
EMBEDDING_MODEL_NAME = os.getenv("EMBEDDING_MODEL_NAME", "jina-embeddings-v2-base-en")

# Multilingual reranker — a superset of English, fine here. Newer options
# exist (jina-reranker-v3.5); switching one would shift the score
# distribution, so RELEVANCE_THRESHOLD below would need recalibrating.
RERANKER_MODEL_NAME = os.getenv("RERANKER_MODEL_NAME", "jina-reranker-v2-base-multilingual")

## CHUNK / TEXT SPLITTING CONFIG

CHUNK_SIZE = 500
CHUNK_OVERLAP = 60

## RETRIEVAL RESULTS

# Broad questions ("list all maternity leave provisions") need enough
# chunks in context to answer in full; at CHUNK_SIZE=500 a single
# multi-section policy doc is often 4-5 chunks, so a small top_k can't
# return the whole thing no matter how the prompt is worded.
TOP_K_RESULTS = 5
RERANK_CANDIDATE_K = 12  # wider shortlist retrieved before re-ranking

## LANGSMITH — tracing (the app) + datasets/experiments (evaluate.py)
# Env-var based: langchain/langgraph auto-trace when these are set. The
# @traceable-decorated guardrail/cache functions pick them up the same way.

LANGSMITH_TRACING = os.getenv("LANGSMITH_TRACING", "false")
LANGSMITH_ENDPOINT = os.getenv("LANGSMITH_ENDPOINT", "https://api.smith.langchain.com")
LANGSMITH_API_KEY = os.getenv("LANGSMITH_API_KEY")
LANGSMITH_PROJECT = os.getenv("LANGSMITH_PROJECT", "hr-policy-assistant")

def check_api_keys() -> None:
    """Stop early with a clear message if a required key/config is missing."""
    missing = [
        name for name, value in [
            ("PROJECT_ID", PROJECT_ID),
            ("JINA_API_KEY", JINA_API_KEY),
            ("QDRANT_URL", QDRANT_URL),
            ("QDRANT_API_KEY", QDRANT_API_KEY),
            ("GCS_BUCKET_NAME", GCS_BUCKET_NAME),
        ]
        if not value
    ]
    if missing:
        raise ValueError(f"Missing required .env values: {', '.join(missing)}")