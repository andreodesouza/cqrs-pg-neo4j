from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import text
from sqlalchemy.orm import Session
from neo4j import Session as Neo4jSession
from app.db_postgres import get_pg
from app.db_neo4j import get_neo4j
from app.auth import exigir_usuario_autenticado
from app.schemas import ClienteInput, LivroInput, PedidoInput, StatusUpdateInput
from app.sync_service import sincronizar_livraria

router = APIRouter(prefix="/escrita", tags=["Escrita e Sincronização"])


@router.post("/clientes", status_code=status.HTTP_201_CREATED)
def criar_cliente(
    dados: ClienteInput,
    pg: Session = Depends(get_pg),
    neo: Neo4jSession = Depends(get_neo4j),
    _: str = Depends(exigir_usuario_autenticado),
):
    pg.execute(
        text("""
            INSERT INTO localidades (cep, cidade, estado)
            VALUES (:cep, :cidade, :estado)
            ON CONFLICT (cep) DO UPDATE
            SET cidade = EXCLUDED.cidade, estado = EXCLUDED.estado
        """),
        {"cep": dados.cep, "cidade": dados.cidade, "estado": dados.estado.upper()},
    )
    cliente = pg.execute(
        text("""
            INSERT INTO clientes (nome, email, cep)
            VALUES (:nome, :email, :cep)
            RETURNING id
        """),
        {"nome": dados.nome, "email": dados.email, "cep": dados.cep},
    ).fetchone()
    pg.commit()
    sincronizar_livraria(pg, neo)
    return {"cliente_id": cliente.id}


@router.post("/livros", status_code=status.HTTP_201_CREATED)
def criar_livro(
    dados: LivroInput,
    pg: Session = Depends(get_pg),
    neo: Neo4jSession = Depends(get_neo4j),
    _: str = Depends(exigir_usuario_autenticado),
):
    editora = pg.execute(
        text("""
            INSERT INTO editoras (nome, pais)
            VALUES (:nome, :pais)
            ON CONFLICT (nome) DO UPDATE SET pais = EXCLUDED.pais
            RETURNING id
        """),
        {"nome": dados.editora, "pais": dados.pais_editora},
    ).fetchone()

    livro = pg.execute(
        text("""
            INSERT INTO livros (titulo, autor, preco_atual, editora_id)
            VALUES (:titulo, :autor, :preco, :editora_id)
            RETURNING id
        """),
        {
            "titulo": dados.titulo,
            "autor": dados.autor,
            "preco": dados.preco_atual,
            "editora_id": editora.id,
        },
    ).fetchone()
    pg.commit()
    sincronizar_livraria(pg, neo)
    return {"livro_id": livro.id}


@router.post("/pedidos", status_code=status.HTTP_201_CREATED)
def criar_pedido(
    dados: PedidoInput,
    pg: Session = Depends(get_pg),
    neo: Neo4jSession = Depends(get_neo4j),
    _: str = Depends(exigir_usuario_autenticado),
):
    cliente = pg.execute(
        text("SELECT id FROM clientes WHERE id = :id"),
        {"id": dados.cliente_id},
    ).fetchone()
    if not cliente:
        raise HTTPException(status_code=404, detail="Cliente não encontrado.")

    pedido = pg.execute(
        text("""
            INSERT INTO pedidos (cliente_id, status)
            VALUES (:cliente_id, :status)
            RETURNING id
        """),
        {"cliente_id": dados.cliente_id, "status": dados.status.upper()},
    ).fetchone()

    for item in dados.itens:
        livro = pg.execute(
            text("SELECT preco_atual FROM livros WHERE id = :id"),
            {"id": item.livro_id},
        ).fetchone()
        if not livro:
            pg.rollback()
            raise HTTPException(status_code=404, detail="Livro não encontrado no pedido.")

        pg.execute(
            text("""
                INSERT INTO itens_pedido (pedido_id, livro_id, quantidade, preco_unitario)
                VALUES (:pedido_id, :livro_id, :quantidade, :preco_unitario)
            """),
            {
                "pedido_id": pedido.id,
                "livro_id": item.livro_id,
                "quantidade": item.quantidade,
                "preco_unitario": livro.preco_atual,
            },
        )

    pg.commit()
    sincronizar_livraria(pg, neo)
    return {"pedido_id": pedido.id}


@router.patch("/pedidos/{pedido_id}/status")
def atualizar_status_pedido(
    pedido_id: int,
    dados: StatusUpdateInput,
    pg: Session = Depends(get_pg),
    neo: Neo4jSession = Depends(get_neo4j),
    _: str = Depends(exigir_usuario_autenticado),
):
    atualizado = pg.execute(
        text("UPDATE pedidos SET status = :status WHERE id = :id RETURNING id"),
        {"status": dados.status.upper(), "id": pedido_id},
    ).fetchone()
    if not atualizado:
        raise HTTPException(status_code=404, detail="Pedido não encontrado.")

    pg.commit()
    sincronizar_livraria(pg, neo)
    return {"pedido_id": pedido_id, "status": dados.status.upper()}


@router.post("/sincronizar")
def sincronizar(
    pg: Session = Depends(get_pg),
    neo: Neo4jSession = Depends(get_neo4j),
    _: str = Depends(exigir_usuario_autenticado),
):
    resumo = sincronizar_livraria(pg, neo)
    return {"status": "ok", "sincronizado": resumo}