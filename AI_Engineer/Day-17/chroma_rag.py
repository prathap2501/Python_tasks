
import os
import chromadb

from sentence_transformers import SentenceTransformer


# ==========================================
# 1. LOAD EMBEDDING MODEL
# ==========================================

print("Loading embedding model...")

model = SentenceTransformer("all-MiniLM-L6-v2")


# ==========================================
# 2. INITIALIZE CHROMADB
# ==========================================

client = chromadb.PersistentClient(
    path="./chroma_db"
)

collection = client.get_or_create_collection(
    name="ai_engineer_documents",
    metadata={"hnsw:space": "cosine"}
)


# ==========================================
# 3. LOAD DOCUMENTS
# ==========================================

DOCUMENT_FOLDER = "./documents"

documents = []

for filename in sorted(os.listdir(DOCUMENT_FOLDER)):

    if filename.endswith(".txt"):

        file_path = os.path.join(
            DOCUMENT_FOLDER,
            filename
        )

        with open(
            file_path,
            "r",
            encoding="utf-8"
        ) as file:

            content = file.read()

        documents.append({
            "filename": filename,
            "content": content
        })

print("\nTotal documents:", len(documents))


# ==========================================
# 4. CREATE DOCUMENT CHUNKS
# ==========================================

chunks = []
metadatas = []
ids = []

for document in documents:

    filename = document["filename"]
    content = document["content"]

    paragraphs = [
        line.strip()
        for line in content.splitlines()
        if line.strip()
    ]

    for index, paragraph in enumerate(paragraphs):

        chunks.append(paragraph)

        metadatas.append({
            "source_file": filename,
            "chunk_number": index + 1,
            "category": filename.replace(".txt", "")
        })

        chunk_id = (
            f"{filename.replace('.txt', '')}_"
            f"{index + 1:02d}"
        )

        ids.append(chunk_id)


print("Total chunks:", len(chunks))


# ==========================================
# 5. VALIDATE CHUNK COUNT
# ==========================================

if len(chunks) != 50:
    raise ValueError(
        f"Expected 50 chunks, but found {len(chunks)}"
    )


# ==========================================
# 6. GENERATE EMBEDDINGS
# ==========================================

print("\nGenerating embeddings...")

embeddings = model.encode(
    chunks,
    convert_to_numpy=True,
    normalize_embeddings=True
)

print("Embedding count:", len(embeddings))
print("Embedding dimensions:", embeddings.shape)


# ==========================================
# 7. STORE DATA IN CHROMADB
# ==========================================

print("\nStoring data in ChromaDB...")

# Clear previous records in this exercise collection.
# This ensures the collection contains exactly 50 records.

existing = collection.get()

if existing["ids"]:
    collection.delete(
        ids=existing["ids"]
    )

collection.upsert(
    ids=ids,
    documents=chunks,
    embeddings=embeddings.tolist(),
    metadatas=metadatas
)

print("Successfully stored!")
print("Total database records:", collection.count())


# ==========================================
# 8. SEMANTIC SEARCH
# ==========================================

def semantic_search(question, top_k=5):

    query_embedding = model.encode(
        question,
        normalize_embeddings=True
    )

    results = collection.query(
        query_embeddings=[
            query_embedding.tolist()
        ],
        n_results=top_k
    )

    print("\n========== SEARCH RESULTS ==========")
    print("Question:", question)

    for i in range(len(results["ids"][0])):

        print(f"\nResult {i + 1}")

        print("ID:", results["ids"][0][i])

        print(
            "Content:",
            results["documents"][0][i]
        )

        print(
            "Metadata:",
            results["metadatas"][0][i]
        )

        print(
            "Distance:",
            round(results["distances"][0][i], 4)
        )


# ==========================================
# 9. METADATA FILTER SEARCH
# ==========================================

def filtered_search(question, source_file, top_k=5):

    query_embedding = model.encode(
        question,
        normalize_embeddings=True
    )

    results = collection.query(
        query_embeddings=[
            query_embedding.tolist()
        ],
        n_results=top_k,
        where={
            "source_file": source_file
        }
    )

    print("\n========== FILTERED SEARCH ==========")
    print("Question:", question)
    print("Source file:", source_file)

    for i in range(len(results["ids"][0])):

        print(f"\nResult {i + 1}")

        print("ID:", results["ids"][0][i])

        print(
            "Content:",
            results["documents"][0][i]
        )

        print(
            "Metadata:",
            results["metadatas"][0][i]
        )

        print(
            "Distance:",
            round(results["distances"][0][i], 4)
        )


# ==========================================
# 10. RETRIEVE BY METADATA
# ==========================================

def retrieve_by_source(source_file):

    results = collection.get(
        where={
            "source_file": source_file
        }
    )

    print("\n========== SOURCE DOCUMENTS ==========")
    print("Source:", source_file)
    print("Total records:", len(results["ids"]))

    for doc in results["documents"]:
        print("-", doc)


# ==========================================
# 11. TEST THE APPLICATION
# ==========================================

semantic_search(
    "How is artificial intelligence used?",
    top_k=5
)

filtered_search(
    "What programming language is useful for AI?",
    "python.txt",
    top_k=5
)

retrieve_by_source(
    "sql_database.txt"
)


# ==========================================
# 12. FINAL DATABASE STATUS
# ==========================================

print("\n========== FINAL STATUS ==========")

print("Collection:", collection.name)

print("Total stored chunks:", collection.count())

print("Day 17 Vector Database Task Completed!")
