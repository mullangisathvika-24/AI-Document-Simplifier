"""AI Document Simplifier - Streamlit Web App
    Extracts text from PDFs and generates AI-powered summaries and key points."""
import os
import re
import html
import hashlib
from typing import Optional, Tuple

import streamlit as st
import fitz
from google import genai
from config import MAX_PAGES, MAX_FILE_MB


# PAGE CONFIG
st.set_page_config(
    page_title="Document Simplifier",
    page_icon=None,
    layout="centered",
)


# STYLING
st.markdown("""
<style>
#MainMenu, footer {visibility:hidden;}

header[data-testid="stHeader"] {
    background:#F7F7F4;
    border-bottom:1px solid #E5E7E3;
    height:58px;
}

header[data-testid="stHeader"] [data-testid="stToolbar"],
header [data-testid="stToolbar"] {
    visibility:hidden !important;
    display:none !important;
}

header[data-testid="stHeader"] button,
header[data-testid="stHeader"] [role="button"] {
    display:none !important;
}

header[data-testid="stHeader"]::after {
    content:"Document Simplifier";
    position:absolute;
    left:max(24px,calc((100vw - 1120px)/2));
    top:18px;
    color:#202321;
    font-size:14px;
    font-weight:650;
    pointer-events:none;
}

html, body, [data-testid="stAppViewContainer"],
[data-testid="stMain"], .stApp {
    background:#F7F7F4;
    color:#202321;
    font-family:"Inter","Segoe UI",Arial,sans-serif;
}

::selection {
    background:#BCCFC2;
    color:#202321;
}

::-moz-selection {
    background:#BCCFC2;
    color:#202321;
}

[data-testid="stMainBlockContainer"] {
    max-width:1120px;
    width:100%;
    margin:0 auto;
    padding:4.25rem 32px 5rem;
}

h1,h2,h3,p,li {color:#202321;}

h1 {
    font-family:Georgia,"Times New Roman",serif;
    font-size:42px !important;
    line-height:1.08 !important;
    font-weight:400 !important;
}

h2 {font-size:20px !important;}
h3 {font-size:16px !important;}

[data-testid="stMain"] p,
[data-testid="stMain"] li {
    font-size:15px;
    line-height:1.68;
}

.eyebrow {
    color:#356B50;
    font-size:11px;
    font-weight:750;
    letter-spacing:.14em;
    text-transform:uppercase;
    margin-bottom:12px;
}

.page-intro {
    max-width:620px;
    color:#777C78;
    font-size:16px;
    line-height:1.55;
    margin-bottom:38px;
}

.panel-label {
    font-size:12px;
    color:#777C78;
    text-transform:uppercase;
    letter-spacing:.12em;
    font-weight:700;
    margin-bottom:18px;
}

[data-testid="stVerticalBlockBorderWrapper"] > div {
    background:#FFFFFF;
    border:1px solid #E5E7E3 !important;
    border-radius:6px;
    padding:24px;
}

[data-testid="stFileUploaderDropzone"] {
    background:#FAFAF7 !important;
    border:1px dashed #C7CBC6 !important;
    border-radius:5px !important;
    min-height:150px;
    padding:18px 20px !important;
}

[data-testid="stFileUploader"] section {
    background:transparent !important;
}

[data-testid="stFileUploaderDropzone"] *,
[data-testid="stFileUploaderFile"] *,
[data-testid="stFileUploaderFileName"],
[data-testid="stFileUploaderDropzoneInstructions"],
[data-testid="stFileUploaderDropzoneInstructions"] * {
    color:#1a1a1a !important;
}

[data-testid="stFileUploaderDropzone"] button,
[data-testid="stFileUploaderDropzone"] button * {
    color:white !important;
}

[data-testid="stFileUploaderDropzone"]:hover {
    border-color:#356B50 !important;
}

[data-testid="stFileUploader"] button {
    background:#356B50 !important;
    color:white !important;
    border:1px solid #356B50 !important;
    border-radius:4px !important;
}

[data-testid="stFileUploaderDeleteBtn"],
[data-testid="stFileUploaderDeleteBtn"] button {
    width:32px !important;
    height:32px !important;
    min-width:32px !important;
    min-height:32px !important;
    padding:0 !important;
    border-radius:50% !important;
    background:#356B50 !important;
    color:white !important;
    display:inline-flex !important;
    align-items:center !important;
    justify-content:center !important;
    align-self:center !important;
    line-height:1 !important;
}

[data-testid="stFileUploaderDeleteBtn"] svg,
[data-testid="stFileUploaderDeleteBtn"] button svg {
    width:16px !important;
    height:16px !important;
    color:white !important;
}

[data-testid="stFileUploaderDeleteBtn"],
[data-testid="stFileUploaderDeleteBtn"] *,
[data-testid="stFileUploaderDeleteBtn"] button,
[data-testid="stFileUploaderDeleteBtn"] button * {
    color:white !important;
}

[data-testid="stFileUploaderFile"] {
    align-items:center !important;
}

.stButton > button {
    background:#356B50;
    color:white;
    border:1px solid #356B50;
    border-radius:5px;
    min-height:46px;
    padding:0 22px !important;
    font-size:14px;
    font-weight:650;
    letter-spacing:0;
    transition:background-color 140ms ease,border-color 140ms ease;
}

.stButton > button p,
.stButton > button span,
.stButton > button * {
    color:white !important;
}

 .stButton > button:hover,
.stButton > button:active,
.stButton > button:focus,
.stButton > button:focus-visible {
    background:#2C5C44;
    border-color:#2C5C44;
    color:white;
}

.stButton > button:hover p,
.stButton > button:hover span,
.stButton > button:active p,
.stButton > button:active span,
.stButton > button:focus p,
.stButton > button:focus span,
.stButton > button:focus-visible p,
.stButton > button:focus-visible span {
    color:white !important;
}

.stButton > button:disabled {
    background:#ECEEEA !important;
    color:#9A9E99 !important;
}

.stButton > button:disabled p,
.stButton > button:disabled span,
.stButton > button:disabled * {
    color:#9A9E99 !important;
}

.file-meta {
    display:flex;
    align-items:center;
    gap:8px;
    color:#202321;
    font-size:13px;
    margin:14px 0 4px;
    font-weight:600;
}

.file-meta::before {
    content:"";
    width:7px;
    height:7px;
    border-radius:50%;
    background:#356B50;
}

.file-help {
    color:#777C78;
    font-size:12px;
    margin-top:10px;
}

.results-header {
    border-bottom:1px solid #E5E7E3;
    padding-bottom:18px;
    margin-bottom:24px;
}

.result-section {
    padding:22px 0;
    border-bottom:1px solid #E5E7E3;
}

.result-section-title {
    font-family:Georgia,"Times New Roman",serif;
    font-size:24px;
    color:#202321;
}

.key-points-list {
    max-width:780px;
    margin:4px 0 0;
    padding-left:22px;
}

.key-points-list li {
    margin-bottom:12px;
    line-height:1.58;
}

.key-points-list li::marker {
    color:#356B50;
}

div[data-baseweb="textarea"] textarea {
    background:white;
    color:#202321;
}

[data-testid="stMarkdownContainer"] h1 a,
[data-testid="stMarkdownContainer"] h2 a,
[data-testid="stMarkdownContainer"] h3 a,
[data-testid="stMarkdownContainer"] .anchor-link {
    display:none !important;
}

[data-testid="stMarkdownContainer"] h1 {
    font-family:Georgia,"Times New Roman",serif;
    font-size:28px !important;
    margin:8px 0 18px !important;
}

[data-testid="stMarkdownContainer"] h2 {
    font-size:20px !important;
    margin:26px 0 10px !important;
}

[data-testid="stMarkdownContainer"] h3 {
    font-size:17px !important;
    margin:20px 0 8px !important;
}

[data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li {
    max-width:780px;
}

[data-testid="stMarkdownContainer"] ul,
[data-testid="stMarkdownContainer"] ol {
    margin:8px 0 18px;
    padding-left:24px;
}

/* Consistent download button appearance */
div[data-testid="stDownloadButton"] button,
div[data-testid="stDownloadButton"] button:hover,
div[data-testid="stDownloadButton"] button:active,
div[data-testid="stDownloadButton"] button:focus,
div[data-testid="stDownloadButton"] button:focus-visible {
    background:#EEEEEE !important;
    background-color:#EEEEEE !important;
    color:#222222 !important;
    border:1px solid #E0E0E0 !important;
    box-shadow:none !important;
    outline:none !important;
    transform:none !important;
}

div[data-testid="stDownloadButton"] button * {
    color:#222222 !important;
}

.stTabs [data-baseweb="tab-list"] {
    gap:24px;
    border-bottom:1px solid #E5E7E3;
}

.stTabs [data-baseweb="tab"] {
    color:#777C78;
    background:transparent;
}

.stTabs [aria-selected="true"] {
    color:#202321;
    border-bottom-color:#356B50;
}

div[data-testid="stAlertSuccess"],
div[data-testid="stAlert"][kind="success"],
div[data-testid="stSuccess"],
.stSuccess,
.stAlertSuccess {
    background:#d1fae5 !important;
    color:#065f46 !important;
}

div[data-testid="stAlertSuccess"] *,
div[data-testid="stAlert"][kind="success"] *,
div[data-testid="stSuccess"] *,
.stSuccess *,
.stAlertSuccess * {
    color:#065f46 !important;
}

@media(max-width:760px) {
    [data-testid="stMainBlockContainer"] {
        padding:2.25rem 18px 4rem;
    }

    header[data-testid="stHeader"]::after {
        left:18px;
        top:18px;
    }

    h1 {font-size:35px !important;}

    [data-testid="stVerticalBlockBorderWrapper"] > div {
        padding:18px;
    }

    [data-testid="stFileUploaderDropzone"] {
        min-height:150px;
        padding:18px 14px !important;
    }

    .stButton > button {
        width:100%;
        min-height:48px;
    }
}

@media(prefers-reduced-motion:reduce) {
    * {transition:none !important;}
}
.stTextArea textarea {
    background-color: white !important;
    color: black !important;
}
div[data-testid="stAlert"] {
    background-color: #e8f5e9 !important;
    color: #1b5e20 !important;
}
div[data-testid="stAlert"] p {
    color: #1b5e20 !important;
}
</style>
""", unsafe_allow_html=True)


# SESSION STATE
for key, default in {
    "summary": None,
    "key_points": None,
    "extracted_text": None,
    "processed_file_hash": None,
    "processing_complete": False,
}.items():
    if key not in st.session_state:
        st.session_state[key] = default


# CONFIGURATION
MAX_CHARS = 15000
MODEL_NAME = "gemini-2.5-flash"


# PDF TEXT EXTRACTION
def extract_text_from_pdf(
    pdf_file,
    max_pages: int = MAX_PAGES
) -> Tuple[Optional[str], Optional[str], int]:

    pdf_document = None

    try:
        pdf_bytes = pdf_file.read()
        pdf_file.seek(0)

        pdf_document = fitz.open(
            stream=pdf_bytes,
            filetype="pdf"
        )

        total_pages = pdf_document.page_count

        if total_pages > max_pages:
            st.warning(
                f"PDF has {total_pages} pages. "
                f"Processing only the first {max_pages} pages."
            )

        text_parts = []

        for page_num in range(min(total_pages, max_pages)):
            try:
                text_parts.append(
                    pdf_document[page_num].get_text()
                )
            except Exception as error:
                st.warning(
                    f"Skipped page {page_num + 1}: {error}"
                )

        text = "\n".join(text_parts)

        if not text.strip():
            return None, (
                "The PDF appears to be empty or image-only. "
                "Please upload a PDF with selectable text."
            ), total_pages

        if len(text) > 1_000_000:
            return None, (
                "Extracted text is too large. "
                "Please upload a shorter document."
            ), total_pages

        return text, None, total_pages

    except fitz.FileDataError as error:
        if "encrypted" in str(error).lower():
            return None, "PDF is encrypted. Please provide an unprotected file.", 0

        return None, "File is corrupted or not a valid PDF.", 0

    except MemoryError:
        return None, "PDF is too large to load into memory.", 0

    except Exception as error:
        return None, f"Unexpected error reading PDF: {error}", 0

    finally:
        if pdf_document is not None:
            pdf_document.close()


# GEMINI API
def _call_gemini(
    prompt: str,
    api_key: str
) -> Tuple[Optional[str], Optional[str]]:

    try:
        client = genai.Client(api_key=api_key)

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )

        try:
            result = response.text
        except ValueError:
            return None, "Response blocked by Gemini safety filters."

        if not result or not result.strip():
            return None, "Gemini returned an empty response."

        return result, None

    except Exception as error:
        message = str(error).lower()

        if any(x in message for x in (
            "api key", "api_key", "authentication",
            "invalid", "401"
        )):
            return None, "Invalid API key. Check your Gemini API key."

        if any(x in message for x in (
            "quota", "rate limit", "429",
            "resource exhausted"
        )):
            return None, "API quota or rate limit reached."

        if any(x in message for x in (
            "network", "connection", "timeout"
        )):
            return None, "Network error. Check your internet connection."

        return None, f"Gemini error: {error}"


# SUMMARY GENERATION
@st.cache_data(show_spinner=False, ttl=3600)
def get_summary(
    text: str,
    api_key: str
) -> Tuple[Optional[str], Optional[str]]:

    truncated = text[:MAX_CHARS]

    prompt = f"""
You are an expert document analysis and summarization assistant.

TASK:
Create a high-quality, informative and accurate summary
of the provided document.

INSTRUCTIONS:

1. Identify the main topic and purpose of the document.
2. Cover all major concepts and explanations present in the text.
3. Preserve important definitions, technical terms, facts,
   figures, examples and conclusions.
4. Explain difficult concepts in simple, clear English.
5. Organize information using meaningful headings and bullet points.
6. Remove repetition and irrelevant details.
7. Maintain the original meaning and context.
8. Do not invent facts or introduce outside information.
9. Do not oversimplify important technical explanations.
10. Give more attention to important concepts than minor details.
11. Include useful examples when they appear in the document.

OUTPUT FORMAT:

# Document Summary

## Overview
Briefly explain what the document is about.

## Main Concepts
Explain the most important concepts in a logical order.

## Important Details
Include relevant facts, definitions, technical terms,
examples and supporting information.

## Key Takeaways
Present the most important conclusions in bullet points.

QUALITY REQUIREMENTS:

- Make the summary sufficiently detailed to understand the document.
- Avoid generic three-sentence summaries.
- Use simple but professional language.
- Maintain logical flow.
- Do not add irrelevant headings.
- Do not claim missing information is present.
- Summarize only the text actually provided.

DOCUMENT TEXT:
{truncated}
"""

    return _call_gemini(prompt, api_key)


# KEY POINT EXTRACTION
@st.cache_data(show_spinner=False, ttl=3600)
def get_key_points(
    text: str,
    api_key: str
) -> Tuple[Optional[str], Optional[str]]:

    truncated = text[:MAX_CHARS]

    prompt = f"""
You are an expert document analysis assistant.

Extract the most important information from the document.

INSTRUCTIONS:

1. Identify the central ideas and important concepts.
2. Include important facts, definitions and technical terms.
3. Each point must communicate one meaningful idea.
4. Avoid repeated, vague or generic points.
5. Preserve the original meaning.
6. Do not introduce information outside the document.
7. Use simple and understandable English.
8. Select normally 5 to 10 points according to the content.
9. Make each point informative and useful on its own.

OUTPUT FORMAT:

- **Point:** First important concept.
- **Point:** Second important concept.

Return only Markdown bullet points.

DOCUMENT TEXT:
{truncated}
"""

    return _call_gemini(prompt, api_key)


# KEY POINT FORMATTING
def normalize_key_points(markdown_text: str) -> list[str]:

    points = []

    for line in markdown_text.splitlines():

        point = line.strip()

        point = re.sub(
            r"^(?:[-*+]\s+|\d+[.)]\s+)",
            "",
            point
        )

        if not point:
            continue

        point = re.sub(
            r"^(?:\*\*Point:\*\*|\*\*Point\*\*:|"
            r"__Point:__|__Point__:\s*|Point:)\s*",
            "",
            point,
            flags=re.IGNORECASE
        )

        if point:
            points.append(point)

    return points


def render_key_points(markdown_text: str):

    items = []

    for point in normalize_key_points(markdown_text):

        point = html.escape(point)

        point = re.sub(
            r"\*\*(.+?)\*\*",
            r"<strong>\1</strong>",
            point
        )

        items.append(f"<li>{point}</li>")

    st.markdown(
        '<div class="key-points-list"><ul>'
        + "".join(items)
        + "</ul></div>",
        unsafe_allow_html=True
    )


# FILE HASH
def get_file_hash(uploaded_file):

    try:
        file_bytes = uploaded_file.read()
        uploaded_file.seek(0)

        return hashlib.sha256(file_bytes).hexdigest()

    except Exception:
        return None


# RESULTS DISPLAY
def render_results():

    st.markdown(
        '<div class="results-header">'
        '<h2>Document output</h2>'
        '</div>',
        unsafe_allow_html=True
    )

    tab1, tab2, tab3 = st.tabs([
        "Summary",
        "Key Points",
        "Full Text"
    ])

    with tab1:

        if st.session_state.summary:

            st.markdown(st.session_state.summary)

            st.download_button(
                "Download summary",
                data=st.session_state.summary,
                file_name="summary.txt",
                mime="text/plain"
            )

        else:
            st.markdown("No summary available.")

    with tab2:

        if st.session_state.key_points:

            render_key_points(st.session_state.key_points)

            st.download_button(
                "Download key points",
                data=st.session_state.key_points,
                file_name="key_points.txt",
                mime="text/plain"
            )

        else:
            st.markdown("No key points available.")

    with tab3:

        if st.session_state.extracted_text:

            st.text_area(
                "Full Extracted Text",
                value=st.session_state.extracted_text,
                height=400,
                help="Complete text extracted from the PDF",
                label_visibility="visible"
            )

        else:
            st.markdown("No extracted text available.")


# MAIN APPLICATION
def main():

    st.markdown(
        '<div class="eyebrow">Document workspace</div>'
        '<h1>Make complex documents readable.</h1>'
        '<div class="page-intro">'
        'Upload a PDF to extract its text, generate a '
        'plain-English summary and identify the points that matter.'
        '</div>',
        unsafe_allow_html=True
    )

    api_key = os.getenv("GEMINI_API_KEY", "")

    if not api_key:
        try:
            api_key = st.secrets.get("GEMINI_API_KEY", "")
        except Exception:
            api_key = ""

    st.session_state.api_key = api_key

    with st.container(border=True):

        st.markdown(
            '<div class="panel-label">Source document</div>',
            unsafe_allow_html=True
        )

        uploaded_file = st.file_uploader(
            "Choose PDF",
            type=["pdf"],
            label_visibility="collapsed",
            help=f"Text-based PDF up to {MAX_FILE_MB} MB "
                 f"and {MAX_PAGES} pages",
            key="pdf_uploader"
        )

        if uploaded_file:

            file_size_mb = uploaded_file.size / (1024 * 1024)

            if uploaded_file.size > MAX_FILE_MB * 1024 * 1024:

                st.error(
                    f"File is {file_size_mb:.2f} MB — "
                    f"exceeds the {MAX_FILE_MB} MB limit."
                )

                uploaded_file = None

        st.markdown(
            f'<div class="file-help">'
            f'PDF only · {MAX_FILE_MB} MB maximum · '
            f'up to {MAX_PAGES} pages</div>',
            unsafe_allow_html=True
        )

    # Ready check UI removed.
    # Keep validation for safe document processing.
    ready = bool(uploaded_file and api_key and api_key.strip())

    process_button = st.button(
        "Process Document",
        type="primary",
        disabled=not ready,
        use_container_width=True,
        key="process_document",
    )

    if process_button:

        if not uploaded_file:
            st.error("No file uploaded.")
            return

        if not api_key or not api_key.strip():
            st.error("No API key provided.")
            return

        if uploaded_file.size > MAX_FILE_MB * 1024 * 1024:
            st.error(f"File exceeds the {MAX_FILE_MB} MB limit.")
            return

        current_hash = get_file_hash(uploaded_file)

        if current_hash != st.session_state.processed_file_hash:

            st.session_state.summary = None
            st.session_state.key_points = None
            st.session_state.extracted_text = None
            st.session_state.processing_complete = False

        with st.spinner("Reading PDF..."):

            text, extract_error, total_pages = extract_text_from_pdf(
                uploaded_file,
                max_pages=MAX_PAGES
            )

        if extract_error:
            st.error(extract_error)
            return

        st.session_state.extracted_text = text
        st.session_state.processed_file_hash = current_hash

        with st.spinner("Generating document summary..."):

            summary, sum_err = get_summary(
                text,
                api_key.strip()
            )

        if sum_err:
            st.error(sum_err)
            st.session_state.summary = None
        else:
            st.session_state.summary = summary

        with st.spinner("Extracting key points..."):

            key_points, kp_err = get_key_points(
                text,
                api_key.strip()
            )

        if kp_err:
            st.error(kp_err)
            st.session_state.key_points = None
        else:
            st.session_state.key_points = key_points

        if st.session_state.summary and st.session_state.key_points:

            st.session_state.processing_complete = True

            st.success("Document processed successfully.")

    if any([
        st.session_state.summary,
        st.session_state.key_points,
        st.session_state.extracted_text
    ]):

        with st.container(border=True):
            render_results()


if __name__ == "__main__":
    main()
