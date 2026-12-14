import os

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

# os modelos podem ser trocados no .env; se nao tiver nada la, uso esses
modelo_texto = os.getenv("MODELO_GEMINI", "gemini-3.5-flash")
modelo_agente = os.getenv("MODELO_AGENTE", "gemini-3.5-flash-lite")


class ErroLLM(Exception):
    # uso essa excecao pra API e o Streamlit mostrarem uma mensagem clara
    pass


def criar_llm(temperatura=0.2, modelo=None):
    chave = os.getenv("GOOGLE_API_KEY")
    if not chave:
        raise ErroLLM("Não encontrei a GOOGLE_API_KEY. Coloque a chave no arquivo .env (veja o .env.example).")
    if modelo is None:
        modelo = modelo_texto
    return ChatGoogleGenerativeAI(model=modelo, google_api_key=chave, temperature=temperatura,
                                  timeout=120, max_retries=2)


def traduzir_erro(erro):
    # o google devolve erros diferentes dependendo da versao, entao olho o texto
    texto = str(erro).lower()
    if "per day" in texto and ("429" in texto or "quota" in texto):
        return "A cota diária gratuita do Gemini acabou (20 pedidos por dia). Só volta amanhã ou com outra chave."
    if "429" in texto or "resource_exhausted" in texto or "quota" in texto:
        return "A cota gratuita do Gemini acabou por enquanto. Espere um pouco e tente de novo."
    if "503" in texto or "unavailable" in texto or "high demand" in texto:
        return "O Gemini está sobrecarregado agora (erro 503 do Google). Tente de novo em alguns minutos."
    if "timeout" in texto or "timed out" in texto or "deadline" in texto:
        return "O Gemini demorou demais para responder. Tente de novo."
    if "api key" in texto or "api_key" in texto or "403" in texto or "401" in texto:
        return "A chave do Gemini não foi aceita. Confira a GOOGLE_API_KEY no .env."
    return f"Não consegui falar com o Gemini: {erro}"


def perguntar_llm(prompt, temperatura=0.2):
    llm = criar_llm(temperatura)
    try:
        resposta = llm.invoke(prompt)
    except Exception as erro:
        raise ErroLLM(traduzir_erro(erro))

    texto = resposta.text if hasattr(resposta, "text") else str(resposta.content)
    if not texto or not texto.strip():
        raise ErroLLM("O Gemini devolveu uma resposta vazia. Tente de novo.")
    return texto.strip()


def responder_com_seguranca(prompt, temperatura=0.2):
    # versao que nunca quebra: devolve o texto ou a mensagem de erro
    try:
        return perguntar_llm(prompt, temperatura)
    except ErroLLM as erro:
        return str(erro)
