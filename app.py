import os

import httpx
from fastapi import FastAPI
from pydantic import BaseModel

from rag import Documento, IndiceVetorial, documento_de_investimento

API_INVESTIMENTOS = os.getenv(
    "INVESTIMENTOS_API_URL",
    "https://api-relatorio-investimentos.vercel.app/investimentos",
)

app = FastAPI(title="Assistente de Investimentos com RAG")


class Pergunta(BaseModel):
    pergunta: str


def buscar_investimentos() -> list[dict]:
    resposta = httpx.get(API_INVESTIMENTOS, timeout=15)
    resposta.raise_for_status()
    return resposta.json()


def montar_documentos(investimentos: list[dict]) -> list[Documento]:
    total_atual = sum(inv["valor_atual"] for inv in investimentos)
    return [documento_de_investimento(inv, total_atual) for inv in investimentos]


def responder_com_llm(pergunta: str, fontes: list[Documento]) -> str | None:
    chave = os.getenv("OPENAI_API_KEY")
    if not chave:
        return None
    contexto = "\n".join(f"[{doc.id}] {doc.texto}" for doc in fontes)
    instrucao = (
        "Responda em portugues, somente com base nos trechos abaixo. "
        "Cite o id da fonte entre colchetes. "
        "Se os trechos nao tiverem a resposta, diga que nao ha dado suficiente. "
        "Nunca invente numeros.\n\n"
        f"Trechos:\n{contexto}\n\nPergunta: {pergunta}"
    )
    resposta = httpx.post(
        "https://api.openai.com/v1/chat/completions",
        headers={"Authorization": f"Bearer {chave}"},
        json={
            "model": os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            "messages": [{"role": "user", "content": instrucao}],
            "temperature": 0,
        },
        timeout=30,
    )
    resposta.raise_for_status()
    return resposta.json()["choices"][0]["message"]["content"]


def responder_dos_dados(pergunta: str, fontes: list[Documento]) -> str:
    texto = pergunta.lower()
    if "concentra" in texto or "maior" in texto:
        principal = max(fontes, key=lambda doc: doc.valor_atual)
        return (
            f"O ativo que concentra a maior parte da carteira e "
            f"{principal.nome}, com R$ {principal.valor_atual:.2f}, "
            f"cerca de {principal.participacao:.2f}% do valor atual [{principal.id}]."
        )
    trechos = " ".join(f"{doc.texto} [{doc.id}]" for doc in fontes)
    return f"Com base nos registros recuperados: {trechos}"


@app.post("/perguntar")
def perguntar(entrada: Pergunta) -> dict:
    investimentos = buscar_investimentos()
    if not investimentos:
        return {
            "resposta": "Nao ha dados suficientes: a API de investimentos esta vazia.",
            "fontes": [],
        }
    documentos = montar_documentos(investimentos)
    encontrados = IndiceVetorial(documentos).buscar(entrada.pergunta)
    if not encontrados:
        return {
            "resposta": "Nao ha dados suficientes nos registros para essa pergunta.",
            "fontes": [],
        }
    fontes = [doc for doc, _score in encontrados]
    resposta = responder_com_llm(entrada.pergunta, fontes)
    if resposta is None:
        resposta = responder_dos_dados(entrada.pergunta, fontes)
    return {
        "resposta": resposta,
        "fontes": [
            {"id": doc.id, "nome": doc.nome, "texto": doc.texto} for doc in fontes
        ],
    }
