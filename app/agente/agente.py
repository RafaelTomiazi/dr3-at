# Agente ReAct: o create_agent do LangChain faz o ciclo pensar -> chamar ferramenta ->
# ler o resultado -> decidir se precisa de outra ferramenta -> responder.
# Parti do agente que fiz no TP3, mas aqui sem memoria de conversa (cada pergunta e separada).

from langchain.agents import create_agent
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

from app.agente.ferramentas import escolher_partida, ferramentas
from app.core.llm import ErroLLM, criar_llm, modelo_agente, traduzir_erro

instrucoes = """Você é um analista de futebol que responde perguntas sobre uma partida.
Responda sempre em português, de forma curta e clara.
Para qualquer número (passes, finalizações, gols, cartões, minutos) use as ferramentas. Nunca invente números.
Se a pergunta tiver mais de uma parte, chame as ferramentas que forem precisas, uma de cada vez.
Se houver empate no ranking, diga que houve empate.
A disputa de pênaltis não entra nas estatísticas."""


def criar_agente(match_id, eventos=None):
    escolher_partida(match_id, eventos)
    return create_agent(model=criar_llm(temperatura=0, modelo=modelo_agente), tools=ferramentas, system_prompt=instrucoes)


def texto_da_resposta(mensagem):
    # o Gemini as vezes devolve a resposta como lista de blocos, junto so o texto
    conteudo = mensagem.content
    if isinstance(conteudo, str):
        return conteudo
    return "".join(b.get("text", "") for b in conteudo if isinstance(b, dict) and b.get("type") == "text")


def perguntar(agente, pergunta):
    """Devolve (resposta, passos). Os passos mostram cada ferramenta chamada e o que ela devolveu."""
    try:
        resultado = agente.invoke({"messages": [HumanMessage(pergunta)]})
    except Exception as erro:
        raise ErroLLM(traduzir_erro(erro))

    # cada chamada de ferramenta tem um id, e a resposta da ferramenta volta com o mesmo id
    passos = {}
    for msg in resultado["messages"]:
        if isinstance(msg, AIMessage) and msg.tool_calls:
            for chamada in msg.tool_calls:
                passos[chamada["id"]] = {"ferramenta": chamada["name"], "argumentos": chamada["args"]}
        elif isinstance(msg, ToolMessage) and msg.tool_call_id in passos:
            passos[msg.tool_call_id]["resultado"] = msg.content
    passos = list(passos.values())
    return texto_da_resposta(resultado["messages"][-1]), passos
