import random

import pygame

from config import *
from entidades import Jogador
from fases import Fase, TOTAL_FASES
from misterio import SUSPEITOS, Misterio, ficha
from obstaculos import desenhar_icone_chave
from recursos import Sons, carregar_imagem

HISTORIA = (
    "Na véspera da coroação do jovem rei Theodric, o Grimório das Sete Chamas foi roubado da Academia Arcana de Valdris.",
    "Sem ele, o feitiço que protege o reino se desfaz ao amanhecer.",

    "Você, aprendiz de mago e investigador da Ordem, deve vasculhar a Biblioteca, a Masmorra e a Torre em busca de pistas.",
    "Depois, acuse o traidor diante do Conselho.",
    "Cinco suspeitos. Uma noite. Nenhum erro permitido.",
)

CONTROLES = [
    ("Setas  /  A  D", "Mover"),
    ("Espaço", "Pular"),
    ("Z", "Lançar feitiço"),
    ("E", "Examinar / abrir / alavanca"),
    ("ESC", "Pausar"),
]


class Jogo:
    def __init__(self):
        pygame.init()
        try:
            pygame.mixer.init()
        except pygame.error:
            pass
        self.tela = pygame.display.set_mode((LARGURA, ALTURA))
        pygame.display.set_caption(TITULO)
        icone = carregar_imagem("mago.png", (32, 32))
        if icone:
            pygame.display.set_icon(icone)
        self.relogio = pygame.time.Clock()
        self.fonte_titulo = pygame.font.SysFont(FONTE, 60, bold=True)
        self.fonte_grande = pygame.font.SysFont(FONTE, 34, bold=True)
        self.fonte = pygame.font.SysFont(FONTE, 22)
        self.fonte_pequena = pygame.font.SysFont(FONTE, 17)
        self.fonte_negrito = pygame.font.SysFont(FONTE, 18, bold=True)
        self.fonte_mini = pygame.font.SysFont(FONTE, 15)
        self.fonte_mini_negrito = pygame.font.SysFont(FONTE, 15, bold=True)
        self.sons = Sons()
        self.sons.tocar_musica()

        self.estado = "menu"
        self.rodando = True
        self.fundo_menu = self.criar_fundo_menu()
        self.particulas = [self.nova_particula(True) for _ in range(70)]
        self.efeitos = []
        self.camera = [0.0, 0.0]

    # -- partida --
    def novo_jogo(self):
        self.misterio = Misterio()
        self.tempo_restante = TEMPO_TOTAL
        self.jogador = Jogador(0, 0)
        self.selecionado = 0
        self.motivo = ""
        self.cristais = 0
        self.carregar_fase(0)

    def carregar_fase(self, indice):
        self.indice_fase = indice
        self.fase = Fase(indice)
        self.jogador.reposicionar(*self.fase.inicio)
        self.projeteis = []
        self.efeitos = []
        self.aviso, self.tempo_aviso, self.aviso_alerta = "", 0, False
        self.flash = 0
        self.ferido_no_quadro = False
        self.tempo_titulo_sala = 210
        self.centralizar_camera(imediato=True)
        self.sons.tocar_musica("musica.ogg")

    def proxima_sala(self):
        self.sons.tocar_musica("musica.ogg")
        if self.indice_fase + 1 >= TOTAL_FASES:
            self.estado = "acusacao"
        else:
            self.carregar_fase(self.indice_fase + 1)

    def perto_da_pista(self):
        pista = self.fase.pista
        return not pista.coletada and self.jogador.rect.colliderect(pista.rect.inflate(40, 40))

    def interagir(self):
        fase, jogador = self.fase, self.jogador
        pista, porta = fase.pista, fase.porta
        alavanca = fase.alavanca_perto(jogador)
        if self.perto_da_pista():
            if pista.trancada:
                if not fase.chave_coletada:
                    self.mostrar_aviso("O baú está trancado. Procure a chave nesta sala!", alerta=True)
                    return
                pista.trancada = False
                self.sons.tocar("bau")
            pista.coletada = True
            self.misterio.registrar(self.indice_fase)
            self.texto_pista = self.misterio.texto_pista(self.indice_fase, fase.lugar)
            self.explosao(pista.rect.center, DOURADO, 24)
            self.sons.tocar("pista")
            self.estado = "pista"
        elif alavanca:
            fase.puxar(alavanca)
            self.sons.tocar("alavanca")
        elif jogador.rect.colliderect(porta.rect):
            if porta.aberta:
                self.proxima_sala()
            elif not pista.coletada:
                self.mostrar_aviso("A porta está selada por magia. Encontre a pista desta sala!", alerta=True)
            else:
                self.mostrar_aviso("O Guardião de Pedra protege a porta. Derrote-o com seus feitiços!", alerta=True)

    def mostrar_aviso(self, texto, alerta=False, duracao=130):
        self.aviso, self.tempo_aviso, self.aviso_alerta = texto, duracao, alerta

    def levar_golpe(self, origem_x):
        jogador = self.jogador
        if self.ferido_no_quadro or jogador.invencivel > 0:
            return
        self.ferido_no_quadro = True
        jogador.coracoes -= 1
        self.sons.tocar("dano")
        if jogador.coracoes <= 0:
            self.perder_vida()
            return
        self.flash = 10
        jogador.invencivel = FRAMES_INVENCIVEL
        jogador.recuar(origem_x)

    def cair(self):
        if not self.ferido_no_quadro:
            self.ferido_no_quadro = True
            self.jogador.coracoes -= 1
            self.sons.tocar("dano")
            if self.jogador.coracoes <= 0:
                self.perder_vida()
                return
        self.flash = 10
        self.voltar_para_vela()

    def perder_vida(self):
        jogador = self.jogador
        jogador.vidas -= 1
        jogador.coracoes = CORACOES
        self.flash = 24
        if jogador.vidas <= 0:
            return
        self.mostrar_aviso("Você perdeu uma vida!", alerta=True, duracao=90)
        self.voltar_para_vela()

    def voltar_para_vela(self):
        jogador = self.jogador
        jogador.reposicionar(*self.fase.checkpoint)
        jogador.invencivel = FRAMES_INVENCIVEL
        self.projeteis = [p for p in self.projeteis if p.dono == "jogador"]
        self.centralizar_camera(imediato=True)

    def coletar_cristal(self, centro):
        self.cristais += 1
        self.sons.tocar("cristal")
        self.explosao(centro, COR_CRISTAL, 6)
        if self.cristais % CRISTAIS_POR_VIDA == 0 and self.jogador.vidas < VIDAS_MAX:
            self.jogador.vidas += 1
            self.sons.tocar("vida")
            self.mostrar_aviso(f"{CRISTAIS_POR_VIDA} cristais de mana! Você ganhou uma vida extra.")

    def tratar_eventos_fase(self, eventos):
        for evento in eventos:
            tipo = evento[0]
            if tipo == "som":
                self.sons.tocar(evento[1])
            elif tipo == "dano":
                self.levar_golpe(evento[1])
            elif tipo == "queda":
                self.cair()
            elif tipo == "cristal":
                self.coletar_cristal(evento[1])
            elif tipo == "checkpoint":
                self.sons.tocar("checkpoint")
            elif tipo == "chave":
                self.sons.tocar("chave")
                self.mostrar_aviso("Você encontrou a chave do baú das relíquias!")

    def acusar(self):
        acusado = SUSPEITOS[self.selecionado]
        if self.misterio.acusar(acusado):
            self.fim_de_jogo(True, f"{acusado['nome']} confessou o roubo! "
                                   "O Grimório das Sete Chamas voltou à Academia e o reino está protegido.")
        else:
            culpado = self.misterio.culpado["nome"]
            self.fim_de_jogo(False, f"Você acusou {acusado['nome']} injustamente...  "
                                    f"O verdadeiro culpado era {culpado}, que fugiu com o grimório.")

    def fim_de_jogo(self, venceu, motivo):
        self.estado = "vitoria" if venceu else "derrota"
        self.motivo = motivo
        if venceu:
            self.sons.tocar_musica("vitoria.ogg")
        else:
            self.sons.tocar_musica("musica.ogg")
            self.sons.tocar("derrota")

    def executar(self):
        while self.rodando:
            dt = self.relogio.tick(FPS) / 1000
            self.tratar_eventos()
            self.atualizar(dt)
            self.desenhar()
            pygame.display.flip()
        pygame.quit()

    def tratar_eventos(self):
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                self.rodando = False
            elif evento.type == pygame.KEYDOWN:
                self.tecla_pressionada(evento.key)
            elif evento.type == pygame.KEYUP and self.estado == "jogando":
                if evento.key in (pygame.K_SPACE, pygame.K_w, pygame.K_UP):
                    self.jogador.soltar_pulo()

    def tecla_pressionada(self, tecla):
        confirmar = tecla in (pygame.K_RETURN, pygame.K_KP_ENTER)
        if self.estado == "menu":
            if confirmar:
                self.novo_jogo()
                self.estado = "historia"
            elif tecla == pygame.K_ESCAPE:
                self.rodando = False

        elif self.estado == "historia":
            if confirmar:
                self.estado = "como_jogar"

        elif self.estado == "como_jogar":
            if confirmar:
                self.estado = "jogando"

        elif self.estado == "jogando":
            if tecla == pygame.K_ESCAPE:
                self.estado = "pausa"
            elif tecla in (pygame.K_SPACE, pygame.K_w, pygame.K_UP):
                if self.jogador.pular():
                    self.sons.tocar("pulo")
            elif tecla == pygame.K_z:
                feitico = self.jogador.lancar_feitico()
                if feitico:
                    self.projeteis.append(feitico)
                    self.sons.tocar("feitico")
            elif tecla == pygame.K_e:
                self.interagir()

        elif self.estado == "pista":
            if confirmar or tecla == pygame.K_e:
                self.estado = "jogando"

        elif self.estado == "pausa":
            if tecla == pygame.K_ESCAPE:
                self.estado = "jogando"
            elif tecla == pygame.K_m:
                self.sons.tocar_musica("musica.ogg")
                self.estado = "menu"

        elif self.estado == "acusacao":
            if tecla in (pygame.K_LEFT, pygame.K_a):
                self.selecionado = (self.selecionado - 1) % len(SUSPEITOS)
            elif tecla in (pygame.K_RIGHT, pygame.K_d):
                self.selecionado = (self.selecionado + 1) % len(SUSPEITOS)
            elif confirmar:
                self.acusar()

        elif self.estado in ("vitoria", "derrota"):
            if confirmar:
                self.estado = "menu"
                self.sons.tocar_musica("musica.ogg")
            elif tecla == pygame.K_ESCAPE:
                self.rodando = False

    def atualizar(self, dt):
        for p in self.particulas:
            p["y"] -= p["vel"]
            if p["y"] < -5:
                p.update(self.nova_particula(False))
        if self.estado == "jogando":
            self.atualizar_jogo(dt)

    def atualizar_jogo(self, dt):
        self.tempo_restante -= dt
        if self.tempo_restante <= 0:
            self.tempo_restante = 0
            self.fim_de_jogo(False, "O sol nasceu... O feitiço de proteção se desfez e o ladrão escapou com o grimório.")
            return

        fase, jogador = self.fase, self.jogador
        self.ferido_no_quadro = False
        self.tratar_eventos_fase(fase.atualizar(jogador))
        jogador.atualizar(pygame.key.get_pressed(), fase.solidos_frame)

        if jogador.rect.top > fase.altura_px:
            self.cair()

        for inimigo in fase.inimigos:
            inimigo.atualizar(fase.solidos_frame, jogador, self.projeteis)
        for projetil in self.projeteis:
            projetil.atualizar(fase.solidos_frame)
        self.verificar_colisoes()
        self.projeteis = [p for p in self.projeteis if p.ativo]
        fase.inimigos = [i for i in fase.inimigos if i.vida > 0]

        if fase.chefe_vivo() and fase.chefe.ativo:
            self.sons.tocar_musica("chefe.mp3")
        fase.porta.aberta = fase.pista.coletada and not fase.chefe_vivo()

        for e in self.efeitos:
            e["x"] += e["vx"]
            e["y"] += e["vy"]
            e["vy"] += 0.2
            e["vida"] -= 1
        self.efeitos = [e for e in self.efeitos if e["vida"] > 0]

        if self.tempo_aviso > 0:
            self.tempo_aviso -= 1
        if self.flash > 0:
            self.flash -= 1
        if self.tempo_titulo_sala > 0:
            self.tempo_titulo_sala -= 1

        self.centralizar_camera()

        if jogador.vidas <= 0:
            self.fim_de_jogo(False, "Suas forças se esgotaram. O ladrão escapou com o grimório.")

    def centralizar_camera(self, imediato=False):
        fase, jogador = self.fase, self.jogador
        alvo_x = jogador.rect.centerx - LARGURA // 2
        alvo_y = jogador.rect.centery - ALTURA // 2 - 30
        alvo_x = max(0, min(alvo_x, fase.largura_px - LARGURA))
        alvo_y = max(0, min(alvo_y, fase.altura_px - ALTURA))
        if imediato:
            self.camera = [float(alvo_x), float(alvo_y)]
        else:
            self.camera[0] = alvo_x
            self.camera[1] += (alvo_y - self.camera[1]) * 0.12
        fase.cam = (int(self.camera[0]), int(self.camera[1]))

    def verificar_colisoes(self):
        jogador = self.jogador
        for projetil in self.projeteis:
            if not projetil.ativo:
                continue
            if projetil.dono == "jogador":
                for inimigo in self.fase.inimigos:
                    if inimigo.vida > 0 and projetil.rect.colliderect(inimigo.rect):
                        projetil.ativo = False
                        inimigo.levar_dano()
                        if inimigo.vida <= 0:
                            self.inimigo_derrotado(inimigo)
                        break
            elif projetil.rect.colliderect(jogador.rect):
                projetil.ativo = False
                self.levar_golpe(projetil.rect.centerx)

        for inimigo in self.fase.inimigos:
            if inimigo.vida > 0 and jogador.rect.colliderect(inimigo.rect):
                self.levar_golpe(inimigo.rect.centerx)

    def inimigo_derrotado(self, inimigo):
        if inimigo is self.fase.chefe:
            for _ in range(4):
                self.explosao(inimigo.rect.center, inimigo.COR, 30)
            self.sons.tocar("chefe")
            self.sons.tocar_musica("musica.ogg")
            self.mostrar_aviso("O Guardião de Pedra desmoronou! O caminho está livre.")
        else:
            self.explosao(inimigo.rect.center, inimigo.COR)
            self.sons.tocar("inimigo")

    def explosao(self, centro, cor, quantidade=18):
        for _ in range(quantidade):
            self.efeitos.append({"x": centro[0], "y": centro[1], "vida": 30, "cor": cor,
                                 "vx": random.uniform(-3, 3), "vy": random.uniform(-4, 1)})

    def nova_particula(self, aleatoria):
        return {"x": random.randint(0, LARGURA),
                "y": random.randint(0, ALTURA) if aleatoria else ALTURA + 5,
                "vel": random.uniform(0.3, 1.2), "raio": random.choice((1, 1, 2, 3)),
                "cor": random.choice((DOURADO, COR_FEITICO, (200, 160, 255)))}

    # -- desenho: utilidades --
    def escrever(self, texto, fonte, cor, pos, centro=True):
        superficie = fonte.render(texto, True, cor)
        ret = superficie.get_rect(center=pos) if centro else superficie.get_rect(topleft=pos)
        self.tela.blit(fonte.render(texto, True, PRETO), ret.move(2, 2))
        self.tela.blit(superficie, ret)
        return ret

    def escrever_paragrafo(self, texto, fonte, cor, centro_x, y, largura_max, espaco=6, esquerda=False):
        palavras, linhas, atual = texto.split(), [], ""
        for palavra in palavras:
            teste = f"{atual} {palavra}".strip()
            if fonte.size(teste)[0] <= largura_max:
                atual = teste
            else:
                linhas.append(atual)
                atual = palavra
        linhas.append(atual)
        for linha in linhas:
            self.escrever(linha, fonte, cor, (centro_x, y), centro=not esquerda)
            y += fonte.get_height() + espaco
        return y

    def painel(self, ret, borda=DOURADO, alpha=210):
        fundo = pygame.Surface(ret.size, pygame.SRCALPHA)
        pygame.draw.rect(fundo, (16, 12, 32, alpha), fundo.get_rect(), border_radius=10)
        self.tela.blit(fundo, ret.topleft)
        pygame.draw.rect(self.tela, borda, ret, 2, border_radius=10)

    def escurecer(self, alpha=160):
        camada = pygame.Surface((LARGURA, ALTURA), pygame.SRCALPHA)
        camada.fill((0, 0, 0, alpha))
        self.tela.blit(camada, (0, 0))

    def criar_fundo_menu(self):
        imagem = carregar_imagem("fundo_menu.png", (LARGURA, ALTURA))
        if imagem:
            return imagem
        fundo = pygame.Surface((LARGURA, ALTURA))
        for y in range(ALTURA):
            t = y / ALTURA
            fundo.fill((int(12 + 30 * t), int(10 + 14 * t), int(35 + 40 * t)), (0, y, LARGURA, 1))
        cor = (8, 6, 20)
        pygame.draw.rect(fundo, cor, (0, ALTURA - 70, LARGURA, 70))
        for x, larg, alt in ((60, 70, 220), (180, 120, 160), (380, 200, 120), (640, 110, 190), (800, 80, 260)):
            pygame.draw.rect(fundo, cor, (x, ALTURA - 70 - alt, larg, alt))
            pygame.draw.polygon(fundo, cor, [(x - 10, ALTURA - 70 - alt), (x + larg + 10, ALTURA - 70 - alt),
                                             (x + larg // 2, ALTURA - 130 - alt)])
            pygame.draw.rect(fundo, (230, 190, 90), (x + larg // 2 - 6, ALTURA - 40 - alt, 12, 18))
        pygame.draw.circle(fundo, (235, 235, 210), (860, 70), 34)
        return fundo

    def desenhar_fundo_magico(self):
        self.tela.blit(self.fundo_menu, (0, 0))
        for p in self.particulas:
            pygame.draw.circle(self.tela, p["cor"], (int(p["x"]), int(p["y"])), p["raio"])

    def desenhar_coracao(self, x, y, cheio):
        cor = VERMELHO if cheio else (70, 50, 60)
        pygame.draw.circle(self.tela, cor, (x - 5, y - 3), 6)
        pygame.draw.circle(self.tela, cor, (x + 5, y - 3), 6)
        pygame.draw.polygon(self.tela, cor, [(x - 11, y - 1), (x + 11, y - 1), (x, y + 11)])

    def desenhar_icone_mago(self, x, y):
        imagem = carregar_imagem("mago.png", (20, 28))
        if imagem:
            self.tela.blit(imagem, imagem.get_rect(center=(x, y)))
            return
        pygame.draw.rect(self.tela, COR_MANTO, (x - 7, y, 14, 12), border_radius=3)
        pygame.draw.circle(self.tela, COR_PELE, (x, y - 1), 5)
        pygame.draw.polygon(self.tela, COR_CHAPEU, [(x - 9, y - 3), (x + 9, y - 3), (x + 3, y - 14)])

    def desenhar_cristal(self, x, y):
        pontos = [(x, y - 9), (x + 7, y), (x, y + 9), (x - 7, y)]
        pygame.draw.polygon(self.tela, COR_CRISTAL, pontos)
        pygame.draw.polygon(self.tela, (40, 140, 130), pontos, 2)

    def desenhar_retrato(self, suspeito, centro, tamanho=72):
        retrato = carregar_imagem(suspeito["imagem"], (tamanho, tamanho))
        if retrato:
            self.tela.blit(retrato, retrato.get_rect(center=centro))
            return
        raio = tamanho // 2
        pygame.draw.circle(self.tela, suspeito["cor"], centro, raio)
        pygame.draw.circle(self.tela, COR_PELE, (centro[0], centro[1] + 4), raio // 2)
        pygame.draw.circle(self.tela, PRETO, (centro[0] - 6, centro[1] + 2), 2)
        pygame.draw.circle(self.tela, PRETO, (centro[0] + 6, centro[1] + 2), 2)

    # -- desenho: telas --
    def desenhar(self):
        telas = {
            "menu": self.desenhar_menu,
            "historia": self.desenhar_historia,
            "como_jogar": self.desenhar_como_jogar,
            "jogando": self.desenhar_jogo,
            "pista": self.desenhar_pista,
            "pausa": self.desenhar_pausa,
            "acusacao": self.desenhar_acusacao,
            "vitoria": self.desenhar_final,
            "derrota": self.desenhar_final,
        }
        telas[self.estado]()

    def desenhar_menu(self):
        self.desenhar_fundo_magico()
        self.escrever(TITULO, self.fonte_titulo, DOURADO, (LARGURA // 2, 80))
        self.escrever("Um mistério na Academia Arcana de Valdris", self.fonte, COR_TEXTO, (LARGURA // 2, 130))
        if (pygame.time.get_ticks() // 500) % 2 == 0:
            self.escrever("Pressione ENTER para iniciar a investigação", self.fonte, BRANCO, (LARGURA // 2, 182))

        painel = pygame.Rect(0, 0, 520, 230)
        painel.center = (LARGURA // 2, 340)
        self.painel(painel)
        self.escrever("CONTROLES", self.fonte_negrito, DOURADO, (painel.centerx, painel.y + 24))
        for i, (tecla, acao) in enumerate(CONTROLES):
            y = painel.y + 50 + i * 34
            self.escrever(tecla, self.fonte_negrito, DOURADO, (painel.x + 40, y), centro=False)
            self.escrever(acao, self.fonte, COR_TEXTO, (painel.x + 230, y - 2), centro=False)
        self.escrever("ESC - Sair do jogo", self.fonte_pequena, COR_TEXTO, (LARGURA // 2, ALTURA - 26))

    def desenhar_historia(self):
        self.desenhar_fundo_magico()
        painel = pygame.Rect(80, 50, LARGURA - 160, ALTURA - 100)
        self.painel(painel)
        self.escrever("O Caso do Grimório", self.fonte_grande, DOURADO, (LARGURA // 2, painel.y + 40))
        y = painel.y + 90
        for paragrafo in HISTORIA:
            y = self.escrever_paragrafo(paragrafo, self.fonte, COR_TEXTO, LARGURA // 2, y, painel.w - 80) + 16
        self.escrever("ENTER - Continuar", self.fonte_negrito, BRANCO, (LARGURA // 2, painel.bottom - 30))

    def desenhar_como_jogar(self):
        self.desenhar_fundo_magico()
        painel = pygame.Rect(80, 20, LARGURA - 160, ALTURA - 40)
        self.painel(painel)
        self.escrever("Como jogar", self.fonte_grande, DOURADO, (LARGURA // 2, painel.y + 34))
        icone_x = painel.x + 80
        texto_x = painel.x + 140
        largura_texto = painel.right - texto_x - 40
        itens = [
            ("coracoes", "Corações", "Cada golpe tira 1 coração. Sem corações, você perde uma vida."),
            ("vidas", "Vidas", "Você começa com 3. Quando acabam, é fim de jogo."),
            ("cristal", "Cristais de mana", f"Junte {CRISTAIS_POR_VIDA} cristais e ganhe 1 vida extra."),
            ("vela", "Velas", "Toque para acender. Se perder uma vida ou cair, você volta para a última vela acesa."),
            ("tecla", "Tecla E", "Examina pistas, abre o baú, puxa alavancas e abre portas."),
        ]
        y = painel.y + 72
        for icone, titulo, texto in itens:
            centro_y = y + 20
            if icone == "coracoes":
                for i in range(3):
                    self.desenhar_coracao(icone_x - 26 + i * 26, centro_y, True)
            elif icone == "vidas":
                self.desenhar_icone_mago(icone_x - 10, centro_y)
                self.escrever("x3", self.fonte_negrito, COR_TEXTO, (icone_x + 14, centro_y))
            elif icone == "cristal":
                self.desenhar_cristal(icone_x, centro_y)
            elif icone == "vela":
                pygame.draw.rect(self.tela, (235, 225, 200), (icone_x - 5, centro_y - 6, 10, 20), border_radius=3)
                pygame.draw.polygon(self.tela, (255, 170, 40), [(icone_x - 5, centro_y - 6), (icone_x + 5, centro_y - 6),
                                                                (icone_x, centro_y - 20)])
            else:
                tecla = pygame.Rect(0, 0, 32, 32)
                tecla.center = (icone_x, centro_y)
                pygame.draw.rect(self.tela, (60, 55, 80), tecla, border_radius=6)
                pygame.draw.rect(self.tela, DOURADO, tecla, 2, border_radius=6)
                self.escrever("E", self.fonte_negrito, BRANCO, tecla.center)
            self.escrever(titulo, self.fonte_negrito, DOURADO, (texto_x, y), centro=False)
            self.escrever_paragrafo(texto, self.fonte_pequena, COR_TEXTO, texto_x, y + 24, largura_texto, 2,
                                    esquerda=True)
            y += 76
        self.escrever("ENTER - Começar", self.fonte_negrito, BRANCO, (LARGURA // 2, painel.bottom - 26))

    def desenhar_jogo(self):
        cam = self.fase.cam
        self.fase.desenhar(self.tela, cam)
        for inimigo in self.fase.inimigos:
            inimigo.desenhar(self.tela, cam)
        for projetil in self.projeteis:
            projetil.desenhar(self.tela, cam)
        self.jogador.desenhar(self.tela, cam)
        for e in self.efeitos:
            pygame.draw.circle(self.tela, e["cor"], (int(e["x"] - cam[0]), int(e["y"] - cam[1])),
                               max(1, e["vida"] // 8))
        self.fase.desenhar_frente(self.tela)
        self.desenhar_dica()
        self.desenhar_hud()
        self.desenhar_barra_chefe()

        if self.tempo_aviso > 0:
            self.desenhar_aviso()
        if self.flash > 0:
            camada = pygame.Surface((LARGURA, ALTURA), pygame.SRCALPHA)
            camada.fill((255, 90, 70, self.flash * 6))
            self.tela.blit(camada, (0, 0))
        if self.tempo_titulo_sala > 0:
            alfa = min(255, self.tempo_titulo_sala * 4)
            for texto, fonte, y in ((self.fase.nome, self.fonte_grande, 100),
                                    (self.fase.subtitulo, self.fonte, 140)):
                superficie = fonte.render(texto, True, DOURADO if fonte is self.fonte_grande else COR_TEXTO)
                superficie.set_alpha(alfa)
                self.tela.blit(superficie, superficie.get_rect(center=(LARGURA // 2, y)))

    def desenhar_aviso(self):
        alfa = min(255, self.tempo_aviso * 8)
        chefe_na_tela = self.fase.chefe_vivo() and self.fase.chefe.ativo
        y = 108 if chefe_na_tela else 64
        texto = self.fonte_negrito.render(self.aviso, True, COR_TEXTO)
        caixa = pygame.Surface((texto.get_width() + 32, texto.get_height() + 14), pygame.SRCALPHA)
        borda = VERMELHO if self.aviso_alerta else DOURADO
        pygame.draw.rect(caixa, (16, 12, 32, 200), caixa.get_rect(), border_radius=8)
        pygame.draw.rect(caixa, borda, caixa.get_rect(), 2, border_radius=8)
        caixa.blit(texto, (16, 7))
        caixa.set_alpha(alfa)
        self.tela.blit(caixa, caixa.get_rect(center=(LARGURA // 2, y)))

    def desenhar_dica(self):
        jogador, porta = self.jogador.rect, self.fase.porta
        dica = ""
        if self.perto_da_pista():
            dica = "E - Abrir baú" if self.fase.pista.trancada else "E - Examinar"
        elif self.fase.alavanca_perto(self.jogador):
            dica = "E - Puxar alavanca"
        elif jogador.colliderect(porta.rect):
            dica = "E - Entrar" if porta.aberta else "Porta selada"
        if dica:
            cam = self.fase.cam
            self.escrever(dica, self.fonte_negrito, BRANCO, (jogador.centerx - cam[0], jogador.y - 30 - cam[1]))

    def desenhar_hud(self):
        barra = pygame.Surface((LARGURA, 40), pygame.SRCALPHA)
        barra.fill((10, 8, 20, 175))
        self.tela.blit(barra, (0, 0))
        for i in range(CORACOES):
            self.desenhar_coracao(24 + i * 30, 20, i < self.jogador.coracoes)
        x = 24 + CORACOES * 30
        self.desenhar_icone_mago(x + 4, 20)
        self.escrever(f"x{self.jogador.vidas}", self.fonte_negrito, COR_TEXTO, (x + 18, 9), centro=False)
        x += 70
        self.desenhar_cristal(x, 20)
        self.escrever(f"{self.cristais % CRISTAIS_POR_VIDA}/{CRISTAIS_POR_VIDA}", self.fonte_negrito, COR_CRISTAL,
                      (x + 14, 9), centro=False)
        encontradas = len(self.misterio.encontradas)
        self.escrever(f"Pistas: {encontradas}/{TOTAL_FASES}", self.fonte_negrito, DOURADO, (x + 80, 9), centro=False)
        if self.fase.chave:
            cor = DOURADO if self.fase.chave_coletada else (80, 75, 90)
            desenhar_icone_chave(self.tela, x + 200, 12, cor)
        self.escrever(f"Sala {self.indice_fase + 1}/{TOTAL_FASES}: {self.fase.nome}",
                      self.fonte_negrito, COR_TEXTO, (LARGURA // 2 + 70, 20))
        minutos, segundos = divmod(int(self.tempo_restante), 60)
        cor = VERMELHO if self.tempo_restante < 60 else COR_TEXTO
        self.escrever(f"Amanhecer em {minutos}:{segundos:02d}", self.fonte_negrito, cor, (LARGURA - 100, 20))

    def desenhar_barra_chefe(self):
        chefe = self.fase.chefe
        if not self.fase.chefe_vivo() or not chefe.ativo:
            return
        ret = pygame.Rect(0, 0, 420, 18)
        ret.center = (LARGURA // 2, 70)
        self.escrever("Guardião de Pedra", self.fonte_negrito, COR_TEXTO, (LARGURA // 2, 52))
        pygame.draw.rect(self.tela, (40, 30, 40), ret, border_radius=6)
        cheio = ret.copy()
        cheio.w = int(ret.w * chefe.vida / chefe.VIDA_MAX)
        pygame.draw.rect(self.tela, VERMELHO if chefe.furioso() else (200, 140, 60), cheio, border_radius=6)
        pygame.draw.rect(self.tela, DOURADO, ret, 2, border_radius=6)

    def desenhar_pista(self):
        self.desenhar_jogo()
        self.escurecer()
        painel = pygame.Rect(0, 0, 640, 280)
        painel.center = (LARGURA // 2, ALTURA // 2)
        self.painel(painel)
        self.escrever("Pista encontrada!", self.fonte_grande, DOURADO, (painel.centerx, painel.y + 40))
        y = self.escrever_paragrafo(self.texto_pista, self.fonte, COR_TEXTO, painel.centerx,
                                    painel.y + 95, painel.w - 70)
        self.escrever("(anotado no caderno de investigação)", self.fonte_pequena, (180, 175, 160),
                      (painel.centerx, y + 12))
        self.escrever("ENTER - Continuar", self.fonte_negrito, BRANCO, (painel.centerx, painel.bottom - 28))

    def desenhar_pausa(self):
        self.desenhar_jogo()
        self.escurecer()
        self.escrever("PAUSADO", self.fonte_titulo, DOURADO, (LARGURA // 2, ALTURA // 2 - 80))
        self.escrever("ESC - Continuar", self.fonte, COR_TEXTO, (LARGURA // 2, ALTURA // 2 + 30))
        self.escrever("M - Voltar ao menu", self.fonte, COR_TEXTO, (LARGURA // 2, ALTURA // 2 + 65))

    def desenhar_acusacao(self):
        self.desenhar_fundo_magico()
        self.escrever("Salão do Conselho", self.fonte_grande, DOURADO, (LARGURA // 2, 28))
        self.escrever("Quem roubou o grimório?", self.fonte, COR_TEXTO, (LARGURA // 2, 60))

        conhecidos = self.misterio.encontradas
        caderno = pygame.Rect(110, 78, LARGURA - 220, 116)
        self.painel(caderno)
        self.escrever("Caderno de investigação", self.fonte_negrito, DOURADO, (caderno.centerx, caderno.y + 15))
        for i, atributo in enumerate(conhecidos):
            self.escrever("- " + self.misterio.resumo_pista(atributo), self.fonte_pequena, COR_TEXTO,
                          (caderno.centerx, caderno.y + 38 + i * 20))

        quantidade = len(SUSPEITOS)
        largura, espaco = 180, 6
        inicio_x = (LARGURA - (quantidade * largura + (quantidade - 1) * espaco)) // 2
        for i, suspeito in enumerate(SUSPEITOS):
            cartao = pygame.Rect(inicio_x + i * (largura + espaco), 206, largura, 274)
            escolhido = i == self.selecionado
            if escolhido:
                cartao.y -= 6
            self.painel(cartao, borda=DOURADO if escolhido else (90, 85, 110), alpha=235)
            self.desenhar_retrato(suspeito, (cartao.centerx, cartao.y + 40), 60)
            texto_largura = cartao.w - 12
            y = self.escrever_paragrafo(suspeito["nome"], self.fonte_negrito,
                                        DOURADO if escolhido else COR_TEXTO,
                                        cartao.centerx, cartao.y + 86, texto_largura, espaco=1)
            y = self.escrever_paragrafo(suspeito["titulo"], self.fonte_mini, (180, 175, 160),
                                        cartao.centerx, y + 2, texto_largura, espaco=1)
            pygame.draw.line(self.tela, (90, 85, 110), (cartao.x + 20, y + 2), (cartao.right - 20, y + 2))
            y += 16
            for linha in ficha(suspeito, conhecidos):
                y = self.escrever_paragrafo(linha, self.fonte_mini, COR_TEXTO, cartao.centerx, y,
                                            texto_largura, espaco=1) + 4

        self.escrever("Setas - Escolher suspeito     ENTER - Acusar", self.fonte_negrito, BRANCO,
                      (LARGURA // 2, ALTURA - 26))

    def desenhar_final(self):
        self.desenhar_fundo_magico()
        venceu = self.estado == "vitoria"
        painel = pygame.Rect(110, 70, LARGURA - 220, ALTURA - 140)
        self.painel(painel, borda=DOURADO if venceu else VERMELHO)
        titulo = "CASO ENCERRADO!" if venceu else "FIM DE JOGO"
        self.escrever(titulo, self.fonte_titulo, DOURADO if venceu else VERMELHO, (LARGURA // 2, painel.y + 55))
        y = self.escrever_paragrafo(self.motivo, self.fonte, COR_TEXTO, LARGURA // 2, painel.y + 120, painel.w - 80)
        if venceu:
            minutos, segundos = divmod(int(self.tempo_restante), 60)
            self.escrever(f"Tempo restante até o amanhecer: {minutos}:{segundos:02d}", self.fonte_negrito,
                          DOURADO, (LARGURA // 2, y + 20))
        self.escrever("ENTER - Voltar ao menu     ESC - Sair", self.fonte_negrito, BRANCO,
                      (LARGURA // 2, painel.bottom - 30))


if __name__ == "__main__":
    Jogo().executar()
