# Day 18 - LangChain RAG Chatbot

## Project Overview
Built an automobile knowledge assistant using
LangChain, ChromaDB, Hugging Face and Gemini.

## Technologies
- Python
- LangChain
- Gemini API
- ChromaDB
- Hugging Face
- Sentence Transformers

## Architecture
Document Loader
→ Text Splitter
→ Embeddings
→ ChromaDB
→ Retriever
→ Gemini LLM
→ Answer

## Features
- Multiple TXT document loading
- Automatic text chunking
- Semantic search
- Vector database storage
- Context-based question answering
- Source document tracking

## Run Project

pip install -r requirements.txt

python langchain_rag.py

## Learning Outcome
Understood LangChain components and
compared manual RAG with LangChain RAG.