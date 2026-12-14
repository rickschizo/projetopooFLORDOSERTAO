"""Testa o modelo no terminal (sem janela).  Rodar:  python teste_modelo.py

Os arquivos de teste ficam numa pasta temporária: o catalogo.txt e o pedidos.txt de verdade não são mexidos.
"""

import os
import tempfile

from modelo.excecoes import (ItemDuplicadoError, ItemNaoEncontradoError, PedidoVazioError,
                             QuantidadeInvalidaError, TamanhoInvalidoError, ValorInvalidoError)
from modelo.floricultura import Floricultura
from modelo.item_flor import Arranjo, FlorAvulsa, ItemFlor, formatar_moeda
from modelo.pedido import Pedido

def itens():
    print("== Itens ==")
    try:
        ItemFlor("X", "Qualquer", 5)
    except TypeError:
        print("[TypeError] ItemFlor é abstrata e não pode ser criada")

    rosa = FlorAvulsa("F01", "Rosa vermelha", 6.0)
    arranjo = Arranjo("R01", "Arranjo do campo", 60.0, "M")
    print(rosa, "|", arranjo)
    print("Rosa x3 =", formatar_moeda(rosa.calcular_valor(3)), "(R$ 18,00) | Arranjo M x2 =",
          formatar_moeda(arranjo.calcular_valor(2)), "(R$ 160,00)")
    print("Linhas:", rosa.para_linha(), "|", arranjo.para_linha())

    try:
        rosa.set_preco(-3)
    except ValorInvalidoError as erro:
        print("[ValorInvalidoError] preço negativo:", erro)
    try:
        FlorAvulsa("F02", "Margarida", "abc")
    except ValorInvalidoError as erro:
        print("[ValorInvalidoError] preço não numérico:", erro)
    try:
        rosa.calcular_valor(0)
    except QuantidadeInvalidaError as erro:
        print("[QuantidadeInvalidaError] zero:", erro)
    try:
        rosa.calcular_valor(2.5)
    except QuantidadeInvalidaError as erro:
        print("[QuantidadeInvalidaError] fracionada:", erro)
    try:
        Arranjo("R09", "Arranjo do campo", 60.0, "X")
    except TamanhoInvalidoError as erro:
        print("[TamanhoInvalidoError]", erro)

def pedido():
    print("\n== Pedido ==")
    p = Pedido(1, "Lucas Melo")
    p.adicionar(FlorAvulsa("F01", "Rosa vermelha", 6.0), 2)
    p.adicionar(Arranjo("R01", "Arranjo do campo", 60.0, "M"), 1)
    print("Bruto:", formatar_moeda(p.total_bruto()), "(R$ 92,00) | Dinheiro, total:", formatar_moeda(p.total()))
    p.definir_pagamento("Pix")
    print("Pix: desconto", formatar_moeda(p.desconto()), "(R$ 4,60) | total", formatar_moeda(p.total()), "(R$ 87,40)")
    print("Linha:", p.para_linha())
    try:
        p.definir_pagamento("Fiado")
    except ValorInvalidoError as erro:
        print("[ValorInvalidoError] pagamento:", erro)
    try:
        p.adicionar(p.itens[0].item, -1)
    except QuantidadeInvalidaError as erro:
        print("[QuantidadeInvalidaError] item de pedido:", erro)

def floricultura(pasta):
    print("\n== Floricultura ==")
    catalogo, pedidos = os.path.join(pasta, "catalogo.txt"), os.path.join(pasta, "pedidos.txt")
    loja = Floricultura("Flor do Sertão", catalogo, pedidos)
    loja.cadastrar_item(FlorAvulsa("F01", "Rosa vermelha", 6.0))
    loja.cadastrar_item(FlorAvulsa("F02", "Girassol", 8.5))
    loja.cadastrar_item(Arranjo("R01", "Arranjo do campo", 60.0, "M"))
    loja.salvar_catalogo()
    for item in loja.listar_catalogo():
        print(" ", item)

    try:
        loja.cadastrar_item(FlorAvulsa("F01", "Outra", 5.0))
    except ItemDuplicadoError as erro:
        print("[ItemDuplicadoError]", erro)
    try:
        loja.buscar_item("Z99")
    except ItemNaoEncontradoError as erro:
        print("[ItemNaoEncontradoError]", erro)
    print("Busca 'ROSA':", [str(i) for i in loja.buscar_por_nome("ROSA")], "| 'xyz':", loja.buscar_por_nome("xyz"))

    try:
        loja.registrar_pedido(loja.novo_pedido("Maria"))
    except PedidoVazioError as erro:
        print("[PedidoVazioError]", erro)

    p1 = loja.novo_pedido("Lucas Melo")
    p1.adicionar(loja.buscar_item("F01"), 2)
    p1.adicionar(loja.buscar_item("R01"), 1)
    p1.definir_pagamento("Pix")
    loja.registrar_pedido(p1)
    p2 = loja.novo_pedido("Ana Souza")
    p2.adicionar(loja.buscar_item("F02"), 4)
    loja.registrar_pedido(p2)
    print("Pedidos:", loja.qtd_pedidos(), "(2) | Total vendido:", formatar_moeda(loja.total_vendido()), "(R$ 121,40)")

    print("\n== Fechar e abrir de novo ==")
    loja = Floricultura("Flor do Sertão", catalogo, pedidos)
    print("Linhas ignoradas:", loja.carregar_catalogo(), "| Itens:", len(loja.listar_catalogo()),
          "| Tamanho do arranjo:", loja.buscar_item("R01").get_tamanho(), "(M)")

    with open(catalogo, "a", encoding="utf-8") as arquivo:
        arquivo.write("F01;Repetida;9.0;avulsa\nX1;Tipo ruim;5.0;plastica\nF20;Preço ruim;abc;avulsa\n"
                      "R20;Sem tamanho;50.0;arranjo\nlixo\n\nF30;Lírio;4.0;avulsa\n")
    print("Com linhas estragadas -> ignoradas:", loja.carregar_catalogo(), "(5) | itens:", len(loja.listar_catalogo()), "(4)")

    print("\n== Sem os arquivos ==")
    os.remove(catalogo)
    os.remove(pedidos)
    print("Ignoradas:", loja.carregar_catalogo(), "| Itens:", len(loja.listar_catalogo()),
          "| Pedidos:", loja.qtd_pedidos(), "| Total:", loja.total_vendido(), "(sem erro)")

if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as pasta:
        itens()
        pedido()
        floricultura(pasta)
