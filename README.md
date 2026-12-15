# &#x20;SeboLiterário

API REST desenvolvida para gerenciar um sebo de livros usados, permitindo o cadastro, a consulta, a atualização e a exclusão de livros, o cadastro de clientes e o registro de vendas.

Tecnologias utilizadas

- Python
- FastAPI
- SQLAlchemy
- Pydantic
- PostgreSQL
- Uvicorn
- DBeaver
- Postman

## &#x20;Como executar

1. Crie o banco de dados `seboliterario` no PostgreSQL.
2. Crie e ative o ambiente virtual.
3. Instale as dependências com `pip install -r requirements.txt`.
4. Configure o arquivo `.env` com as credenciais do banco de dados.
5. Execute `python -m uvicorn app.main:app --reload`.

A documentação da API está disponível em:
[http://localhost:8000/docs](http://localhost:8000/docs)

## &#x20;Endpoints

| Método | Rota            | Descrição                   |
| ------ | --------------- | --------------------------- |
| POST   | /books          | Cadastrar livro             |
| GET    | /books          | Listar livros               |
| GET    | /books/{id}     | Consultar livro             |
| PUT    | /books/update   | Atualizar livro pelo título |
| DELETE | /books/{id}     | Excluir livro               |
| POST   | /customers      | Cadastrar cliente           |
| GET    | /customers      | Listar clientes             |
| GET    | /customers/{id} | Consultar cliente           |
| POST   | /books/sell     | Registrar venda             |

## &#x20;Regras de negócio

- Todo livro é cadastrado com status `available`.
- Cada exemplar pode ser vendido apenas uma vez.
- A venda é realizada informando o título do livro e o nome do cliente.
- Após a venda, o status do livro é alterado para `sold`.
- A atualização é realizada pelo título do livro, preservando seu status e comprador.
- A API possui validação de dados e tratamento de erros HTTP.

## Objetivo

Projeto desenvolvido para aplicar conhecimentos de desenvolvimento backend, APIs REST, integração com banco de dados, relacionamento entre tabelas e implementação de regras de negócio.

