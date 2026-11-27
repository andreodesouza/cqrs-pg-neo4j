from sqlalchemy import text
from sqlalchemy.orm import Session
from neo4j import Session as Neo4jSession


def sincronizar_livraria(pg: Session, neo: Neo4jSession) -> dict:
    clientes = pg.execute(
        text("""
            SELECT c.id, c.nome, c.email, c.cep, l.cidade, l.estado
            FROM clientes c
            JOIN localidades l ON l.cep = c.cep
        """)
    ).fetchall()

    for c in clientes:
        neo.run(
            """
            MERGE (cli:Cliente {pg_id: $pg_id})
            SET cli.nome = $nome,
                cli.email = $email,
                cli.cep = $cep,
                cli.cidade = $cidade,
                cli.estado = $estado
            """,
            pg_id=c.id,
            nome=c.nome,
            email=c.email,
            cep=c.cep,
            cidade=c.cidade,
            estado=c.estado,
        )

    livros = pg.execute(
        text("""
            SELECT lv.id, lv.titulo, lv.autor, lv.preco_atual,
                   ed.nome AS editora, ed.pais AS pais_editora
            FROM livros lv
            JOIN editoras ed ON ed.id = lv.editora_id
        """)
    ).fetchall()

    for lv in livros:
        neo.run(
            """
            MERGE (liv:Livro {pg_id: $pg_id})
            SET liv.titulo = $titulo,
                liv.autor = $autor,
                liv.preco_atual = $preco_atual,
                liv.editora = $editora,
                liv.pais_editora = $pais_editora
            """,
            pg_id=lv.id,
            titulo=lv.titulo,
            autor=lv.autor,
            preco_atual=float(lv.preco_atual),
            editora=lv.editora,
            pais_editora=lv.pais_editora,
        )

    pedidos = pg.execute(
        text("""
            SELECT p.id, p.cliente_id, p.status, p.criado_em::text AS criado_em,
                   COALESCE(SUM(ip.quantidade * ip.preco_unitario), 0) AS valor_total,
                   COALESCE(SUM(ip.quantidade), 0) AS total_livros
            FROM pedidos p
            LEFT JOIN itens_pedido ip ON ip.pedido_id = p.id
            GROUP BY p.id, p.cliente_id, p.status, p.criado_em
        """)
    ).fetchall()

    for p in pedidos:
        neo.run(
            """
            MATCH (cli:Cliente {pg_id: $cliente_id})
            MERGE (ped:Pedido {pg_id: $pg_id})
            SET ped.status = $status,
                ped.criado_em = $criado_em,
                ped.valor_total = $valor_total,
                ped.total_livros = $total_livros
            MERGE (cli)-[:FEZ_PEDIDO]->(ped)
            """,
            cliente_id=p.cliente_id,
            pg_id=p.id,
            status=p.status,
            criado_em=p.criado_em,
            valor_total=float(p.valor_total),
            total_livros=int(p.total_livros),
        )

    itens = pg.execute(
        text("""
            SELECT pedido_id, livro_id, quantidade, preco_unitario
            FROM itens_pedido
        """)
    ).fetchall()

    for item in itens:
        neo.run(
            """
            MATCH (ped:Pedido {pg_id: $pedido_id})
            MATCH (liv:Livro {pg_id: $livro_id})
            MERGE (ped)-[rel:INCLUI]->(liv)
            SET rel.quantidade = $quantidade,
                rel.preco_unitario = $preco_unitario,
                rel.subtotal = $subtotal
            """,
            pedido_id=item.pedido_id,
            livro_id=item.livro_id,
            quantidade=item.quantidade,
            preco_unitario=float(item.preco_unitario),
            subtotal=float(item.quantidade * item.preco_unitario),
        )

    return {
        "clientes": len(clientes),
        "livros": len(livros),
        "pedidos": len(pedidos),
        "itens": len(itens),
    }