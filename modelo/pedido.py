"""Pedido e ItemPedido."""

from datetime import datetime

from modelo.excecoes import ValorInvalidoError
from modelo.item_flor import formatar_moeda


class ItemPedido:
    """Uma linha do pedido. Guarda só a referência ao item (associação)."""

    def __init__(self, item, quantidade):
        item.calcular_valor(quantidade)  # valida a quantidade
        self.item = item
        self.quantidade = quantidade

    def subtotal(self):
        return self.item.calcular_valor(self.quantidade)

    def __str__(self):
        return f"{self.quantidade}x {self.item.get_nome()} - {formatar_moeda(self.subtotal())}"


class Pedido:
    """O pedido cria os seus ItemPedido (composição)."""

    FORMAS_PAGAMENTO = ("Dinheiro", "Pix", "Cartão")

    def __init__(self, numero, cliente=""):
        self.numero = numero
        self.data = datetime.now().strftime("%d/%m/%Y %H:%M")
        self.cliente = cliente
        self.forma_pagamento = Pedido.FORMAS_PAGAMENTO[0]
        self.itens = []

    def adicionar(self, item, quantidade):
        self.itens.append(ItemPedido(item, quantidade))

    def remover(self, posicao):
        self.itens.pop(posicao)

    def definir_pagamento(self, forma):
        if forma not in Pedido.FORMAS_PAGAMENTO:
            raise ValorInvalidoError(forma, f"Forma de pagamento inválida: {forma!r}")
        self.forma_pagamento = forma

    def total_bruto(self):
        return round(sum(linha.subtotal() for linha in self.itens), 2)

    def desconto(self):
        """5% só no Pix."""
        return round(self.total_bruto() * 0.05, 2) if self.forma_pagamento == "Pix" else 0.0

    def total(self):
        return round(self.total_bruto() - self.desconto(), 2)

    def para_linha(self):
        cliente = self.cliente.replace(";", ",")
        return f"{self.numero};{self.data};{cliente};{self.forma_pagamento};{self.total()};{len(self.itens)}"
