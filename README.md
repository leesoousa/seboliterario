# SeboLiterário

API REST para um sebo de livros usados. Permite cadastrar e consultar clientes, gerenciar exemplares do acervo e registrar vendas, impedindo que o mesmo exemplar seja vendido duas vezes.

## Tecnologias

Python 3.11+, FastAPI, Uvicorn, Pydantic v2, SQLAlchemy 2, PostgreSQL, psycopg2-binary e python-dotenv. DBeaver para administrar e conferir o banco, Postman para demonstrar a API e Git/GitHub para versionamento.

## Estrutura

```text
seboliterario/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   └── routes/
│       ├── __init__.py
│       ├── books.py
│       └── customers.py
├── tests/
│   └── test_api.py
├── .env.example
├── .gitignore
├── requirements.txt
├── requirements-dev.txt
├── seboliterario.postman_collection.json
├── DEMO.md
└── README.md
```

- `main.py`: configura a API, cria as tabelas ao iniciar e registra as rotas.
- `database.py`: lê a configuração, estabelece a conexão e fornece sessões.
- `models.py`: define as duas tabelas e o relacionamento 1:N.
- `schemas.py`: valida entradas e serializa respostas.
- `routes/`: implementa o CRUD de livros, o cadastro e as consultas de clientes e a venda.

## Como executar (Windows / PowerShell)

### 1. Criar o banco

Instale e inicie o servidor PostgreSQL caso ainda não esteja instalado. O DBeaver é um cliente de administração e não substitui o servidor.

No DBeaver, conecte-se ao PostgreSQL (host `localhost`, porta `5432`, banco inicial `postgres`, usuário e senha definidos na instalação). Abra um editor SQL nessa conexão e execute em modo autocommit:

```sql
CREATE DATABASE seboliterario;
```

Execute uma única vez. Se o banco já existir, apenas conecte-se a ele. Abra uma conexão para o banco `seboliterario`.

### 2. Abrir o projeto e instalar as dependências

Extraia o ZIP e abra a pasta `seboliterario` no VS Code. No terminal, dentro dessa pasta:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Se o PowerShell bloquear a ativação, use diretamente o executável do ambiente virtual, sem precisar alterar a política do sistema:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

No Linux/macOS, a ativação é `source .venv/bin/activate`.

### 3. Configurar o `.env`

```powershell
Copy-Item .env.example .env
```

Abra o arquivo `.env` e troque `SUA_SENHA` pela senha do seu PostgreSQL; ajuste o usuário se não for `postgres`.

```dotenv
DATABASE_URL=postgresql://postgres:SUA_SENHA@localhost:5432/seboliterario
```

Se a senha tiver caracteres reservados de URL (como `@`, `#`, `/` ou `%`), codifique esses caracteres na URL. Não publique o `.env`: ele está no `.gitignore`. O arquivo `.env.example` contém apenas um marcador, não uma credencial real.

### 4. Iniciar a API

```powershell
uvicorn app.main:app --reload
```

Ou, caso não tenha ativado o ambiente:

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

- API: http://localhost:8000
- Swagger: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

Ao iniciar, a API cria as tabelas automaticamente. Atualize a árvore de tabelas no DBeaver, em `Schemas > public > Tables`, e verifique `books` e `customers`.

A rota auxiliar `GET /` confirma que o servidor está funcionando, com `{"message": "SeboLiterário no ar"}`. Ela não é contada entre as nove rotas de negócio.

## Modelo de dados

| Tabela | Campos |
| --- | --- |
| `customers` | `id` (PK), `name`, `email` |
| `books` | `id` (PK), `title`, `author`, `price`, `status`, `customer_id` (FK, aceita nulo) |

```mermaid
erDiagram
    CUSTOMERS o|--o{ BOOKS : compra
    CUSTOMERS {
        int id PK
        string name
        string email
    }
    BOOKS {
        int id PK
        string title
        string author
        float price
        string status
        int customer_id FK
    }
```

Cada registro de `books` representa um exemplar físico. Um cliente pode adquirir vários exemplares; cada livro tem zero ou um comprador. O preço é `Float`, como no modelo do escopo.

## Contrato da API: nove endpoints

| Método | Rota | Descrição | Sucesso | Erros previstos |
| --- | --- | --- | --- | --- |
| POST | `/books` | Cadastrar livro | 201 | 422 |
| GET | `/books` | Listar livros | 200 | — |
| GET | `/books/{id}` | Consultar livro | 200 | 404, 422 |
| PUT | `/books/{id}` | Editar título, autor e preço | 200 | 404, 422 |
| DELETE | `/books/{id}` | Excluir livro | 204 | 404, 422 |
| POST | `/customers` | Cadastrar cliente | 201 | 422 |
| GET | `/customers` | Listar clientes | 200 | — |
| GET | `/customers/{id}` | Consultar cliente | 200 | 404, 422 |
| POST | `/books/{id}/sell` | Vender um livro | 200 | 404, 409, 422 |

Os parâmetros `{id}` aparecem como `book_id` ou `customer_id` no código e no Swagger. A URL concreta é a mesma (por exemplo, `/books/1`). Listagens vazias retornam `[]` com 200; exclusões bem-sucedidas retornam 204 sem corpo.

### Exemplo de uso

`POST /books`

```json
{"title":"Dom Casmurro","author":"Machado de Assis","price":25.90}
```

`POST /customers`

```json
{"name":"Carlos Silva","email":"carlos@email.com"}
```

`POST /books/1/sell` (use os IDs reais retornados nos cadastros)

```json
{"customer_id":1}
```

Exemplo de resposta da venda, em um banco inicialmente vazio:

```json
{
  "id": 1,
  "title": "Dom Casmurro",
  "author": "Machado de Assis",
  "price": 25.9,
  "status": "sold",
  "customer_id": 1
}
```

## Regras de negócio e validações

1. Livro recém-criado recebe `available` e comprador nulo.
2. A atualização altera apenas título, autor e preço. A venda é a única rota que altera o status e o comprador de um livro existente.
3. A venda verifica, na ordem: existência do livro (404), existência do cliente (404) e disponibilidade (409). Se passar, associa o cliente ao livro e muda o status para `sold` na mesma transação.
4. É permitido excluir um livro vendido.
5. Título, autor, nome e email devem conter texto não vazio; preço deve ser positivo e finito; `customer_id` deve ser inteiro no JSON da venda. Entradas inválidas recebem 422 automaticamente pelo Pydantic/FastAPI.

Mensagens de negócio:

| HTTP | `detail` |
| --- | --- |
| 404 | Livro não encontrado |
| 404 | Cliente não encontrado |
| 409 | Este livro já foi vendido |

O erro 422 usa uma lista em `detail` com os campos e motivos da falha. A API também rejeita campos extras nos schemas de entrada, evitando alterações diretas de status e comprador. O email não é único e não tem validação de formato, conforme os requisitos obrigatórios. A consulta de venda usa `SELECT FOR UPDATE` no PostgreSQL para serializar tentativas concorrentes sobre o mesmo exemplar.

## Testar no Postman

1. Com o servidor em execução, abra o Postman e clique em **Import**.
2. Selecione `seboliterario.postman_collection.json`.
3. Confira a variável `base_url` (padrão `http://localhost:8000`).
4. Em um banco **de demonstração descartável**, vazio e com IDs reiniciados, execute a coleção completa pelo Runner, ou envie as requisições manualmente de 01 a 17. Os testes usam IDs fixos, como no escopo.
5. Confira as abas **Test Results** e **Body**. Cada requisição verifica o código HTTP e o resultado esperado.

A collection tem as quatro pastas pedidas: Livros, Clientes, Vendas e Erros. Os passos 16 e 17 estão juntos em Erros para que a exclusão e sua confirmação ocorram ao final, preservando a ordem do roteiro original.

Para repetir em um banco descartável, é possível reiniciar as tabelas pelo DBeaver. **Atenção: o comando abaixo apaga todos os livros e clientes desse banco. Não execute em banco com dados importantes.**

```sql
TRUNCATE TABLE books, customers RESTART IDENTITY;
```

| Passos | Resultado esperado |
| --- | --- |
| 01–02 | Cadastrar dois livros (201) |
| 03–05 | Listar, consultar e atualizar livros (200) |
| 06–08 | Cadastrar cliente (201), listar e consultar (200) |
| 09 | Vender livro (200) |
| 10 | Segunda venda do mesmo livro (409) |
| 11–14 | Livro ou cliente inexistente (404) |
| 15 | Livro inválido (422) |
| 16–17 | Excluir (204) e confirmar ausência (404) |

Para conferir a venda diretamente no DBeaver:

```sql
SELECT b.id, b.title, b.status, b.customer_id, c.name AS customer_name
FROM books b
LEFT JOIN customers c ON c.id = b.customer_id
ORDER BY b.id;
```

## Testes automatizados (extra)

```powershell
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

Os testes automatizados criam um SQLite temporário, separado do PostgreSQL, e abrangem as 17 requisições do roteiro, listagens vazias, validações, precedência dos erros, atualização e exclusão de livros vendidos. Não alteram o banco configurado no `.env`.

Na preparação do projeto, os 16 testes do pytest passaram (incluindo um teste que executa o roteiro completo de 17 requisições). A execução com PostgreSQL e o Runner do Postman deve ser confirmada localmente. SQLite não testa a semântica de bloqueios de linha do PostgreSQL.

## Publicar no GitHub

O ZIP inclui um repositório Git local com commits por etapa. Crie um repositório vazio no GitHub (sem README inicial) e, dentro da pasta extraída, confira `git status` e `git log --oneline`. Configure sua identidade Git para commits futuros, se necessário, e adicione a URL do seu repositório:

```powershell
git remote add origin https://github.com/SEU_USUARIO/seboliterario.git
git push -u origin main
```

Substitua `SEU_USUARIO` pelo seu usuário. Autentique-se pelo GitHub quando solicitado. Não foi criado nem publicado um repositório remoto nesta entrega.

## Demonstração

Veja [DEMO.md](DEMO.md) para o roteiro sugerido de apresentação de aproximadamente 10 minutos e o checklist final.
