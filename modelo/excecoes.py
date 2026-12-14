"""Exceções da floricultura. O modelo lança; a tela trata e mostra num QMessageBox.warning."""

class FloriculturaError(Exception):
    pass

class ValorInvalidoError(FloriculturaError):
    def __init__(self, valor, mensagem=None):
        self.valor = valor
        super().__init__(mensagem or f"Valor inválido: {valor!r}")

class QuantidadeInvalidaError(FloriculturaError):
    def __init__(self, quantidade):
        self.quantidade = quantidade
        super().__init__(f"Quantidade inválida: {quantidade!r}. Use um inteiro maior ou igual a 1.")

class TamanhoInvalidoError(FloriculturaError):
    def __init__(self, tamanho, nome_arranjo="Arranjo"):
        self.tamanho = tamanho
        super().__init__(f"Tamanho inválido para {nome_arranjo}: {tamanho}")

class ItemDuplicadoError(FloriculturaError):
    def __init__(self, codigo):
        self.codigo = codigo
        super().__init__(f"Já existe um item com o código {codigo}.")

class ItemNaoEncontradoError(FloriculturaError):
    def __init__(self, codigo):
        self.codigo = codigo
        super().__init__(f"Nenhum item com o código {codigo}.")

class PedidoVazioError(FloriculturaError):
    def __init__(self):
        super().__init__("O pedido está vazio. Adicione pelo menos um item.")