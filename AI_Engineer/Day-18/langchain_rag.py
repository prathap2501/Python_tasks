
import os
from dotenv import load_dotenv

# LangChain imports
from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from langchain_google_genai import ChatGoogleGenerativeAI

from langchain_core.prompts import ChatPromptTemplate

# LangChain chain imports (LangChain 1.x)
from langchain_classic.chains import create_retrieval_chain
from langchain_classic.chains.combine_documents import (
    create_stuff_documents_chain
)


# ==================================================
# 1. LOAD ENVIRONMENT VARIABLES
# ==================================================

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")

if not API_KEY:
    raise ValueError(
        "GEMINI_API_KEY not found. Please check your .env file."
    )

print("\nEnvironment loaded successfully!")


# ==================================================
# 2. LOAD DOCUMENTS
# ==================================================

print("\nLoading documents...")

loader = DirectoryLoader(
    path="documents",
    glob="*.txt",
    loader_cls=TextLoader,
    loader_kwargs={"encoding": "utf-8"}
)

documents = loader.load()

if not documents:
    raise ValueError(
        "No documents found. Check your documents folder."
    )

print("Total documents loaded:", len(documents))

for doc in documents:
    print("Source:", doc.metadata.get("source"))


# ==================================================
# 3. SPLIT DOCUMENTS INTO CHUNKS
# ==================================================

print("\nSplitting documents...")

splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=100
)

chunks = splitter.split_documents(documents)

print("Total chunks created:", len(chunks))

for i, chunk in enumerate(chunks[:3]):
    print(f"\nChunk {i + 1}:")
    print(chunk.page_content[:150])


# ==================================================
# 4. CREATE HUGGING FACE EMBEDDINGS
# ==================================================

print("\nLoading embedding model...")

embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2",
    model_kwargs={"device": "cpu"},
    encode_kwargs={"normalize_embeddings": True}
)

print("Embedding model loaded successfully!")


# ==================================================
# 5. STORE DOCUMENTS IN CHROMADB
# ==================================================

print("\nStoring documents in ChromaDB...")

vector_store = Chroma.from_documents(
    documents=chunks,
    embedding=embeddings,
    collection_name="day18_automobile_knowledge",
    persist_directory="./chroma_db"
)

print("Documents stored successfully in ChromaDB!")


# ==================================================
# 6. CREATE RETRIEVER
# ==================================================

print("\nCreating retriever...")

retriever = vector_store.as_retriever(
    search_type="similarity",
    search_kwargs={"k": 3}
)

print("Retriever created successfully!")


# ==================================================
# 7. CONNECT GEMINI LLM
# ==================================================

print("\nConnecting to Gemini...")

llm = ChatGoogleGenerativeAI(
    model=MODEL,
    google_api_key=API_KEY,
    temperature=0.2
)

print("Gemini connected successfully!")


# ==================================================
# 8. CREATE PROMPT TEMPLATE
# ==================================================

prompt = ChatPromptTemplate.from_template("""
You are an automobile knowledge assistant.

Answer the question using ONLY the provided context.

Rules:
1. Give a clear and simple explanation.
2. Do not invent information.
3. If the answer is not available in the context,
   say: "Sorry, this information is not available
   in the provided documents."

Context:
{context}

Question:
{input}

Answer:
""")


# ==================================================
# 9. CREATE DOCUMENT CHAIN
# ==================================================

print("\nCreating document chain...")

document_chain = create_stuff_documents_chain(
    llm,
    prompt
)

print("Document chain created successfully!")


# ==================================================
# 10. CREATE RETRIEVAL CHAIN
# ==================================================

print("\nCreating RAG retrieval chain...")

rag_chain = create_retrieval_chain(
    retriever,
    document_chain
)

print("LangChain RAG created successfully!")


# ==================================================
# 11. CHATBOT FUNCTION
# ==================================================

def chatbot():

    print("\n" + "=" * 55)
    print("       AUTOMOBILE KNOWLEDGE ASSISTANT")
    print("=" * 55)

    print("\nAsk questions about automobiles and EVs.")
    print("Type 'exit' or 'quit' to close the chatbot.")

    while True:

        question = input("\nYou: ").strip()

        if not question:
            print("Please enter a question.")
            continue

        if question.lower() in ["exit", "quit"]:
            print("\nChatbot closed. Thank you!")
            break

        try:

            print("\nSearching relevant documents...")

            response = rag_chain.invoke({
                "input": question
            })

            # Display AI answer
            print("\nAI Answer:")
            print("-" * 55)
            print(response["answer"])

            # Display retrieved documents
            retrieved_docs = response.get("context", [])

            print("\nRetrieved Documents:")
            print("-" * 55)

            for i, doc in enumerate(retrieved_docs, start=1):

                print(f"\nDocument {i}")
                print("Source:", doc.metadata.get("source", "Unknown"))
                print("Content:", doc.page_content[:300])

            print("\n" + "=" * 55)

        except Exception as error:

            print("\nError occurred:")
            print(error)


# ==================================================
# 12. MAIN PROGRAM
# ==================================================

if __name__ == "__main__":

    try:
        chatbot()

    except KeyboardInterrupt:
        print("\n\nChatbot stopped by user.")

    except Exception as error:
        print("\nApplication error:", error)
