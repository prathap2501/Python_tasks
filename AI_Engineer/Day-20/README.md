
# Day 20 - AI PDF Question Answering Bot

## Project Overview

An AI-powered PDF Question Answering application
built using Retrieval-Augmented Generation (RAG).

Users can ask questions about PDF documents and
receive context-based answers with source citations.

## Features

- PDF text extraction using PyMuPDF
- Text chunking with overlap
- Local embeddings using Sentence Transformers
- Vector storage using ChromaDB
- Gemini-powered answer generation
- Interactive command-line interface
- Source page and chunk references
- No-answer handling
- PDF validation and error handling

## Technologies

- Python
- PyMuPDF
- ChromaDB
- Sentence Transformers
- Google Gemini API
- Python Dotenv

## Installation

```bash
pip install -r requirements.txt
```

## Environment Setup

Create a `.env` file:

GEMINI_API_KEY=your_api_key
GEMINI_MODEL=gemini-2.5-flash

## Run Application

```bash
python pdf_qa.py documents/sample.pdf
```

## Example Questions

- What is this PDF about?
- Explain the main objectives.
- What are the key findings?
- Summarize the document.

## Architecture

PDF -> Text Extraction -> Chunking ->
Embeddings -> ChromaDB -> Retrieval ->
Gemini -> Answer with Sources

## Developer

Prathap M

GitHub: https://github.com/prathap2501
