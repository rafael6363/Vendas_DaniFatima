# calendario.py
import calendar
import sqlite3
from datetime import datetime
from kivy.uix.popup import Popup
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.core.window import Window
import locale

# Define português para meses
try:
    locale.setlocale(locale.LC_TIME, 'pt_BR.UTF-8')
except:
    pass  # Caso não funcione, mantém padrão do sistema

class CalendarioPopup:
    def __init__(self, parent):
        self.parent = parent  # TelaPrincipal para referência se precisar
        self.hoje = datetime.today()
        self.mes = self.hoje.month
        self.ano = self.hoje.year
        self.popup = None

        # Conectar ao banco
        self.conn = sqlite3.connect('vendas.db')
        self.cursor = self.conn.cursor()

    def abrir(self):
        self.mostrar_mes(self.ano, self.mes)

    def mostrar_mes(self, ano, mes):
        if self.popup:
            self.popup.dismiss()  # fecha popup anterior

        layout = BoxLayout(orientation='vertical', spacing=10, padding=10)

        # ------------------ Cabeçalho com botões ------------------
        cabecalho = BoxLayout(size_hint=(1, 0.1), spacing=5)
        botao_prev = Button(text="<", size_hint=(0.2, 1))
        botao_prev.bind(on_press=lambda x: self.mudar_mes(-1))
        botao_next = Button(text=">", size_hint=(0.2, 1))
        botao_next.bind(on_press=lambda x: self.mudar_mes(1))
        nome_mes = datetime(ano, mes, 1).strftime("%B").capitalize()
        label_mes = Label(text=f"{nome_mes} {ano}", size_hint=(0.6, 1))
        cabecalho.add_widget(botao_prev)
        cabecalho.add_widget(label_mes)
        cabecalho.add_widget(botao_next)
        layout.add_widget(cabecalho)

        # ------------------ Dias da semana ------------------
        dias_semana = ['Seg','Ter','Qua','Qui','Sex','Sáb','Dom']
        dias_layout = GridLayout(cols=7, spacing=5, size_hint=(1,0.1), padding=[0,5,0,5])
        for d in dias_semana:
            dias_layout.add_widget(Label(text=d, bold=True))
        layout.add_widget(dias_layout)

        # ------------------ Dias do mês ------------------
        grid = GridLayout(cols=7, spacing=5, size_hint=(1,0.7))

        # Pegar datas do banco
        datas_reformas = self.carregar_datas_reformas(ano, mes)
        datas_vendas = self.carregar_datas_vendas(ano, mes)

        cal = calendar.Calendar(firstweekday=0)
        for dia in cal.itermonthdays(ano, mes):
            if dia == 0:
                grid.add_widget(Label(text=''))
            else:
                btn = Button(text=str(dia))
                # Marcar cores
                data_str = f"{ano}-{mes:02d}-{dia:02d}"
                if data_str in datas_reformas:
                    btn.background_color = (1, 0, 0, 1)  # vermelho para reforma
                elif data_str in datas_vendas:
                    btn.background_color = (0, 1, 0, 1)  # verde para venda
                grid.add_widget(btn)

        layout.add_widget(grid)

        # ------------------ Botão fechar ------------------
        botao_fechar = Button(text="Fechar", size_hint=(1,0.1))
        botao_fechar.bind(on_press=lambda x: self.popup.dismiss())
        layout.add_widget(botao_fechar)

        self.popup = Popup(title="Calendário", content=layout, size_hint=(0.9, 0.9))
        self.popup.open()

    def mudar_mes(self, delta):
        self.mes += delta
        if self.mes > 12:
            self.mes = 1
            self.ano += 1
        elif self.mes < 1:
            self.mes = 12
            self.ano -= 1
        self.mostrar_mes(self.ano, self.mes)

    # ------------------ Funções para buscar datas no banco ------------------
    def carregar_datas_reformas(self, ano, mes):
        self.cursor.execute("""
            SELECT data_entrega FROM Reforma
        """)
        resultados = self.cursor.fetchall()
        datas = [d[0] for d in resultados if d[0].startswith(f"{ano}-{mes:02d}")]
        return datas

    def carregar_datas_vendas(self, ano, mes):
        self.cursor.execute("""
            SELECT data_entrega FROM Vendas
        """)
        resultados = self.cursor.fetchall()
        datas = [d[0] for d in resultados if d[0].startswith(f"{ano}-{mes:02d}")]
        return datas
