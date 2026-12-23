from pathlib import Path
import sqlite3

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "estoque.db"
SCHEMA_PATH = BASE_DIR / "schema.sql"


def conectar() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def inicializar_banco() -> None:
    with conectar() as conn:
        if SCHEMA_PATH.exists():
            conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS produtos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sku TEXT NOT NULL UNIQUE,
                nome TEXT NOT NULL,
                categoria TEXT NOT NULL,
                quantidade INTEGER NOT NULL DEFAULT 0,
                estoque_minimo INTEGER NOT NULL DEFAULT 0,
                preco_unitario REAL NOT NULL DEFAULT 0.0
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS movimentacoes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sku TEXT NOT NULL,
                tipo TEXT NOT NULL,
                quantidade INTEGER NOT NULL,
                observacao TEXT DEFAULT '',
                data_hora TEXT DEFAULT CURRENT_TIMESTAMP
            )
            """
        )


def cadastrar_produto(
    sku: str,
    nome: str,
    categoria: str,
    quantidade: int,
    estoque_minimo: int,
    preco_unitario: float,
) -> None:
    with conectar() as conn:
        conn.execute(
            """
            INSERT INTO produtos (sku, nome, categoria, quantidade, estoque_minimo, preco_unitario)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                sku.strip().upper(),
                nome.strip(),
                categoria.strip(),
                quantidade,
                estoque_minimo,
                preco_unitario,
            ),
        )

def editar_produto(
    sku: str,
    categoria: str,
    quantidade: int,
    estoque_minimo: int,
    preco_unitario: float,
) -> None:
    with conectar() as conn:
        conn.execute(
            """
            UPDATE produtos
            SET categoria = ?, quantidade = ?, estoque_minimo = ?, preco_unitario = ?
            WHERE sku = ?
            """,
            (
                categoria.strip(),
                quantidade,
                estoque_minimo,
                preco_unitario,
                sku.strip().upper(),
            ),
        )

def registrar_movimentacao(
    sku: str,
    tipo: str,
    quantidade: int,
    observacao: str = "",
) -> None:
    sku_limpo = sku.strip().upper()
    tipo_limpo = tipo.strip().upper()

    with conectar() as conn:
        if tipo_limpo == "ENTRADA":
            conn.execute(
                "UPDATE produtos SET quantidade = quantidade + ? WHERE sku = ?",
                (quantidade, sku_limpo),
            )
        elif tipo_limpo == "SAIDA":
            conn.execute(
                "UPDATE produtos SET quantidade = MAX(0, quantidade - ?) WHERE sku = ?",
                (quantidade, sku_limpo),
            )
        conn.execute(
            """
            INSERT INTO movimentacoes (sku, tipo, quantidade, observacao)
            VALUES (?, ?, ?, ?)
            """,
            (sku_limpo, tipo_limpo, quantidade, observacao.strip()),
        ) 