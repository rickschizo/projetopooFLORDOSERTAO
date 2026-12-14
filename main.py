"""Tela da Floricultura: carrega o .ui, liga os botões e chama o modelo.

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

# Trabalha dentro da pasta do projeto: os arquivos (.txt, imagens, .ui) são achados por caminho curto.
os.chdir(Path(__file__).resolve().parent)


class JanelaFloricultura:
    def __init__(self):
        self.loja = Floricultura("Flor do Sertão", "catalogo.txt", "pedidos.txt")
        ignoradas = self.loja.carregar_catalogo()  # roda ao abrir o programa
        self.pedido = self.loja.novo_pedido()

        arquivo = QFile("telas/janela_floricultura.ui")
        arquivo.open(QFile.ReadOnly)
        self.janela = j = QUiLoader().load(arquivo)
        arquivo.close()

        j.lbl_logo.setPixmap(QPixmap("imagens/logo.png"))
        j.lbl_nome_floricultura.setText(self.loja.nome_floricultura)
        j.lbl_boas_vindas.setText(f"Bem-vindo à Floricultura {self.loja.nome_floricultura}")
        j.cmb_pagamento.clear()
        j.cmb_pagamento.addItems(Pedido.FORMAS_PAGAMENTO)  # mesma ordem da tupla
        j.cmb_tamanho.setEnabled(False)  # tamanho só vale para arranjo

        # menu lateral e atalhos (0 = início, 1 = catálogo, 2 = pedidos)
        self.botoes_menu = [j.btn_menu_inicio, j.btn_menu_itens, j.btn_menu_pedidos]
        for n, botao in enumerate(self.botoes_menu):
            botao.clicked.connect(lambda checked=False, n=n: self.mostrar_pagina(n))
        j.btn_atalho_itens.clicked.connect(lambda: self.mostrar_pagina(1))
        j.btn_atalho_pedidos.clicked.connect(lambda: self.mostrar_pagina(2))

        # catálogo
        j.rad_arranjo.toggled.connect(j.cmb_tamanho.setEnabled)
        j.btn_cadastrar.clicked.connect(self.cadastrar_item)
        j.txt_busca.textChanged.connect(self.atualizar_lista_itens)
        j.btn_remover.clicked.connect(self.remover_item_catalogo)

        # pedidos
        j.btn_adicionar_item.clicked.connect(self.adicionar_ao_pedido)
        j.btn_remover_item.clicked.connect(self.remover_do_pedido)
        j.cmb_pagamento.currentIndexChanged.connect(self.mudar_pagamento)
        j.btn_finalizar.clicked.connect(self.finalizar_pedido)
        j.btn_cancelar.clicked.connect(self.iniciar_novo_pedido)

        self.atualizar()
        j.show()
        if ignoradas > 0:
            self.avisar(f"{ignoradas} linha(s) do catalogo.txt foram ignoradas (estragadas ou repetidas).")

    def avisar(self, mensagem):
        QMessageBox.warning(self.janela, "Atenção", mensagem)

    # ---------- navegação e atualização ----------
    def mostrar_pagina(self, indice):
        self.janela.stk_paginas.setCurrentIndex(indice)
        self.botoes_menu[indice].setChecked(True)  # destaca o botão (vale também para os atalhos)
        self.atualizar()

    def atualizar(self):
        j = self.janela
        total = formatar_moeda(self.loja.total_vendido())
        j.lbl_qtd_itens.setText(str(len(self.loja.listar_catalogo())))
        j.lbl_qtd_pedidos.setText(str(self.loja.qtd_pedidos()))
        j.lbl_total_vendido_inicio.setText(total)
        j.lbl_total_vendido.setText(total)
        self.atualizar_lista_itens()
        j.cmb_item.clear()
        for item in self.loja.listar_catalogo():
            j.cmb_item.addItem(str(item), item.get_codigo())  # o código fica guardado no item do combo
        self.atualizar_pedido()

    # ---------- página Catálogo ----------
    def cadastrar_item(self):
        j = self.janela
        codigo, nome = j.txt_codigo.text().strip(), j.txt_nome.text().strip()
        if codigo == "" or nome == "":
            self.avisar("Preencha o código e o nome do item.")
            return
        try:
            preco = float(j.txt_preco.text().strip().replace(",", "."))  # aceita vírgula decimal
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
        self.loja.salvar_catalogo()
        for campo in (j.txt_codigo, j.txt_nome, j.txt_preco, j.txt_busca):
            campo.clear()
        j.rad_avulsa.setChecked(True)
        j.txt_codigo.setFocus()
        self.atualizar()

    def atualizar_lista_itens(self):
        """Todos os itens, ou só os que têm o texto da busca no nome."""
        lista = self.janela.lst_itens
        lista.clear()
        for item in self.loja.buscar_por_nome(self.janela.txt_busca.text()):
            linha = QListWidgetItem(str(item))
            linha.setData(Qt.UserRole, item.get_codigo())
            lista.addItem(linha)

    def remover_item_catalogo(self):
        selecionado = self.janela.lst_itens.currentItem()
        if selecionado is None:
            self.avisar("Selecione um item da lista para remover.")
            return
        try:
            self.loja.remover_item(selecionado.data(Qt.UserRole))
        except FloriculturaError as erro:
            self.avisar(str(erro))
            return
        self.loja.salvar_catalogo()
        self.atualizar()

    # ---------- página Pedidos ----------
    def atualizar_pedido(self):
        j = self.janela
        j.lst_itens_pedido.clear()
        for linha in self.pedido.itens:
            j.lst_itens_pedido.addItem(str(linha))
        resumo = f"Subtotal: {formatar_moeda(self.pedido.total_bruto())}"
        if self.pedido.forma_pagamento == "Pix":
            resumo += f" · Desconto Pix (5%): - {formatar_moeda(self.pedido.desconto())}"
        j.lbl_resumo_pedido.setText(resumo)
        j.lbl_total.setText(formatar_moeda(self.pedido.total()))

    def adicionar_ao_pedido(self):
        codigo = self.janela.cmb_item.currentData()
        if codigo is None:
            self.avisar("Não há itens no catálogo. Cadastre um item antes.")
            return
        try:
            self.pedido.adicionar(self.loja.buscar_item(codigo), self.janela.spn_quantidade.value())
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
        self.pedido.remover(posicao)
        self.atualizar_pedido()

    def mudar_pagamento(self):
        try:
            self.pedido.definir_pagamento(self.janela.cmb_pagamento.currentText())
        except FloriculturaError as erro:
            self.avisar(str(erro))
            return
        self.atualizar_pedido()

    def finalizar_pedido(self):
        cliente = self.janela.txt_cliente.text().strip()
        if cliente == "" and self.pedido.itens:  # pedido sem itens: o modelo avisa (PedidoVazioError)
            self.avisar("Informe o nome do cliente.")
            return
        self.pedido.cliente = cliente
        try:
            self.loja.registrar_pedido(self.pedido)  # valida e grava no pedidos.txt
        except FloriculturaError as erro:
            self.avisar(str(erro))
            return
        p = self.pedido
        QMessageBox.information(self.janela, "Pedido registrado",
                                f"Pedido nº {p.numero} registrado!\nCliente: {p.cliente}\n"
                                f"Pagamento: {p.forma_pagamento}\nTotal: {formatar_moeda(p.total())}")
        self.iniciar_novo_pedido()

    def iniciar_novo_pedido(self):
        """Descarta o pedido atual (cancelar) ou prepara o próximo (depois de finalizar)."""
        j = self.janela
        self.pedido = self.loja.novo_pedido()
        j.txt_cliente.clear()
        j.spn_quantidade.setValue(1)
        j.cmb_pagamento.blockSignals(True)
        j.cmb_pagamento.setCurrentIndex(0)  # a primeira forma, igual ao Pedido novo
        j.cmb_pagamento.blockSignals(False)
        self.atualizar()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")  # aparência igual em Windows, Linux e macOS
    sistema = JanelaFloricultura()  # precisa ficar guardado numa variável
    sys.exit(app.exec())
