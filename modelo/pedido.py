"""Pedido e ItemPedido."""

from datetime import datetime

from modelo.excecoes import ValorInvalidoError
from modelo.item_flor import formatar_moeda


class ItemPedido:
    """Uma linha do pedido: um item do catálogo e a quantidade pedida.

    Guarda só a referência ao item (associação): o item continua existindo
    no catálogo mesmo que o pedido seja descartado.
    """

    def __init__(self, item, quantidade):
        item.calcular_valor(quantidade)  # já valida a quantidade (lança erro se ruim)
        self.item = item
        self.quantidade = quantidade

    def subtotal(self):
        return self.item.calcular_valor(self.quantidade)

    def __str__(self):
        return (
            f"{self.quantidade}x {self.item.get_nome()} - "
            f"{formatar_moeda(self.subtotal())}"
        )


class Pedido:
    """Pedido de um cliente com vários itens (composição com ItemPedido).

    O Pedido cria os seus ItemPedido; se o pedido deixa de existir, as linhas
    dele também deixam.
    """

    FORMAS_PAGAMENTO = ("Dinheiro", "Pix", "Cartão")  # tupla: não muda
    DESCONTO_PIX = 0.05

    def __init__(self, numero, cliente="", data=None):
        self.numero = numero
        self.cliente = cliente
        self.data = data if data is not None else datetime.now().strftime("%d/%m/%Y %H:%M")
        self.forma_pagamento = Pedido.FORMAS_PAGAMENTO[0]
        self.itens = []

    def adicionar(self, item, quantidade):
        """Cria um ItemPedido e coloca na lista (pode lançar QuantidadeInvalidaError)."""
        self.itens.append(ItemPedido(item, quantidade))

    def remover(self, posicao):
        """Remove o item que está na posição indicada da lista."""
        self.itens.pop(posicao)

    def definir_pagamento(self, forma):
        if forma not in Pedido.FORMAS_PAGAMENTO:
            raise ValorInvalidoError(
                forma, f"Forma de pagamento inválida: {forma!r}"
            )
        self.forma_pagamento = forma

    def total_bruto(self):
        return round(sum(linha.subtotal() for linha in self.itens), 2)

    def desconto(self):
        """5% do total bruto, só quando o pagamento é no Pix."""
        if self.forma_pagamento == "Pix":
            return round(self.total_bruto() * Pedido.DESCONTO_PIX, 2)
        return 0.0

    def total(self):
        return round(self.total_bruto() - self.desconto(), 2)

    def para_linha(self):
        """Linha do pedidos.txt: numero;data;cliente;pagamento;total;qtd_itens"""
        cliente = self.cliente.replace(";", ",")
        return (
            f"{self.numero};{self.data};{cliente};"
            f"{self.forma_pagamento};{self.total()};{len(self.itens)}"
        )
