# Assistente de Investimentos com RAG

Assistente que responde perguntas sobre a carteira registrada na API de investimentos, buscando os dados reais antes de responder e citando a fonte de cada resposta.

## O problema

Um modelo de linguagem sozinho não conhece os dados da carteira. Sem acesso aos registros reais, ele responde de memória e pode inventar números. Este projeto resolve isso com RAG: antes de responder, o sistema busca os registros relevantes da carteira e entrega esses trechos como contexto para o modelo, que responde só com base neles e cita quais registros usou. Se não houver dado suficiente, a resposta é dizer isso, nunca inventar.

## Arquitetura

1. Fonte de dados: a API Relatório de Investimentos, já publicada e dockerizada, em https://api-relatorio-investimentos.vercel.app
2. Ingestão: um script lê os investimentos da API e transforma cada registro em um documento de texto curto e legível.
3. Busca: os documentos viram vetores em um banco vetorial leve e local, e a pergunta do usuário busca os documentos mais parecidos.
4. Resposta: o LLM recebe a pergunta mais os documentos encontrados e responde só com base neles, citando as fontes.
5. Interface: endpoint FastAPI POST /perguntar, recebendo a pergunta e devolvendo resposta e fontes.

## Perguntas que o assistente precisa responder bem

1. Qual ativo concentra a maior parte da carteira?
2. Quanto rendeu cada posição no período registrado?
3. Quais investimentos vencem nos próximos 90 dias?
4. O que mudou na carteira desde o mês passado?

## Decisões

1. Reaproveitar a API existente como fonte, sem base paralela.
2. Chave de API do LLM fora do código, em variável de ambiente, com .env fora do Git desde o primeiro commit.
3. Teste mínimo: uma pergunta conhecida com resposta conhecida, conferida de forma automática.

## Estado atual

Desenho fechado em 22/12/2026. Próximo passo: ingestão, busca e resposta funcionando de ponta a ponta com poucos registros.
