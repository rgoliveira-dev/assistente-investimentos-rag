import httpx

API = "https://api-relatorio-investimentos.vercel.app/investimentos"

EXEMPLOS = [
    {"nome": "Tesouro Selic 2029 (exemplo)", "tipo": "renda_fixa", "valor_aquisicao": 4000, "valor_atual": 4350},
    {"nome": "FII Logística Exemplo", "tipo": "fii", "valor_aquisicao": 2500, "valor_atual": 2625},
    {"nome": "FII Papel Exemplo", "tipo": "fii", "valor_aquisicao": 1500, "valor_atual": 1440},
    {"nome": "Ação Banco Exemplo", "tipo": "acao", "valor_aquisicao": 1200, "valor_atual": 1380},
    {"nome": "CDB Exemplo", "tipo": "renda_fixa", "valor_aquisicao": 800, "valor_atual": 856},
]


def main() -> None:
    existentes = httpx.get(API, timeout=15).json()
    if existentes:
        print(f"API ja tem {len(existentes)} registros. Seed nao aplicado.")
        return
    for exemplo in EXEMPLOS:
        resposta = httpx.post(API, json=exemplo, timeout=15)
        resposta.raise_for_status()
        print("criado:", exemplo["nome"])


if __name__ == "__main__":
    main()
