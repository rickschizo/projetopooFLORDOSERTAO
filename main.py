"""Sistema da Floricultura Flor do Sertão.

Este é o único arquivo que conhece a tela (PySide6). Ele carrega o
telas/janela_floricultura.ui, liga os botões e chama as classes do pacote
modelo/. As exceções lançadas pelo modelo são tratadas aqui e mostradas em
um QMessageBox.warning.

Executar:  python main.py
"""

import os
import sys
from pathlib import Path

from PySide6.QtCore import QFile, Qt
from PySide6.QtGui import QPixmap
from PySide6.QtUiTools import QUiLoader
from PySide6.QtWidgets import QApplication, QListWidgetItem, QMessageBox

from modelo.excecoes import FloriculturaError
from modelo.floricultura import Floricultura
from modelo.item_flor import Arranjo, FlorAvulsa, formatar_moeda
from modelo.pedido import Pedido

# Pasta do projeto: assim os arquivos são achados mesmo que o programa
# seja executado de outra pasta.
PASTA = Path(__file__).resolve().parent

# O estilo da tela (.ui) usa imagens/seta_*.png com caminho relativo; por isso o
# programa trabalha dentro da pasta do projeto.
os.chdir(PASTA)

PAGINA_INICIO = 0
PAGINA_CATALOGO = 1
PAGINA_PEDIDOS = 2


class JanelaFloricultura:
    """Liga a tela (janela) ao modelo (loja)."""

    def __init__(self):
        # ---- modelo ----
        self.loja = Floricultura(
            "Flor do Sertão",
            str(PASTA / "catalogo.txt"),
            str(PASTA / "pedidos.txt"),
        )
        linhas_ignoradas = self.loja.carregar_catalogo()  # roda ao abrir o programa
        self.pedido_atual = self.loja.novo_pedido()

        # ---- tela ----
        self.janela = self.carregar_tela()
        self.configurar_tela()
        self.ligar_botoes()
        self.atualizar_tudo()

        self.janela.show()

        if linhas_ignoradas > 0:
            texto = "linha foi ignorada" if linhas_ignoradas == 1 else "linhas foram ignoradas"
            QMessageBox.warning(
                self.janela,
                "Atenção",
                f"{linhas_ignoradas} {texto} ao ler o catalogo.txt "
                "(estavam estragadas ou com código repetido).",
            )

    # ------------------------------------------------------------------
    # Montagem da tela
    # ------------------------------------------------------------------
    def carregar_tela(self):
        arquivo = QFile(str(PASTA / "telas" / "janela_floricultura.ui"))
        arquivo.open(QFile.ReadOnly)
        janela = QUiLoader().load(arquivo)
        arquivo.close()
        return janela

    def configurar_tela(self):
        j = self.janela
        j.lbl_logo.setPixmap(QPixmap(str(PASTA / "imagens" / "logo.png")))
        j.lbl_nome_floricultura.setText(self.loja.nome_floricultura)
        j.lbl_boas_vindas.setText(f"Bem-vindo à Floricultura {self.loja.nome_floricultura}")

        # O combo de pagamento usa a mesma tupla do modelo, na mesma ordem.
        j.cmb_pagamento.clear()
        j.cmb_pagamento.addItems(Pedido.FORMAS_PAGAMENTO)

        # O tamanho só vale para arranjo.
        j.cmb_tamanho.setEnabled(False)
        j.stk_paginas.setCurrentIndex(PAGINA_INICIO)

    def ligar_botoes(self):
        j = self.janela

        # menu lateral e atalhos
        j.btn_menu_inicio.clicked.connect(lambda: self.mostrar_pagina(PAGINA_INICIO))
        j.btn_menu_itens.clicked.connect(lambda: self.mostrar_pagina(PAGINA_CATALOGO))
        j.btn_menu_pedidos.clicked.connect(lambda: self.mostrar_pagina(PAGINA_PEDIDOS))
        j.btn_atalho_itens.clicked.connect(lambda: self.mostrar_pagina(PAGINA_CATALOGO))
        j.btn_atalho_pedidos.clicked.connect(lambda: self.mostrar_pagina(PAGINA_PEDIDOS))

        # catálogo
        j.rad_arranjo.toggled.connect(self.alternar_tipo)
        j.btn_cadastrar.clicked.connect(self.cadastrar_item)
        j.txt_preco.returnPressed.connect(self.cadastrar_item)
        j.txt_busca.textChanged.connect(self.atualizar_lista_itens)
        j.btn_remover.clicked.connect(self.remover_item_catalogo)

        # pedidos
        j.btn_adicionar_item.clicked.connect(self.adicionar_ao_pedido)
        j.btn_remover_item.clicked.connect(self.remover_do_pedido)
        j.cmb_pagamento.currentIndexChanged.connect(self.mudar_pagamento)
        j.btn_finalizar.clicked.connect(self.finalizar_pedido)
        j.btn_cancelar.clicked.connect(self.cancelar_pedido)

    # ------------------------------------------------------------------
    # Navegação e atualização das telas
    # ------------------------------------------------------------------
    def mostrar_pagina(self, indice):
        j = self.janela
        j.stk_paginas.setCurrentIndex(indice)
        botoes = [j.btn_menu_inicio, j.btn_menu_itens, j.btn_menu_pedidos]
        botoes[indice].setChecked(True)  # destaca o botão da página (vale também para os atalhos)
        self.atualizar_tudo()

    def atualizar_tudo(self):
        self.atualizar_cards()
        self.atualizar_lista_itens()
        self.atualizar_combo_itens()
        self.atualizar_pedido()

    def atualizar_cards(self):
        j = self.janela
        total = formatar_moeda(self.loja.total_vendido())
        j.lbl_qtd_itens.setText(str(len(self.loja.listar_catalogo())))
        j.lbl_qtd_pedidos.setText(str(self.loja.qtd_pedidos()))
        j.lbl_total_vendido_inicio.setText(total)
        j.lbl_total_vendido.setText(total)

    def avisar(self, mensagem):
        QMessageBox.warning(self.janela, "Atenção", mensagem)

    # ------------------------------------------------------------------
    # Página Catálogo
    # ------------------------------------------------------------------
    def alternar_tipo(self, arranjo_marcado):
        self.janela.cmb_tamanho.setEnabled(arranjo_marcado)

    def cadastrar_item(self):
        j = self.janela
        codigo = j.txt_codigo.text().strip()
        nome = j.txt_nome.text().strip()
        texto_preco = j.txt_preco.text().strip().replace(",", ".")  # aceita vírgula decimal

        try:
            preco = float(texto_preco)
        except ValueError:
            self.avisar("Preço inválido: digite um número, por exemplo 6,50.")
            return

        try:
            if j.rad_arranjo.isChecked():
                item = Arranjo(codigo, nome, preco, j.cmb_tamanho.currentText())
            else:
                item = FlorAvulsa(codigo, nome, preco)
            self.loja.cadastrar_item(item)
        except FloriculturaError as erro:
            self.avisar(str(erro))
            return

        try:
            self.loja.salvar_catalogo()
        except OSError as erro:
            self.avisar(f"O item foi cadastrado, mas não deu para gravar o catalogo.txt: {erro}")

        # limpa o formulário
        j.txt_codigo.clear()
        j.txt_nome.clear()
        j.txt_preco.clear()
        j.rad_avulsa.setChecked(True)
        j.cmb_tamanho.setCurrentIndex(0)
        j.txt_busca.clear()  # para o item novo aparecer na lista
        j.txt_codigo.setFocus()
        self.atualizar_tudo()

    def atualizar_lista_itens(self):
        """Mostra todos os itens ou só os que têm o texto da busca no nome."""
        lista = self.janela.lst_itens
        lista.clear()
        for item in self.loja.buscar_por_nome(self.janela.txt_busca.text()):
            linha = QListWidgetItem(str(item))
            linha.setData(Qt.UserRole, item.get_codigo())  # guarda o código para remover depois
            lista.addItem(linha)

    def remover_item_catalogo(self):
        selecionado = self.janela.lst_itens.currentItem()
        if selecionado is None:
            self.avisar("Selecione um item da lista para remover.")
            return
        codigo = selecionado.data(Qt.UserRole)
        try:
            self.loja.remover_item(codigo)
        except FloriculturaError as erro:
            self.avisar(str(erro))
            return
        try:
            self.loja.salvar_catalogo()
        except OSError as erro:
            self.avisar(f"O item foi removido, mas não deu para gravar o catalogo.txt: {erro}")
        self.atualizar_tudo()

    # ------------------------------------------------------------------
    # Página Pedidos
    # ------------------------------------------------------------------
    def atualizar_combo_itens(self):
        combo = self.janela.cmb_item
        escolhido = combo.currentData()  # lembra o código escolhido
        combo.blockSignals(True)
        combo.clear()
        for item in self.loja.listar_catalogo():
            combo.addItem(str(item), item.get_codigo())
        posicao = combo.findData(escolhido)
        combo.setCurrentIndex(posicao if posicao >= 0 else 0)
        combo.blockSignals(False)

    def atualizar_pedido(self):
        lista = self.janela.lst_itens_pedido
        lista.clear()
        for linha in self.pedido_atual.itens:
            lista.addItem(str(linha))
        self.atualizar_totais_pedido()

    def atualizar_totais_pedido(self):
        pedido = self.pedido_atual
        resumo = f"Subtotal: {formatar_moeda(pedido.total_bruto())}"
        if pedido.forma_pagamento == "Pix":
            resumo += f" · Desconto Pix (5%): - {formatar_moeda(pedido.desconto())}"
        self.janela.lbl_resumo_pedido.setText(resumo)
        self.janela.lbl_total.setText(formatar_moeda(pedido.total()))

    def adicionar_ao_pedido(self):
        codigo = self.janela.cmb_item.currentData()
        if codigo is None:
            self.avisar("Não há itens no catálogo. Cadastre um item antes de montar o pedido.")
            return
        try:
            item = self.loja.buscar_item(codigo)
            self.pedido_atual.adicionar(item, self.janela.spn_quantidade.value())
        except FloriculturaError as erro:
            self.avisar(str(erro))
            return
        self.janela.spn_quantidade.setValue(1)
        self.atualizar_pedido()

    def remover_do_pedido(self):
        posicao = self.janela.lst_itens_pedido.currentRow()
        if posicao < 0:
            self.avisar("Selecione um item do pedido para remover.")
            return
        self.pedido_atual.remover(posicao)
        self.atualizar_pedido()

    def mudar_pagamento(self):
        try:
            self.pedido_atual.definir_pagamento(self.janela.cmb_pagamento.currentText())
        except FloriculturaError as erro:
            self.avisar(str(erro))
            return
        self.atualizar_totais_pedido()

    def finalizar_pedido(self):
        cliente = self.janela.txt_cliente.text().strip()
        # Pedido sem itens: quem avisa é o modelo (PedidoVazioError), logo abaixo.
        if cliente == "" and len(self.pedido_atual.itens) > 0:
            self.avisar("Informe o nome do cliente.")
            return

        self.pedido_atual.cliente = cliente
        try:
            self.loja.registrar_pedido(self.pedido_atual)  # valida e grava no pedidos.txt
        except FloriculturaError as erro:
            self.avisar(str(erro))
            return
        except OSError as erro:
            self.avisar(f"Não deu para gravar o pedidos.txt: {erro}")
            return

        pedido = self.pedido_atual
        QMessageBox.information(
            self.janela,
            "Pedido registrado",
            f"Pedido nº {pedido.numero} registrado!\n"
            f"Cliente: {pedido.cliente}\n"
            f"Pagamento: {pedido.forma_pagamento}\n"
            f"Total: {formatar_moeda(pedido.total())}",
        )
        self.iniciar_novo_pedido()
        self.atualizar_cards()

    def cancelar_pedido(self):
        if len(self.pedido_atual.itens) > 0:
            resposta = QMessageBox.question(
                self.janela,
                "Cancelar pedido",
                "Descartar o pedido atual e todos os seus itens?",
            )
            if resposta != QMessageBox.Yes:
                return
        self.iniciar_novo_pedido()

    def iniciar_novo_pedido(self):
        """Descarta o pedido atual e deixa a tela pronta para o próximo."""
        j = self.janela
        self.pedido_atual = self.loja.novo_pedido()
        j.txt_cliente.clear()
        j.spn_quantidade.setValue(1)
        j.cmb_pagamento.blockSignals(True)
        j.cmb_pagamento.setCurrentIndex(0)  # volta para a primeira forma, igual ao Pedido novo
        j.cmb_pagamento.blockSignals(False)
        self.atualizar_pedido()


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")  # aparência igual em Windows, Linux e macOS
    sistema = JanelaFloricultura()  # precisa ficar guardado numa variável
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
