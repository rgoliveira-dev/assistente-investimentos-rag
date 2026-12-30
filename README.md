# Assistente de Investimentos com RAG

Assistente que responde perguntas sobre a carteira registrada na API de investimentos, citando as fontes usadas em cada resposta.

## Como funciona

1. Ingestão: o serviço lê os investimentos da API Relatório de Investimentos.
2. Documentos: cada registro vira um texto curto com nome, tipo, valores, lucro e participação na carteira.
3. Busca vetorial: os documentos são indexados localmente com TF-IDF e similaridade de cosseno, e a pergunta recupera os trechos mais parecidos.
4. Resposta fundamentada: com a chave da OpenAI no ambiente, o LLM responde somente com base nos trechos recuperados e cita o id da fonte. Sem chave, a resposta é montada direto dos dados recuperados. Sem dado suficiente, o assistente diz isso em vez de inventar número.
5. Interface: endpoint FastAPI POST /perguntar, devolvendo resposta e fontes.

## Exemplo real

Pergunta: Qual ativo concentra a maior parte da carteira?

Resposta: O ativo que concentra a maior parte da carteira e Tesouro Selic 2029 (exemplo), com R$ 4350.00, cerca de 40.84% do valor atual [14].

Os registros de exemplo são fictícios e recriáveis pelo seed.py quando a API está vazia. A carteira real nunca entra, porque o banco da API é público e compartilhado.

## Como rodar

    uv sync
    uv run python seed.py
    uv run uvicorn app:app --port 8001
    uv run pytest -q

A chave do LLM fica só em variável de ambiente OPENAI_API_KEY, fora do código e fora do Git.

## Decisões

- Índice vetorial leve e local, sem serviço externo, para a primeira versão provar o fluxo inteiro com custo zero.
- Seed fictício e idempotente para reprodutibilidade, porque qualquer pessoa pode apagar os dados da API pública.
- Teste automático da pergunta conhecida, conferindo resposta, percentual e fonte citada.
