import sqlite3
from kivy.uix.popup import Popup
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.spinner import Spinner
from kivy.uix.scrollview import ScrollView


class GerenciarMoveis:
    def __init__(self, banco='vendas.db'):
        self.banco = banco
        self.conn = sqlite3.connect(self.banco)
        self.cursor = self.conn.cursor()
        self.criar_tabelas()

    def criar_tabelas(self):
        # Tabela categorias
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS Categorias(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL UNIQUE
            )
        ''')
        # Tabela móveis
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS Moveis(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                categoria_id INTEGER,
                preco_base REAL NOT NULL,
                FOREIGN KEY(categoria_id) REFERENCES Categorias(id)
            )
        ''')
        self.conn.commit()

    # ------------------ Gerenciador popup ------------------
    def abrir_gerenciador(self):
        # Layout principal vertical
        self.layout = BoxLayout(orientation='vertical', spacing=10, padding=10)

        # -------------------- Formulário de adicionar --------------------
        form_layout = GridLayout(cols=2, spacing=5, size_hint_y=None, height=150)

        form_layout.add_widget(Label(text="Nome do Móvel:"))
        self.input_nome = TextInput(multiline=False)
        form_layout.add_widget(self.input_nome)

        form_layout.add_widget(Label(text="Categoria:"))
        categoria_box = BoxLayout(orientation='horizontal', spacing=5)
        self.spinner_categoria = Spinner(text='Selecione', values=self.carregar_categorias())
        categoria_box.add_widget(self.spinner_categoria)

        btn_add_categoria = Button(text="+", size_hint_x=None, width=40)
        btn_add_categoria.bind(on_press=lambda x: self.abrir_gerenciar_categorias())
        categoria_box.add_widget(btn_add_categoria)
        form_layout.add_widget(categoria_box)

        form_layout.add_widget(Label(text="Preço Base:"))
        self.input_preco = TextInput(multiline=False, input_filter='float')
        form_layout.add_widget(self.input_preco)

        btn_adicionar = Button(text="Adicionar Móvel", size_hint_y=None, height=40)
        btn_adicionar.bind(on_press=self.adicionar_movel)

        # Adiciona formulário + botão
        self.layout.add_widget(form_layout)
        self.layout.add_widget(btn_adicionar)

        # -------------------- Catálogo --------------------
        self.catalogo_scroll = ScrollView(size_hint=(1, 1))
        self.catalogo_layout = GridLayout(cols=1, spacing=5, size_hint_y=None, padding=5)
        self.catalogo_layout.bind(minimum_height=self.catalogo_layout.setter('height'))
        self.catalogo_scroll.add_widget(self.catalogo_layout)
        self.layout.add_widget(self.catalogo_scroll)

        self.atualizar_catalogo()

        # -------------------- Botão fechar --------------------
        btn_fechar = Button(text="Fechar", size_hint_y=None, height=40)
        btn_fechar.bind(on_press=lambda x: self.popup.dismiss())
        self.layout.add_widget(btn_fechar)

        # -------------------- Popup --------------------
        self.popup = Popup(title="Gerenciar Móveis", content=self.layout, size_hint=(0.9, 0.9))
        self.popup.open()

    # -------------------- Carregar categorias --------------------
    def carregar_categorias(self):
        self.cursor.execute("SELECT nome FROM Categorias")
        resultados = self.cursor.fetchall()
        return [r[0] for r in resultados] if resultados else []

    # -------------------- Adicionar móvel --------------------
    def adicionar_movel(self, instance):
        nome = self.input_nome.text.strip()
        categoria_nome = self.spinner_categoria.text
        preco = self.input_preco.text.strip()

        if not nome or categoria_nome == 'Selecione' or not preco:
            return  # pode adicionar alerta depois

        self.cursor.execute("SELECT id FROM Categorias WHERE nome=?", (categoria_nome,))
        res = self.cursor.fetchone()
        categoria_id = res[0] if res else None

        self.cursor.execute("INSERT INTO Moveis(nome,categoria_id,preco_base) VALUES (?,?,?)",
                            (nome, categoria_id, float(preco)))
        self.conn.commit()

        # limpar inputs
        self.input_nome.text = ''
        self.input_preco.text = ''
        self.spinner_categoria.text = 'Selecione'

        self.atualizar_catalogo()

    # -------------------- Atualizar catálogo --------------------
    def atualizar_catalogo(self):
        self.catalogo_layout.clear_widgets()
        self.cursor.execute("""
            SELECT m.id, m.nome, m.preco_base, c.nome
            FROM Moveis m LEFT JOIN Categorias c
            ON m.categoria_id = c.id
        """)
        moveis = self.cursor.fetchall()

        for m in moveis:
            id_m, nome, preco, categoria = m
            categoria_txt = categoria if categoria else "Sem categoria"
            texto = f"{nome} - R$ {preco:.2f} ({categoria_txt})"
            lbl = Label(text=texto, size_hint_y=None, height=30)
            self.catalogo_layout.add_widget(lbl)

    # -------------------- Gerenciar categorias --------------------
    def abrir_gerenciar_categorias(self):
        layout = BoxLayout(orientation='vertical', spacing=10, padding=10)

        input_nome = TextInput(hint_text="Nome da Categoria", multiline=False)
        layout.add_widget(input_nome)

        btn_add = Button(text="Adicionar Categoria", size_hint_y=None, height=40)
        layout.add_widget(btn_add)

        scroll = ScrollView(size_hint=(1, 1))
        self.lista_categorias = GridLayout(cols=1, spacing=5, size_hint_y=None)
        self.lista_categorias.bind(minimum_height=self.lista_categorias.setter('height'))
        scroll.add_widget(self.lista_categorias)
        layout.add_widget(scroll)

        btn_fechar = Button(text="Fechar", size_hint_y=None, height=40)
        layout.add_widget(btn_fechar)

        popup = Popup(title="Gerenciar Categorias", content=layout, size_hint=(0.8, 0.8))
        btn_fechar.bind(on_press=lambda x: popup.dismiss())

        def salvar_categoria(instance):
            nome = input_nome.text.strip()
            if nome:
                try:
                    self.cursor.execute("INSERT INTO Categorias(nome) VALUES(?)", (nome,))
                    self.conn.commit()
                    input_nome.text = ''
                    self.spinner_categoria.values = self.carregar_categorias()
                    self.atualizar_lista_categorias()
                except sqlite3.IntegrityError:
                    pass

        btn_add.bind(on_press=salvar_categoria)
        self.atualizar_lista_categorias()
        popup.open()

    def atualizar_lista_categorias(self):
        self.lista_categorias.clear_widgets()
        self.cursor.execute("SELECT nome FROM Categorias")
        categorias = self.cursor.fetchall()

        for c in categorias:
            lbl = Label(text=c[0], size_hint_y=None, height=30)
            self.lista_categorias.add_widget(lbl)
