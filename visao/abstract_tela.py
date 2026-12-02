from abc import ABC, abstractmethod
from datetime import datetime
from decimal import Decimal, InvalidOperation

import FreeSimpleGUI as sg

from utilidades import ErroDeRegra

sg.theme("LightBlue2")
sg.set_options(font=("Helvetica", 11))

FONTE_TITULO = ("Helvetica", 14, "bold")
TITULO_JANELA = "Sistema de Clínicas"
VALOR_MAXIMO = Decimal("1000000000")

MESES = ["Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho", "Julho",
         "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"]
DIAS = ["Dom", "Seg", "Ter", "Qua", "Qui", "Sex", "Sáb"]


class AbstractTela(ABC):

    @abstractmethod
    def mostra_menu(self) -> int:
        pass

    def mostra_mensagem(self, texto: str):
        if texto.startswith("Não foi possível"):
            sg.popup_error(texto, title=TITULO_JANELA, modal=True)
        else:
            sg.popup_ok(texto, title=TITULO_JANELA, modal=True)

    def confirma_acao(self, mensagem: str) -> bool:
        resposta = sg.popup_yes_no(mensagem, title="Confirmação", modal=True)
        return resposta == "Yes"

    def mostra_lista(self, titulo: str, linhas: list, rodape: list = None):
        itens = [f"{i}) {linha}" for i, linha in enumerate(linhas, 1)] or ["(nenhum registro)"]
        layout = [
            [sg.Text(titulo, font=FONTE_TITULO)],
            [sg.Listbox(itens, size=self.__tamanho_lista(itens), horizontal_scroll=True,
                        expand_x=True, expand_y=True)],
        ]
        for linha in rodape or []:
            layout.append([sg.Text(linha)])
        layout.append([sg.Push(), sg.Button("OK", size=(10, 1), bind_return_key=True)])
        janela = sg.Window(titulo, layout, modal=True, resizable=True, finalize=True)
        janela.read()
        janela.close()

    def mostra_texto(self, titulo: str, texto: str):
        linhas = texto.splitlines() or [""]
        largura = min(max(max(len(l) for l in linhas) + 4, 50), 120)
        altura = min(max(len(linhas) + 1, 8), 25)
        layout = [
            [sg.Text(titulo, font=FONTE_TITULO)],
            [sg.Multiline(texto, size=(largura, altura), disabled=True, horizontal_scroll=True,
                          expand_x=True, expand_y=True)],
            [sg.Push(), sg.Button("OK", size=(10, 1), bind_return_key=True)],
        ]
        janela = sg.Window(titulo, layout, modal=True, resizable=True, finalize=True)
        janela.read()
        janela.close()

    def le_opcao_menu(self, titulo: str, opcoes: list, rotulo_zero: str = "Voltar") -> int:
        largura = max(max(len(o) for o in opcoes + [rotulo_zero]) + 4, 32)
        layout = [[sg.Text(titulo, font=FONTE_TITULO, justification="center", expand_x=True)]]
        layout += [[sg.Button(opcao, key=i, size=(largura, 1))]
                   for i, opcao in enumerate(opcoes, 1)]
        layout.append([sg.HorizontalSeparator(key="-SEP-")])
        layout.append([sg.Button(rotulo_zero, key=0, size=(largura, 1),
                                 button_color=("white", "firebrick3"))])
        janela = sg.Window(titulo, layout, element_justification="center", modal=True)
        evento, _ = janela.read()
        janela.close()
        return 0 if evento in (sg.WIN_CLOSED, None) else evento

    def escolhe_da_lista(self, titulo: str, linhas: list):
        if not linhas:
            self.mostra_mensagem("Nenhum item disponível para escolher.")
            return None
        itens = [f"{i}) {linha}" for i, linha in enumerate(linhas, 1)]
        layout = [
            [sg.Text(titulo, font=FONTE_TITULO)],
            [sg.Text("Selecione um item e clique em Selecionar (ou dê um duplo clique).")],
            [sg.Listbox(itens, key="-LISTA-", size=self.__tamanho_lista(itens),
                        select_mode=sg.LISTBOX_SELECT_MODE_SINGLE, horizontal_scroll=True,
                        default_values=[itens[0]], expand_x=True, expand_y=True)],
            [sg.Push(), sg.Button("Selecionar", size=(12, 1), bind_return_key=True),
             sg.Button("Cancelar", size=(12, 1))],
        ]
        janela = sg.Window(titulo, layout, modal=True, resizable=True, finalize=True)
        janela["-LISTA-"].bind("<Double-Button-1>", "-DUPLO-")
        indice = None
        while True:
            evento, _ = janela.read()
            if evento in (sg.WIN_CLOSED, "Cancelar"):
                break
            if evento in ("Selecionar", "-LISTA--DUPLO-"):
                selecionados = janela["-LISTA-"].get_indexes()
                if selecionados:
                    indice = selecionados[0]
                    break
                sg.popup_error("Selecione um item da lista.", title=titulo, modal=True)
        janela.close()
        return indice

    def le_formulario(self, titulo: str, campos: list) -> dict:
        largura_rotulo = max(len(rotulo) for _, rotulo, _ in campos) + 2
        layout = [[sg.Text(titulo, font=FONTE_TITULO)]]
        for chave, rotulo, tipo in campos:
            linha = [sg.Text(rotulo, size=(largura_rotulo, 1)),
                     sg.Input(key=chave, size=(30, 1))]
            if tipo == "data":
                linha.append(sg.CalendarButton(
                    "Calendário", target=chave, format="%d/%m/%Y", close_when_date_chosen=True,
                    month_names=MESES, day_abbreviations=DIAS, title="Escolha a data",
                    no_titlebar=False))
            layout.append(linha)
        layout.append([sg.Push(), sg.Button("Confirmar", size=(12, 1), bind_return_key=True),
                       sg.Button("Cancelar", size=(12, 1))])

        janela = sg.Window(titulo, layout, modal=True, finalize=True)
        janela[campos[0][0]].set_focus()
        try:
            while True:
                evento, valores = janela.read()
                if evento in (sg.WIN_CLOSED, "Cancelar"):
                    raise ErroDeRegra("Operação cancelada.")
                if evento != "Confirmar":
                    continue
                resultado, erros = {}, []
                for chave, rotulo, tipo in campos:
                    try:
                        resultado[chave] = self.__converte(tipo, valores[chave])
                    except ValueError as erro:
                        erros.append(f"• {rotulo}: {erro}")
                if not erros:
                    return resultado
                sg.popup_error("Corrija os campos abaixo:\n\n" + "\n".join(erros),
                               title=titulo, modal=True)
        finally:
            janela.close()

    def __converte(self, tipo: str, bruto):
        texto = (bruto or "").strip()
        if tipo == "texto":
            if not texto:
                raise ValueError("valor vazio.")
            return texto
        if tipo == "data":
            try:
                return datetime.strptime(texto, "%d/%m/%Y").date()
            except ValueError:
                raise ValueError("data inválida. Use dd/mm/aaaa (ex.: 20/11/2026).") from None
        if tipo == "hora":
            try:
                return datetime.strptime(texto, "%H:%M").time()
            except ValueError:
                raise ValueError("hora inválida. Use HH:MM (ex.: 14:30).") from None
        if tipo == "decimal":
            return self.__converte_decimal(texto)
        raise ValueError(f"tipo de campo desconhecido: {tipo}")

    def __converte_decimal(self, texto: str) -> Decimal:
        entrada = texto.replace(",", ".")
        if "e" in entrada.lower():
            raise ValueError("notação científica não permitida.")
        try:
            valor = Decimal(entrada)
        except InvalidOperation:
            raise ValueError("digite um valor numérico (ex.: 150,50).") from None
        if not valor.is_finite() or valor < 0:
            raise ValueError("valor inválido.")
        if valor > VALOR_MAXIMO:
            raise ValueError("valor máximo permitido: R$ 1.000.000.000,00.")
        return valor

    def __tamanho_lista(self, itens: list):
        largura = min(max(max(len(i) for i in itens) + 4, 50), 120)
        altura = min(max(len(itens), 5), 15)
        return (largura, altura)
