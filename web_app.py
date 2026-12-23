import csv
from io import StringIO

from flask import Flask, Response, redirect, render_template, request, url_for

from database import (
    BASE_DIR,
    cadastrar_produto,
    conectar,
    editar_produto,
    inicializar_banco,
    registrar_movimentacao,
)

app = Flask(__name__)
inicializar_banco()


@app.route("/")
def index():
    with conectar() as conn:
        produtos = conn.execute(
            """
            SELECT id, sku, nome, categoria, quantidade, estoque_minimo, preco_unitario
            FROM produtos
            ORDER BY nome ASC
            """
        ).fetchall()

    alertas = [p for p in produtos if p[4] <= p[5]]
    total_itens = sum(p[4] for p in produtos)
    valor_total = sum(p[4] * p[6] for p in produtos)

    return render_template(
        "index.html",
        produtos=produtos,
        alertas=alertas,
        total_itens=total_itens,
        valor_total=valor_total,
    )


@app.route("/cadastrar", methods=["POST"])
def rota_cadastrar():
    sku = request.form["sku"].strip().upper()
    nome = request.form["nome"].strip()
    categoria = request.form["categoria"].strip()
    quantidade = int(request.form["quantidade"])
    estoque_minimo = int(request.form["estoque_minimo"])
    preco_raw = (
        request.form["preco"]
        .replace("R$", "")
        .replace("$", "")
        .replace(",", ".")
        .strip()
    )
    preco = float(preco_raw)
    cadastrar_produto(sku, nome, categoria, quantidade, estoque_minimo, preco)
    return redirect(url_for("index"))


@app.route("/movimentar", methods=["POST"])
def rota_movimentar():
    sku = request.form["sku"].strip().upper()
    tipo = request.form["tipo"].strip().upper()
    quantidade = int(request.form["quantidade"])
    motivo = request.form.get("motivo", "").strip()
    registrar_movimentacao(sku, tipo, quantidade, motivo)
    return redirect(url_for("index"))

@app.route("/editar", methods=["POST"])
def rota_editar():
    sku = request.form["sku"].strip().upper()
    categoria = request.form["categoria"].strip()
    quantidade = int(request.form["quantidade"])
    estoque_minimo = int(request.form["estoque_minimo"])
    preco_raw = (
        request.form["preco"]
        .replace("R$", "")
        .replace("$", "")
        .replace(",", ".")
        .strip()
    )
    preco = float(preco_raw)
    editar_produto(sku, categoria, quantidade, estoque_minimo, preco)
    return redirect(url_for("index"))

@app.route("/exportar.csv")
def exportar_csv():
    with conectar() as conn:
        linhas = conn.execute(
            """
            SELECT sku, nome, categoria, quantidade, estoque_minimo, preco_unitario
            FROM produtos
            ORDER BY nome ASC
            """
        ).fetchall()

    buffer = StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["sku", "nome", "categoria", "quantidade", "estoque_minimo", "preco_unitario"])
    for linha in linhas:
        writer.writerow(linha)

    destino = BASE_DIR / "relatorio_estoque.csv"
    destino.write_text(buffer.getvalue(), encoding="utf-8")

    return Response(
        buffer.getvalue(),
        mimetype="text/csv; charset=utf-8",
        headers={"Content-Disposition": "attachment; filename=relatorio_estoque.csv"},
    )


if __name__ == "__main__":
    app.run(debug=True)