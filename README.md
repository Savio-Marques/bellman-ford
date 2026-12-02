# Algoritmo de Bellman-Ford — Visualizador Interativo em Python

Implementação em Python do **Algoritmo de Bellman-Ford** (`O(m · n)`) fiel ao pseudocódigo das notas de aula, acompanhada de uma janela interativa em `tkinter` para visualizar o funcionamento passo a passo no grafo.

Repositório: [github.com/Savio-Marques/bellman-ford](https://github.com/Savio-Marques/bellman-ford)

## Arquivos do Projeto

- [`bellman_ford_limpo.py`](bellman_ford_limpo.py): implementação pura e enxuta do pseudocódigo (ideal para leitura e apresentação em sala).
- [`bellman_ford.py`](bellman_ford.py): mesma lógica do algoritmo registrando os passos para a animação e abrindo o visualizador.
- [`visualizador.py`](visualizador.py): janela gráfica redimensionável em `tkinter` com o grafo, tabela horizontal de estados (`vértice`, `d`, `π`), controle de velocidade e navegação por teclado.

## Como Executar

Requer apenas **Python 3** (com `tkinter`, já incluso na instalação padrão do Python no Windows — nenhuma biblioteca externa precisa ser instalada).

```bash
git clone https://github.com/Savio-Marques/bellman-ford.git
cd bellman-ford
python bellman_ford.py
```

## Exemplos Incluídos

1. **Pesos negativos (Dijkstra falha)**: demonstra um grafo em que a escolha gulosa de Dijkstra erra, mas Bellman-Ford encontra os menores caminhos corretos.
2. **Exemplo clássico**: dígrafo completo com pesos positivos e negativos sem ciclo negativo.
3. **Ciclo negativo**: demonstra a verificação final identificando um ciclo de soma negativa e retornando `"Ciclo negativo"`.

## Controles na Janela

- `→` / botão **Próximo**: avança um passo
- `←` / botão **Anterior**: volta um passo
- `Espaço` / botão **Play / Pausar**: reprodução automática
- **Velocidade**: slider ajustável de `150ms` a `2000ms`
- **Mostrar tabela**: exibe ou oculta a tabela horizontal com `d` e `π`
- **Reiniciar**: retorna ao estado inicial
