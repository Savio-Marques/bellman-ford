import math
import tkinter as tk
from tkinter import ttk
from bellman_ford import bellman_ford

BASE_W = 760
BASE_H = 400

EXEMPLOS = [
    {
        "titulo": "1. Pesos negativos (Dijkstra falha)",
        "s": "s",
        "V": ["s", "A", "B", "C"],
        "E": [("s", "A"), ("s", "B"), ("B", "A"), ("A", "C")],
        "w": {("s", "A"): 2, ("s", "B"): 5, ("B", "A"): -4, ("A", "C"): 2},
        "pos": {"s": (120, 200), "A": (370, 100), "B": (370, 300), "C": (630, 100)},
    },
    {
        "titulo": "2. Exemplo clássico",
        "s": "s",
        "V": ["s", "A", "B", "C", "D"],
        "E": [("s", "A"), ("s", "B"), ("A", "C"), ("A", "D"), ("B", "C"), ("C", "A"), ("D", "s")],
        "w": {("s", "A"): 6, ("s", "B"): 7, ("A", "C"): 5, ("A", "D"): -4, ("B", "C"): -3, ("C", "A"): -2, ("D", "s"): 2},
        "pos": {"s": (120, 200), "A": (350, 95), "B": (350, 305), "C": (620, 95), "D": (620, 305)},
        "label_t": {("A", "D"): 0.28, ("B", "C"): 0.72, ("D", "s"): 0.68},
    },
    {
        "titulo": "3. Ciclo negativo",
        "s": "s",
        "V": ["s", "A", "B", "C"],
        "E": [("s", "A"), ("A", "B"), ("B", "C"), ("C", "A")],
        "w": {("s", "A"): 4, ("A", "B"): 2, ("B", "C"): -6, ("C", "A"): 1},
        "pos": {"s": (120, 200), "A": (340, 200), "B": (560, 95), "C": (560, 305)},
    },
]


def _fmt(val):
    return "∞" if math.isinf(val) else str(int(val) if float(val).is_integer() else val)


class JanelaBellmanFord:
    def __init__(self, root):
        self.root = root
        self.root.title("Bellman-Ford — Passo a Passo no Grafo")
        self.root.geometry("900x680")
        self.root.minsize(720, 540)
        self.root.resizable(True, True)
        self.passos = []
        self.idx = 0
        self.after_id = None
        self.ex = EXEMPLOS[0]

        topo = tk.Frame(root, padx=10, pady=8)
        topo.pack(fill=tk.X)
        tk.Label(topo, text="Exemplo:").pack(side=tk.LEFT, padx=(0, 6))
        self.combo = ttk.Combobox(topo, state="readonly", width=34, values=[e["titulo"] for e in EXEMPLOS])
        self.combo.current(0)
        self.combo.pack(side=tk.LEFT)
        self.combo.bind("<<ComboboxSelected>>", lambda _e: self.carregar(self.combo.current()))

        self.mostrar_tabela = tk.BooleanVar(value=True)
        ttk.Checkbutton(
            topo,
            text="Mostrar tabela",
            variable=self.mostrar_tabela,
            command=self._alternar_tabela,
        ).pack(side=tk.RIGHT)

        self.canvas = tk.Canvas(
            root,
            width=BASE_W,
            height=BASE_H,
            bg="white",
            highlightthickness=1,
            highlightbackground="#cbd5e1",
        )
        self.canvas.pack(fill=tk.BOTH, expand=True, padx=10)
        self.canvas.bind("<Configure>", lambda _e: self.desenhar())

        self.lbl_texto = tk.Label(root, text="", font=("Segoe UI", 11), pady=6, padx=10, anchor="w")
        self.lbl_texto.pack(fill=tk.X)

        # Tabela de estado atual horizontal (vértice / d / π)
        self.card_tabela = tk.Frame(root, bg="white", highlightthickness=1, highlightbackground="#cbd5e1")
        self.card_tabela.pack(fill=tk.X, padx=10, pady=(0, 8))

        cabecalho_tab = tk.Frame(self.card_tabela, bg="#f8fafc", padx=10, pady=4)
        cabecalho_tab.pack(fill=tk.X)
        tk.Label(
            cabecalho_tab,
            text="TABELA DE ESTADO ATUAL",
            font=("Segoe UI", 9, "bold"),
            fg="#334155",
            bg="#f8fafc",
        ).pack(side=tk.LEFT)
        self.lbl_origem_tab = tk.Label(
            cabecalho_tab,
            text="Origem: s",
            font=("Segoe UI", 9),
            fg="#475569",
            bg="#f8fafc",
        )
        self.lbl_origem_tab.pack(side=tk.RIGHT)

        self.grade_tabela = tk.Frame(self.card_tabela, bg="#cbd5e1")
        self.grade_tabela.pack(fill=tk.X, padx=8, pady=(0, 8))
        self.celulas_d = {}
        self.celulas_pi = {}

        self.rodape = tk.Frame(root, padx=10)
        self.rodape.pack(fill=tk.X, pady=(0, 10))
        ttk.Button(self.rodape, text="Anterior", command=self.anterior).pack(side=tk.LEFT, padx=(0, 4))
        self.btn_play = ttk.Button(self.rodape, text="Play", command=self.alternar_play)
        self.btn_play.pack(side=tk.LEFT, padx=(0, 4))
        ttk.Button(self.rodape, text="Próximo", command=self.proximo).pack(side=tk.LEFT, padx=(0, 4))
        ttk.Button(self.rodape, text="Reiniciar", command=self.reiniciar).pack(side=tk.LEFT)

        self.velocidade = tk.IntVar(value=700)
        tk.Label(self.rodape, text="Velocidade:").pack(side=tk.LEFT, padx=(16, 4))
        self.lbl_vel = tk.Label(self.rodape, text="700ms", font=("Consolas", 9), width=6)
        tk.Scale(
            self.rodape,
            from_=2000,
            to=150,
            resolution=50,
            orient=tk.HORIZONTAL,
            length=120,
            showvalue=False,
            variable=self.velocidade,
            command=lambda v: self.lbl_vel.config(text=f"{v}ms"),
        ).pack(side=tk.LEFT)
        self.lbl_vel.pack(side=tk.LEFT, padx=(4, 0))

        self.lbl_passo = tk.Label(self.rodape, text="", font=("Consolas", 10))
        self.lbl_passo.pack(side=tk.RIGHT)

        self.root.bind("<Right>", lambda _e: self.proximo())
        self.root.bind("<Left>", lambda _e: self.anterior())
        self.root.bind("<space>", lambda _e: self.alternar_play())

        self.carregar(0)

    def _alternar_tabela(self):
        if self.mostrar_tabela.get():
            self.card_tabela.pack(fill=tk.X, padx=10, pady=(0, 8), before=self.rodape)
        else:
            self.card_tabela.pack_forget()

    def _montar_grade_tabela(self):
        for widget in self.grade_tabela.winfo_children():
            widget.destroy()
        self.celulas_d = {}
        self.celulas_pi = {}

        vertices = self.ex["V"]
        for col in range(len(vertices) + 1):
            self.grade_tabela.columnconfigure(col, weight=1, uniform="col")

        def cel(row, col, texto, bg="white", fg="#0f172a", bold=False):
            fonte = ("Consolas", 10, "bold") if bold else ("Consolas", 10)
            lbl = tk.Label(self.grade_tabela, text=texto, bg=bg, fg=fg, font=fonte, pady=6)
            lbl.grid(row=row, column=col, sticky="nsew", padx=(1 if col else 0, 0), pady=(1 if row else 0, 0))
            return lbl

        cel(0, 0, "vértice", bg="#e2e8f0", fg="#1e293b", bold=True)
        cel(1, 0, "d", bg="#f8fafc", fg="#334155", bold=True)
        cel(2, 0, "π", bg="#f8fafc", fg="#334155", bold=True)

        for idx, v in enumerate(vertices, start=1):
            cor_v = "#1d4ed8" if v == self.ex["s"] else "#1e293b"
            bg_v = "#eff6ff" if v == self.ex["s"] else "#f1f5f9"
            cel(0, idx, v, bg=bg_v, fg=cor_v, bold=True)
            self.celulas_d[v] = cel(1, idx, "∞")
            self.celulas_pi[v] = cel(2, idx, "—")

    def carregar(self, i):
        self.pausar()
        self.ex = EXEMPLOS[i]
        _, self.passos = bellman_ford({"V": self.ex["V"], "E": self.ex["E"]}, self.ex["s"], self.ex["w"])
        self.idx = 0
        self.lbl_origem_tab.config(text=f"Origem: {self.ex['s']}")
        self._montar_grade_tabela()
        self.canvas.focus_set()
        self.desenhar()

    def pausar(self):
        if self.after_id:
            self.root.after_cancel(self.after_id)
            self.after_id = None
        self.btn_play.config(text="Play")

    def alternar_play(self):
        if self.after_id:
            self.pausar()
            return
        if self.idx >= len(self.passos) - 1:
            self.idx = 0
        self.btn_play.config(text="Pausar")
        self._avancar_auto()

    def _avancar_auto(self):
        if self.idx < len(self.passos) - 1:
            self.idx += 1
            self.desenhar()
            self.after_id = self.root.after(self.velocidade.get(), self._avancar_auto)
        else:
            self.pausar()

    def anterior(self):
        self.pausar()
        if self.idx > 0:
            self.idx -= 1
            self.desenhar()

    def proximo(self):
        self.pausar()
        if self.idx < len(self.passos) - 1:
            self.idx += 1
            self.desenhar()

    def reiniciar(self):
        self.pausar()
        self.idx = 0
        self.desenhar()

    def _atualizar_tabela(self, d, pi, aresta_ativa, status):
        for v in self.ex["V"]:
            pi_txt = pi[v] if pi[v] is not None else "—"
            bg, fg = "white", "#0f172a"
            if aresta_ativa and aresta_ativa[1] == v and status == "relaxou":
                bg, fg = "#d1fae5", "#065f46"
            elif aresta_ativa and aresta_ativa[1] == v and status == "ciclo":
                bg, fg = "#fee2e2", "#b91c1c"
            elif v == self.ex["s"]:
                bg, fg = "#eff6ff", "#1d4ed8"

            self.celulas_d[v].config(text=_fmt(d[v]), bg=bg, fg=fg)
            self.celulas_pi[v].config(text=pi_txt, bg=bg, fg=fg)

    def desenhar(self):
        if not self.passos:
            return
        d, pi, aresta_ativa, status, texto = self.passos[self.idx]
        self.lbl_texto.config(text=texto)
        self.lbl_passo.config(text=f"Passo {self.idx + 1}/{len(self.passos)}")
        self._atualizar_tabela(d, pi, aresta_ativa, status)

        self.canvas.delete("all")
        cw = self.canvas.winfo_width()
        ch = self.canvas.winfo_height()
        if cw <= 1:
            cw, ch = BASE_W, BASE_H
        escala = min(cw / BASE_W, ch / BASE_H)
        ox = (cw - BASE_W * escala) / 2
        oy = (ch - BASE_H * escala) / 2

        pos = {v: (ox + px * escala, oy + py * escala) for v, (px, py) in self.ex["pos"].items()}
        r = max(18, 24 * escala)
        fonte_no = max(10, int(13 * escala))
        fonte_peso = max(8, int(10 * escala))
        fonte_d = max(8, int(10 * escala))

        arvore_pi = {(u, v) for v, u in pi.items() if u is not None}
        pares = set(self.ex["E"])
        label_ts = self.ex.get("label_t", {})

        for (u, v) in self.ex["E"]:
            x1, y1 = pos[u]
            x2, y2 = pos[v]
            dx, dy = x2 - x1, y2 - y1
            dist = math.hypot(dx, dy) or 1
            ux, uy, nx, ny = dx / dist, dy / dist, -dy / dist, dx / dist

            cor, larg = "#64748b", max(1.8, 2 * escala)
            if (u, v) in arvore_pi:
                cor, larg = "#059669", max(2.5, 3 * escala)
            if (u, v) == aresta_ativa:
                cor = {"relaxou": "#059669", "teste": "#d97706", "ciclo": "#dc2626"}.get(status, cor)
                larg = max(3.2, 4 * escala)

            t = label_ts.get((u, v), 0.5)
            if (v, u) in pares:
                mx = (x1 + x2) / 2 + nx * 28 * escala
                my = (y1 + y2) / 2 + ny * 28 * escala
                sx = x1 + (mx - x1) / math.hypot(mx - x1, my - y1) * r
                sy = y1 + (my - y1) / math.hypot(mx - x1, my - y1) * r
                fx = x2 - (x2 - mx) / math.hypot(x2 - mx, y2 - my) * (r + 3)
                fy = y2 - (y2 - my) / math.hypot(x2 - mx, y2 - my) * (r + 3)
                self.canvas.create_line(sx, sy, mx, my, fx, fy, smooth=True, fill=cor, width=larg, arrow=tk.LAST)
                lx = (1 - t) ** 2 * sx + 2 * (1 - t) * t * mx + t ** 2 * fx
                ly = (1 - t) ** 2 * sy + 2 * (1 - t) * t * my + t ** 2 * fy
            else:
                sx, sy = x1 + ux * r, y1 + uy * r
                fx, fy = x2 - ux * (r + 3), y2 - uy * (r + 3)
                self.canvas.create_line(sx, sy, fx, fy, fill=cor, width=larg, arrow=tk.LAST)
                lx = sx + (fx - sx) * t + nx * 13 * escala
                ly = sy + (fy - sy) * t + ny * 13 * escala

            peso_txt = str(self.ex["w"][(u, v)])
            bw = max(14, len(peso_txt) * (fonte_peso * 0.55) + 8)
            bh = max(9, fonte_peso + 1)
            self.canvas.create_rectangle(lx - bw, ly - bh, lx + bw, ly + bh, fill="white", outline="#cbd5e1")
            self.canvas.create_text(lx, ly, text=peso_txt, font=("Consolas", fonte_peso, "bold"))

        for v in self.ex["V"]:
            vx, vy = pos[v]
            borda = "#4f46e5" if v == self.ex["s"] else "#334155"
            fill = "#eef2ff" if v == self.ex["s"] else "white"
            if aresta_ativa and aresta_ativa[1] == v and status == "relaxou":
                borda, fill = "#059669", "#d1fae5"
            elif aresta_ativa and aresta_ativa[1] == v and status == "ciclo":
                borda, fill = "#dc2626", "#fee2e2"

            self.canvas.create_oval(vx - r, vy - r, vx + r, vy + r, fill=fill, outline=borda, width=max(2.2, 3 * escala))
            self.canvas.create_text(vx, vy, text=v, font=("Segoe UI", fonte_no, "bold"))
            self.canvas.create_text(vx, vy + r + 13 * escala, text=f"d={_fmt(d[v])}", font=("Consolas", fonte_d, "bold"))


def abrir_janela():
    root = tk.Tk()
    JanelaBellmanFord(root)
    root.mainloop()


if __name__ == "__main__":
    abrir_janela()
