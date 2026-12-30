import math
import re
import unicodedata
from collections import Counter
from dataclasses import dataclass


@dataclass
class Documento:
    id: int
    texto: str
    nome: str
    valor_atual: float
    participacao: float


def documento_de_investimento(investimento: dict, total_atual: float) -> Documento:
    participacao = 0.0
    if total_atual > 0:
        participacao = investimento["valor_atual"] / total_atual * 100
    lucro = investimento["valor_atual"] - investimento["valor_aquisicao"]
    texto = (
        f"Ativo {investimento['nome']}, tipo {investimento['tipo']}. "
        f"Valor de aquisicao R$ {investimento['valor_aquisicao']:.2f}. "
        f"Valor atual R$ {investimento['valor_atual']:.2f}. "
        f"Lucro R$ {lucro:.2f}. "
        f"Participacao e concentracao na carteira de {participacao:.2f}%."
    )
    return Documento(
        id=investimento["id"],
        texto=texto,
        nome=investimento["nome"],
        valor_atual=investimento["valor_atual"],
        participacao=participacao,
    )


def tokenizar(texto: str) -> list[str]:
    normalizado = unicodedata.normalize("NFKD", texto.lower())
    sem_acento = "".join(c for c in normalizado if not unicodedata.combining(c))
    return re.findall(r"[a-z0-9]+", sem_acento)


class IndiceVetorial:
    """Indice vetorial leve e local, com TF-IDF e similaridade de cosseno."""

    def __init__(self, documentos: list[Documento]):
        self.documentos = documentos
        self.vetores = [Counter(tokenizar(doc.texto)) for doc in documentos]
        total = len(documentos)
        frequencia_documento: Counter = Counter()
        for vetor in self.vetores:
            frequencia_documento.update(vetor.keys())
        self.idf = {
            termo: math.log((total + 1) / (freq + 1)) + 1
            for termo, freq in frequencia_documento.items()
        }

    def _pesos(self, vetor: Counter) -> dict[str, float]:
        return {termo: qtd * self.idf.get(termo, 1.0) for termo, qtd in vetor.items()}

    @staticmethod
    def _cosseno(a: dict[str, float], b: dict[str, float]) -> float:
        termos = set(a) & set(b)
        numerador = sum(a[t] * b[t] for t in termos)
        norma_a = math.sqrt(sum(v * v for v in a.values()))
        norma_b = math.sqrt(sum(v * v for v in b.values()))
        if norma_a == 0 or norma_b == 0:
            return 0.0
        return numerador / (norma_a * norma_b)

    def buscar(self, pergunta: str, limite: int = 5) -> list[tuple[Documento, float]]:
        pesos_pergunta = self._pesos(Counter(tokenizar(pergunta)))
        resultados = [
            (doc, self._cosseno(pesos_pergunta, self._pesos(vetor)))
            for doc, vetor in zip(self.documentos, self.vetores)
        ]
        resultados.sort(key=lambda item: item[1], reverse=True)
        return [(doc, score) for doc, score in resultados[:limite] if score > 0]
