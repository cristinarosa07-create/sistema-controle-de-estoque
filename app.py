import csv
from pathlib import Path
from database import (
    BASE_DIR,
    cadastrar_produto,
    conectar,
    inicializar_banco,
    listar_alertas_baixo_estoque,
    registrar_movimentacao,
)


def exportar_csv() -> Path:
    destino = BASE_DIR / "relatorio_estoque.csv"
    with conectar() as conn:
        linhas = conn.execute(
            """
            SELECT sku, nome, categoria, quantidade, estoque_minimo, preco_unitario
            FROM produtos
            ORDER BY nome ASC
            """
        ).fetchall()

    with destino.open("w", newline="", encoding="utf-8") as arquivo:
        writer = csv.writer(arquivo)
        writer.writerow(["sku", "nome", "categoria", "quantidade", "estoque_minimo", "preco_unitario"])
        for linha in linhas:
            writer.writerow(list(linha))
    return destino


def menu() -> None:
    inicializar_banco()
    while True:
        print("\n=== CONTROLE DE ESTOQUE (PYTHON + SQL) ===")
        print("1. Cadastrar produto")
        print("2. Registrar entrada/saída")
        print("3. Ver alertas de estoque baixo")
        print("4. Exportar CSV")
        print("0. Sair")
        opcao = input("Escolha: ").strip()

        try:
            if opcao == "1":
                cadastrar_produto(
                    sku=input("SKU: "),
                    nome=input("Nome: "),
                    categoria=input("Categoria: "),
                    estoque_minimo=int(input("Estoque mínimo: ")),
                    preco_unitario=float(input("Preço unitário: ")),
                )
                print("Produto cadastrado.")
            elif opcao == "2":
                registrar_movimentacao(
                    sku=input("SKU: "),
                    tipo=input("Tipo (ENTRADA/SAIDA): "),
                    quantidade=int(input("Quantidade: ")),
                    observacao=input("Observação (opcional): "),
                )
                print("Movimentação registrada.")
            elif opcao == "3":
                alertas = listar_alertas_baixo_estoque()
                if not alertas:
                    print("Nenhum produto em alerta.")
                for item in alertas:
                    print(f"- {item['sku']} | {item['nome']}: {item['quantidade']} (mín: {item['estoque_minimo']})")
            elif opcao == "4":
                caminho = exportar_csv()
                print(f"Exportado para: {caminho.name}")
            elif opcao == "0":
                break
            else:
                print("Opção inválida.")
        except Exception as erro:
            print(f"Erro: {erro}")


if __name__ == "__main__":
    menu()