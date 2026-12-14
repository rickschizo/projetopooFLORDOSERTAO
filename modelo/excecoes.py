"""Exceções personalizadas da Floricultura.

O modelo LANÇA estas exceções (raise); a tela (main.py) TRATA (try/except)
e mostra a mensagem em um QMessageBox.warning.

Todas herdam de FloriculturaError, que herda de Exception. Assim, a tela pode
capturar qualquer erro do sistema com um único "except FloriculturaError".
"""


class FloriculturaError(Exception):
    """Erro base de todo o sistema da floricultura."""


class ValorInvalidoError(FloriculturaError):
    """Preço <= 0 ou não numérico; forma de pagamento fora da tupla."""

    def __init__(self, valor, mensagem=None):
        self.valor = valor
        if mensagem is None:
            mensagem = f"Valor inválido: {valor!r}"
        super().__init__(mensagem)


class QuantidadeInvalidaError(FloriculturaError):
    """Quantidade <= 0 ou fracionada (precisa ser inteiro >= 1)."""

    def __init__(self, quantidade):
        self.quantidade = quantidade
        super().__init__(
            f"Quantidade inválida: {quantidade!r}. "
            "Use um número inteiro maior ou igual a 1."
        )


class TamanhoInvalidoError(FloriculturaError):
    """Tamanho de arranjo fora de P, M, G."""

    def __init__(self, tamanho, nome_arranjo="Arranjo"):
        self.tamanho = tamanho
        super().__init__(f"Tamanho inválido para {nome_arranjo}: {tamanho}")


class ItemDuplicadoError(FloriculturaError):
    """Código já cadastrado no catálogo."""

    def __init__(self, codigo):
        self.codigo = codigo
        super().__init__(f"Já existe um item cadastrado com o código {codigo}.")


class ItemNaoEncontradoError(FloriculturaError):
    """Código inexistente no catálogo."""

    def __init__(self, codigo):
        self.codigo = codigo
        super().__init__(f"Nenhum item encontrado com o código {codigo}.")


class PedidoVazioError(FloriculturaError):
    """Tentativa de finalizar um pedido sem itens."""

    def __init__(self):
        super().__init__("O pedido está vazio. Adicione pelo menos um item.")
