def test_criar_e_listar_produtos(client):
    payload = {
        "nome": "Camiseta ERP Universitario",
        "sku": "CAM-001",
        "unidade": "un",
        "saldoAtual": 50,
        "estoqueMinimo": 10,
    }

    resp = client.post("/estoque/produtos/", json=payload)
    assert resp.status_code == 201, resp.text
    data = resp.json()

    assert data["sku"] == "CAM-001"
    assert data["saldoAtual"] == 50
    assert data["estoqueMinimo"] == 10
    assert "saldo_atual" not in data
    assert "estoque_minimo" not in data

    resp = client.get("/estoque/produtos/")
    assert resp.status_code == 200, resp.text
    produtos = resp.json()
    assert len(produtos) == 1
    assert produtos[0]["sku"] == "CAM-001"


def test_nao_permite_sku_duplicado(client):
    payload = {
        "nome": "Camiseta",
        "sku": "CAM-001",
        "saldoAtual": 1,
        "estoqueMinimo": 0,
    }
    resp1 = client.post("/estoque/produtos/", json=payload)
    assert resp1.status_code == 201, resp1.text

    resp2 = client.post("/estoque/produtos/", json=payload)
    assert resp2.status_code == 400, resp2.text


def test_filtra_por_sku_e_exclui_produto_sem_movimentacao(client):
    p1 = client.post(
        "/estoque/produtos/",
        json={"nome": "P1", "sku": "SKU-1", "saldoAtual": 1, "estoqueMinimo": 0},
    ).json()
    client.post(
        "/estoque/produtos/",
        json={"nome": "P2", "sku": "SKU-2", "saldoAtual": 2, "estoqueMinimo": 0},
    )

    resp = client.get("/estoque/produtos/?sku=SKU-2")
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert len(data) == 1
    assert data[0]["sku"] == "SKU-2"

    resp = client.delete(f"/estoque/produtos/{p1['id']}")
    assert resp.status_code == 204, resp.text

    resp = client.get("/estoque/produtos/")
    assert resp.status_code == 200, resp.text
    produtos = resp.json()
    assert len(produtos) == 1
    assert produtos[0]["sku"] == "SKU-2"

    resp = client.get(f"/estoque/produtos/{p1['id']}")
    assert resp.status_code == 404, resp.text
    assert resp.json() == {"detail": "Produto nao encontrado", "code": "NOT_FOUND"}


def test_lista_produtos_com_paginacao(client):
    for indice in range(3):
        client.post(
            "/estoque/produtos/",
            json={
                "nome": f"Produto {indice}",
                "sku": f"PAGE-{indice}",
                "saldoAtual": indice,
                "estoqueMinimo": 0,
            },
        )

    resp = client.get("/estoque/produtos/?page=2&size=2")
    assert resp.status_code == 200, resp.text
    assert len(resp.json()) == 1


def test_erro_de_validacao_tem_formato_padrao(client):
    resp = client.get("/estoque/produtos/?page=0")
    assert resp.status_code == 422, resp.text
    assert resp.json() == {"detail": "Dados invalidos", "code": "VALIDATION_ERROR"}


def test_rota_inexistente_tem_formato_padrao(client):
    resp = client.get("/nao-existe")
    assert resp.status_code == 404, resp.text
    assert resp.json() == {"detail": "Not Found", "code": "NOT_FOUND"}


def test_normalize_database_url_com_senha_com_arroba():
    from app.core.database import normalize_database_url

    raw = "postgresql://postgres:Banco@erp2026@db.pwjpaubkkrqjadciubeh.supabase.co:5432/postgres"
    normalized = normalize_database_url(raw)
    assert "postgres:Banco%40erp2026@" in normalized
    assert "sslmode=require" in normalized
