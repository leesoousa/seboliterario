# Roteiro de demonstração — SeboLiterário

Duração sugerida: 10 minutos. Antes da apresentação, tenha PostgreSQL e DBeaver conectados, o `.env` configurado, o Postman com a collection importada e um banco de demonstração vazio. Não use um banco com informações importantes.

| Tempo | Ação | O que explicar |
| --- | --- | --- |
| 0–1 min | Apresentar o problema | A API organiza livros usados, clientes e vendas. Cada exemplar pode ter um único comprador. |
| 1–3 min | Mostrar a estrutura e o DBeaver | `database.py` conecta ao banco, `models.py` define as tabelas, `schemas.py` valida dados, `routes/` contém as operações e `main.py` integra tudo. Mostrar a chave estrangeira `books.customer_id`. |
| 3–4 min | Subir a API com `uvicorn app.main:app --reload` | Mostrar `GET /` ou o Swagger em `/docs`. |
| 4–6 min | Executar requisições 01–08 do Postman | Mostrar cadastros (201), buscas (200) e atualização de preço. |
| 6–7 min | Executar requisição 09 | Mostrar o livro mudando para `sold`, com `customer_id` preenchido, e atualizar a tabela no DBeaver. |
| 7–8 min | Executar 10–15 | Mostrar 409 ao repetir a venda, 404 para recursos inexistentes e 422 para entrada inválida. |
| 8–9 min | Abrir `sell_book` em `app/routes/books.py` | Explicar a ordem livro → cliente → disponibilidade, o bloqueio da linha e o commit da transação. |
| 9–10 min | Executar 16–17 e encerrar | Mostrar a exclusão 204 sem corpo, a confirmação 404 e o README no repositório. |

## Checklist para conferir antes de entregar

- [ ] PostgreSQL local iniciado e conectado no DBeaver.
- [ ] Tabelas `books` e `customers` criadas e chave estrangeira visível.
- [ ] Nove rotas de negócio testadas localmente e `GET /` funcionando.
- [ ] Códigos 200, 201, 204, 404, 409 e 422 verificados no Postman.
- [ ] Venda altera status e comprador; nova venda do mesmo exemplar falha.
- [ ] PUT mantém o status e comprador; DELETE permite apagar um livro vendido.
- [ ] Collection completa importada e executada na ordem.
- [ ] `.env` ignorado pelo Git e `.env.example` versionado.
- [ ] README conferido e commits presentes.
- [ ] Repositório publicado no GitHub e link pronto para envio.
- [ ] Demonstração ensaiada.

Os itens do checklist devem ser conferidos na máquina da apresentação; não são alegações de que o PostgreSQL, o DBeaver ou o Postman já foram executados nela.
