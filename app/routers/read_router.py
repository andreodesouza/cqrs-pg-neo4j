from fastapi import APIRouter, Depends, HTTPException
from neo4j import Session as Neo4jSession
from app.db_neo4j import get_neo4j
from app.auth import exigir_usuario_autenticado

router = APIRouter(prefix="/leitura", tags=["Leitura (Neo4j)"])


@router.get("/clientes/{cliente_id}/resumo")
def resumo_cliente(cliente_id: int, neo: Neo4jSession = Depends(get_neo4j)):
    registro = neo.run(
        """
        MATCH (c:Cliente {pg_id: $cliente_id})
        OPTIONAL MATCH (c)-[:FEZ_PEDIDO]->(p:Pedido)-[r:INCLUI]->(l:Livro)
        WITH c, p, collect({
            livro_id: l.pg_id,
            titulo: l.titulo,
            editora: l.editora,
            quantidade: r.quantidade,
            preco_unitario: r.preco_unitario,
            subtotal: r.subtotal
        }) AS livros
        RETURN c { .pg_id, .nome, .email, .cep, .cidade, .estado } AS cliente,
               collect(
                   CASE WHEN p IS NULL THEN NULL ELSE {
                       pedido_id: p.pg_id,
                       status: p.status,
                       criado_em: p.criado_em,
                       valor_total: p.valor_total,
                       total_livros: p.total_livros,
                       livros: livros
                   } END
               ) AS pedidos
        """,
        cliente_id=cliente_id,
    ).single()

    if not registro or not registro["cliente"]:
        raise HTTPException(status_code=404, detail="Cliente não encontrado.")

    return {
        "cliente": registro["cliente"],
        "pedidos": [p for p in registro["pedidos"] if p is not None],
    }


@router.get("/relatorios/vendas-por-editora")
def relatorio_vendas_por_editora(
    neo: Neo4jSession = Depends(get_neo4j),
    _: str = Depends(exigir_usuario_autenticado),
):
    registros = neo.run(
        """
        MATCH (:Pedido)-[r:INCLUI]->(l:Livro)
        RETURN l.editora AS editora,
               l.pais_editora AS pais,
               SUM(r.quantidade) AS exemplares_vendidos,
               ROUND(SUM(r.subtotal), 2) AS receita_total
        ORDER BY receita_total DESC
        """
    )
    return [dict(r) for r in registros]