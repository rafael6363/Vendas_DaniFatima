import sqlite3

conn = sqlite3.connect('vendas.db')
cursor = conn.cursor()

# Apagar todas as tabelas (reset geral)
cursor.execute("DROP TABLE IF EXISTS Vendas")
cursor.execute("DROP TABLE IF EXISTS Reforma")
cursor.execute("DROP TABLE IF EXISTS Moveis")
cursor.execute("DROP TABLE IF EXISTS Clientes")
cursor.execute("DROP TABLE IF EXISTS Produtos")
cursor.execute("DROP TABLE IF EXISTS Categorias")

# Criar tabelas do zero
cursor.execute('''
CREATE TABLE Moveis (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    preco_base REAL NOT NULL,
    categoria_id INTEGER,
    FOREIGN KEY (categoria_id) REFERENCES Categorias(id)
)
''')

cursor.execute('''
CREATE TABLE Clientes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    telefone TEXT,
    endereco TEXT
)
''')

cursor.execute('''
CREATE TABLE Vendas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    id_cliente INTEGER NOT NULL,
    id_produto INTEGER NOT NULL,
    quantidade INTEGER NOT NULL,
    desconto REAL NOT NULL,
    valor_total REAL NOT NULL,     
    data_venda TEXT NOT NULL,
    data_entrega TEXT NOT NULL,
    antecedencia_notificacao TEXT,
    FOREIGN KEY (id_cliente) REFERENCES Clientes(id),
    FOREIGN KEY (id_produto) REFERENCES Produtos(id)
)
''')

cursor.execute('''
CREATE TABLE Reforma (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    id_cliente INTEGER NOT NULL,
    nome_movel TEXT NOT NULL,
    descricao TEXT,
    valor REAL NOT NULL,
    data_entrada TEXT NOT NULL,
    data_entrega TEXT NOT NULL,
    antecedencia TEXT,
    FOREIGN KEY (id_cliente) REFERENCES Clientes(id)
)
''')

cursor.execute('''
CREATE TABLE Categorias (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL
)
''')

cursor.execute('''
CREATE TABLE Produtos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    preco REAL NOT NULL,
    categoria_id INTEGER,
    FOREIGN KEY (categoria_id) REFERENCES Categorias(id)
)
''')

conn.commit()
conn.close()

print("Banco de dados resetado e recriado com sucesso!")
