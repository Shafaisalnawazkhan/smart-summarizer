import asyncio
import base64
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
import html
import inspect
import io
import json
import os
import re
import secrets
import time
from PIL import Image
import streamlit as st
from txtai.pipeline import Summary
from PyPDF2 import PdfReader
from googletrans import Translator, LANGUAGES
from langdetect import detect, LangDetectException
from gtts import gTTS
from ddgs import DDGS

st.set_page_config(
    page_title="Smart Summarizer — Text, PDF & Code",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded",
)


def inject_custom_css():
    """Inject modern frontend CSS styling for the Streamlit app."""
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

        html, body, [class*="css"] {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        }

        [data-testid="stAppViewContainer"] {
            background:
                radial-gradient(circle at 12% 18%, rgba(191, 219, 254, 0.55) 0%, transparent 45%),
                radial-gradient(circle at 88% 12%, rgba(147, 197, 253, 0.45) 0%, transparent 42%),
                radial-gradient(circle at 75% 82%, rgba(219, 234, 254, 0.6) 0%, transparent 45%),
                linear-gradient(180deg, #f0f6ff 0%, #ffffff 55%, #eef4ff 100%);
        }

        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #f3f7ff 0%, #e8f0fe 100%);
            border-right: 1px solid rgba(147, 197, 253, 0.45);
        }

        .sidebar-pill-header {
            background: linear-gradient(135deg, #2563eb 0%, #3b82f6 55%, #60a5fa 100%);
            color: #ffffff;
            padding: 0.7rem 1rem;
            border-radius: 12px;
            font-weight: 600;
            font-size: 1rem;
            margin-bottom: 1rem;
            box-shadow: 0 6px 18px rgba(37, 99, 235, 0.28);
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }

        [data-testid="stTextArea"] textarea,
        [data-testid="stTextInput"] input {
            background: rgba(255, 255, 255, 0.92) !important;
            border: 1px solid rgba(147, 197, 253, 0.65) !important;
            border-radius: 14px !important;
            box-shadow: 0 6px 22px rgba(37, 99, 235, 0.08) !important;
            padding: 0.8rem 1rem !important;
        }

        [data-testid="stFileUploaderDropzone"] {
            background: rgba(255, 255, 255, 0.9) !important;
            border: 1.5px dashed #60a5fa !important;
            border-radius: 14px !important;
            box-shadow: 0 6px 20px rgba(37, 99, 235, 0.06) !important;
        }

        .block-container {
            padding-top: 1.5rem;
            padding-bottom: 3rem;
            max-width: 1200px;
        }

        .hero-banner {
            background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 55%, #2563eb 100%);
            color: #ffffff;
            padding: 2rem 2.25rem;
            border-radius: 16px;
            margin-bottom: 1.5rem;
            box-shadow: 0 10px 30px rgba(30, 58, 138, 0.18);
        }

        .hero-banner h1 {
            margin: 0 0 0.4rem 0;
            font-size: 2rem;
            font-weight: 700;
            letter-spacing: -0.02em;
            color: #ffffff;
        }

        .hero-banner p {
            margin: 0;
            font-size: 1rem;
            color: #dbeafe;
            line-height: 1.5;
        }

        .badge-row {
            display: flex;
            flex-wrap: wrap;
            gap: 0.5rem;
            margin-top: 1rem;
        }

        .hero-badge {
            background: rgba(255, 255, 255, 0.14);
            border: 1px solid rgba(255, 255, 255, 0.22);
            color: #f8fafc;
            padding: 0.28rem 0.75rem;
            border-radius: 999px;
            font-size: 0.8rem;
            font-weight: 500;
        }

        .ui-card {
            background: #ffffff;
            border: 1px solid #e2e8f0;
            border-radius: 14px;
            padding: 1.25rem 1.4rem;
            box-shadow: 0 2px 10px rgba(15, 23, 42, 0.04);
            margin-bottom: 1rem;
        }

        .ui-card-title {
            font-size: 0.9rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            color: #475569;
            margin-bottom: 0.75rem;
        }

        .summary-box {
            background: #f0fdf4;
            border: 1px solid #bbf7d0;
            border-left: 4px solid #16a34a;
            border-radius: 10px;
            padding: 1rem 1.2rem;
            color: #14532d;
            line-height: 1.7;
            font-size: 0.98rem;
            text-align: justify;
            text-justify: inter-word;
        }

        .summary-list {
            margin: 0;
            padding-left: 1.2rem;
        }

        .summary-list li {
            margin-bottom: 0.5rem;
            text-align: justify;
            text-justify: inter-word;
        }

        .summary-list li:last-child {
            margin-bottom: 0;
        }

        .input-box {
            background: #f8fafc;
            border: 1px solid #e2e8f0;
            border-left: 4px solid #3b82f6;
            border-radius: 10px;
            padding: 1rem 1.15rem;
            color: #1e293b;
            line-height: 1.6;
            font-size: 0.95rem;
            max-height: 360px;
            overflow-y: auto;
            white-space: pre-wrap;
            text-align: justify;
            text-justify: inter-word;
        }

        .source-card {
            display: block;
            text-decoration: none !important;
            background: #f8fafc;
            border: 1px solid #e2e8f0;
            border-radius: 10px;
            padding: 0.75rem 1rem;
            margin-bottom: 0.55rem;
            transition: all 0.15s ease-in-out;
        }

        .source-card:hover {
            background: #eff6ff;
            border-color: #93c5fd;
            transform: translateY(-1px);
        }

        .source-title {
            color: #1d4ed8;
            font-weight: 600;
            font-size: 0.95rem;
            margin-bottom: 0.15rem;
        }

        .source-url {
            color: #64748b;
            font-size: 0.8rem;
            word-break: break-all;
        }

        .stButton > button[kind="primary"] {
            background: linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%);
            color: #ffffff;
            border: none;
            border-radius: 10px;
            padding: 0.6rem 1.25rem;
            font-weight: 600;
            box-shadow: 0 4px 12px rgba(37, 99, 235, 0.22);
        }

        .stButton > button[kind="primary"]:hover {
            background: linear-gradient(135deg, #1d4ed8 0%, #1e40af 100%);
        }

        .stButton > button[kind="secondary"] {
            background: #ffffff;
            color: #0f172a;
            border: 1px solid #cbd5e1;
            border-radius: 10px;
            padding: 0.6rem 1.25rem;
            font-weight: 600;
        }

        .stButton > button[kind="secondary"]:hover {
            background: #eff6ff;
            border-color: #3b82f6;
            color: #1d4ed8;
        }

        @keyframes pulse-ring {
            0% {
                box-shadow: 0 0 0 0 rgba(37, 99, 235, 0.55);
            }
            70% {
                box-shadow: 0 0 0 10px rgba(37, 99, 235, 0);
            }
            100% {
                box-shadow: 0 0 0 0 rgba(37, 99, 235, 0);
            }
        }

        @keyframes spin {
            to {
                transform: rotate(360deg);
            }
        }

        @keyframes stripe-move {
            0% {
                background-position: 0 0;
            }
            100% {
                background-position: 40px 0;
            }
        }

        @keyframes active-glow {
            0%, 100% {
                box-shadow: 0 0 0 0 rgba(37, 99, 235, 0.25), 0 4px 12px rgba(37, 99, 235, 0.14);
                transform: translateY(0px);
            }
            50% {
                box-shadow: 0 0 0 4px rgba(59, 130, 246, 0.22), 0 6px 16px rgba(37, 99, 235, 0.24);
                transform: translateY(-2px);
            }
        }

        @keyframes wave-bounce {
            0%, 100% {
                transform: scaleY(0.4);
                opacity: 0.6;
            }
            50% {
                transform: scaleY(1.0);
                opacity: 1;
            }
        }

        .wave-loader {
            display: inline-flex;
            align-items: center;
            gap: 3px;
            height: 16px;
            margin-right: 6px;
        }

        .wave-bar {
            width: 3px;
            height: 14px;
            border-radius: 999px;
            background: #2563eb;
            animation: wave-bounce 0.9s ease-in-out infinite;
        }

        .wave-bar:nth-child(2) { animation-delay: 0.15s; }
        .wave-bar:nth-child(3) { animation-delay: 0.30s; }
        .wave-bar:nth-child(4) { animation-delay: 0.45s; }

        @keyframes border-glow {
            0%, 100% {
                border-color: #93c5fd;
                box-shadow: 0 6px 24px rgba(37, 99, 235, 0.12);
            }
            50% {
                border-color: #2563eb;
                box-shadow: 0 8px 30px rgba(37, 99, 235, 0.28);
            }
        }

        .pipeline-card {
            background: #ffffff;
            border: 1.5px solid #cbd5e1;
            border-radius: 16px;
            padding: 1.2rem 1.4rem;
            margin: 0.75rem 0 1.25rem 0;
            box-shadow: 0 6px 20px rgba(15, 23, 42, 0.06);
        }

        .pipeline-card-running {
            border: 1.5px solid #3b82f6;
            animation: border-glow 1.6s ease-in-out infinite;
        }

        .pipeline-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 0.85rem;
            font-weight: 600;
            color: #0f172a;
            font-size: 0.98rem;
        }

        .pipeline-status-left {
            display: inline-flex;
            align-items: center;
            gap: 0.45rem;
        }

        .pipeline-bar-track {
            width: 100%;
            height: 11px;
            background: #e2e8f0;
            border-radius: 999px;
            overflow: hidden;
            margin-bottom: 1rem;
        }

        .pipeline-bar-fill {
            position: relative;
            height: 100%;
            border-radius: 999px;
            background-color: #2563eb;
            background-image: repeating-linear-gradient(
                -45deg,
                rgba(255, 255, 255, 0.34) 0px,
                rgba(255, 255, 255, 0.34) 10px,
                transparent 10px,
                transparent 20px
            );
            background-size: 40px 40px;
            animation: stripe-move 0.65s linear infinite;
            transition: width 0.4s ease;
        }

        .pipeline-bar-fill::after {
            content: "";
            position: absolute;
            right: 0;
            top: 0;
            bottom: 0;
            width: 18px;
            border-radius: 999px;
            background: radial-gradient(circle, #ffffff 0%, #60a5fa 70%, transparent 100%);
            box-shadow: 0 0 10px #38bdf8;
        }

        .pipeline-bar-done {
            height: 100%;
            border-radius: 999px;
            background: linear-gradient(90deg, #16a34a, #22c55e);
            transition: width 0.4s ease;
        }

        .pipeline-steps {
            display: grid;
            grid-template-columns: repeat(5, minmax(0, 1fr));
            gap: 0.65rem;
        }

        @media (max-width: 900px) {
            .pipeline-steps {
                grid-template-columns: repeat(2, minmax(0, 1fr));
            }
        }

        .pipeline-step {
            display: flex;
            align-items: center;
            gap: 0.5rem;
            padding: 0.65rem 0.75rem;
            border-radius: 10px;
            font-size: 0.82rem;
            font-weight: 500;
            border: 1px solid #e2e8f0;
            background: #f8fafc;
            color: #64748b;
            transition: all 0.25s ease;
        }

        .pipeline-step-active {
            border-color: #2563eb;
            background: linear-gradient(135deg, #eff6ff 0%, #bfdbfe 100%);
            color: #1e3a8a;
            font-weight: 700;
            transform: scale(1.04) translateY(-3px);
            box-shadow: 0 10px 26px rgba(37, 99, 235, 0.28), 0 0 0 3px rgba(96, 165, 250, 0.35);
            animation: active-glow 1.2s ease-in-out infinite;
        }

        .pipeline-step-done {
            border-color: #86efac;
            background: #f0fdf4;
            color: #15803d;
        }

        .step-spinner {
            width: 14px;
            height: 14px;
            border: 2.5px solid #bfdbfe;
            border-top-color: #2563eb;
            border-radius: 50%;
            animation: spin 0.75s linear infinite, pulse-ring 1.4s infinite;
            flex-shrink: 0;
        }

        .step-dot-pending {
            width: 10px;
            height: 10px;
            border-radius: 50%;
            background: #cbd5e1;
            flex-shrink: 0;
        }

        .step-dot-done {
            color: #16a34a;
            font-weight: 700;
            flex-shrink: 0;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


@st.cache_resource(show_spinner=False)
def get_summary_pipeline():
    """Load and cache the txtai Summary pipeline using facebook/bart-large-cnn."""
    return Summary(path="facebook/bart-large-cnn")


@st.cache_resource(show_spinner=False)
def get_qwen_causal_model(model_name):
    """Load and cache a Qwen2.5 causal LM (code or document summarization)."""
    from transformers import AutoModelForCausalLM, AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModelForCausalLM.from_pretrained(
        model_name,
        torch_dtype="auto",
        device_map="auto",
    )
    return tokenizer, model


@st.cache_resource(show_spinner=False)
def get_image_summary_model():
    """Load and cache Qwen/Qwen2.5-VL-7B-Instruct for image summarization."""
    from transformers import AutoProcessor, Qwen2_5_VLForConditionalGeneration

    model_name = "Qwen/Qwen2.5-VL-7B-Instruct"
    processor = AutoProcessor.from_pretrained(model_name)
    model = Qwen2_5_VLForConditionalGeneration.from_pretrained(
        model_name,
        torch_dtype="auto",
        device_map="auto",
    )
    return processor, model


@st.cache_resource(show_spinner=False)
def get_flux_pipeline(hf_token=None):
    """Load and cache black-forest-labs/FLUX.1-dev for reference image generation."""
    import torch
    from diffusers import FluxPipeline

    dtype = torch.bfloat16 if torch.cuda.is_available() else torch.float32
    pipe = FluxPipeline.from_pretrained(
        "black-forest-labs/FLUX.1-dev",
        torch_dtype=dtype,
        token=hf_token or None,
    )
    if torch.cuda.is_available():
        pipe.enable_model_cpu_offload()
    return pipe


def format_pointwise_summary(text):
    """Format a summary string into clean bullet points."""
    if not text:
        return ""
    raw_lines = [line.strip() for line in text.splitlines() if line.strip()]
    points = []
    for line in raw_lines:
        cleaned = re.sub(r"^(?:[-*•]+|\d+[.)])\s*", "", line).strip()
        if cleaned:
            # If a single line has multiple sentences and wasn't already bulleted, split it into points
            if len(raw_lines) == 1 or not re.match(r"^(?:[-*•]+|\d+[.)])\s*", line):
                sentences = re.split(r"(?<=[.!?])\s+", cleaned)
                points.extend([s.strip() for s in sentences if s.strip()])
            else:
                points.append(cleaned)
    return "\n".join(f"• {pt}" for pt in points)


HISTORY_FILE = "user_histories.json"


def _load_all_histories():
    """Load all per-token summary histories from disk."""
    if not os.path.exists(HISTORY_FILE):
        return {}
    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _save_all_histories(all_data):
    """Persist all per-token summary histories to disk."""
    try:
        with open(HISTORY_FILE, "w", encoding="utf-8") as f:
            json.dump(all_data, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def get_active_history_token():
    """Return the active user history token (or GUEST if none set)."""
    tok = (st.session_state.get("user_history_token") or "").strip().upper()
    return tok or "GUEST"


def generate_user_token():
    """Generate a unique user access token for saving/loading chat history."""
    all_data = _load_all_histories()
    while True:
        new_token = f"SUM-{secrets.token_hex(4).upper()}"
        if new_token not in all_data:
            break
    all_data[new_token] = []
    _save_all_histories(all_data)
    return new_token


def load_history(user_token=None):
    """Load saved summary history entries for a specific user token."""
    tok = (user_token or get_active_history_token()).strip().upper()
    all_data = _load_all_histories()
    entries = all_data.get(tok, [])
    return entries if isinstance(entries, list) else []


def save_history_entry(mode, title, input_preview, long_s, short_s, key_pts, sources=None, out_lang="en", eng_long=None, eng_short=None, eng_pts=None, user_token=None):
    """Append a completed summary entry to persistent JSON history for the active token."""
    tok = (user_token or get_active_history_token()).strip().upper()
    all_data = _load_all_histories()
    history = all_data.get(tok, [])
    if not isinstance(history, list):
        history = []
    entry = {
        "id": f"{int(time.time() * 1000)}",
        "timestamp": datetime.now().strftime("%d %b, %H:%M"),
        "mode": mode,
        "title": (title or mode).strip()[:36],
        "input_preview": (input_preview or "")[:1200],
        "long_summary": long_s or "",
        "short_summary": short_s or "",
        "important_points": key_pts or "",
        "english_long": eng_long or "",
        "english_short": eng_short or "",
        "english_points": eng_pts or "",
        "out_lang": out_lang or "en",
        "sources": sources or [],
    }
    history.insert(0, entry)
    all_data[tok] = history[:30]
    _save_all_histories(all_data)


def clear_history(user_token=None):
    """Clear all saved summary history for the active user token."""
    tok = (user_token or get_active_history_token()).strip().upper()
    all_data = _load_all_histories()
    if tok in all_data:
        all_data[tok] = []
        _save_all_histories(all_data)


def get_hf_client(hf_token=None):
    """Create a Hugging Face InferenceClient when an HF token is available."""
    token = (hf_token or os.environ.get("HF_TOKEN") or st.session_state.get("hf_token") or "").strip()
    if not token:
        return None
    from huggingface_hub import InferenceClient

    return InferenceClient(token=token)


def render_summary_html(summary_text, pointwise=True):
    """Render summary text (pointwise or paragraph) inside a justified HTML summary box."""
    if not pointwise:
        return f'<div class="summary-box">{html.escape(summary_text or "")}</div>'
    lines = [line.strip() for line in (summary_text or "").splitlines() if line.strip()]
    items = []
    for line in lines:
        cleaned = re.sub(r"^(?:[-*•]+|\d+[.)])\s*", "", line).strip()
        if cleaned:
            items.append(f"<li>{html.escape(cleaned)}</li>")
    if items:
        return f'<div class="summary-box"><ul class="summary-list">{"".join(items)}</ul></div>'
    return f'<div class="summary-box">{html.escape(summary_text or "")}</div>'


def parse_structured_summary(raw_output):
    """Parse [LONG SUMMARY], [SHORT SUMMARY], and [IMPORTANT POINTS] sections."""
    text = (raw_output or "").strip()
    long_match = re.search(r"\[LONG SUMMARY\]\s*(.*?)(?=\[SHORT SUMMARY\]|\[IMPORTANT POINTS\]|\Z)", text, re.S | re.I)
    short_match = re.search(r"\[SHORT SUMMARY\]\s*(.*?)(?=\[IMPORTANT POINTS\]|\Z)", text, re.S | re.I)
    pts_match = re.search(r"\[IMPORTANT POINTS\]\s*(.*)", text, re.S | re.I)

    long_s = long_match.group(1).strip() if long_match else text
    short_s = short_match.group(1).strip() if short_match else " ".join(long_s.split()[:55])
    pts_s = format_pointwise_summary(pts_match.group(1).strip() if pts_match else long_s)
    return long_s, short_s, pts_s


def _bart_summarize_raw(text, min_len, max_len, hf_token=None):
    """Run facebook/bart-large-cnn via HF Inference API or local txtai fallback safely."""
    safe_text = " ".join((text or "").split()[:500])[:1800]
    if not safe_text:
        return ""
    client = get_hf_client(hf_token)
    if client is not None:
        try:
            res = client.summarization(
                safe_text,
                model="facebook/bart-large-cnn",
                generate_parameters={"min_length": min_len, "max_length": max_len},
            )
            return (res.summary_text if hasattr(res, "summary_text") else str(res)).strip()
        except Exception:
            pass

    summary = get_summary_pipeline()
    try:
        return summary(safe_text, minlength=min_len, maxlength=max_len).strip()
    except IndexError:
        shorter_text = safe_text[:600]
        return summary(shorter_text, minlength=min(15, min_len), maxlength=max_len).strip()


def text_summary_tiers(text, maxlength=None, hf_token=None):
    """Generate (long_summary, short_summary, important_points) covering all topics & sections."""
    paragraphs = [" ".join(p.split()) for p in (text or "").splitlines() if p.strip()]
    if not paragraphs:
        return "", "", ""

    # Group paragraphs into ~1200-char chunks so every topic/section is covered
    chunks = []
    current = []
    current_len = 0
    for para in paragraphs:
        sentences = re.split(r"(?<=[.!?])\s+", para)
        for sentence in sentences:
            if current_len + len(sentence) > 1200 and current:
                chunks.append(" ".join(current))
                current = [sentence]
                current_len = len(sentence)
            else:
                current.append(sentence)
                current_len += len(sentence) + 1
    if current:
        chunks.append(" ".join(current))

    chunk_summaries = []
    for chunk in chunks[:16]:
        wc = len(chunk.split())
        c_max = min(maxlength or 160, max(50, int(wc * 0.50)))
        c_min = min(25, max(12, c_max // 3))
        part = _bart_summarize_raw(chunk, c_min, c_max, hf_token=hf_token)
        if part:
            chunk_summaries.append(part)

    long_s = "\n".join(chunk_summaries).strip()
    # Build short summary from the key lead sentences across all sections so all topics are represented
    short_source = " ".join(
        re.split(r"(?<=[.!?])\s+", s)[0] for s in chunk_summaries if s.strip()
    )
    short_max = min(110, max(40, len(short_source.split()) // 2 + 20))
    short_min = min(25, max(12, short_max // 3))
    short_s = _bart_summarize_raw(short_source or long_s, short_min, short_max, hf_token=hf_token)

    important_pts = format_pointwise_summary(long_s)
    return long_s, short_s, important_pts


def text_summary(text, maxlength=None, hf_token=None):
    """Generate a compressed, pointwise abstractive summary for English text."""
    _, _, pts = text_summary_tiers(text, maxlength=maxlength, hf_token=hf_token)
    return pts


def extract_text_from_pdf(file_path):
    """Extract text from all pages of a PDF file using PyPDF2."""
    with open(file_path, "rb") as f:
        reader = PdfReader(f)
        pages_text = [page.extract_text() or "" for page in reader.pages]
    return "\n".join(pages_text).strip()


MYMEMORY_LANG_MAP = {
    "en": "en-US",
    "kn": "kn-IN",
    "hi": "hi-IN",
    "ta": "ta-IN",
    "te": "te-IN",
    "ml": "ml-IN",
    "mr": "mr-IN",
    "bn": "bn-IN",
    "gu": "gu-IN",
    "pa": "pa-IN",
    "ur": "ur-PK",
    "ne": "ne-NP",
    "fr": "fr-FR",
    "es": "es-ES",
    "de": "de-DE",
    "it": "it-IT",
    "pt": "pt-PT",
    "ru": "ru-RU",
    "ja": "ja-JP",
    "ko": "ko-KR",
    "zh-cn": "zh-CN",
    "zh-tw": "zh-TW",
    "ar": "ar-SA",
    "nl": "nl-NL",
    "tr": "tr-TR",
    "vi": "vi-VN",
    "id": "id-ID",
    "pl": "pl-PL",
    "uk": "uk-UA",
    "th": "th-TH",
    "fa": "fa-IR",
}


def _normalize_lang_code(lang_code, for_gtts=False):
    """Normalize language codes across langdetect, deep-translator, and gTTS."""
    if not lang_code:
        return "en"
    code = lang_code.lower()
    if for_gtts:
        if code == "zh-cn":
            return "zh-CN"
        if code == "zh-tw":
            return "zh-TW"
    return code


def translate_text(text, target_lang="en", src_lang="auto", hf_token=None):
    """Translate text to target_lang using Qwen Cloud API, deep-translator, or googletrans."""
    if not text:
        return None
    if src_lang and src_lang != "auto" and src_lang.lower() == target_lang.lower():
        return text

    client = get_hf_client(hf_token)
    if client is not None:
        try:
            lang_label = LANGUAGES.get(target_lang.lower(), target_lang)
            resp = client.chat_completion(
                model="Qwen/Qwen2.5-7B-Instruct",
                messages=[
                    {
                        "role": "system",
                        "content": f"Translate the user's text accurately into {lang_label}. Preserve bullet points if present. Output ONLY the translated text.",
                    },
                    {"role": "user", "content": text[:6000]},
                ],
                max_tokens=1024,
                temperature=0.1,
            )
            out = resp.choices[0].message.content.strip()
            if out:
                return out
        except Exception:
            pass

    try:
        from deep_translator import GoogleTranslator, MyMemoryTranslator

        # Try GoogleTranslator per paragraph first
        paragraphs = [p.strip() for p in text.splitlines() if p.strip()]
        google_parts = []
        google_ok = True
        for para in paragraphs:
            try:
                out = GoogleTranslator(source=src_lang or "auto", target=target_lang).translate(para[:4500])
                if out and out.strip() != para.strip():
                    google_parts.append(out.strip())
                else:
                    google_ok = False
                    break
            except Exception:
                google_ok = False
                break
        if google_ok and google_parts:
            return "\n".join(google_parts)

        # Fallback: MyMemoryTranslator per 420-char chunk across all paragraphs
        if src_lang and src_lang != "auto":
            mm_src = MYMEMORY_LANG_MAP.get(src_lang.lower(), src_lang)
            mm_tgt = MYMEMORY_LANG_MAP.get(target_lang.lower(), target_lang)
            translated_paras = []
            for para in paragraphs:
                chunks = [para[i : i + 420] for i in range(0, min(len(para), 6000), 420)]
                para_out = []
                for chunk in chunks:
                    try:
                        part = MyMemoryTranslator(source=mm_src, target=mm_tgt).translate(chunk)
                        if part:
                            para_out.append(part.strip())
                    except Exception:
                        pass
                if para_out:
                    translated_paras.append(" ".join(para_out))
            if translated_paras:
                return "\n".join(translated_paras)
    except Exception:
        pass

    try:
        if inspect.iscoroutinefunction(Translator.translate):
            async def _translate_async():
                async with Translator() as translator:
                    translated = await translator.translate(text, dest=target_lang)
                    return translated.text

            return asyncio.run(_translate_async())
        translator = Translator()
        translated = translator.translate(text, dest=target_lang)
        return translated.text
    except Exception as e:
        st.warning(f"Translation unavailable ({e}); proceeding with original text.")
        return text


MMS_TTS_LANG_MAP = {
    "en": "eng",
    "fr": "fra",
    "es": "spa",
    "de": "deu",
    "hi": "hin",
    "kn": "kan",
    "ta": "tam",
    "te": "tel",
    "ml": "mal",
    "mr": "mar",
    "bn": "ben",
    "gu": "guj",
    "pa": "pan",
    "ur": "urd",
    "ne": "npi",
    "or": "ori",
    "ar": "ara",
    "pt": "por",
    "ru": "rus",
    "nl": "nld",
    "tr": "tur",
    "vi": "vie",
    "id": "ind",
    "ko": "kor",
    "sw": "swh",
    "pl": "pol",
    "uk": "ukr",
    "ro": "ron",
    "hu": "hun",
    "sv": "swe",
    "fi": "fin",
    "el": "ell",
    "th": "tha",
    "fa": "fas",
    "he": "heb",
    "bg": "bul",
}


@st.cache_resource(show_spinner=False)
def get_mms_tts_model(iso3_lang):
    """Load and cache a facebook/mms-tts VitsModel and tokenizer for the given ISO 639-3 code."""
    import torch
    from transformers import AutoTokenizer, VitsModel

    model_name = f"facebook/mms-tts-{iso3_lang}"
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = VitsModel.from_pretrained(model_name)
    if torch.cuda.is_available():
        model = model.to("cuda")
    model.eval()
    return tokenizer, model


def text_to_speech(text, lang="en", fast_audio=False):
    """Convert text to a clear audio file using gTTS (fast mode) or sentence-chunked facebook/mms-tts."""
    if not text:
        return None
    clean_speech_text = re.sub(r"\[[^\]]*\]", "", text)
    clean_speech_text = re.sub(r"(?m)^\s*(?:[-*•]+|\d+[.)])\s*", "", clean_speech_text)
    clean_speech_text = " ".join(clean_speech_text.split()).strip()
    if not clean_speech_text:
        return None

    iso3 = None if fast_audio else MMS_TTS_LANG_MAP.get(lang)
    if iso3:
        try:
            import numpy as np
            import scipy.io.wavfile as wavfile
            import torch

            tokenizer, model = get_mms_tts_model(iso3)
            sr = model.config.sampling_rate
            silence = np.zeros(int(sr * 0.25), dtype=np.float32)
            segments = []
            sentences = [s.strip() for s in re.split(r"(?<=[.!?।])\s+", clean_speech_text) if s.strip()]
            for sent in (sentences or [clean_speech_text]):
                inputs = tokenizer(sent[:300], return_tensors="pt").to(model.device)
                with torch.inference_mode():
                    output = model(**inputs).waveform
                seg = output.squeeze().cpu().numpy()
                if seg.size > 0:
                    segments.append(seg)
                    segments.append(silence)
            if segments:
                waveform = np.concatenate(segments)
                peak = np.max(np.abs(waveform)) or 1.0
                waveform_int16 = np.int16(np.clip(waveform / peak * 0.95, -1.0, 1.0) * 32767)
                tts_file = f"{lang}_speech.wav"
                wavfile.write(tts_file, rate=sr, data=waveform_int16)
                return tts_file
        except Exception:
            pass

    try:
        tts = gTTS(clean_speech_text, lang=_normalize_lang_code(lang, for_gtts=True))
        tts_file = f"{lang}_speech.mp3"
        tts.save(tts_file)
        return tts_file
    except Exception:
        return None


def display_audio(file_path, label=None):
    """Render an audio player in Streamlit for the given WAV or MP3 file path."""
    if not file_path or not os.path.exists(file_path):
        return
    if label:
        st.caption(label)
    audio_format = "audio/wav" if file_path.lower().endswith(".wav") else "audio/mp3"
    with open(file_path, "rb") as audio_file:
        audio_bytes = audio_file.read()
    st.audio(audio_bytes, format=audio_format)


def fetch_web_sources(query_text, max_results=4):
    """Fetch related web source links across all topics present in the summary."""
    lines = [line.strip() for line in (query_text or "").splitlines() if line.strip()]
    if not lines:
        return []
    # Pick up to 3 distinct sections (first, middle, last) so multi-topic inputs get links for each topic
    sample_indices = sorted(set([0, len(lines) // 2, len(lines) - 1]))
    queries = []
    for idx in sample_indices:
        q = " ".join(re.sub(r"[^\w\s]", " ", lines[idx]).split()[:8])
        if q and q not in queries:
            queries.append(q)

    sources = []
    seen_urls = set()
    per_query = max(1, max_results // max(1, len(queries)))
    for q in queries:
        try:
            results = list(DDGS().text(q, max_results=per_query + 1))
            for item in results:
                href = item.get("href")
                title = item.get("title") or href
                if href and href not in seen_urls:
                    seen_urls.add(href)
                    sources.append((title, href))
                if len(sources) >= max_results:
                    return sources
        except Exception:
            continue
    return sources


def fetch_topic_context(topic, max_results=5):
    """Fetch web snippets and source links for a given topic."""
    if not topic or not topic.strip():
        return "", []
    try:
        results = list(DDGS().text(topic.strip(), max_results=max_results))
        snippets = []
        sources = []
        for item in results:
            body = item.get("body") or item.get("snippet") or ""
            if body:
                snippets.append(body)
            title = item.get("title") or item.get("href")
            href = item.get("href")
            if href:
                sources.append((title, href))
        return " ".join(snippets).strip(), sources[:3]
    except Exception:
        return "", []


def fetch_reference_images(topic, max_results=4):
    """Fetch reference image URLs and titles for a topic."""
    if not topic or not topic.strip():
        return []
    try:
        results = list(DDGS().images(topic.strip(), max_results=max_results))
        images = []
        for item in results:
            img_url = item.get("image")
            title = item.get("title") or topic.strip()
            if img_url:
                images.append((title, img_url))
        return images
    except Exception:
        return []


def render_web_sources(query_text, preloaded_sources=None):
    """Display related web source links as styled cards at the bottom of the summary."""
    st.markdown("#### 🔗 Related Web Sources")
    sources = preloaded_sources if preloaded_sources is not None else fetch_web_sources(query_text)
    if sources:
        cards_html = "".join(
            f"""
            <a class="source-card" href="{html.escape(url, quote=True)}" target="_blank" rel="noopener noreferrer">
                <div class="source-title">{html.escape(title)}</div>
                <div class="source-url">{html.escape(url)}</div>
            </a>
            """
            for title, url in sources
        )
        st.markdown(cards_html, unsafe_allow_html=True)
    else:
        st.info("No related web sources found for this summary.")


def render_execution_pipeline(placeholder, steps, active_index, status_text, completed=False):
    """Render an animated step-by-step execution progress tracker."""
    total = len(steps)
    pct = 100 if completed else int((active_index / total) * 100)
    bar_class = "pipeline-bar-done" if completed else "pipeline-bar-fill"

    steps_html = []
    for idx, label in enumerate(steps):
        if completed or idx < active_index:
            cls = "pipeline-step pipeline-step-done"
            icon = '<span class="step-dot-done">✓</span>'
        elif idx == active_index:
            cls = "pipeline-step pipeline-step-active"
            icon = '<span class="step-spinner"></span>'
        else:
            cls = "pipeline-step"
            icon = '<span class="step-dot-pending"></span>'
        steps_html.append(f'<div class="{cls}">{icon}<span>{html.escape(label)}</span></div>')

    wave_html = (
        '<span class="step-dot-done">✓</span>'
        if completed
        else '<span class="wave-loader"><span class="wave-bar"></span><span class="wave-bar"></span><span class="wave-bar"></span><span class="wave-bar"></span></span>'
    )

    card_cls = "pipeline-card" if completed else "pipeline-card pipeline-card-running"

    placeholder.markdown(
        f"""
        <div class="{card_cls}">
            <div class="pipeline-header">
                <span class="pipeline-status-left">{wave_html}<span>{html.escape(status_text)}</span></span>
                <span>{pct}%</span>
            </div>
            <div class="pipeline-bar-track">
                <div class="{bar_class}" style="width: {pct}%;"></div>
            </div>
            <div class="pipeline-steps">
                {''.join(steps_html)}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def run_qwen_causal_summary(model_name, system_prompt, user_prompt, maxlength=None, hf_token=None):
    """Generate a summary using Hugging Face Inference API (with local fallback)."""
    max_new_tokens = maxlength if maxlength is not None else 256
    client = get_hf_client(hf_token)
    if client is not None:
        resp = client.chat_completion(
            model=model_name,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            max_tokens=max_new_tokens,
            temperature=0.2,
        )
        return resp.choices[0].message.content.strip()

    import torch

    tokenizer, model = get_qwen_causal_model(model_name)
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]
    prompt = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    model_inputs = tokenizer([prompt], return_tensors="pt").to(model.device)
    with torch.inference_mode():
        generated_ids = model.generate(
            **model_inputs,
            max_new_tokens=max_new_tokens,
            do_sample=False,
            use_cache=True,
        )
    output_ids = [
        out_ids[len(in_ids):]
        for in_ids, out_ids in zip(model_inputs.input_ids, generated_ids)
    ]
    return tokenizer.batch_decode(output_ids, skip_special_tokens=True)[0].strip()


def summarize_code(code_text, filename=None, maxlength=None):
    """Summarize source code using Qwen/Qwen2.5-Coder-7B-Instruct into 3 structured parts."""
    file_note = f"File: {filename}\n" if filename else ""
    result = run_qwen_causal_summary(
        model_name="Qwen/Qwen2.5-Coder-7B-Instruct",
        system_prompt=(
            "You are an expert software engineer. Return ONLY these 3 sections:\n"
            "[LONG SUMMARY]\nDetailed paragraph explaining the code architecture and logic.\n"
            "[SHORT SUMMARY]\n2 concise sentences.\n"
            "[IMPORTANT POINTS]\n5 concise bullet points (- ...)."
        ),
        user_prompt=f"{file_note}Summarize the following code:\n\n```\n{code_text[:6000]}\n```",
        maxlength=maxlength or 420,
    )
    return parse_structured_summary(result)


def summarize_document(doc_text, maxlength=None):
    """Summarize PDF document text using Qwen/Qwen2.5-7B-Instruct into 3 structured parts."""
    result = run_qwen_causal_summary(
        model_name="Qwen/Qwen2.5-7B-Instruct",
        system_prompt=(
            "You are an expert document analyst. Return ONLY these 3 sections:\n"
            "[LONG SUMMARY]\nDetailed multi-sentence summary covering the document.\n"
            "[SHORT SUMMARY]\n2 concise sentences.\n"
            "[IMPORTANT POINTS]\n5 concise bullet points (- ...)."
        ),
        user_prompt=f"Summarize the following document:\n\n{doc_text[:8000]}",
        maxlength=maxlength or 420,
    )
    return parse_structured_summary(result)


def summarize_topic(topic, context_text, requirement=None, maxlength=None):
    """Summarize a topic using Qwen/Qwen2.5-7B-Instruct into 3 structured parts."""
    req_note = f"\nUser focus/requirement: {requirement}" if requirement else ""
    result = run_qwen_causal_summary(
        model_name="Qwen/Qwen2.5-7B-Instruct",
        system_prompt=(
            "You are an expert educator and analyst. Return ONLY these 3 sections:\n"
            "[LONG SUMMARY]\nDetailed, comprehensive explanation of the topic.\n"
            "[SHORT SUMMARY]\n2 concise sentences.\n"
            "[IMPORTANT POINTS]\n5 concise bullet points (- ...)."
        ),
        user_prompt=f"Topic: {topic}{req_note}\n\nWeb Context:\n{context_text[:8000]}",
        maxlength=maxlength or 420,
    )
    return parse_structured_summary(result)


def generate_topic_flowchart_dot(topic, requirement=None):
    """Generate a Graphviz DOT flowchart for the topic using Qwen/Qwen2.5-7B-Instruct."""
    req_note = f" focusing on: {requirement}" if requirement else ""
    raw_dot = run_qwen_causal_summary(
        model_name="Qwen/Qwen2.5-7B-Instruct",
        system_prompt=(
            "Output ONLY valid Graphviz DOT syntax for a clean top-to-bottom flowchart "
            "(digraph G { rankdir=TB; ... }) with 4 to 7 concise nodes. No markdown fences or explanation."
        ),
        user_prompt=f"Create a clear concept/process flowchart for the topic '{topic}'{req_note}.",
        maxlength=220,
    )
    cleaned = re.sub(r"^```(?:dot|graphviz)?\s*|\s*```$", "", raw_dot.strip(), flags=re.IGNORECASE)
    if "digraph" in cleaned:
        return cleaned[cleaned.index("digraph"):]
    return None


def generate_flux_reference_image(topic, requirement=None, hf_token=None):
    """Generate a reference flowchart/illustration image using black-forest-labs/FLUX.1-dev API."""
    req_part = f", {requirement}" if requirement else ""
    prompt = (
        f"Clean, modern educational infographic and visual flowchart diagram explaining {topic}{req_part}, "
        "crisp vector-style blocks and arrows, soft blue and white palette, high clarity"
    )
    client = get_hf_client(hf_token)
    if client is not None:
        return client.text_to_image(
            prompt,
            model="black-forest-labs/FLUX.1-dev",
            height=768,
            width=1024,
            guidance_scale=3.5,
            num_inference_steps=28,
        )

    import torch

    pipe = get_flux_pipeline(hf_token=hf_token)
    with torch.inference_mode():
        result = pipe(
            prompt,
            height=768,
            width=1024,
            guidance_scale=3.5,
            num_inference_steps=28,
        )
    return result.images[0]


def summarize_image(pil_image, maxlength=None, hf_token=None):
    """Summarize an uploaded image using Qwen/Qwen2.5-VL-7B-Instruct API (or local fallback)."""
    max_new_tokens = maxlength if maxlength is not None else 256
    client = get_hf_client(hf_token)
    if client is not None:
        buf = io.BytesIO()
        pil_image.save(buf, format="JPEG")
        b64_img = base64.b64encode(buf.getvalue()).decode("utf-8")
        resp = client.chat_completion(
            model="Qwen/Qwen2.5-VL-7B-Instruct",
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64_img}"}},
                        {
                            "type": "text",
                            "text": "Return ONLY these 3 sections:\n[LONG SUMMARY]\nDetailed description.\n[SHORT SUMMARY]\n2 concise sentences.\n[IMPORTANT POINTS]\n5 bullet points (- ...).",
                        },
                    ],
                }
            ],
            max_tokens=max_new_tokens,
            temperature=0.2,
        )
        return parse_structured_summary(resp.choices[0].message.content.strip())

    import torch

    processor, model = get_image_summary_model()
    messages = [
        {
            "role": "user",
            "content": [
                {"type": "image"},
                {
                    "type": "text",
                    "text": "Return ONLY these 3 sections:\n[LONG SUMMARY]\nDetailed description.\n[SHORT SUMMARY]\n2 concise sentences.\n[IMPORTANT POINTS]\n5 bullet points (- ...).",
                },
            ],
        }
    ]
    prompt = processor.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    inputs = processor(
        text=[prompt],
        images=[pil_image],
        padding=True,
        return_tensors="pt",
    ).to(model.device)
    max_new_tokens = maxlength if maxlength is not None else 256
    with torch.inference_mode():
        generated_ids = model.generate(
            **inputs,
            max_new_tokens=max_new_tokens,
            do_sample=False,
            use_cache=True,
        )
    output_ids = [
        out_ids[len(in_ids):]
        for in_ids, out_ids in zip(inputs.input_ids, generated_ids)
    ]
    return parse_structured_summary(processor.batch_decode(output_ids, skip_special_tokens=True)[0].strip())


def render_summary_workflow(
    raw_text="",
    is_code=False,
    is_document=False,
    image_input=None,
    filename=None,
    maxlength=None,
    fast_audio=False,
    target_lang_override=None,
):
    """Run summarization, parallel audio + web source lookup with live execution animation."""
    start_time = time.perf_counter()
    is_image = image_input is not None
    steps = [
        "1. Load Image" if is_image else ("1. Parse Code" if is_code else "1. Detect Language"),
        "2. Prepare Visuals" if is_image else "2. Translate Input",
        "3. AI Summarization",
        "4. Audio Synthesis",
        "5. Web Sources",
    ]
    pipeline_box = st.empty()

    try:
        render_execution_pipeline(pipeline_box, steps, 0, "Analyzing input...")
        if is_image:
            detected_lang = "en"
            lang_display = f"Image ({image_input.width}×{image_input.height})"
            working_text = ""
        elif is_code:
            detected_lang = "en"
            lang_display = "Source Code"
            working_text = raw_text
        else:
            detected_lang = detect(raw_text)
            lang_display = LANGUAGES.get(detected_lang, detected_lang).title()
            working_text = raw_text

        render_execution_pipeline(pipeline_box, steps, 1, "Preparing input..." if is_image else "Translating if needed...")
        if not is_code and not is_image and detected_lang != "en":
            working_text = translate_text(raw_text, "en", src_lang=detected_lang)

        render_execution_pipeline(pipeline_box, steps, 2, "Generating Long, Short & Key Points...")
        if is_image:
            long_s, short_s, key_pts = summarize_image(image_input, maxlength=maxlength)
        elif is_code:
            long_s, short_s, key_pts = summarize_code(working_text, filename=filename, maxlength=maxlength)
        elif is_document:
            long_s, short_s, key_pts = summarize_document(working_text, maxlength=maxlength) if working_text else ("", "", "")
        else:
            long_s, short_s, key_pts = text_summary_tiers(working_text, maxlength=maxlength) if working_text else ("", "", "")

        out_lang = target_lang_override or detected_lang
        out_lang_display = LANGUAGES.get(out_lang, out_lang).title()

        english_summary = long_s or short_s
        local_long = translate_text(long_s, out_lang, src_lang="en") if (out_lang != "en" and long_s) else None
        local_short = translate_text(short_s, out_lang, src_lang="en") if (out_lang != "en" and short_s) else None
        local_pts = translate_text(key_pts, out_lang, src_lang="en") if (out_lang != "en" and key_pts) else None

        display_long = local_long or long_s
        display_short = local_short or short_s
        display_pts = local_pts or key_pts

        eng_speech_file = None
        local_speech_file = None
        preloaded_sources = []

        if english_summary:
            render_execution_pipeline(pipeline_box, steps, 3, "Synthesizing audio & searching web sources in parallel...")
            with ThreadPoolExecutor(max_workers=3) as executor:
                eng_audio_fut = executor.submit(text_to_speech, short_s or english_summary, "en", fast_audio)
                local_audio_fut = (
                    executor.submit(text_to_speech, local_short or local_long, out_lang, fast_audio)
                    if (out_lang != "en" and (local_short or local_long))
                    else None
                )
                sources_fut = executor.submit(fetch_web_sources, english_summary)

                eng_speech_file = eng_audio_fut.result()
                local_speech_file = local_audio_fut.result() if local_audio_fut else None
                preloaded_sources = sources_fut.result()

        elapsed = time.perf_counter() - start_time
        render_execution_pipeline(pipeline_box, steps, len(steps), f"Execution complete in {elapsed:.1f}s!", completed=True)

        mode_label = "Image" if is_image else ("Code" if is_code else ("PDF" if is_document else "Text"))
        title_src = filename or (raw_text.strip().splitlines()[0] if raw_text.strip() else "Image Summary")
        save_history_entry(
            mode=mode_label,
            title=title_src,
            input_preview=raw_text if not is_image else lang_display,
            long_s=display_long,
            short_s=display_short,
            key_pts=display_pts,
            sources=preloaded_sources,
            out_lang=out_lang,
            eng_long=long_s if out_lang != "en" else "",
            eng_short=short_s if out_lang != "en" else "",
            eng_pts=key_pts if out_lang != "en" else "",
        )

        # Top stats bar
        m1, m2, m3 = st.columns(3)
        if is_image:
            input_stat = f"{image_input.width}×{image_input.height} px"
        elif is_code:
            input_stat = f"{len(raw_text.splitlines())} lines"
        else:
            input_stat = f"{len(raw_text.split())} words"
        m1.metric("Input Size", input_stat)
        m2.metric("Detected", lang_display)
        m3.metric("Long / Short Words", f"{len((display_long or '').split())} / {len((display_short or '').split())}")

        # 3-Block Layout: Original Input | Long Summary | Short Summary
        b1, b2, b3 = st.columns(3, gap="medium")
        with b1:
            st.markdown("#### 📄 Original Input")
            if is_image:
                st.image(image_input, use_container_width=True)
            elif is_code:
                st.code(raw_text)
            else:
                st.markdown(f'<div class="input-box">{html.escape(raw_text)}</div>', unsafe_allow_html=True)

        with b2:
            st.markdown("#### 📝 Long Summary")
            if display_long:
                st.markdown(render_summary_html(display_long, pointwise=False), unsafe_allow_html=True)
            else:
                st.error("Error in generating long summary.")

        with b3:
            st.markdown("#### ⚡ Short Summary")
            if display_short:
                st.markdown(render_summary_html(display_short, pointwise=False), unsafe_allow_html=True)
            else:
                st.error("Error in generating short summary.")

        # Main Important Points + English Translation (when non-English) + Audio + Web Sources
        st.markdown("#### 📌 Main Important Points")
        if display_pts:
            st.markdown(render_summary_html(display_pts, pointwise=True), unsafe_allow_html=True)

        if out_lang != "en" and english_summary:
            st.markdown(f"#### 🌐 English Translation ({out_lang_display} ↔ English)")
            e1, e2 = st.columns(2, gap="medium")
            with e1:
                st.markdown("**English Long Summary**")
                st.markdown(render_summary_html(long_s, pointwise=False), unsafe_allow_html=True)
            with e2:
                st.markdown("**English Short Summary**")
                st.markdown(render_summary_html(short_s, pointwise=False), unsafe_allow_html=True)
            if key_pts:
                st.markdown("**English Important Points**")
                st.markdown(render_summary_html(key_pts, pointwise=True), unsafe_allow_html=True)

        if english_summary:
            c_aud, c_src = st.columns([1, 1], gap="large")
            with c_aud:
                st.markdown("#### 🔊 Audio Summary")
                display_audio(eng_speech_file, label="English Audio Summary")
                if out_lang != "en" and local_speech_file:
                    display_audio(local_speech_file, label=f"{out_lang_display} Audio Summary")
            with c_src:
                render_web_sources(english_summary, preloaded_sources=preloaded_sources)

    except LangDetectException as e:
        pipeline_box.empty()
        st.error(f"Language detection error: {e}")
    except Exception as e:
        pipeline_box.empty()
        st.error(f"An error occurred: {e}")


def render_topic_summary_workflow(topic, requirement=None, hf_token=None, maxlength=None, fast_audio=False, target_lang_override=None):
    """Research a topic, summarize with Qwen2.5-7B-Instruct, generate FLUX.1-dev image & flowchart, audio, and web sources."""
    start_time = time.perf_counter()
    steps = [
        "1. Search Topic",
        "2. Qwen2.5 Summary",
        "3. FLUX.1-dev & Flowchart",
        "4. Audio Synthesis",
        "5. Web Sources",
    ]
    pipeline_box = st.empty()

    try:
        render_execution_pipeline(pipeline_box, steps, 0, "Searching topic context & web references...")
        context_text, preloaded_sources = fetch_topic_context(topic)
        if not context_text:
            context_text = f"Topic: {topic}. {requirement or ''}".strip()

        render_execution_pipeline(pipeline_box, steps, 1, "Generating topic summary with Qwen/Qwen2.5-7B-Instruct...")
        long_s, short_s, key_pts = summarize_topic(topic, context_text, requirement=requirement, maxlength=maxlength)
        out_lang = target_lang_override or "en"
        if out_lang != "en":
            long_s = translate_text(long_s, out_lang, src_lang="en") or long_s
            short_s = translate_text(short_s, out_lang, src_lang="en") or short_s
            key_pts = translate_text(key_pts, out_lang, src_lang="en") or key_pts
        summary_text = short_s or long_s

        render_execution_pipeline(pipeline_box, steps, 2, "Generating FLUX.1-dev reference image & flowchart...")
        flowchart_dot = None
        try:
            flowchart_dot = generate_topic_flowchart_dot(topic, requirement=requirement)
        except Exception:
            flowchart_dot = None

        flux_image = None
        flux_error = None
        ref_images = []
        try:
            flux_image = generate_flux_reference_image(topic, requirement=requirement, hf_token=hf_token)
        except Exception as exc:
            flux_error = str(exc)
            ref_images = fetch_reference_images(topic, 4)

        eng_speech_file = None
        if summary_text:
            render_execution_pipeline(pipeline_box, steps, 3, "Synthesizing audio summary...")
            eng_speech_file = text_to_speech(summary_text, out_lang, fast_audio=fast_audio)

        elapsed = time.perf_counter() - start_time
        render_execution_pipeline(pipeline_box, steps, len(steps), f"Execution complete in {elapsed:.1f}s!", completed=True)

        save_history_entry(
            mode="Topic",
            title=topic,
            input_preview=f"Topic: {topic}" + (f"\nRequirement: {requirement}" if requirement else ""),
            long_s=long_s,
            short_s=short_s,
            key_pts=key_pts,
            sources=preloaded_sources,
            out_lang=out_lang,
        )

        m1, m2, m3 = st.columns(3)
        m1.metric("Topic", topic.strip()[:28])
        m2.metric("Visual Output", "FLUX.1-dev + Flowchart" if flux_image else f"{len(ref_images)} Web Images")
        m3.metric("Summary Length", f"{len((summary_text or '').split())} words")

        col_left, col_right = st.columns([1, 1], gap="large")
        with col_left:
            st.markdown('<div class="ui-card"><div class="ui-card-title">Reference Image & Flowchart</div>', unsafe_allow_html=True)
            if flux_image is not None:
                st.image(flux_image, caption=f"FLUX.1-dev Reference Visual: {topic}", use_container_width=True)
            else:
                if flux_error:
                    st.warning(f"FLUX.1-dev unavailable ({flux_error[:140]}). Showing web reference images instead.")
                if ref_images:
                    img_cols = st.columns(2)
                    for idx, (img_title, img_url) in enumerate(ref_images):
                        with img_cols[idx % 2]:
                            try:
                                st.image(img_url, caption=img_title[:60], use_container_width=True)
                            except Exception:
                                pass
                else:
                    st.info("No reference images available.")

            if flowchart_dot:
                st.markdown("#### 🔀 Topic Flowchart")
                st.graphviz_chart(flowchart_dot)
            st.markdown("</div>", unsafe_allow_html=True)

        with col_right:
            st.markdown("#### 📝 Long Summary")
            if long_s:
                st.markdown(render_summary_html(long_s, pointwise=False), unsafe_allow_html=True)
            st.markdown("#### ⚡ Short Summary")
            if short_s:
                st.markdown(render_summary_html(short_s, pointwise=False), unsafe_allow_html=True)
            st.markdown("#### 📌 Main Important Points")
            if key_pts:
                st.markdown(render_summary_html(key_pts, pointwise=True), unsafe_allow_html=True)
            if summary_text:
                st.markdown("#### 🔊 Audio Summary")
                display_audio(eng_speech_file, label="English Audio Summary")
                render_web_sources(topic, preloaded_sources=preloaded_sources)
            else:
                st.error("Error in generating topic summary.")

    except Exception as e:
        pipeline_box.empty()
        st.error(f"An error occurred: {e}")


# --- Page Layout ---
inject_custom_css()

with st.sidebar:
    st.markdown('<div class="sidebar-pill-header">⚙️ Summary Settings</div>', unsafe_allow_html=True)
    fast_audio_mode = st.checkbox("⚡ Fast Clear Audio (gTTS)", value=True, help="Crystal-clear fast cloud TTS (uncheck to use local facebook/mms-tts)")
    use_custom_len = st.checkbox("Limit summary length", value=False)
    max_len = st.slider("Max summary tokens", min_value=40, max_value=300, value=140, step=10, disabled=not use_custom_len)
    effective_max_len = max_len if use_custom_len else None

    lang_options = {"Auto (Same as Input)": None}
    for code, name in sorted(LANGUAGES.items(), key=lambda x: x[1]):
        lang_options[name.title()] = code
    selected_out_lang_label = st.selectbox("🌐 Output Language", list(lang_options.keys()), index=0)
    selected_out_lang = lang_options[selected_out_lang_label]

    st.divider()
    st.markdown("### 🔑 User Token & History")
    if "user_history_token" not in st.session_state:
        st.session_state["user_history_token"] = "GUEST"

    if st.button("🔑 Generate New Token", key="gen_user_tok", type="primary", use_container_width=True):
        new_tok = generate_user_token()
        st.session_state["user_history_token"] = new_tok
        st.session_state["token_input_box"] = new_tok
        st.session_state.pop("selected_history", None)
        st.rerun()

    entered_tok = st.text_input(
        "Enter Token to Load History",
        value=st.session_state["user_history_token"] if st.session_state["user_history_token"] != "GUEST" else "",
        key="token_input_box",
        placeholder="e.g. SUM-A1B2C3D4",
    )
    if st.button("🔓 Load History", key="load_user_tok", use_container_width=True):
        cleaned_tok = entered_tok.strip().upper()
        if cleaned_tok:
            st.session_state["user_history_token"] = cleaned_tok
            st.session_state.pop("selected_history", None)
            st.rerun()
        else:
            st.warning("Please enter a valid token.")

    active_tok = get_active_history_token()
    if active_tok != "GUEST":
        st.caption("Active Token (save this to access later):")
        st.code(active_tok, language=None)
    else:
        st.caption("Using Guest History (generate a token to save personally).")

    st.markdown("#### 🕒 Saved History")
    saved_history = load_history(active_tok)
    if saved_history:
        for item in saved_history[:12]:
            label = f"{item.get('mode', 'Text')} • {item.get('title', 'Summary')} ({item.get('timestamp', '')})"
            if st.button(label, key=f"hist_{item['id']}", use_container_width=True):
                st.session_state["selected_history"] = item
        if st.button("🗑️ Clear History", key="clear_hist", use_container_width=True):
            clear_history(active_tok)
            st.session_state.pop("selected_history", None)
            st.rerun()
    else:
        st.caption("No saved summaries for this token yet.")

    st.divider()
    st.markdown("### ✨ Features")
    st.markdown(
        """
        - **Text Summary** (`facebook/bart-large-cnn`) with auto translation
        - **PDF Document Summary** (`Qwen/Qwen2.5-7B-Instruct`) across all pages
        - **Code Summary** (`Qwen/Qwen2.5-Coder-7B-Instruct`)
        - **Image Summary** (`Qwen/Qwen2.5-VL-7B-Instruct`)
        - **Topic Summary** with reference images
        - **Audio Summary** (`facebook/mms-tts`)
        - **Related Web Sources** linked at the bottom
        """
    )

st.markdown(
    """
    <div class="hero-banner">
        <h1>✨ Smart Summarizer</h1>
        <p>Summarize text, PDF documents, source code, images, and topics with live execution tracking, instant audio narration, and related web source links.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if "active_mode" not in st.session_state:
    st.session_state.active_mode = "text"

nav1, nav2, nav3, nav4, nav5 = st.columns(5, gap="small")
with nav1:
    if st.button(
        "📝 Summarize Text",
        key="nav_text",
        type="primary" if st.session_state.active_mode == "text" else "secondary",
        use_container_width=True,
    ):
        st.session_state.active_mode = "text"
        st.rerun()

with nav2:
    if st.button(
        "📄 Summarize PDF",
        key="nav_pdf",
        type="primary" if st.session_state.active_mode == "pdf" else "secondary",
        use_container_width=True,
    ):
        st.session_state.active_mode = "pdf"
        st.rerun()

with nav3:
    if st.button(
        "💻 Summarize Code",
        key="nav_code",
        type="primary" if st.session_state.active_mode == "code" else "secondary",
        use_container_width=True,
    ):
        st.session_state.active_mode = "code"
        st.rerun()

with nav4:
    if st.button(
        "🖼️ Summarize Image",
        key="nav_image",
        type="primary" if st.session_state.active_mode == "image" else "secondary",
        use_container_width=True,
    ):
        st.session_state.active_mode = "image"
        st.rerun()

with nav5:
    if st.button(
        "🔎 Topic Summary",
        key="nav_topic",
        type="primary" if st.session_state.active_mode == "topic" else "secondary",
        use_container_width=True,
    ):
        st.session_state.active_mode = "topic"
        st.rerun()

st.divider()

if st.session_state.get("selected_history"):
    h_item = st.session_state["selected_history"]
    h_col1, h_col2 = st.columns([4, 1])
    with h_col1:
        st.subheader(f"🕒 Saved {h_item.get('mode', '')} Summary — {h_item.get('title', '')}")
    with h_col2:
        if st.button("✖ Close History", key="close_hist", use_container_width=True):
            st.session_state.pop("selected_history", None)
            st.rerun()

    hb1, hb2, hb3 = st.columns(3, gap="medium")
    with hb1:
        st.markdown("#### 📄 Original Input")
        st.markdown(f'<div class="input-box">{html.escape(h_item.get("input_preview", ""))}</div>', unsafe_allow_html=True)
    with hb2:
        st.markdown("#### 📝 Long Summary")
        st.markdown(render_summary_html(h_item.get("long_summary", ""), pointwise=False), unsafe_allow_html=True)
    with hb3:
        st.markdown("#### ⚡ Short Summary")
        st.markdown(render_summary_html(h_item.get("short_summary", ""), pointwise=False), unsafe_allow_html=True)

    if h_item.get("important_points"):
        st.markdown("#### 📌 Main Important Points")
        st.markdown(render_summary_html(h_item["important_points"], pointwise=True), unsafe_allow_html=True)

    if h_item.get("english_long"):
        st.markdown("#### 🌐 English Translation")
        he1, he2 = st.columns(2, gap="medium")
        with he1:
            st.markdown("**English Long Summary**")
            st.markdown(render_summary_html(h_item["english_long"], pointwise=False), unsafe_allow_html=True)
        with he2:
            st.markdown("**English Short Summary**")
            st.markdown(render_summary_html(h_item.get("english_short", ""), pointwise=False), unsafe_allow_html=True)

    if h_item.get("sources"):
        render_web_sources(h_item.get("title", ""), preloaded_sources=h_item["sources"])
    st.divider()

if st.session_state.active_mode == "text":
    st.subheader("📝 Summarize Text")
    input_text = st.text_area(
        "Paste or type any article, paragraph, or notes below",
        height=200,
        placeholder="Enter text in any language...",
    )
    if st.button("🚀 Generate Text Summary", key="run_text", type="primary", use_container_width=True):
        if not input_text.strip():
            st.warning("Please enter some text to summarize.")
        else:
            render_summary_workflow(input_text, maxlength=effective_max_len, fast_audio=fast_audio_mode, target_lang_override=selected_out_lang)

elif st.session_state.active_mode == "pdf":
    st.subheader("📄 Summarize PDF Document")
    input_file = st.file_uploader("Upload a PDF file", type=["pdf"])
    if st.button("🚀 Generate PDF Summary", key="run_pdf", type="primary", use_container_width=True):
        if input_file is None:
            st.warning("Please upload a PDF file first.")
        else:
            with open("doc_file.pdf", "wb") as f:
                f.write(input_file.getbuffer())
            extracted_text = extract_text_from_pdf("doc_file.pdf")
            if not extracted_text:
                st.error("Could not extract any text from the uploaded PDF.")
            else:
                render_summary_workflow(extracted_text, is_document=True, maxlength=effective_max_len, fast_audio=fast_audio_mode, target_lang_override=selected_out_lang)

elif st.session_state.active_mode == "code":
    st.subheader("💻 Summarize Source Code")
    code_file = st.file_uploader(
        "Upload a code file (optional)",
        type=["py", "js", "ts", "java", "cpp", "c", "cs", "go", "rs", "html", "css", "sql", "json", "md"],
    )
    pasted_code = st.text_area(
        "Or paste your code snippet here",
        height=220,
        placeholder="def example():\n    ...",
    )
    if st.button("🚀 Generate Code Summary", key="run_code", type="primary", use_container_width=True):
        code_content = ""
        filename = None
        if code_file is not None:
            filename = code_file.name
            code_content = code_file.getvalue().decode("utf-8", errors="replace")
        elif pasted_code.strip():
            code_content = pasted_code

        if not code_content.strip():
            st.warning("Please upload a code file or paste code to summarize.")
        else:
            render_summary_workflow(code_content, is_code=True, filename=filename, maxlength=effective_max_len, fast_audio=fast_audio_mode, target_lang_override=selected_out_lang)

elif st.session_state.active_mode == "image":
    st.subheader("🖼️ Summarize Image")
    image_file = st.file_uploader("Upload an image", type=["png", "jpg", "jpeg", "webp"])
    if image_file is not None:
        st.image(Image.open(image_file), caption="Uploaded Image Preview", width=360)
    if st.button("🚀 Generate Image Summary", key="run_image", type="primary", use_container_width=True):
        if image_file is None:
            st.warning("Please upload an image first.")
        else:
            pil_image = Image.open(image_file).convert("RGB")
            render_summary_workflow(image_input=pil_image, maxlength=effective_max_len, fast_audio=fast_audio_mode, target_lang_override=selected_out_lang)

elif st.session_state.active_mode == "topic":
    st.subheader("🔎 Topic Summary with FLUX.1-dev Reference & Flowchart")
    topic_query = st.text_input(
        "Enter any topic to research and summarize",
        placeholder="e.g. Formula 1, Quantum Computing, Machine Learning Pipeline...",
    )
    topic_requirement = st.text_input(
        "Flowchart & image requirement (optional)",
        placeholder="e.g. step-by-step architecture workflow, timeline, key components...",
    )
    if st.button("🚀 Generate Topic Summary", key="run_topic", type="primary", use_container_width=True):
        if not topic_query.strip():
            st.warning("Please enter a topic to summarize.")
        else:
            render_topic_summary_workflow(
                topic_query.strip(),
                requirement=topic_requirement.strip() or None,
                hf_token=os.environ.get("HF_TOKEN"),
                maxlength=effective_max_len,
                fast_audio=fast_audio_mode,
                target_lang_override=selected_out_lang,
            )
