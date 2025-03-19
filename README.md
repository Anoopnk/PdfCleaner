# PdfCleaner

A small command-line tool that extracts the text from a PDF with
[PyMuPDF](https://pymupdf.readthedocs.io/) and then cleans it up using an
OpenAI-compatible chat model. PDF text extraction often introduces broken line
breaks, stray hyphenation, and layout artifacts; PdfCleaner streams the raw
text through an LLM that rewrites it into a clean, faithful verbatim version.

## What it does

1. Reads a PDF you provide and extracts its raw text (PyMuPDF).
2. Saves that raw text alongside the PDF as `<name>.raw.txt` (unless skipped).
3. Sends the raw text to an OpenAI-compatible endpoint and streams the cleaned
   result to `<name>.txt`.

## Requirements

- Python 3.8+
- An OpenAI-compatible chat endpoint. This can be a hosted API or a local
  server such as [Ollama](https://ollama.com/) or
  [LM Studio](https://lmstudio.ai/) that exposes an OpenAI-compatible `/v1`
  route.

## Install

```bash
pip install -r requirements.txt
```

## Configuration

PdfCleaner reads its endpoint settings from two environment variables:

| Variable          | Default                       | Purpose                                       |
| ----------------- | ----------------------------- | --------------------------------------------- |
| `OPENAI_API_KEY`  | `not-needed`                  | API key. Local servers usually ignore it.     |
| `OPENAI_BASE_URL` | `http://127.0.0.1:9740/v1`    | Base URL of the OpenAI-compatible endpoint.   |

Copy `.env.example` to `.env` and adjust as needed, or export the variables in
your shell:

```bash
export OPENAI_BASE_URL="http://127.0.0.1:11434/v1"   # e.g. Ollama
export OPENAI_API_KEY="not-needed"
```

If you use a local server such as Ollama or LM Studio, start it and make sure
the model named in `pdf_cleaner.py` (`qwen2.5-7b-instruct-1m`) is available, or
change that name to a model you have pulled.

## Usage

Point the tool at **your own** PDF:

```bash
./pdf_cleaner.py path/to/your.pdf
```

This writes `path/to/your.raw.txt` (raw extracted text) and
`path/to/your.txt` (LLM-cleaned text).

Options:

```bash
# Choose a custom output path for the cleaned text
./pdf_cleaner.py path/to/your.pdf --output cleaned.txt

# Skip writing the raw extracted text
./pdf_cleaner.py path/to/your.pdf --skip-raw
```

You can also invoke it through Python directly:

```bash
python pdf_cleaner.py path/to/your.pdf
```

## License

[MIT](LICENSE)
