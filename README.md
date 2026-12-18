# AI Document Simplifier

A Streamlit web application that converts complex PDF documents into clear, concise summaries and key points using **PyMuPDF** and the **Google Gemini API**. Designed with session state management, smart caching, and customizable UI themes for a fast, seamless experience.

Live Demo: https://ai-document-simplifier.streamlit.app

---

## Overview

Reading dense technical papers, reports, or lengthy PDFs is time-consuming. **AI Document Simplifier** extracts raw text directly in the browser and processes it through Google Gemini to produce structured, easy-to-read summaries and essential takeaways in seconds.

## Features

- **PDF Extraction:** Upload PDF documents and extract text reliably using PyMuPDF (`fitz`).
- **AI Summarization:** Generates simplified summaries and highlights key points via the Google Gemini API.
- **Session State & Smart Caching:** Preserves state across interactions and caches outputs to minimize redundant API calls.
- **Multiple UI Themes:** Includes clean, customizable styling options such as the glassmorphism theme (`ui_option1_glass.py`).
- **Centralized Configuration:** Handles app settings and API keys securely through `config.py` and `.streamlit/secrets.toml`.
- **Testing Suite:** Includes automated tests in `test_app.py` to validate core functionality.

## 🤖 Also Available as Agensi Skill

This project is also live as an AI Agent Skill on Agensi marketplace.

**Try the Skill:** https://www.agensi.io/skills/ai-document-simplifier

Agents can use it to automatically simplify any PDF without opening the web app.

## Tech Stack

- **Language:** Python
- **Web Framework:** Streamlit
- **PDF Processing:** PyMuPDF (`fitz`)
- **AI Integration:** Google Gemini API
- **Testing:** `pytest`

## How It Works

1. **Upload:** Select a PDF file using the Streamlit interface.
2. **Extract:** PyMuPDF parses the document and extracts the text content.
3. **Cache Check:** Streamlit session state and caching verify whether the document has already been processed.
4. **Summarize:** Uncached text is sent to the Google Gemini API.
5. **Display:** The application presents a simplified summary alongside structured key points.

## Project Structure

```text
AI-Document-Simplifier/
├── .devcontainer/        # Dev container configuration
├── .streamlit/           # Streamlit app and theme configuration
├── app.py                # Main Streamlit application
├── config.py             # Centralized config and API key handling
├── ui_option1_glass.py   # Custom glassmorphism UI theme
├── test_app.py           # Test suite
├── requirements.txt      # Project dependencies
├── QUICK_START.md        # Quick setup guide
├── DEPLOYMENT.md         # Deployment instructions
└── CHANGELOG.md          # Release and change history
