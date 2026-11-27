# Declaração de Uso de IA

* **Ferramentas utilizadas:** Google Gemini.
* **Partes em que a IA foi usada:** Estruturação do projeto em FastAPI, modelagem relacional em 3FN e justificativa das anomalias, desenho do modelo de leitura desnormalizado no Neo4j com deduplicação via `MERGE`, e implementação de autenticação JWT, hash de senha e tratamento de erros.
* **Métricas de validação antes de aceitar as sugestões:**
  * **Métrica quantitativa:** 100% das rotas testadas no Swagger/cliente HTTP, com retorno `401` em 100% das requisições sem token nas rotas protegidas e 0 duplicações de nós/relacionamentos no Neo4j após executar `POST /escrita/sincronizar` 2 vezes seguidas.
  * **Justificativa qualitativa:** Verificação manual das queries parametrizadas (`:param` no SQLAlchemy e `$param` no Neo4j), conferência de que segredos ficam apenas no `.env` e validação da separação de dependências funcionais na 3FN.

# Autoavaliação de Entendimento, Domínio e Tempo Gasto

| Parte | Nota (1–5) | Justificativa | Tempo aproximado |
| :--- | :---: | :--- | :---: |
| Modelagem do banco de escrita (até 3FN) | 5 | Entendo a transição da tabela achatada até 3FN e sei explicar as anomalias de inserção, atualização e remoção em cada etapa. | 25 min |
| Banco de leitura desnormalizado + deduplicação | 4 | Compreendo o modelo em grafo com dados desnormalizados e como `MERGE` com constraints impede registros duplicados. | 25 min |
| Serviço de integração | 4 | Sei explicar a leitura dos dados no PostgreSQL e a atualização idempotente no Neo4j. | 20 min |
| Autenticação (login/token) | 4 | Domino a geração/validação de JWT via `HTTPBearer` e a exigência de token retornando `401` quando ausente ou inválido. | 20 min |
| Segurança (`.env`, hash, queries parametrizadas) | 5 | Aplico variáveis de ambiente, hash de senha com salt e parâmetros nomeados em todas as consultas. | 15 min |

* **Tempo total aproximado:** ~1h 45min.