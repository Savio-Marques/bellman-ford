import math


def bellman_ford(G, s, w):
    V = G["V"]
    E = G["E"]
    n = len(V)

    pi = {}
    d = {}
    for v in V:
        pi[v] = None
        d[v] = math.inf
    d[s] = 0

    passos = [(dict(d), dict(pi), None, "inicio", f"Inicialização: d[{s}] = 0 e demais d[v] = ∞")]

    for i in range(1, n):
        for (u, v) in E:
            if d[v] > d[u] + w[(u, v)]:
                d[v] = d[u] + w[(u, v)]
                pi[v] = u
                passos.append((dict(d), dict(pi), (u, v), "relaxou",
                               f"Rodada {i}/{n-1}: ({u}, {v}) relaxou -> d[{v}] = {d[v]}, π[{v}] = {u}"))
            else:
                passos.append((dict(d), dict(pi), (u, v), "teste",
                               f"Rodada {i}/{n-1}: testando ({u}, {v}) [peso {w[(u, v)]}] -> sem melhora"))

    for (u, v) in E:
        if d[v] > d[u] + w[(u, v)]:
            passos.append((dict(d), dict(pi), (u, v), "ciclo",
                           f'Ciclo negativo detectado em ({u}, {v})! Retornar "Ciclo negativo"'))
            return "Ciclo negativo", passos

    passos.append((dict(d), dict(pi), None, "fim", "Concluído! Menores caminhos determinados."))
    return (d, pi), passos


if __name__ == "__main__":
    from visualizador import abrir_janela

    abrir_janela()
