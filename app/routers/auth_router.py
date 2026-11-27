from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.db_postgres import get_pg
from app.schemas import UsuarioRegistro, LoginInput
from app.auth import gerar_hash_senha, verificar_senha, gerar_token

router = APIRouter(tags=["Autenticação"])


@router.post("/registrar", status_code=status.HTTP_201_CREATED)
def registrar(dados: UsuarioRegistro, pg: Session = Depends(get_pg)):
    existente = pg.execute(
        text("SELECT id FROM usuarios WHERE email = :email"),
        {"email": dados.email},
    ).fetchone()
    if existente:
        raise HTTPException(status_code=400, detail="E-mail já cadastrado.")

    pg.execute(
        text("""
            INSERT INTO usuarios (nome, email, senha_hash)
            VALUES (:nome, :email, :senha_hash)
        """),
        {
            "nome": dados.nome,
            "email": dados.email,
            "senha_hash": gerar_hash_senha(dados.senha),
        },
    )
    pg.commit()
    return {"mensagem": "Usuário registrado com sucesso."}


@router.post("/login")
def login(dados: LoginInput, pg: Session = Depends(get_pg)):
    usuario = pg.execute(
        text("SELECT email, senha_hash FROM usuarios WHERE email = :email"),
        {"email": dados.email},
    ).fetchone()

    if not usuario or not verificar_senha(dados.senha, usuario.senha_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciais inválidas.",
        )

    token = gerar_token(usuario.email)
    return {"access_token": token, "token_type": "bearer"}