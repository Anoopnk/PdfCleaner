#!/usr/bin/env python3

import argparse
import os
import sys
import fitz  # PyMuPDF
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY", "not-needed"),
    base_url=os.getenv("OPENAI_BASE_URL", "http://127.0.0.1:9740/v1"),
)


def extract_text_from_pdf(pdf_path: str) -> str:
    """Extract text from PDF using PyMuPDF."""
    text = ""
    try:
        with fitz.open(pdf_path) as doc:
            for page in doc:
                text += page.get_text()
        return text
    except Exception as e:
        print(f"Error extracting text from PDF: {e}")
        sys.exit(1)


def clean_text_with_llm(text: str, output_file) -> None:
    """Clean text using OpenAI LLM API and stream the output to a file."""
    try:
        response = client.chat.completions.create(model=os.getenv("OPENAI_MODEL", "qwen2.5-7b-instruct-1m"),
        messages=[
            {"role": "system", "content": "You are Qwen, created by Alibaba Cloud. You are a helpful assistant."},
            {"role": "user", "content": f"Clean the given text and give cleaned and fixed verbatim of the text extracted from a PDF.\n\n------------PDF EXTRACTED TEXT BEGINS------------{text}\n\n------------PDF EXTRACTED TEXT ENDS------------"}
        ],
        temperature=0.1,
        max_tokens=1010000,
        stream=True)

        for chunk in response:
            if chunk.choices[0].delta.content is not None:
                output_file.write(chunk.choices[0].delta.content)
                output_file.flush()  # Ensure the content is written to the file immediately
    except Exception as e:
        print(f"Error cleaning text with OpenAI LLM: {e}")
        sys.exit(1)


def save_raw_text(text: str, output_path: str) -> None:
    """Save raw extracted text to a file."""
    try:
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(text)
        print(f"Raw extracted text saved to {output_path}")
    except Exception as e:
        print(f"Error saving raw text to file: {e}")
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(description="Clean PDF text using LLM")
    parser.add_argument("pdf_path", help="Path to the PDF file")
    parser.add_argument("--output", "-o", help="Custom output path (default: same as PDF but with .txt extension)")
    parser.add_argument("--skip-raw", action="store_true", help="Skip saving raw extracted text")

    args = parser.parse_args()

    # Check if PDF file exists
    if not os.path.isfile(args.pdf_path):
        print(f"Error: PDF file '{args.pdf_path}' not found")
        sys.exit(1)

    # Extract text from PDF
    print("Extracting text from PDF...")
    extracted_text = extract_text_from_pdf(args.pdf_path)

    # Determine output paths
    if args.output:
        output_path = args.output
        raw_output_path = os.path.splitext(output_path)[0] + ".raw.txt"
    else:
        base_path = os.path.splitext(args.pdf_path)[0]
        output_path = base_path + ".txt"
        raw_output_path = base_path + ".raw.txt"

    # Save raw extracted text
    if not args.skip_raw:
        print("Saving raw extracted text...")
        save_raw_text(extracted_text, raw_output_path)

    # Clean text using LLM (streamed directly to the output file)
    print("Cleaning text with LLM...")
    with open(output_path, 'w', encoding='utf-8') as output_file:
        clean_text_with_llm(extracted_text, output_file)
    print(f"Cleaned text saved to {output_path}")


if __name__ == "__main__":
    main()
