import ctypes
import math
import os
import random
import pygame
import ACO

# parametros
largura, altura = 1280, 720   # resolucao da janela
fps = 60

espaco = 1.6                  # distancia entre tendas
escala_formiga = 1.5          # tamanho da formiga
escala_seta = 1               # tamanho da seta do menu
zooms = [0.5, 1, 2, 3]        # niveis de zoom
velocidades = [0.5, 1, 2, 4, 8, 16]
pixels_por_segundo = 600      # velocidade da formiga
pausa_no_fim = 0.4

altura_painel = 64
largura_grafico = 340         # espaco do menu e do grafico

# cores
GRAMA = (86, 125, 70)
MADEIRA = (122, 82, 52)
MADEIRA_ESCURA = (74, 48, 32)
PERGAMINHO = (236, 218, 172)
TINTA = (58, 38, 26)
FEROMONIO = (240, 150, 50)
TRILHA = (250, 220, 110)
MELHOR = (130, 220, 120)
INICIO = (240, 120, 80)
BRANCO = (250, 244, 228)
CINZA = (205, 185, 150)
PRETO = (30, 22, 18)
AZUL = (86, 140, 170)
VERDE = (60, 150, 70)


# carregar imagem
def carregar_imagem(nome):
    return pygame.image.load("sprites/" + nome).convert_alpha()


# guardar imagens ja escaladas
cache = {}


def escalar(imagem, fator):
    chave = (id(imagem), fator)
    if chave not in cache:
        w, h = imagem.get_size()
        cache[chave] = pygame.transform.scale(imagem, (int(w * fator), int(h * fator)))
    return cache[chave]


# criar texto e placa
def texto(conteudo, cor, fonte_usada=None):
    return (fonte_usada or fonte_pequena).render(conteudo, True, cor)


def placa(conteudo, borda=PRETO):
    letras = texto(conteudo, TINTA)
    superficie = pygame.Surface((letras.get_width() + 12, letras.get_height() + 6))
    superficie.fill(borda)
    superficie.fill(PERGAMINHO, superficie.get_rect().inflate(-4, -4))
    superficie.blit(letras, (6, 3))
    return superficie


# desenhar sombra
def sombra(x, y, w, h):
    chave = ("sombra", int(w), int(h))
    if chave not in cache:
        cache[chave] = pygame.Surface((max(1, int(w)), max(1, int(h))), pygame.SRCALPHA)
        pygame.draw.ellipse(cache[chave], (0, 0, 0, 60), cache[chave].get_rect())
    tela.blit(cache[chave], cache[chave].get_rect(center=(x, y)))


# criar placas dos vertices
def criar_placas():
    placas = {}
    for vertice in range(1, num_vertices + 1):
        rotulo = {1: "1 saida", num_vertices: f"{num_vertices} chegada"}.get(vertice, str(vertice))
        placas[vertice] = placa(rotulo, {1: INICIO, num_vertices: MELHOR}.get(vertice, PRETO))
    return placas


# posicionar vertices em grade pela ordem dos numeros
def calcular_posicoes(num_vertices, passo):
    sorteio = random.Random(7)
    ordem = list(range(1, num_vertices + 1))

    # calcular numero de colunas
    livre_w = largura - largura_grafico - 40
    livre_h = altura - altura_painel - 40
    colunas = math.ceil(math.sqrt(len(ordem) * livre_w / livre_h))
    colunas = max(2, min(colunas, int(livre_w // passo)))

    posicoes = {}
    for k, vertice in enumerate(ordem):
        linha, coluna = divmod(k, colunas)
        torto = passo * 0.1
        posicoes[vertice] = (coluna * passo + sorteio.uniform(-torto, torto),
                             linha * passo + sorteio.uniform(-torto, torto))

    return posicoes


# converter posicao para a tela
def na_tela(ponto):
    return (int(ponto[0] * zoom + camera_x), int(ponto[1] * zoom + camera_y))


# enquadrar grafo
def enquadrar():
    livre_w = largura - largura_grafico - 40
    livre_h = altura - altura_painel - 40
    xs = [x for x, _ in posicoes.values()]
    ys = [y for _, y in posicoes.values()]
    w = max(xs) - min(xs) + passo
    h = max(ys) - min(ys) + passo

    indice = 0
    for k, z in enumerate(zooms):
        if w * z <= livre_w and h * z <= livre_h and z <= 2:
            indice = k

    z = zooms[indice]
    centro_x = (max(xs) + min(xs)) / 2
    centro_y = (max(ys) + min(ys)) / 2
    meio_x = (livre_w + 40) / 2
    meio_y = altura_painel + (livre_h + 40) / 2
    return indice, meio_x - centro_x * z, meio_y - centro_y * z


# andar pelo caminho
def andar(caminho, progresso, distancia):
    while distancia > 0 and progresso < len(caminho) - 1:
        k = int(progresso)
        comprimento = math.dist(posicoes[caminho[k]], posicoes[caminho[k + 1]])
        falta = (k + 1 - progresso) * comprimento
        if distancia >= falta:
            progresso, distancia = k + 1, distancia - falta
        else:
            progresso, distancia = progresso + distancia / comprimento, 0
    return progresso


# somar custo das arestas ja completadas
def custo_percorrido(caminho, progresso):
    k = min(int(progresso), len(caminho) - 1)
    return sum(matriz_pesos[caminho[i], caminho[i + 1]] for i in range(k))


# calcular posicao da formiga
def posicao_formiga(caminho, progresso):
    k = min(int(progresso), len(caminho) - 2)
    f = progresso - k
    x1, y1 = posicoes[caminho[k]]
    x2, y2 = posicoes[caminho[k + 1]]
    return (x1 + (x2 - x1) * f, y1 + (y2 - y1) * f), x2 < x1


# desenho
# desenhar arestas com feromonio
def desenhar_arestas(feromonio, todas):
    camada.fill((0, 0, 0, 0))
    maximo = feromonio.max()

    # todas as arestas possiveis, fracas por baixo
    if todas:
        for i, j in arestas:
            pygame.draw.line(camada, (*PRETO, 50), na_tela(posicoes[i]), na_tela(posicoes[j]), 1)

    for i, j in arestas:
        forca = feromonio[i, j] / maximo
        if forca > 0.3:   # desenhar so as mais fortes
            cor = (*FEROMONIO, int(70 + 160 * forca))
            pygame.draw.line(camada, cor, na_tela(posicoes[i]), na_tela(posicoes[j]), 1 + int(5 * forca))

    tela.blit(camada, (0, 0))


# desenhar trilha
def desenhar_caminho(pontos, cor):
    if len(pontos) > 1:
        pontos = [na_tela(p) for p in pontos]
        pygame.draw.lines(tela, PRETO, False, pontos, 8)
        pygame.draw.lines(tela, cor, False, pontos, 4)


# desenhar tendas e placas
def desenhar_tendas(caminho, progresso):
    tenda_tela = escalar(tenda, zoom)
    bandeira_tela = escalar(bandeira, zoom)
    meia_altura = tenda_tela.get_height() // 2

    for vertice, ponto in sorted(posicoes.items(), key=lambda item: item[1][1]):
        x, y = na_tela(ponto)
        sombra(x, y + meia_altura, meia_altura * 2, meia_altura / 2)

        # marcar saida e chegada
        destaque = {1: INICIO, num_vertices: MELHOR}.get(vertice)
        if destaque:
            anel = pygame.Rect(0, 0, meia_altura * 2.4, meia_altura * 0.8)
            anel.center = (x, y + meia_altura)
            pygame.draw.ellipse(tela, destaque, anel, 2)

        # trocar tenda visitada
        visitada = vertice in caminho[1:] and progresso >= caminho.index(vertice)
        imagem = bandeira_tela if visitada else tenda_tela
        tela.blit(imagem, imagem.get_rect(center=(x, y)))

        tela.blit(placas[vertice], placas[vertice].get_rect(midtop=(x, y + meia_altura + 4)))


# desenhar formiga
def desenhar_formiga(ponto, esquerda, pulo):
    x, y = na_tela(ponto)
    imagem = escalar(formiga, zoom * escala_formiga)
    sombra(x, y + 4, imagem.get_width() * 0.6, imagem.get_height() / 6)

    if esquerda:   # espelhar
        imagem = pygame.transform.flip(imagem, True, False)
    tela.blit(imagem, imagem.get_rect(midbottom=(x, y + 8 * zoom - pulo)))


# criar tecla do menu
def tecla(rotulo):
    giro = {"cima": 0, "esq": 90, "baixo": 180, "dir": 270}   # girar seta
    if rotulo in giro:
        return pygame.transform.rotate(escalar(seta, escala_seta), giro[rotulo])

    conteudo = texto(rotulo, TINTA, fonte_mini)
    largura_tecla = max(26, conteudo.get_width() + 14)
    superficie = pygame.Surface((largura_tecla, 26), pygame.SRCALPHA)
    pygame.draw.rect(superficie, PRETO, (0, 2, largura_tecla, 24), border_radius=4)   # sombra da tecla
    pygame.draw.rect(superficie, PERGAMINHO, (0, 0, largura_tecla, 23), border_radius=4)
    superficie.blit(conteudo, conteudo.get_rect(center=(largura_tecla / 2, 12)))
    return superficie


def criar_menu():
    itens = [(["Espaco"], "pausar"), (["esq", "dir"], "iteracao"), (["cima", "baixo"], "velocidade"),
             (["Scroll"], "zoom"), (["A"], "arestas"), (["G"], "grafico"),
             (["F"], "pular")]
    linhas = [([tecla(rotulo) for rotulo in teclas], texto(descricao, BRANCO, fonte_mini))
              for teclas, descricao in itens]

    # alinhar descricoes numa coluna
    coluna = max(sum(t.get_width() + 5 for t in teclas) for teclas, _ in linhas) + 10
    w, h = largura_grafico - 20, 44 + 30 * len(linhas)
    menu = pygame.Surface((w, h))
    menu.fill(PRETO)
    menu.fill(MADEIRA, (2, 2, w - 4, h - 4))
    menu.blit(texto("Controles", PERGAMINHO), (12, 10))

    y = 38
    for teclas, descricao in linhas:
        x = 12
        for t in teclas:
            menu.blit(t, (x, y + (26 - t.get_height()) // 2))
            x += t.get_width() + 5
        menu.blit(descricao, (12 + coluna, y + (26 - descricao.get_height()) // 2))
        y += 30
    return menu


# desenhar painel
def valor(rotulo, numero, cor, x):
    tela.blit(texto(rotulo, CINZA), (x, 8))
    tela.blit(texto(numero, cor, fonte), (x, 28))


def desenhar_painel():
    tela.fill(MADEIRA_ESCURA, (0, 0, largura, altura_painel))
    tela.fill(MADEIRA, (0, 0, largura, altura_painel - 4))
    # recorde so conta as viagens ja terminadas
    if final:
        terras, melhor = melhor_custo, melhor_custo
    else:
        terras = custo_percorrido(caminho, progresso)
        terminadas = iteracao + 1 if chegou else iteracao
        melhor = recorde[terminadas - 1] if terminadas > 0 else 0

    valor("Expedicao", f"{iteracao + 1}/{len(caminhos)}", BRANCO, 20)
    valor("Terras da viagem", f"{terras:.2f}".replace(".", ","), TRILHA, 320)
    valor("Recorde da colonia", f"{melhor:.2f}".replace(".", ","), MELHOR, 640)
    valor("Velocidade", f"{velocidades[indice_velocidade]}x", BRANCO, 1000)

    # menu de teclas
    tela.blit(ajuda, (largura - ajuda.get_width() - 10, altura_painel + 10))


# desenhar grafico de convergencia
def desenhar_grafico():
    w = largura_grafico - 20
    x0, y0 = largura - w - 10, altura_painel + 20 + ajuda.get_height()   # logo abaixo do menu
    h = altura - y0 - 10
    tela.fill(PRETO, (x0, y0, w, h))
    tela.fill(PERGAMINHO, (x0 + 2, y0 + 2, w - 4, h - 4))
    tela.blit(texto("Convergencia", TINTA), (x0 + 10, y0 + 8))

    area = pygame.Rect(x0 + 12, y0 + 32, w - 24, h - 64)
    minimo, maximo = min(pior_iteracao), max(melhor_iteracao)
    ultima = len(caminhos) if final else (iteracao + 1 if chegou else iteracao)

    # desenhar curvas
    ultima = max(ultima, 1)
    for serie, cor in ((pior_iteracao, VERDE), (media_iteracao, FEROMONIO), (melhor_iteracao, AZUL)):
        pontos = [(area.x + area.w * k / (len(serie) - 1),
                   area.bottom - area.h * (custo - minimo) / ((maximo - minimo) or 1))
                  for k, custo in enumerate(serie[:ultima])]
        if len(pontos) > 1:
            pygame.draw.lines(tela, cor, False, pontos, 2)

    # marcar iteracao atual
    x_atual = area.x + area.w * (ultima - 1) / (len(caminhos) - 1)
    pygame.draw.line(tela, CINZA, (x_atual, area.y), (x_atual, area.bottom))

    # legenda
    x = x0 + 12
    for nome, cor in (("melhor", AZUL), ("media", FEROMONIO), ("pior", VERDE)):
        tela.fill(cor, (x, y0 + h - 22, 10, 10))
        tela.blit(texto(nome, TINTA, fonte_mini), (x + 16, y0 + h - 24))
        x += 36 + fonte_mini.size(nome)[0]


# execucao
if os.name == "nt":   # evitar janela borrada no windows
    ctypes.windll.user32.SetProcessDPIAware()

pygame.init()
tela = pygame.display.set_mode((largura, altura))
pygame.display.set_caption("ACO - Caminho Mais Longo")
fonte = pygame.font.Font("fonte/fonte.ttf", 24)
fonte_pequena = pygame.font.Font("fonte/fonte.ttf", 16)
fonte_mini = pygame.font.Font("fonte/fonte.ttf", 12)
relogio = pygame.time.Clock()

# sprites
formiga = carregar_imagem("formiga.png")
tenda = carregar_imagem("tenda.png")
bandeira = carregar_imagem("bandeira.png")
seta = carregar_imagem("seta.png")   # seta para cima

# rodar aco
melhor_caminho, melhor_custo, historicos = ACO.aco(ACO.arquivo)
melhor_iteracao, media_iteracao, pior_iteracao, historico_feromonio, caminhos = historicos

# ler grafo para ter os pesos das arestas
matriz_pesos, num_vertices = ACO.carregar_grafo(ACO.arquivo)
arestas = [(i, j) for i in range(1, num_vertices + 1) for j in range(1, num_vertices + 1)
           if matriz_pesos[i, j] > 0]
recorde = [max(melhor_iteracao[:k + 1]) for k in range(len(melhor_iteracao))]

# guardar melhor caminho ate cada iteracao
melhor_ate = [caminhos[melhor_iteracao.index(recorde[k])] for k in range(len(caminhos))]

# posicoes e camera
passo = tenda.get_height() * espaco
posicoes = calcular_posicoes(num_vertices, passo)
indice_zoom, camera_x, camera_y = enquadrar()
zoom = zooms[indice_zoom]

# criar superficies fixas
camada = pygame.Surface((largura, altura), pygame.SRCALPHA)
placas = criar_placas()
ajuda = criar_menu()

# estado
iteracao, progresso, espera = 0, 0.0, 0.0
indice_velocidade = 1
pausado, final = False, False
modo_arestas = 1   # 0 fortes, 1 todas, 2 nenhuma
mostrar_grafico = True
arrastando = False
tempo = 0.0

rodando = True
while rodando:
    dt = relogio.tick(fps) / 1000
    tempo += dt

    # eventos
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            rodando = False

        elif evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_ESCAPE:
                rodando = False
            elif evento.key == pygame.K_SPACE:
                pausado = not pausado
            elif evento.key == pygame.K_RIGHT:
                iteracao, progresso, final = min(iteracao + 1, len(caminhos) - 1), 0.0, False
            elif evento.key == pygame.K_LEFT:
                iteracao, progresso, final = max(iteracao - 1, 0), 0.0, False
            elif evento.key == pygame.K_UP:
                indice_velocidade = min(indice_velocidade + 1, len(velocidades) - 1)
            elif evento.key == pygame.K_DOWN:
                indice_velocidade = max(indice_velocidade - 1, 0)
            elif evento.key == pygame.K_a:
                modo_arestas = (modo_arestas + 1) % 3
            elif evento.key == pygame.K_g:
                mostrar_grafico = not mostrar_grafico
            elif evento.key == pygame.K_f:
                iteracao, final = len(caminhos) - 1, True
            elif evento.key == pygame.K_r:
                iteracao, progresso, final = 0, 0.0, False

        # zoom
        elif evento.type == pygame.MOUSEWHEEL:
            novo = max(0, min(len(zooms) - 1, indice_zoom + (1 if evento.y > 0 else -1)))
            fator = zooms[novo] / zoom
            mx, my = pygame.mouse.get_pos()
            camera_x = mx - (mx - camera_x) * fator
            camera_y = my - (my - camera_y) * fator
            indice_zoom, zoom = novo, zooms[novo]

        # arrastar mapa
        elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            arrastando = True
        elif evento.type == pygame.MOUSEBUTTONUP and evento.button == 1:
            arrastando = False
        elif evento.type == pygame.MOUSEMOTION and arrastando:
            camera_x += evento.rel[0]
            camera_y += evento.rel[1]

    # mover formiga
    caminho = melhor_caminho if final else caminhos[iteracao]
    multiplicador = velocidades[indice_velocidade]
    if not pausado and not final:
        progresso = andar(caminho, progresso, pixels_por_segundo * multiplicador * dt)

        # passar para a proxima iteracao
        if progresso >= len(caminho) - 1:
            espera += dt * multiplicador
            if espera > pausa_no_fim:
                espera = 0.0
                if iteracao < len(caminhos) - 1:
                    iteracao, progresso = iteracao + 1, 0.0
                else:
                    final = True
                caminho = melhor_caminho if final else caminhos[iteracao]

    # ver se a formiga ja chegou no fim
    chegou = progresso >= len(caminho) - 1

    # desenho
    tela.fill(GRAMA)

    # suavizar transicao do feromonio
    if modo_arestas < 2:
        anterior = historico_feromonio[max(iteracao - 1, 0)]
        mistura = 1.0 if final else min(1.0, progresso / (len(caminho) - 1))
        desenhar_arestas(anterior + (historico_feromonio[iteracao] - anterior) * mistura, modo_arestas == 1)

    # mostrar melhor caminho no final
    if final:
        desenhar_caminho([posicoes[v] for v in melhor_caminho], MELHOR)
        desenhar_tendas(melhor_caminho, len(melhor_caminho))
        x, y = posicoes[num_vertices]
        desenhar_formiga((x - passo * 0.4, y), False, abs(math.sin(tempo * 5)) * 10)

    # mostrar formiga andando
    else:
        if iteracao > 0:
            desenhar_caminho([posicoes[v] for v in melhor_ate[iteracao - 1]], MELHOR)
        ponto, esquerda = posicao_formiga(caminho, progresso)
        desenhar_caminho([posicoes[v] for v in caminho[:int(progresso) + 1]] + [ponto], TRILHA)
        desenhar_tendas(caminho, progresso)
        andando = not pausado and progresso < len(caminho) - 1
        desenhar_formiga(ponto, esquerda, abs(math.sin(tempo * 12)) * 6 if andando else 0)

    if mostrar_grafico:
        desenhar_grafico()

    desenhar_painel()
    pygame.display.flip()

pygame.quit()