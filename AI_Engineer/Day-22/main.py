
import os
import json

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from google import genai


# 1. Load environment variables
load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash")


# 2. Create FastAPI application
app = FastAPI(
    title="AutoExpert AI Assistant",
    description="AI Chatbot API using FastAPI and Gemini",
    version="1.0.0"
)


# 3. Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 4. Pydantic request model
class ChatRequest(BaseModel):
    message: str = Field(
        ...,
        min_length=1,
        max_length=2000,
        description="User's automobile-related question"
    )


# 5. Pydantic response model
class HealthResponse(BaseModel):
    status: str
    message: str


# 6. Health check endpoint
@app.get("/health", response_model=HealthResponse)
async def health_check():

    return {
        "status": "healthy",
        "message": "AutoExpert AI API is running"
    }


# 7. Chat endpoint with streaming
@app.post("/chat")
async def chat(request: ChatRequest):

    if not API_KEY:
        raise HTTPException(
            status_code=500,
            detail="GEMINI_API_KEY is not configured"
        )

    async def generate_response():

        try:
            client = genai.Client(api_key=API_KEY)

            prompt = f"""
            You are AutoExpert, an automobile expert AI assistant.

            Answer the user's questions about:
            - Cars
            - Bikes
            - Electric vehicles
            - Automobile maintenance
            - Engine technology
            - Vehicle safety

            User question: {request.message}
            """

            response = client.models.generate_content_stream(
                model=MODEL,
                contents=prompt
            )

            for chunk in response:
                if chunk.text:
                    data = json.dumps({
                        "response": chunk.text
                    })
                    yield f"data: {data}\n\n"

            yield "data: [DONE]\n\n"

        except Exception as e:
            error_data = json.dumps({
                "error": str(e)
            })
            yield f"data: {error_data}\n\n"

    return StreamingResponse(
        generate_response(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no"
        }
    )
