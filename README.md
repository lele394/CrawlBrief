# CrawlBrief

LLM-powered site scanner (not yet) that crawls a domain, extracts visible text, and summarizes pages based on custom questions using a local Ollama model.

> This project was vibe coded for convenience using GitHub Copilot.

## Features
- Crawl same-domain links and avoid revisiting pages [PLANNED NOT DONE].
- Strip non-visual HTML before summarization.
- Summarize each page using your question set and directives.
- Pretty-print LLM output with ANSI markdown rendering (I made that).

## Requirements
- Python 3.10+
- Ollama installed and running locally
- Model available (default: `gemma3:4b`)

## Setup
1. Install dependencies:
   - `requests`
   - `beautifulsoup4`
   - `ollama` (Python package)

2. Configure settings in [config.py](config.py):
   - `BASE_URL`
   - `QUESTIONS`
   - `DIRECTIVES`
   - `ENABLE_CRAWLER`
   - `LLM_MODEL`

## Usage
Run the tool:
- `python main.py`

## Notes
- ~~When `ENABLE_CRAWLER` is `False`, the tool summarizes the base URL and its same-domain links without recursive crawling.~~ (Scrapped for now)
- Output is rendered via [md_parser.py](md_parser.py).