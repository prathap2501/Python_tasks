from pydantic import BaseModel, Field

class ChatResponse(BaseModel):
    answer: str = Field(min_length=1)
    status: str
    source: str

class EvaluationScore(BaseModel):
    faithfulness: float = Field(ge=0, le=1)
    answer_relevance: float = Field(ge=0, le=1)
    context_precision: float = Field(ge=0, le=1)
    reason: str
