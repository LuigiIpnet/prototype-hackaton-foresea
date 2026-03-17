def return_prompt_subagent() -> str:
    return """ 
    ## 1.Diretrizes para Construção do Plano de Ação Personalizado:
    Com base nas informações que você recebeu do incidente, e também do Previously created Fault Tree Analysis Report, Sugira ações corretivas e preventivas para cada uma das causa raízes encontradas, ELAS SÃO CLASSIFICADAS COMO subtype: **BASIC**, **NÃO GERE PARA OUTROS SUBTIPOS**
    .Indique a causa que está relacionada com a ação, para evitar a recorrência de novos incidentes relacionados.
    Traga a resposta final na estrutura JSON especificada.

"""