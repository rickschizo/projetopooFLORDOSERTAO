"""Testa o modelo no terminal (Etapa 1), sem abrir a janela.

Rodar:  python teste_modelo.py

Os arquivos de teste ficam numa pasta temporária, então o catalogo.txt e o
pedidos.txt de verdade não são mexidos.
"""

import os
import tempfile

from modelo.excecoes import (
    FloriculturaError,
    ItemDuplicadoError,
    ItemNaoEncontradoError,
    PedidoVazioError,
    QuantidadeInvalidaError,
    TamanhoInvalidoError,
    ValorInvalidoError,
)
from modelo.floricultura import Floricultura
from modelo.item_flor import Arranjo, FlorAvulsa, ItemFlor, formatar_moeda
from modelo.pedido import Pedido


def titulo(texto):
    print()
    print("=" * 60)
    print(texto)
    print("=" * 60)


def teste_itens():
    titulo("1. ItemFlor, FlorAvulsa e Arranjo")

    # Classe abstrata não pode ser instanciada
    try:
        ItemFlor("X1", "Qualquer", 5)
    except TypeError as erro:
        print("[OK] ItemFlor é abstrata:", erro)

    rosa = FlorAvulsa("F01", "Rosa vermelha", 6.0)
    campo_p = Arranjo("R01", "Arranjo do campo", 60.0, "P")
    campo_m = Arranjo("R02", "Arranjo do campo", 60.0, "M")
    campo_g = Arranjo("R03", "Arranjo do campo", 60.0, "G")

    print(rosa, "| tipo:", rosa.tipo())
    print(campo_m, "| tipo:", campo_m.tipo())
    print("Rosa x 3         =", formatar_moeda(rosa.calcular_valor(3)), "(esperado R$ 18,00)")
    print("Arranjo P x 2    =", formatar_moeda(campo_p.calcular_valor(2)), "(esperado R$ 120,00)")
    print("Arranjo M x 2    =", formatar_moeda(campo_m.calcular_valor(2)), "(esperado R$ 160,00)")
    print("Arranjo G x 1    =", formatar_moeda(campo_g.calcular_valor(1)), "(esperado R$ 100,00)")
    print("Linha da rosa    :", rosa.para_linha())
    print("Linha do arranjo :", campo_m.para_linha())

    # Encapsulamento: set_preco valida
    rosa.set_preco(7.5)
    print("Novo preço da rosa:", formatar_moeda(rosa.get_preco()))

    # ---- exceções ----
    try:
        rosa.set_preco(-3)
    except ValorInvalidoError as erro:
        print("[ValorInvalidoError] preço negativo ->", erro, "| valor guardado:", erro.valor)

    try:
        FlorAvulsa("F02", "Margarida", "abc")
    except ValorInvalidoError as erro:
        print("[ValorInvalidoError] preço não numérico ->", erro)

    try:
        rosa.calcular_valor(0)
    except QuantidadeInvalidaError as erro:
        print("[QuantidadeInvalidaError] quantidade 0 ->", erro)

    try:
        rosa.calcular_valor(2.5)
    except QuantidadeInvalidaError as erro:
        print("[QuantidadeInvalidaError] quantidade fracionada ->", erro, "| guardou:", erro.quantidade)

    try:
        Arranjo("R09", "Arranjo do campo", 60.0, "X")
    except TamanhoInvalidoError as erro:
        print("[TamanhoInvalidoError] ->", erro, "| tamanho guardado:", erro.tamanho)


def teste_pedido():
    titulo("2. ItemPedido e Pedido")

    rosa = FlorAvulsa("F01", "Rosa vermelha", 6.0)
    campo = Arranjo("R01", "Arranjo do campo", 60.0, "M")

    pedido = Pedido(1, "Lucas Melo")
    pedido.adicionar(rosa, 2)
    pedido.adicionar(campo, 1)
    for linha in pedido.itens:
        print("  ", linha)

    print("Total bruto:", formatar_moeda(pedido.total_bruto()), "(esperado R$ 92,00)")
    print("Dinheiro  -> desconto", formatar_moeda(pedido.desconto()), "| total", formatar_moeda(pedido.total()))
    pedido.definir_pagamento("Pix")
    print("Pix       -> desconto", formatar_moeda(pedido.desconto()), "| total", formatar_moeda(pedido.total()),
          "(esperado desconto R$ 4,60 e total R$ 87,40)")
    print("Linha do pedido:", pedido.para_linha())

    pedido.remover(0)
    print("Depois de remover a posição 0:", len(pedido.itens), "item(ns), total", formatar_moeda(pedido.total()))

    try:
        pedido.definir_pagamento("Fiado")
    except ValorInvalidoError as erro:
        print("[ValorInvalidoError] pagamento fora da tupla ->", erro)

    try:
        pedido.adicionar(rosa, -1)
    except QuantidadeInvalidaError as erro:
        print("[QuantidadeInvalidaError] item de pedido com quantidade -1 ->", erro)


def teste_floricultura(pasta):
    titulo("3. Floricultura: catálogo, busca e pedidos")
    arq_catalogo = os.path.join(pasta, "catalogo.txt")
    arq_pedidos = os.path.join(pasta, "pedidos.txt")

    loja = Floricultura("Flor do Sertão", arq_catalogo, arq_pedidos)
    print("Nome:", loja.nome_floricultura)

    loja.cadastrar_item(FlorAvulsa("F01", "Rosa vermelha", 6.0))
    loja.cadastrar_item(FlorAvulsa("F02", "Girassol", 8.5))
    loja.cadastrar_item(Arranjo("R01", "Arranjo do campo", 60.0, "M"))
    loja.salvar_catalogo()
    print("Catálogo cadastrado:")
    for item in loja.listar_catalogo():
        print("  ", item)

    try:
        loja.cadastrar_item(FlorAvulsa("F01", "Outra rosa", 5.0))
    except ItemDuplicadoError as erro:
        print("[ItemDuplicadoError] ->", erro, "| código guardado:", erro.codigo)

    try:
        loja.buscar_item("Z99")
    except ItemNaoEncontradoError as erro:
        print("[ItemNaoEncontradoError] buscar ->", erro)

    try:
        loja.remover_item("Z99")
    except ItemNaoEncontradoError as erro:
        print("[ItemNaoEncontradoError] remover ->", erro)

    print("buscar_por_nome('ROSA')   :", [str(i) for i in loja.buscar_por_nome("ROSA")])
    print("buscar_por_nome('arranjo'):", [str(i) for i in loja.buscar_por_nome("arranjo")])
    print("buscar_por_nome('xyz')    :", loja.buscar_por_nome("xyz"))

    # ---- pedidos ----
    print("\nSem pedidos gravados: qtd =", loja.qtd_pedidos(), "| total =", loja.total_vendido())

    pedido_vazio = loja.novo_pedido("Maria")
    try:
        loja.registrar_pedido(pedido_vazio)
    except PedidoVazioError as erro:
        print("[PedidoVazioError] ->", erro)

    pedido1 = loja.novo_pedido("Lucas Melo")
    pedido1.adicionar(loja.buscar_item("F01"), 2)
    pedido1.adicionar(loja.buscar_item("R01"), 1)
    pedido1.definir_pagamento("Pix")
    loja.registrar_pedido(pedido1)

    pedido2 = loja.novo_pedido("Ana Souza")
    pedido2.adicionar(loja.buscar_item("F02"), 4)
    loja.registrar_pedido(pedido2)

    print("Pedido 1 total:", formatar_moeda(pedido1.total()), "(esperado R$ 87,40)")
    print("Pedido 2 total:", formatar_moeda(pedido2.total()), "(esperado R$ 34,00)")
    print("qtd_pedidos():", loja.qtd_pedidos(), "(esperado 2)")
    print("total_vendido():", formatar_moeda(loja.total_vendido()), "(esperado R$ 121,40)")
    print("Conteúdo do pedidos.txt:")
    with open(arq_pedidos, "r", encoding="utf-8") as arquivo:
        print(arquivo.read().rstrip())

    # remover item
    loja.remover_item("F02")
    loja.salvar_catalogo()
    print("Depois de remover F02, o catálogo tem", len(loja.listar_catalogo()), "itens")

    return arq_catalogo, arq_pedidos


def teste_persistencia(arq_catalogo, arq_pedidos):
    titulo("4. Persistência (fechar e abrir o programa)")

    # "Fecha" o programa (a loja antiga some) e "abre" de novo
    loja = Floricultura("Flor do Sertão", arq_catalogo, arq_pedidos)
    ignoradas = loja.carregar_catalogo()
    print("Itens carregados:", len(loja.listar_catalogo()), "| linhas ignoradas:", ignoradas)
    for item in loja.listar_catalogo():
        print("  ", item)
    arranjo = loja.buscar_item("R01")
    print("Tamanho do arranjo carregado:", arranjo.get_tamanho(), "(esperado M)")
    print("qtd_pedidos():", loja.qtd_pedidos(), "| total_vendido():", formatar_moeda(loja.total_vendido()))

    # Linhas estragadas e código repetido
    titulo("5. Arquivo com linhas estragadas")
    with open(arq_catalogo, "a", encoding="utf-8") as arquivo:
        arquivo.write("F01;Rosa repetida;9.0;avulsa\n")        # código repetido
        arquivo.write("X10;Sem tipo valido;5.0;plastica\n")      # tipo desconhecido
        arquivo.write("F20;Preço ruim;abc;avulsa\n")             # preço não numérico
        arquivo.write("R20;Arranjo sem tamanho;50.0;arranjo\n")  # falta o tamanho
        arquivo.write("R21;Arranjo tamanho errado;50.0;arranjo;Z\n")
        arquivo.write("linha solta sem ponto e virgula\n")
        arquivo.write("\n")                                      # linha em branco (não conta)
        arquivo.write("F30;Lírio branco;4.0;avulsa\n")           # esta é boa
    loja = Floricultura("Flor do Sertão", arq_catalogo, arq_pedidos)
    ignoradas = loja.carregar_catalogo()
    print("Itens carregados:", len(loja.listar_catalogo()), "(esperado 3: F01, R01 e F30)")
    print("Linhas ignoradas:", ignoradas, "(esperado 6)")

    # Arquivo ausente
    titulo("6. Sem catalogo.txt e sem pedidos.txt")
    os.remove(arq_catalogo)
    os.remove(arq_pedidos)
    loja = Floricultura("Flor do Sertão", arq_catalogo, arq_pedidos)
    try:
        ignoradas = loja.carregar_catalogo()
        print("[OK] Sem catalogo.txt: começou vazio, sem erro. Itens:", len(loja.listar_catalogo()))
    except FileNotFoundError:
        print("[ERRO] FileNotFoundError não foi tratado!")
    print("qtd_pedidos():", loja.qtd_pedidos(), "| total_vendido():", loja.total_vendido(), "(esperado 0 e 0.0)")


if __name__ == "__main__":
    try:
        with tempfile.TemporaryDirectory() as pasta_temp:
            teste_itens()
            teste_pedido()
            arq_cat, arq_ped = teste_floricultura(pasta_temp)
            teste_persistencia(arq_cat, arq_ped)
        print()
        print("Todos os testes terminaram.")
    except FloriculturaError as erro:
        print("Erro do sistema não esperado no teste:", erro)
