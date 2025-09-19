# main.py
import sqlite3
from kivy.app import App
from kivy.core.window import Window
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.image import Image
from kivy.uix.popup import Popup
from kivy.graphics import Color, RoundedRectangle

from moveis import GerenciarMoveis
from reforma import GerenciarReformas
from calendario import CalendarioPopup

# Simular tela de celular
Window.size = (360, 640)


# ------------------ Botão arredondado ------------------
class BotaoArredondado(Button):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.background_normal = ''
        self.background_color = (0, 0, 0, 0)
        with self.canvas.before:
            Color(0.2, 0.6, 0.9, 1)
            self.rect = RoundedRectangle(size=self.size, pos=self.pos, radius=[20])
        self.bind(pos=self.update_rect, size=self.update_rect)

    def update_rect(self, *args):
        self.rect.pos = self.pos
        self.rect.size = self.size


# ------------------ Tela Inicial ------------------
class TelaInicial(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = FloatLayout()

        # Imagem de fundo
        imagem_fundo = Image(source='img/fundo_login.png', allow_stretch=True, keep_ratio=False,
                             size_hint=(1, 1), pos_hint={'x': 0, 'y': 0})
        layout.add_widget(imagem_fundo)

        # Label com nome do app
        label = Label(text="Sistema de Controle de Vendas", font_size=24,
                      size_hint=(1, 0.1), pos_hint={'center_x': 0.5, 'top': 0.9}, color=(1, 1, 1, 1))
        layout.add_widget(label)

        # Botão iniciar
        botao_iniciar = BotaoArredondado(text="Iniciar", size_hint=(0.5, 0.1),
                                         pos_hint={'center_x': 0.5, 'y': 0.1})
        botao_iniciar.bind(on_press=self.ir_para_principal)
        layout.add_widget(botao_iniciar)

        self.add_widget(layout)

    def ir_para_principal(self, instance):
        self.manager.current = 'tela_principal'


# ------------------ Tela Principal ------------------
class TelaPrincipal(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = FloatLayout()

        # Imagem de fundo
        imagem_fundo = Image(source='img/fundo_principal.png', allow_stretch=True, keep_ratio=False,
                             size_hint=(1, 1), pos_hint={'x': 0, 'y': 0})
        layout.add_widget(imagem_fundo)

        # --- Resumo de vendas ---
        resumo_layout = BoxLayout(orientation='horizontal', size_hint=(0.6, 0.15), pos_hint={'x': 0, 'top': 1})
        self.label_qtd_vendas = Label(text="Vendas: 0", font_size=16)
        self.label_valor_total = Label(text="Total: R$ 0,00", font_size=16)
        resumo_layout.add_widget(self.label_qtd_vendas)
        resumo_layout.add_widget(self.label_valor_total)
        layout.add_widget(resumo_layout)

        # ------------------- Botão Calendário -------------------
        botao_calendario = Button(text="📅", size_hint=(0.15, 0.08), pos_hint={'right': 1, 'top': 1})
        botao_calendario.bind(on_press=self.abrir_calendario)
        layout.add_widget(botao_calendario)

        # ------------------- Menu de opções -------------------
        menu_layout = GridLayout(cols=2, size_hint=(0.8, 0.4),
                                 pos_hint={'center_x': 0.5, 'center_y': 0.55}, spacing=10)

        # Botão Registrar Venda (pode expandir depois)
        botao_venda = Button(text="Registrar Venda")
        menu_layout.add_widget(botao_venda)

        # Gerenciar Móveis
        self.gerenciar_moveis = GerenciarMoveis(banco='vendas.db')
        botao_movel = Button(text="Gerenciar Móveis")
        botao_movel.bind(on_press=lambda x: self.gerenciar_moveis.abrir_gerenciador())
        menu_layout.add_widget(botao_movel)

        # Registrar Reforma
        self.gerenciar_reformas = GerenciarReformas(banco='vendas.db')
        botao_reforma = Button(text="Registrar Reforma")
        botao_reforma.bind(on_press=lambda x: self.gerenciar_reformas.abrir_gerenciador())
        menu_layout.add_widget(botao_reforma)

        layout.add_widget(menu_layout)

        # ------------------- Lista de próximas entregas -------------------
        scroll = ScrollView(size_hint=(0.9, 0.2), pos_hint={'center_x': 0.5, 'y': 0.05})
        self.lista_entregas = BoxLayout(orientation='vertical', size_hint_y=None)
        self.lista_entregas.bind(minimum_height=self.lista_entregas.setter('height'))
        scroll.add_widget(self.lista_entregas)
        layout.add_widget(scroll)

        self.add_widget(layout)

    # ------------------- Função Calendário -------------------
    def abrir_calendario(self, instance):
        calendario = CalendarioPopup(self)
        calendario.abrir()


# ------------------ App ------------------
class VendasApp(App):
    def build(self):
        self.conn = sqlite3.connect('vendas.db')
        self.cursor = self.conn.cursor()
        sm = ScreenManager()
        sm.add_widget(TelaInicial(name='tela_inicial'))
        sm.add_widget(TelaPrincipal(name='tela_principal'))
        return sm


if __name__ == "__main__":
    VendasApp().run()
