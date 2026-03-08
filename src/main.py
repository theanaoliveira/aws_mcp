import os
import httpx

from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel
from services.bedrock_agent import BedrockAgent
from typing import List, Dict, Optional

# FastAPI app (precisa se chamar app para o Uvicorn)
app = FastAPI(
    title="HR Agent API",
    description="API para interagir com o assistente virtual de RH usando AWS Bedrock e MCP",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Inicializa o agent
agent = BedrockAgent()

class ChatRequest(BaseModel):
    message: str
    conversation_history: Optional[List[Dict]] = None

    class Config:
        json_schema_extra = {
            "example": {
                "message": "Quantos dias de férias o João tem disponível?",
                "conversation_history": []
            }
        }

class ChatResponse(BaseModel):
    response: str

    class Config:
        json_schema_extra = {
            "example": {
                "response": "O João Silva tem 25 dias de férias disponíveis.",
            }
        }

@app.get("/health", tags=["Health"])
async def health():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "hr-agent-api"
    }

@app.post("/chat", response_model=ChatResponse, tags=["Chat"])
async def chat(request: ChatRequest):
    """
    Conversa com o assistente virtual de RH

    O assistente pode ajudar com:
    - Consulta de saldo de férias
    - Informações de funcionários
    - Políticas da empresa (jornada, férias, home office, benefícios)
    - Cálculo de dias de férias
    """
    try:
        response_text = await agent.chat(question=request.message)

        return ChatResponse(
            response=response_text
        )

    except Exception as e:
        import traceback
        error_detail = f"{str(e)}\n\nTraceback:\n{traceback.format_exc()}"
        raise HTTPException(status_code=500, detail=error_detail)

@app.post("/telegram/webhook")
async def telegram_webhook(request: Request):

    body = await request.json()
    telegram_token = os.getenv("TELEGRAM_TOKEN")
    message = body.get("message")

    if not message:
        return {"ok": True}

    chat_id = message["chat"]["id"]
    text = message.get("text")

    async with httpx.AsyncClient() as client:

        # mostra "digitando..."
        await client.post(
            f"https://api.telegram.org/bot{telegram_token}/sendChatAction",
            json={
                "chat_id": chat_id,
                "action": "typing"
            }
        )

        # chama o agent
        response = await agent.chat(question=text)

        # envia resposta
        await client.post(
            f"https://api.telegram.org/bot{telegram_token}/sendMessage",
            json={
                "chat_id": chat_id,
                "text": response
            }
        )

    return {"ok": True}