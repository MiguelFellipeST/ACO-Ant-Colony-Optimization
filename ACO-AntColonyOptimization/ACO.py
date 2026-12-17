import time
import numpy as np
import matplotlib.pyplot as plt

# parametros
arquivo = "grafo2.csv"

num_formigas = 30
num_iteracoes = 100

peso_feromonio = 1.0
peso_heuristica = 2.0
evaporacao = 0.1
deposito_feromonio = 100.0
feromonio_inicial = 0.1

direcionado = True   # os otimos de referencia consideram o sentido origem -> destino
analise_tempo = False
arquivos_tempo = [   # grafos gerados pelo gerador_grafos.R
    "grafosgerados/grafo_10.csv",
    "grafosgerados/grafo_20.csv",
    "grafosgerados/grafo_40.csv",
    "grafosgerados/grafo_80.csv",
    "grafosgerados/grafo_160.csv"
]
seed = 1 
gerador_aleatorio = np.random.default_rng(seed)


# leitura
def carregar_grafo(arquivo):
    arestas = []

    with open(arquivo) as f:
        next(f)
        for linha in f:
            partes = linha.replace(",", " ").replace(";", " ").split()   # separadores
            if len(partes) == 3:
                arestas.append((
                    int(float(partes[0])),
                    int(float(partes[1])),
                    float(partes[2])
                ))

    num_vertices = max(max(o, d) for o, d, _ in arestas)
    matriz_pesos = np.zeros((num_vertices + 1, num_vertices + 1))

    for origem, destino, valor in arestas:
        if origem == destino:
            continue

        # aresta repetida
        matriz_pesos[origem, destino] = max(
            matriz_pesos[origem, destino], valor
        )

        if not direcionado:
            matriz_pesos[destino, origem] = max(
                matriz_pesos[destino, origem], valor
            )

    return matriz_pesos, num_vertices


# roleta
def roleta(candidatos, probabilidades):
    sorteio = gerador_aleatorio.random()
    acumulado = 0

    for vertice, probabilidade in zip(candidatos, probabilidades):
        acumulado += probabilidade
        if sorteio <= acumulado:
            return vertice

    return candidatos[-1]


# heuristica
def vertices_que_chegam_no_fim(matriz_pesos, visitado, vertice_final):
    consegue_chegar = np.zeros(len(matriz_pesos), dtype=bool)
    consegue_chegar[vertice_final] = True
    marcados_agora = consegue_chegar.copy()

    while marcados_agora.any():
        # chega nos marcados
        tem_aresta_para_marcados = (
            matriz_pesos[:, marcados_agora] > 0
        ).any(axis=1)

        novos = tem_aresta_para_marcados & ~visitado & ~consegue_chegar
        consegue_chegar |= novos
        marcados_agora = novos

    return consegue_chegar


# formiga
def construir_caminho(
    matriz_pesos, matriz_feromonio, vertice_inicial, vertice_final
):
    caminho = [vertice_inicial]
    visitado = np.zeros(len(matriz_pesos), dtype=bool)
    visitado[vertice_inicial] = True
    vertice_atual = vertice_inicial

    while vertice_atual != vertice_final:
        # filtros
        tem_aresta = matriz_pesos[vertice_atual] > 0
        nao_visitado = ~visitado

        consegue_chegar = vertices_que_chegam_no_fim(
            matriz_pesos, visitado, vertice_final
        )

        candidatos = np.where(
            tem_aresta & nao_visitado & consegue_chegar
        )[0]

        # probabilidade
        tau = matriz_feromonio[vertice_atual, candidatos]
        eta = matriz_pesos[vertice_atual, candidatos]

        atratividade = (
            tau ** peso_feromonio
        ) * (
            eta ** peso_heuristica
        )

        if atratividade.sum() == 0:
            atratividade = np.ones(len(candidatos))   # tudo zero

        probabilidades = atratividade / atratividade.sum()
        vertice_atual = roleta(candidatos, probabilidades)   # escolha

        caminho.append(int(vertice_atual))
        visitado[vertice_atual] = True

    return caminho


# custo
def calcular_custo(caminho, matriz_pesos):
    custo = 0

    for k in range(len(caminho) - 1):
        de, para = caminho[k], caminho[k + 1]
        custo += matriz_pesos[de, para]

    return custo


# deposito
def depositar(matriz_feromonio, caminho, quantidade):
    for k in range(len(caminho) - 1):
        de, para = caminho[k], caminho[k + 1]
        matriz_feromonio[de, para] += quantidade

        if not direcionado:
            matriz_feromonio[para, de] += quantidade


# aco
def aco(arquivo):
    matriz_pesos, num_vertices = carregar_grafo(arquivo)
    vertice_inicial, vertice_final = 1, num_vertices   # inicio e fim

    # feromonio inicial
    matriz_feromonio = np.where(
        matriz_pesos > 0, feromonio_inicial, 0.0
    )

    # existe caminho?
    sem_visitas = np.zeros(len(matriz_pesos), dtype=bool)

    if not vertices_que_chegam_no_fim(
        matriz_pesos, sem_visitas, vertice_final
    )[vertice_inicial]:
        raise SystemExit(
            f"Não existe caminho de {vertice_inicial} até "
            f"{vertice_final} em {arquivo}."
        )

    melhor_caminho, melhor_custo = None, 0   # recorde inicial
    historico_melhor, historico_media, historico_pior = [], [], []
    historico_feromonio, historico_caminhos = [], []   # para a visualizacao

    for iteracao in range(num_iteracoes):
        caminhos, custos = [], []

        for formiga in range(num_formigas):
            caminho = construir_caminho(
                matriz_pesos,
                matriz_feromonio,
                vertice_inicial,
                vertice_final
            )

            caminhos.append(caminho)
            custos.append(calcular_custo(caminho, matriz_pesos))

        # melhor global
        if max(custos) > melhor_custo:
            melhor_custo = max(custos)
            posicao_melhor = custos.index(melhor_custo)
            melhor_caminho = caminhos[posicao_melhor]

        # evaporacao
        matriz_feromonio *= (1 - evaporacao)

        # deposito
        for caminho, custo in zip(caminhos, custos):
            depositar(
                matriz_feromonio, caminho, custo / deposito_feromonio
            )

        # elitismo
        depositar(
            matriz_feromonio,
            melhor_caminho,
            melhor_custo / deposito_feromonio
        )

        # convergencia
        historico_melhor.append(max(custos))
        historico_media.append(np.mean(custos))
        historico_pior.append(min(custos))

        # visualizacao
        historico_feromonio.append(matriz_feromonio.copy())
        historico_caminhos.append(caminhos[custos.index(max(custos))])

    historicos = (
        historico_melhor,
        historico_media,
        historico_pior,
        historico_feromonio,
        historico_caminhos
    )

    return melhor_caminho, melhor_custo, historicos


# execucao (o __main__ evita rodar isto quando a visualizacao importa o arquivo)
if __name__ == "__main__" and not analise_tempo:
    inicio_cronometro = time.perf_counter()
    melhor_caminho, melhor_custo, historicos = aco(arquivo)
    tempo_execucao = time.perf_counter() - inicio_cronometro

    historico_melhor, historico_media, historico_pior = historicos[:3]

    print("Melhor caminho:", " -> ".join(map(str, melhor_caminho)))
    print(f"Custo do melhor caminho: {melhor_custo:.2f}")
    print(f"Tempo de execução: {tempo_execucao:.2f} s")

    # caminho pronto para colar no relatorio
    print("LaTeX: $" + r" \to ".join(map(str, melhor_caminho)) + "$")

    plt.plot(historico_melhor, label="Melhor da iteração")
    plt.plot(historico_media, label="Média da iteração")
    plt.plot(historico_pior, label="Pior da iteração")
    plt.xlabel("Iteração")
    plt.ylabel("Custo do caminho")
    plt.title(f"Convergência do ACO - {arquivo}")
    plt.legend()
    plt.grid(alpha=0.3)
    nome_grafo = arquivo.replace(".csv", "")
    plt.savefig(f"convergencia_{nome_grafo}.png", dpi=150)   # um por grafo
    plt.show()


# analise de tempo
if __name__ == "__main__" and analise_tempo:
    direcionado = False   # grafos do gerador nao direcionados
    lista_vertices, lista_tempos = [], []

    for nome_arquivo in arquivos_tempo:
        matriz_pesos, num_vertices = carregar_grafo(nome_arquivo)
        num_arestas = int((matriz_pesos > 0).sum() / 2)   # matriz simetrica

        inicio_cronometro = time.perf_counter()
        melhor_caminho, melhor_custo, historicos = aco(nome_arquivo)
        tempo_execucao = time.perf_counter() - inicio_cronometro

        print(
                f"{num_vertices:4d} vértices | "
                f"{num_arestas:4d} arestas | "
                f"custo {melhor_custo:.2f} | "
                f"{tempo_execucao:.2f} s"
            )

        lista_vertices.append(num_vertices)
        lista_tempos.append(tempo_execucao)

    plt.plot(lista_vertices, lista_tempos, marker="o")
    plt.xlabel("Número de vértices")
    plt.ylabel("Tempo (s)")
    plt.title("Tempo de execução do ACO")
    plt.grid(alpha=0.3)
    plt.savefig("tempo_execucao.png", dpi=150)
    plt.show()