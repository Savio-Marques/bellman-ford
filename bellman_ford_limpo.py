import math


def bellman_ford(G, s, w):
    V = G["V"]
    E = G["E"]
    n = len(V)

    # Para todo v ∈ V(G)
    pi = {}
    d = {}
    for v in V:
        pi[v] = None      # π[v] ← NULL
        d[v] = math.inf   # d[v] ← ∞
    d[s] = 0              # d[s] ← 0

    # Para i ← 1 até n - 1
    for i in range(1, n):
        for (u, v) in E:
            if d[v] > d[u] + w[(u, v)]:
                d[v] = d[u] + w[(u, v)]
                pi[v] = u

    # Para todo (u, v) ∈ E(G)
    for (u, v) in E:
        if d[v] > d[u] + w[(u, v)]:
            return "Ciclo negativo"

    return d, pi
