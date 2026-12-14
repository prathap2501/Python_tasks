
import os
import sys
import pymupdf
import chromadb

from dotenv import load_dotenv
from google import genai
from sentence_transformers import SentenceTransformer


# ==========================================
# 1. CONFIGURATION
# ==========================================

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash")

if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY is missing in .env file")

client = genai.Client(api_key=GEMINI_API_KEY)

print("\nLoading embedding model...")

embedding_model = SentenceTransformer(
    "sentence-transformers/all-MiniLM-L6-v2"
)

print("Embedding model loaded!")


# ==========================================
# 2. PDF TEXT EXTRACTION
# ==========================================

def extract_pdf(pdf_path):

    if not os.path.isfile(pdf_path):
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    if not pdf_path.lower().endswith(".pdf"):
        raise ValueError("Please provide a PDF file.")

    pages = []

    try:
        with pymupdf.open(pdf_path) as document:

            if document.is_encrypted:
                raise ValueError("This PDF is password protected.")

            for page_number, page in enumerate(document, start=1):

                text = page.get_text("text").strip()

                if text:
                    pages.append({
                        "page": page_number,
                        "text": text
                    })

    except Exception as error:
        if isinstance(error, ValueError):
            raise
        raise RuntimeError(f"Unable to read PDF: {error}") from error

    if not pages:
        raise ValueError(
            "No extractable text found. "
            "This may be a scanned PDF requiring OCR."
        )

    return pages


# ==========================================
# 3. TEXT CHUNKING
# ==========================================

def create_chunks(pages, chunk_size=1000, overlap=150):

    if chunk_size <= 0 or overlap < 0:
        raise ValueError("Invalid chunk size or overlap.")

    if overlap >= chunk_size:
        raise ValueError("Overlap must be smaller than chunk size.")

    chunks = []
    step = chunk_size - overlap

    for page_data in pages:

        text = page_data["text"]

        for start in range(0, len(text), step):

            chunk_text = text[start:start + chunk_size].strip()

            if chunk_text:
                chunks.append({
                    "text": chunk_text,
                    "page": page_data["page"]
                })

            if start + chunk_size >= len(text):
                break

    return chunks


# ==========================================
# 4. CHROMADB STORAGE
# ==========================================

def store_chunks(chunks, pdf_path):

    db_client = chromadb.PersistentClient(
        path="chroma_db"
    )

    # Each PDF gets its own collection.
    collection_name = "pdf_" + str(
        abs(hash(os.path.abspath(pdf_path)))
    )

    # Rebuild the collection when this PDF is reloaded.
    try:
        db_client.delete_collection(collection_name)
    except Exception:
        pass

    collection = db_client.create_collection(
        name=collection_name,
        metadata={"hnsw:space": "cosine"}
    )

    documents = [item["text"] for item in chunks]

    embeddings = embedding_model.encode(
        documents,
        normalize_embeddings=True
    ).tolist()

    ids = [
        f"chunk_{index + 1}"
        for index in range(len(chunks))
    ]

    metadatas = [
        {
            "page": item["page"],
            "source": os.path.basename(pdf_path)
        }
        for item in chunks
    ]

    collection.add(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas
    )

    print(f"\nStored {len(chunks)} chunks in ChromaDB.")

    return collection


# ==========================================
# 5. RETRIEVE RELEVANT CHUNKS
# ==========================================

def retrieve_chunks(collection, question, top_k=4):

    question_embedding = embedding_model.encode(
        question,
        normalize_embeddings=True
    ).tolist()

    results = collection.query(
        query_embeddings=[question_embedding],
        n_results=min(top_k, collection.count()),
        include=["documents", "metadatas", "distances"]
    )

    retrieved = []

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]
    ids = results["ids"][0]

    for index, document in enumerate(documents):

        retrieved.append({
            "id": ids[index],
            "text": document,
            "page": metadatas[index]["page"],
            "source": metadatas[index]["source"],
            "distance": results["distances"][0][index]
        })

    return retrieved


# ==========================================
# 6. GENERATE ANSWER USING GEMINI
# ==========================================

def generate_answer(question, retrieved_chunks):

    if not retrieved_chunks:
        return "I could not find relevant information in the PDF."

    context = ""

    for index, chunk in enumerate(retrieved_chunks, start=1):

        context += f"""
[S{index}]
Source: {chunk['source']}
Page: {chunk['page']}
Chunk ID: {chunk['id']}

Content:
{chunk['text']}

"""

    prompt = f"""
You are a PDF Question Answering Assistant.

Answer the user's question using ONLY the supplied PDF context.

Rules:
1. Do not use outside knowledge.
2. Do not invent facts.
3. If the answer is not available in the context,
   reply exactly:
   "I could not find this information in the PDF."
4. Keep the answer clear and understandable.
5. Add source references such as [S1] or [S2]
   for the claims you make.
6. Cite only sources that support your answer.

PDF CONTEXT:
{context}

USER QUESTION:
{question}

ANSWER:
"""

    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=prompt
    )

    if not response.text:
        return "The AI could not generate an answer. Please retry."

    return response.text.strip()


# ==========================================
# 7. DISPLAY SOURCE REFERENCES
# ==========================================

def display_sources(retrieved_chunks):

    print("\nSOURCE REFERENCES")
    print("-" * 50)

    for index, chunk in enumerate(retrieved_chunks, start=1):

        print(
            f"[S{index}] "
            f"File: {chunk['source']} | "
            f"Page: {chunk['page']} | "
            f"Chunk: {chunk['id']}"
        )


# ==========================================
# 8. MAIN CLI APPLICATION
# ==========================================

def main():

    if len(sys.argv) < 2:
        print("Usage: python pdf_qa.py <pdf_path>")
        return

    pdf_path = sys.argv[1]

    print("\n" + "=" * 50)
    print("       PDF QUESTION ANSWERING AI BOT")
    print("=" * 50)

    try:

        print("\nReading PDF...")

        pages = extract_pdf(pdf_path)

        print(f"Extracted text from {len(pages)} pages.")

        print("\nCreating text chunks...")

        chunks = create_chunks(pages)

        print(f"Created {len(chunks)} chunks.")

        print("\nGenerating embeddings and storing...")

        collection = store_chunks(chunks, pdf_path)

        print("\nPDF is ready for questions!")

        print("\nType 'exit' to quit.")

        # Interactive question loop
        while True:

            question = input("\nAsk a question: ").strip()

            if question.lower() in ["exit", "quit"]:
                print("\nThank you for using PDF AI Bot!")
                break

            if not question:
                print("Please enter a valid question.")
                continue

            try:

                print("\nSearching PDF...")

                retrieved = retrieve_chunks(
                    collection,
                    question,
                    top_k=4
                )

                answer = generate_answer(
                    question,
                    retrieved
                )

                print("\nAI ANSWER")
                print("-" * 50)
                print(answer)

                display_sources(retrieved)

            except Exception as error:
                print(f"\nQuestion processing error: {error}")

    except Exception as error:
        print(f"\nApplication error: {error}")


# ==========================================
# 9. APPLICATION ENTRY POINT
# ==========================================

if __name__ == "__main__":
    main()
