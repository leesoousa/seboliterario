import importlib

import pytest
from fastapi.testclient import TestClient


@pytest.fixture(scope="module")
def api_modules(tmp_path_factory):
    # Isola os testes do banco PostgreSQL real e de qualquer .env local.
    database_path = tmp_path_factory.mktemp("database") / "test.db"
    with pytest.MonkeyPatch.context() as patch:
        patch.setenv("DATABASE_URL", f"sqlite:///{database_path.as_posix()}")
        main = importlib.import_module("app.main")
        database = importlib.import_module("app.database")
        yield main, database
        database.engine.dispose()


@pytest.fixture
def client(api_modules):
    main, database = api_modules
    database.Base.metadata.drop_all(bind=database.engine)
    with TestClient(main.app) as test_client:
        yield test_client


BOOK = {"title": "Dom Casmurro", "author": "Machado de Assis", "price": 25.90}
BOOK2 = {"title": "Capitães da Areia", "author": "Jorge Amado", "price": 30.00}
CUSTOMER = {"name": "Carlos Silva", "email": "carlos@email.com"}


def test_root_and_empty_lists(client):
    assert client.get("/").json() == {"message": "SeboLiterário no ar"}
    for path in ["/books", "/customers"]:
        result = client.get(path)
        assert result.status_code == 200
        assert result.json() == []


def test_17_step_scope(client):
    def send(method, path, status, body=None):
        result = client.request(method, path, json=body) if body is not None else client.request(method, path)
        assert result.status_code == status, result.text
        return result

    assert send("POST", "/books", 201, BOOK).json() == {
        "id": 1, **BOOK, "status": "available", "customer_id": None
    }
    assert send("POST", "/books", 201, BOOK2).json()["id"] == 2
    assert len(send("GET", "/books", 200).json()) == 2
    assert send("GET", "/books/1", 200).json()["title"] == BOOK["title"]
    assert send("PUT", "/books/2", 200, {**BOOK2, "price": 27.5}).json()["price"] == 27.5
    assert send("POST", "/customers", 201, CUSTOMER).json() == {"id": 1, **CUSTOMER}
    assert send("GET", "/customers", 200).json() == [{"id": 1, **CUSTOMER}]
    assert send("GET", "/customers/1", 200).json() == {"id": 1, **CUSTOMER}
    assert send("POST", "/books/1/sell", 200, {"customer_id": 1}).json() == {
        "id": 1, **BOOK, "status": "sold", "customer_id": 1
    }
    assert send("POST", "/books/1/sell", 409, {"customer_id": 1}).json() == {"detail": "Este livro já foi vendido"}
    assert send("POST", "/books/999/sell", 404, {"customer_id": 1}).json() == {"detail": "Livro não encontrado"}
    assert send("POST", "/books/2/sell", 404, {"customer_id": 999}).json() == {"detail": "Cliente não encontrado"}
    assert send("GET", "/books/999", 404).json() == {"detail": "Livro não encontrado"}
    assert send("GET", "/customers/999", 404).json() == {"detail": "Cliente não encontrado"}
    assert len(send("POST", "/books", 422, {"title": "", "author": "", "price": -10}).json()["detail"]) == 3
    assert send("DELETE", "/books/2", 204).content == b""
    assert send("GET", "/books/2", 404).json() == {"detail": "Livro não encontrado"}


def test_sale_priority_update_and_delete_sold_book(client):
    book = client.post("/books", json=BOOK).json()
    customer = client.post("/customers", json=CUSTOMER).json()
    path = f"/books/{book['id']}"
    sale = path + "/sell"
    assert client.post("/books/999/sell", json={"customer_id": 999}).json() == {"detail": "Livro não encontrado"}
    assert client.post(sale, json={"customer_id": customer['id']}).status_code == 200
    invalid_customer = client.post(sale, json={"customer_id": 999})
    assert invalid_customer.status_code == 404
    assert invalid_customer.json() == {"detail": "Cliente não encontrado"}
    other = client.post("/customers", json={"name": "Ana", "email": "ana@example.com"}).json()
    assert client.post(sale, json={"customer_id": other['id']}).status_code == 409
    updated = client.put(path, json={**BOOK, "price": 40}).json()
    assert (updated["price"], updated["status"], updated["customer_id"]) == (40, "sold", customer['id'])
    assert client.get(path).json() == updated
    assert client.delete(path).status_code == 204
    assert client.get(path).status_code == 404
    assert client.get(f"/customers/{customer['id']}").status_code == 200


@pytest.mark.parametrize("body", [
    {}, {**BOOK, "price": 0}, {**BOOK, "title": "   "},
    {**BOOK, "status": "sold"}, {**BOOK, "customer_id": 1},
])
def test_book_validation(client, body):
    assert client.post("/books", json=body).status_code == 422


@pytest.mark.parametrize("body", [{}, {"name": "", "email": "a"}, {"name": "A", "email": " "}])
def test_customer_validation(client, body):
    assert client.post("/customers", json=body).status_code == 422


@pytest.mark.parametrize("body", [{}, {"customer_id": "abc"}, {"customer_id": 1.5}, {"customer_id": "1"}])
def test_sale_validation(client, body):
    assert client.post("/books/1/sell", json=body).status_code == 422


def test_update_delete_not_found_and_protected_fields(client):
    assert client.put("/books/999", json=BOOK).status_code == 404
    assert client.delete("/books/999").status_code == 404
    book = client.post("/books", json=BOOK).json()
    path = f"/books/{book['id']}"
    for field in [{"status": "sold"}, {"customer_id": 99}]:
        assert client.put(path, json={**BOOK, **field}).status_code == 422
    assert client.get(path).json() == book
