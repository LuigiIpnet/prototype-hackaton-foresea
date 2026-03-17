from .prompt import return_prompt_subagent
from typing import List, Optional
from pydantic import BaseModel, Field
from google.adk.agents import Agent
from google.genai import types

     
class Action(BaseModel):
    causa_raiz: str = Field(description="A causa raiz identificada para esta falha específica")
    acao_corretiva: Optional[str] = Field(description="Ação imediata para corrigir o problema atual")
    acao_preventiva: str = Field(description="Ação para evitar que o problema ocorra novamente no futuro")

class Incident(BaseModel):
    titulo_incidente: str = Field(description="Breve título do incidente (ex: Falha em mangueira hidráulica)")
    actions: List[Action] = Field(description="Lista de ações detalhadas para este incidente")
    
class ActionPlan(BaseModel):
    incidents: List[Incident] = Field(description="Lista de todos os incidentes analisados no plano")

sub_agent = Agent(
    name="foresea_hackaton_sub_agent",
    model="gemini-2.5-pro",
    instruction=return_prompt_subagent(),
    generate_content_config=types.GenerateContentConfig(temperature=0.2),
    output_schema=ActionPlan
)