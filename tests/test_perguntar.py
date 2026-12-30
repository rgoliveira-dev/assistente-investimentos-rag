from fastapi.testclient import TestClient

import app

EXEMPLOS = [
    {"id": 1, "nome": "Tesouro Selic 2029 (exemplo)", "tipo": "renda_fixa", "valor_aquisicao": 4000, "valor_atual": 4350},
    {"id": 2, "nome": "FII Logística Exemplo", "tipo": "fii", "valor_aquisicao": 2500, "valor_atual": 2625},
    {"id": 3, "nome": "FII Papel Exemplo", "tipo": "fii", "valor_aquisicao": 1500, "valor_atual": 1440},
    {"id": 4, "nome": "Ação Banco Exemplo", "tipo": "acao", "valor_aquisicao": 1200, "valor_atual": 1380},
    {"id": 5, "nome": "CDB Exemplo", "tipo": "renda_fixa", "valor_aquisicao": 800, "valor_atual": 856},
]


def test_pergunta_conhecida_cita_a_fonte(monkeypatch):
    monkeypatch.setattr(app, "buscar_investimentos", lambda: EXEMPLOS)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    cliente = TestClient(app.app)
    resposta = cliente.post(
        "/perguntar",
        json={"pergunta": "Qual ativo concentra a maior parte da carteira?"},
    )
    assert resposta.status_code == 200
    dados = resposta.json()
    assert "Tesouro Selic 2029 (exemplo)" in dados["resposta"]
    assert "40.84%" in dados["resposta"]
    assert any(fonte["id"] == 1 for fonte in dados["fontes"])
