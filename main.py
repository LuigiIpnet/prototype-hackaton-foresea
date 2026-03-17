from fastapi import FastAPI, HTTPException
from google.adk.runners import Runner
from google.genai.types import Content, Part
from google.adk.sessions import InMemorySessionService
from google.adk.memory import InMemoryMemoryService
import logging
from agents.agent import root_agent
from agents.subagents.agent import sub_agent
from dotenv import load_dotenv
import os
from pydantic import BaseModel
import uvicorn
from typing import Optional, Dict, Any
from agents.agent import IncidentReport
import json
import uuid
from fastapi.middleware.cors import CORSMiddleware

load_dotenv()
APP_NAME = os.getenv("APP_NAME", "foresea-hackaton")
app = FastAPI(title=APP_NAME, description="API para execução do agente", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*","http"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# 1. Serviços instanciados no ESCOPO GLOBAL
# Assim eles não são apagados a cada nova requisição, mantendo a memória do agente viva.
session_service = InMemorySessionService()
memory_service = InMemoryMemoryService()
user_id = str(uuid.uuid4())
session_id = str(uuid.uuid4())

async def agent_execution(input_text: str, user_id: str, session_id: str):

    try:
        user_input = Content(role='user', parts=[Part(text=input_text)])

        runner = Runner(
            agent=root_agent,
            app_name=APP_NAME,
            session_service=session_service,
            memory_service=memory_service
        )
        
        # 2. Criação da sessão caso seja a primeira vez do usuário
        try:
            # Verifica se a sessão já existe
            await session_service.get_session(session_id)
        except Exception:
            # Se não existir (cair no erro), criamos uma nova sessão para este ID
            await session_service.create_session(session_id=session_id, user_id=user_id, app_name=APP_NAME)

        final_response = ""
        
        async for event in runner.run_async(
            user_id=user_id,
            session_id=session_id,
            new_message=user_input
        ):
            if event.is_final_response():
                if event.content and event.content.parts:
                    final_response = event.content.parts[0].text
                    parsed_json = json.loads(final_response)  # Tenta converter a resposta em JSON
        
        # 3. O return agora está FORA do loop 'async for'
        return RunAgentResponse(response=IncidentReport(**parsed_json), status="success")
            
    except Exception as e:
        logging.error(f"Error during agent execution: {e}")
        raise e

async def agent_execution_2(input_text: str, user_id: str, session_id:str):
    try:
        user_input = Content(role='user', parts=[Part(text=input_text)])

        runner = Runner(
            agent=sub_agent,
            app_name=APP_NAME,
            session_service=session_service,
            memory_service=memory_service
        )
        
        # 2. Criação da sessão caso seja a primeira vez do usuário
        try:
            # Verifica se a sessão já existe
            await session_service.get_session(session_id)
        except Exception:
            # Se não existir (cair no erro), criamos uma nova sessão para este ID
            await session_service.create_session(session_id=session_id, user_id=user_id, app_name=APP_NAME)

        final_response = ""
        
        async for event in runner.run_async(
            user_id=user_id,
            session_id=session_id,
            new_message=user_input
        ):
            if event.is_final_response():
                if event.content and event.content.parts:
                    final_response = event.content.parts[0].text
                    parsed_json = json.loads(final_response)
                    
        return parsed_json
    
    except Exception as e:
        logging.error(f"Error during agent execution: {e}")
        raise e
    
# --- Modelos de Requisição ---
class RunAgentRequest(BaseModel):
    """Estrutura de entrada para a API"""
    request: Dict[str, Any]
    user_id: Optional[str] = "mock_user_id"
    session_id: Optional[str] = "mock_session_id"
    
class RunCustomActionPlanRequest(BaseModel):
    """Estrutura de entrada para geração de plano de ação personalizado"""
    incident_report: Dict[str, Any] 
    request: Dict[str, Any]
    user_id: Optional[str] = "mock_user_id"
    session_id: Optional[str] = "mock_session_id"

class RunAgentResponse(BaseModel):
    """Estrutura de saída da API"""
    response: IncidentReport
    status: str = "success"

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

@app.post("/run")
async def run_agent(request: RunAgentRequest):
    try:
        
        input_string = json.dumps(request.request)  # Converte o dicionário em string JSON
        # Passando as variáveis do JSON (request) corretamente para a função
        result = await agent_execution(
            input_text=input_string,
            user_id=request.user_id,
            session_id=request.session_id
        )
        
        return result
    except Exception as e:
        logging.error(f"Error during agent execution: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    
@app.post("/action-plan")
async def generate_action_plan(request: RunCustomActionPlanRequest):
    try:
        input_string = f"""
        ### Incident Report:
        {json.dumps(request.request)}

        ### Previously created Fault Tree Analysis Report:
        {json.dumps(request.incident_report)}
        """
        
        result = await agent_execution_2(
            input_text=input_string,
            user_id=request.user_id,
            session_id=request.session_id
        )
        
        return result
    except Exception as e:
        logging.error(f"Error during action plan generation: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8080, reload=True)