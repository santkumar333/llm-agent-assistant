"""FastAPI service exposing the agent over HTTP.

Run:  uvicorn app:app --reload
Then: POST /ask  {"message": "..."}
"""
from fastapi import FastAPI
from pydantic import BaseModel, Field

from agent import run_agent

app = FastAPI(
    title="LLM Agent Assistant",
    description="A tool-calling AI agent (calculator, datetime, Wikipedia) built on the Claude API.",
    version="1.0.0",
)


class AskRequest(BaseModel):
    message: str = Field(..., examples=["What is 23*19, and who invented Python?"])


class AskResponse(BaseModel):
    answer: str
    tool_calls: list[str]


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/ask", response_model=AskResponse)
def ask(req: AskRequest) -> AskResponse:
    result = run_agent(req.message)
    return AskResponse(answer=result.answer, tool_calls=result.steps)
