# reforma.py
import sqlite3
from kivy.uix.popup import Popup
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from datetime import datetime
import re

class GerenciarReformas:
    def __init__(self, banco='vendas.db'):
        self.banco = banco
        self.conn = sqlite3.connect(self.banco)
        self.cursor = self.conn.cursor()
        self.criar_tabela()

    def criar_tabela(self):
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS Reforma(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome_movel TEXT,
                descricao TEXT,
                valor REAL,
                data_entrada TEXT,
                data_entrega TEXT
            )
        ''')
        self.conn.commit()

    def abrir_gerenciador(self):
        self.layout = BoxLayout(orientation='vertical', spacing=10, padding=10)

        # Lista de reformas existentes
        self.lista_layout = GridLayout(cols=1, spacing=5, size_hint_y=None)
        self.lista_layout.bind(minimum_height=self.lista_layout.setter('height'))
        self.atualizar_lista()
        scroll = ScrollView(size_hint=(1, 0.5))
        scroll.add_widget(self.lista_layout)
        self.layout.add_widget(scroll)

        # Botão Adicionar
        self.btn_adicionar = Button(text="Adicionar Reforma", size_hint_y=None, height=40)
        self.btn_adicionar.bind(on_press=self.abrir_formulario)
        self.layout.add_widget(self.btn_adicionar)

        # Botão Fechar
        self.btn_fechar = Button(text="Fechar", size_hint_y=None, height=40)
        self.btn_fechar.bind(on_press=lambda x: self.popup.dismiss())
        self.layout.add_widget(self.btn_fechar)

        self.popup = Popup(title="Gerenciar Reformas", content=self.layout, size_hint=(0.9, 0.9))
        self.popup.open()

    def atualizar_lista(self):
        self.lista_layout.clear_widgets()
        self.cursor.execute("SELECT nome_movel, valor, data_entrega FROM Reforma")
        reformas = self.cursor.fetchall()
        for nome, valor, data_entrega in reformas:
            texto = f"{nome} - R$ {valor:,.2f} - Entrega: {data_entrega}"
            lbl = Label(text=texto, size_hint_y=None, height=30)
            self.lista_layout.add_widget(lbl)

    def abrir_formulario(self, instance):
        # Remove botão Adicionar
        self.layout.remove_widget(self.btn_adicionar)

        # ScrollView para o formulário
        scroll_form = ScrollView(size_hint=(1, 0.4))
        self.form_layout = BoxLayout(orientation='vertical', spacing=10, size_hint_y=None)
        self.form_layout.bind(minimum_height=self.form_layout.setter('height'))
        scroll_form.add_widget(self.form_layout)

        # Campos do formulário
        self.input_nome = self.criar_campo("Nome do Móvel:")
        self.input_desc = self.criar_campo("Descrição:", altura=100)
        self.input_valor = self.criar_campo("Valor (R$):", altura=60)
        self.input_valor.bind(text=self.formatar_valor)
        self.input_data = self.criar_campo("Data Entrega (DD/MM/AAAA):", altura=60)
        self.input_data.bind(text=self.formatar_data)

        # Botão Salvar
        self.btn_salvar = Button(text="Salvar", size_hint_y=None, height=40)
        self.btn_salvar.bind(on_press=self.salvar_reforma)

        # Adiciona Scroll e Salvar ao layout principal
        self.layout.add_widget(scroll_form, index=1)
        self.layout.add_widget(self.btn_salvar, index=2)

    def criar_campo(self, label_text, altura=60, multiline=False):
        box = BoxLayout(orientation='vertical', spacing=5, size_hint_y=None, height=altura)
        box.add_widget(Label(text=label_text))
        input_txt = TextInput(multiline=multiline)
        box.add_widget(input_txt)
        self.form_layout.add_widget(box)
        return input_txt

    def formatar_data(self, instance, valor):
        valor = re.sub(r'[^\d]', '', valor)[:8]  # só números, máximo 8 dígitos
        if len(valor) > 2:
            valor = valor[:2] + '/' + valor[2:]
        if len(valor) > 5:
            valor = valor[:5] + '/' + valor[5:8]
        self.input_data.text = valor

    def formatar_valor(self, instance, valor):
        valor = re.sub(r'[^\d]', '', valor)
        if valor == '':
            self.input_valor.text = ''
            return
        num = int(valor)
        self.input_valor.text = f"{num:,}".replace(",", ".")

    def salvar_reforma(self, instance):
        nome = self.input_nome.text.strip()
        descricao = self.input_desc.text.strip()
        valor_text = self.input_valor.text.strip().replace('.', '').replace(',', '.')
        data_entrega = self.input_data.text.strip()

        if not nome or not valor_text or not re.match(r'^\d{2}/\d{2}/\d{4}$', data_entrega):
            return

        valor = float(valor_text)

        self.cursor.execute(
            "INSERT INTO Reforma(nome_movel, descricao, valor, data_entrada, data_entrega) VALUES (?,?,?,?,?)",
            (nome, descricao, valor, datetime.today().strftime("%d/%m/%Y"), data_entrega)
        )
        self.conn.commit()

        # Limpar formulário
        self.form_layout.clear_widgets()
        self.layout.remove_widget(self.form_layout)
        self.layout.remove_widget(self.btn_salvar)

        # Atualizar lista
        self.atualizar_lista()

        # Reexibe botão Adicionar
        self.layout.add_widget(self.btn_adicionar, index=1)
