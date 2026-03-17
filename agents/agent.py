from google.genai import types
from google.adk.agents import Agent
from pydantic import BaseModel, Field
from typing import List, Literal, Optional
from .prompt import return_prompt_root_agent

class MetaData(BaseModel):
    id: str = Field(description="ID do Credit 360")
    title: str = Field(description="Título Curto do Incidente")
    platform: str = Field(description="Plataforma onde ocorreu")
    date: str = Field(description="Data do incidente no formato YYYY-MM-DD")
    analyst: str = Field(description="Nome do Modelo AI responsável pela análise")
    revision: str = Field(description="Versão da revisão, ex: 1.0")
    total_nodes: int = Field(description="Número total de nós para conferência de integridade")

class IncidentNode(BaseModel):
    id: str = Field(description="ID único do nó, ex: TOP-001, MID-001, BAS-001")
    parentId: Optional[str] = Field(None, description="ID do nó pai. Nulo se for o nó raiz.")
    subtype: Literal["top", "intermediate", "basic"] = Field(description="Subtipo do nó")
    gate: Optional[Literal["OR", "AND"]] = Field(None, description="Porta lógica associada. Nulo para causas raiz.")
    label: str = Field(description="Título descritivo curto do nó")
    description: str = Field(description="Explicação detalhada do nó/incidente")
    severity: Literal["critical", "high", "medium", "low"] = Field(description="Nível de severidade")
    component: str = Field(description="Sistema, subsistema ou item específico afetado")
    tags: List[str] = Field(default_factory=list, description="Tags de categorização, ex: root-cause, categoria-falha")

class TreeStructure(BaseModel):
    root_id: str = Field(description="ID do evento de topo")
    nodes: List[IncidentNode] = Field(description="Lista contendo todos os nós da árvore")

class ValidationData(BaseModel):
    is_hierarchical: bool = Field(description="Verdadeiro se a estrutura mantiver a hierarquia correta")
    orphan_nodes_count: int = Field(description="Contagem de nós sem pai que não são o nó raiz")

# --- MODELO PRINCIPAL ---
class IncidentReport(BaseModel):
    """Estrutura principal do relatório de árvore de falhas/incidentes"""
    meta: MetaData
    tree_structure: TreeStructure
    validation: ValidationData

root_agent = Agent(
    name="foresea_hackaton_root_agent",
    model="gemini-2.5-pro",
    instruction=return_prompt_root_agent(),
    generate_content_config=types.GenerateContentConfig(temperature=0.3),
    output_schema=IncidentReport
)