import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime


# ==========================================
# CONFIGURAÇÕES
# ==========================================

BG = "#08111f"
SIDEBAR = "#0d1b2e"
CARD = "#11243a"
BLUE = "#078cff"
CYAN = "#00c8ff"
WHITE = "#f0f6ff"
GRAY = "#8ba3bd"
GREEN = "#19c37d"
RED = "#ff526d"
ORANGE = "#ffad42"

BANCO = "tarefas.db"


# ==========================================
# BANCO DE DADOS
# ==========================================

def conectar():
    return sqlite3.connect(BANCO)


def criar_banco():

    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tarefas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            titulo TEXT NOT NULL,
            descricao TEXT,
            categoria TEXT,
            prioridade TEXT,
            prazo TEXT,
            status TEXT DEFAULT 'Pendente',
            data_criacao TEXT
        )
    """)

    conexao.commit()
    conexao.close()


# ==========================================
# APLICAÇÃO
# ==========================================

class GerenciadorTarefas:

    def __init__(self, janela):

        self.janela = janela

        self.janela.title("TASKFLOW | Gerenciador de Tarefas")
        self.janela.geometry("1150x720")
        self.janela.minsize(950, 620)
        self.janela.configure(bg=BG)

        self.filtro_atual = "Todas"
        self.pesquisa = tk.StringVar()

        criar_banco()

        self.configurar_estilo()
        self.criar_interface()
        self.carregar_tarefas()

    # ======================================
    # ESTILO
    # ======================================

    def configurar_estilo(self):

        estilo = ttk.Style()

        estilo.theme_use("clam")

        estilo.configure(
            "Treeview",
            background=CARD,
            foreground=WHITE,
            fieldbackground=CARD,
            rowheight=42,
            borderwidth=0,
            font=("Arial", 10)
        )

        estilo.configure(
            "Treeview.Heading",
            background=SIDEBAR,
            foreground=CYAN,
            font=("Arial", 10, "bold"),
            relief="flat",
            padding=10
        )

        estilo.map(
            "Treeview",
            background=[("selected", "#075b9e")],
            foreground=[("selected", WHITE)]
        )

    # ======================================
    # INTERFACE PRINCIPAL
    # ======================================

    def criar_interface(self):

        # Cabeçalho
        header = tk.Frame(
            self.janela,
            bg=BG
        )

        header.pack(fill="x", padx=25, pady=20)

        tk.Label(
            header,
            text="TASKFLOW",
            font=("Arial", 23, "bold"),
            bg=BG,
            fg=CYAN
        ).pack(side="left")

        tk.Label(
            header,
            text="GERENCIADOR INTELIGENTE DE TAREFAS",
            font=("Arial", 9),
            bg=BG,
            fg=GRAY
        ).pack(side="left", padx=15, pady=10)

        # Painel de indicadores
        self.criar_indicadores()

        # Área principal
        principal = tk.Frame(
            self.janela,
            bg=BG
        )

        principal.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=10
        )

        # Barra de ferramentas
        ferramentas = tk.Frame(
            principal,
            bg=BG
        )

        ferramentas.pack(fill="x", pady=(0, 15))

        # Pesquisa
        self.campo_pesquisa = tk.Entry(
            ferramentas,
            textvariable=self.pesquisa,
            font=("Arial", 11),
            bg=CARD,
            fg=WHITE,
            insertbackground=WHITE,
            bd=0
        )

        self.campo_pesquisa.pack(
            side="left",
            fill="x",
            expand=True,
            ipady=12,
            padx=(0, 10)
        )

        self.campo_pesquisa.insert(0, "Pesquisar tarefa...")
        self.campo_pesquisa.bind(
            "<FocusIn>",
            self.limpar_placeholder
        )

        self.campo_pesquisa.bind(
            "<KeyRelease>",
            lambda e: self.carregar_tarefas()
        )

        # Botão adicionar
        self.botao(
            ferramentas,
            "+ Nova tarefa",
            self.abrir_cadastro,
            BLUE
        ).pack(side="right")

        # Filtros
        filtros = tk.Frame(
            principal,
            bg=BG
        )

        filtros.pack(fill="x", pady=(0, 12))

        for filtro in [
            "Todas",
            "Pendente",
            "Em andamento",
            "Concluída",
            "Atrasada"
        ]:

            tk.Button(
                filtros,
                text=filtro,
                command=lambda f=filtro: self.alterar_filtro(f),
                bg=SIDEBAR,
                fg=CYAN if filtro == self.filtro_atual else GRAY,
                activebackground=BLUE,
                activeforeground=WHITE,
                font=("Arial", 9, "bold"),
                bd=0,
                padx=12,
                pady=9,
                cursor="hand2"
            ).pack(side="left", padx=(0, 7))

        # Tabela
        tabela_frame = tk.Frame(
            principal,
            bg=CARD
        )

        tabela_frame.pack(
            fill="both",
            expand=True
        )

        colunas = (
            "id",
            "titulo",
            "categoria",
            "prioridade",
            "prazo",
            "status"
        )

        self.tabela = ttk.Treeview(
            tabela_frame,
            columns=colunas,
            show="headings",
            selectmode="browse"
        )

        configuracoes = {
            "id": ("ID", 45),
            "titulo": ("TAREFA", 240),
            "categoria": ("CATEGORIA", 125),
            "prioridade": ("PRIORIDADE", 110),
            "prazo": ("PRAZO", 110),
            "status": ("STATUS", 135)
        }

        for coluna, (titulo, largura) in configuracoes.items():

            self.tabela.heading(
                coluna,
                text=titulo
            )

            self.tabela.column(
                coluna,
                width=largura,
                minwidth=45,
                anchor="center"
            )

        self.tabela.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=10
        )

        self.tabela.bind(
            "<Double-1>",
            lambda e: self.editar_tarefa()
        )

        # Botões inferiores
        acoes = tk.Frame(
            principal,
            bg=BG
        )

        acoes.pack(fill="x", pady=15)

        self.botao(
            acoes,
            "Editar",
            self.editar_tarefa,
            "#174c78"
        ).pack(side="left", padx=(0, 8))

        self.botao(
            acoes,
            "Concluir",
            self.concluir_tarefa,
            GREEN
        ).pack(side="left", padx=8)

        self.botao(
            acoes,
            "Excluir",
            self.excluir_tarefa,
            "#9d3045"
        ).pack(side="left", padx=8)

        self.botao(
            acoes,
            "Atualizar",
            self.carregar_tarefas,
            SIDEBAR
        ).pack(side="right")

    # ======================================
    # BOTÕES
    # ======================================

    def botao(self, pai, texto, comando, cor):

        return tk.Button(
            pai,
            text=texto,
            command=comando,
            bg=cor,
            fg=WHITE,
            activebackground=BLUE,
            activeforeground=WHITE,
            font=("Arial", 10, "bold"),
            bd=0,
            padx=15,
            pady=10,
            cursor="hand2"
        )

    # ======================================
    # INDICADORES
    # ======================================

    def criar_indicadores(self):

        area = tk.Frame(
            self.janela,
            bg=BG
        )

        area.pack(fill="x", padx=25)

        self.indicadores = {}

        dados = [
            ("total", "TOTAL DE TAREFAS", CYAN),
            ("pendentes", "PENDENTES", ORANGE),
            ("andamento", "EM ANDAMENTO", BLUE),
            ("concluidas", "CONCLUÍDAS", GREEN)
        ]

        for chave, titulo, cor in dados:

            card = tk.Frame(
                area,
                bg=CARD,
                padx=15,
                pady=13
            )

            card.pack(
                side="left",
                expand=True,
                fill="x",
                padx=5
            )

            tk.Label(
                card,
                text=titulo,
                font=("Arial", 8, "bold"),
                bg=CARD,
                fg=GRAY
            ).pack(anchor="w")

            valor = tk.Label(
                card,
                text="0",
                font=("Arial", 24, "bold"),
                bg=CARD,
                fg=cor
            )

            valor.pack(anchor="w", pady=(5, 0))

            self.indicadores[chave] = valor

    def atualizar_indicadores(self):

        conexao = conectar()
        cursor = conexao.cursor()

        cursor.execute("""
            SELECT
                COUNT(*),
                SUM(CASE WHEN status = 'Pendente' THEN 1 ELSE 0 END),
                SUM(CASE WHEN status = 'Em andamento' THEN 1 ELSE 0 END),
                SUM(CASE WHEN status = 'Concluída' THEN 1 ELSE 0 END)
            FROM tarefas
        """)

        resultado = cursor.fetchone()
        conexao.close()

        valores = [
            resultado[0] or 0,
            resultado[1] or 0,
            resultado[2] or 0,
            resultado[3] or 0
        ]

        chaves = [
            "total",
            "pendentes",
            "andamento",
            "concluidas"
        ]

        for chave, valor in zip(chaves, valores):
            self.indicadores[chave].config(text=str(valor))

    # ======================================
    # PLACEHOLDER DA PESQUISA
    # ======================================

    def limpar_placeholder(self, evento):

        if self.campo_pesquisa.get() == "Pesquisar tarefa...":

            self.campo_pesquisa.delete(0, tk.END)

    # ======================================
    # FILTROS
    # ======================================

    def alterar_filtro(self, filtro):

        self.filtro_atual = filtro
        self.carregar_tarefas()

    # ======================================
    # CARREGAR TAREFAS
    # ======================================

    def carregar_tarefas(self):

        for item in self.tabela.get_children():
            self.tabela.delete(item)

        conexao = conectar()
        cursor = conexao.cursor()

        cursor.execute("""
            SELECT id, titulo, categoria, prioridade, prazo, status
            FROM tarefas
            ORDER BY id DESC
        """)

        tarefas = cursor.fetchall()

        conexao.close()

        pesquisa = self.campo_pesquisa.get().strip().lower()

        if pesquisa == "pesquisar tarefa...":
            pesquisa = ""

        for tarefa in tarefas:

            id_tarefa, titulo, categoria, prioridade, prazo, status = tarefa

            if pesquisa and pesquisa not in titulo.lower():
                continue

            if self.filtro_atual == "Atrasada":

                atrasada = (
                    status != "Concluída"
                    and prazo
                    and prazo < datetime.now().strftime("%Y-%m-%d")
                )

                if not atrasada:
                    continue

            elif self.filtro_atual != "Todas":

                if status != self.filtro_atual:
                    continue

            self.tabela.insert(
                "",
                tk.END,
                values=(
                    id_tarefa,
                    titulo,
                    categoria,
                    prioridade,
                    prazo,
                    status
                )
            )

        self.atualizar_indicadores()

    # ======================================
    # CADASTRAR TAREFA
    # ======================================

    def abrir_cadastro(self):

        self.janela_formulario()

    # ======================================
    # FORMULÁRIO DE TAREFAS
    # ======================================

    def janela_formulario(self, tarefa=None):

        editar = tarefa is not None

        formulario = tk.Toplevel(self.janela)

        formulario.title(
            "Editar tarefa" if editar else "Nova tarefa"
        )

        formulario.geometry("430x550")
        formulario.resizable(False, False)
        formulario.configure(bg=BG)

        formulario.transient(self.janela)
        formulario.grab_set()

        tk.Label(
            formulario,
            text="EDITAR TAREFA" if editar else "NOVA TAREFA",
            font=("Arial", 19, "bold"),
            bg=BG,
            fg=CYAN
        ).pack(pady=20)

        container = tk.Frame(
            formulario,
            bg=BG
        )

        container.pack(
            fill="both",
            expand=True,
            padx=30
        )

        def criar_campo(rotulo):

            tk.Label(
                container,
                text=rotulo,
                font=("Arial", 9, "bold"),
                bg=BG,
                fg=GRAY
            ).pack(anchor="w", pady=(8, 4))

        criar_campo("Título da tarefa")

        campo_titulo = tk.Entry(
            container,
            font=("Arial", 11),
            bg=CARD,
            fg=WHITE,
            insertbackground=WHITE,
            bd=0
        )

        campo_titulo.pack(fill="x", ipady=9)

        criar_campo("Descrição")

        campo_descricao = tk.Text(
            container,
            height=4,
            font=("Arial", 10),
            bg=CARD,
            fg=WHITE,
            insertbackground=WHITE,
            bd=0
        )

        campo_descricao.pack(fill="x")

        criar_campo("Categoria")

        categoria = ttk.Combobox(
            container,
            values=[
                "Estudos",
                "Trabalho",
                "Projetos",
                "Pessoal",
                "Outros"
            ],
            state="readonly",
            font=("Arial", 10)
        )

        categoria.pack(fill="x", ipady=5)
        categoria.set("Estudos")

        criar_campo("Prioridade")

        prioridade = ttk.Combobox(
            container,
            values=["Baixa", "Média", "Alta"],
            state="readonly",
            font=("Arial", 10)
        )

        prioridade.pack(fill="x", ipady=5)
        prioridade.set("Média")

        criar_campo("Prazo (AAAA-MM-DD)")

        campo_prazo = tk.Entry(
            container,
            font=("Arial", 10),
            bg=CARD,
            fg=WHITE,
            insertbackground=WHITE,
            bd=0
        )

        campo_prazo.pack(fill="x", ipady=8)

        criar_campo("Status")

        status = ttk.Combobox(
            container,
            values=[
                "Pendente",
                "Em andamento",
                "Concluída"
            ],
            state="readonly",
            font=("Arial", 10)
        )

        status.pack(fill="x", ipady=5)
        status.set("Pendente")

        # Preencher campos para edição
        if editar:

            campo_titulo.insert(0, tarefa[1])

            campo_descricao.insert(
                "1.0",
                tarefa[2] or ""
            )

            categoria.set(tarefa[3])
            prioridade.set(tarefa[4])
            campo_prazo.insert(0, tarefa[5] or "")
            status.set(tarefa[6])

        def salvar():

            titulo = campo_titulo.get().strip()
            descricao = campo_descricao.get("1.0", tk.END).strip()
            cat = categoria.get()
            prio = prioridade.get()
            prazo = campo_prazo.get().strip()
            situacao = status.get()

            if not titulo:
                messagebox.showwarning(
                    "Atenção",
                    "Informe o título da tarefa.",
                    parent=formulario
                )
                return

            if prazo:
                try:
                    datetime.strptime(prazo, "%Y-%m-%d")
                except ValueError:
                    messagebox.showwarning(
                        "Data inválida",
                        "Informe a data no formato AAAA-MM-DD.",
                        parent=formulario
                    )
                    return

            if not cat or not prio or not situacao:
                messagebox.showwarning(
                    "Atenção",
                    "Preencha todos os campos.",
                    parent=formulario
                )
                return

            conexao = conectar()
            cursor = conexao.cursor()

            if editar:

                cursor.execute("""
                    UPDATE tarefas
                    SET titulo = ?,
                        descricao = ?,
                        categoria = ?,
                        prioridade = ?,
                        prazo = ?,
                        status = ?
                    WHERE id = ?
                """, (
                    titulo,
                    descricao,
                    cat,
                    prio,
                    prazo,
                    situacao,
                    tarefa[0]
                ))

            else:

                cursor.execute("""
                    INSERT INTO tarefas (
                        titulo,
                        descricao,
                        categoria,
                        prioridade,
                        prazo,
                        status,
                        data_criacao
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    titulo,
                    descricao,
                    cat,
                    prio,
                    prazo,
                    situacao,
                    datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                ))

            conexao.commit()
            conexao.close()

            formulario.destroy()

            self.carregar_tarefas()

            messagebox.showinfo(
                "Sucesso",
                "Tarefa salva com sucesso!",
                parent=self.janela
            )

        self.botao(
            formulario,
            "SALVAR TAREFA",
            salvar,
            BLUE
        ).pack(fill="x", padx=30, pady=20)

    # ======================================
    # SELECIONAR TAREFA
    # ======================================

    def obter_tarefa_selecionada(self):

        selecao = self.tabela.selection()

        if not selecao:

            messagebox.showwarning(
                "Atenção",
                "Selecione uma tarefa primeiro.",
                parent=self.janela
            )

            return None

        valores = self.tabela.item(
            selecao[0],
            "values"
        )

        return valores

    # ======================================
    # EDITAR TAREFA
    # ======================================

    def editar_tarefa(self):

        selecionada = self.obter_tarefa_selecionada()

        if not selecionada:
            return

        conexao = conectar()
        cursor = conexao.cursor()

        cursor.execute("""
            SELECT id, titulo, descricao, categoria,
                   prioridade, prazo, status
            FROM tarefas
            WHERE id = ?
        """, (selecionada[0],))

        tarefa = cursor.fetchone()

        conexao.close()

        if tarefa:
            self.janela_formulario(tarefa)

    # ======================================
    # CONCLUIR TAREFA
    # ======================================

    def concluir_tarefa(self):

        tarefa = self.obter_tarefa_selecionada()

        if not tarefa:
            return

        conexao = conectar()
        cursor = conexao.cursor()

        cursor.execute("""
            UPDATE tarefas
            SET status = 'Concluída'
            WHERE id = ?
        """, (tarefa[0],))

        conexao.commit()
        conexao.close()

        self.carregar_tarefas()

        messagebox.showinfo(
            "Sucesso",
            "Tarefa concluída!",
            parent=self.janela
        )

    # ======================================
    # EXCLUIR TAREFA
    # ======================================

    def excluir_tarefa(self):

        tarefa = self.obter_tarefa_selecionada()

        if not tarefa:
            return

        confirmar = messagebox.askyesno(
            "Confirmar exclusão",
            f"Deseja excluir a tarefa '{tarefa[1]}'?",
            parent=self.janela
        )

        if not confirmar:
            return

        conexao = conectar()
        cursor = conexao.cursor()

        cursor.execute("""
            DELETE FROM tarefas
            WHERE id = ?
        """, (tarefa[0],))

        conexao.commit()
        conexao.close()

        self.carregar_tarefas()

        messagebox.showinfo(
            "Sucesso",
            "Tarefa excluída!",
            parent=self.janela
        )


# ==========================================
# INICIALIZAÇÃO
# ==========================================

if __name__ == "__main__":

    criar_banco()

    janela = tk.Tk()

    app = GerenciadorTarefas(janela)

    janela.mainloop()
