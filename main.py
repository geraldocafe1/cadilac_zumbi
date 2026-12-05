"""CADILLAC ZUMBI - Arcade 2.5D com 3 herois, trilha dinamica, viloes e 2P Co-op!"""

import math
import os
import random
import sys

import pygame

from jogo import (
    ALT_TELA,
    AMARELO,
    AZUL,
    BRANCO,
    CIANO,
    CINZA,
    FASES_CONFIG,
    HEROIS_CONFIG,
    LARG_TELA,
    LARANJA,
    PRETO,
    ROXO,
    VERDE,
    VERDE_ACIDO,
    VERMELHO,
    Z_MAX,
    Z_MIN,
    BombaMotoqueiro,
    CacheRecursos,
    CadillacEspecial,
    ChefaoVilao,
    DIFICULDADES_CONFIG,
    FINAIS_HEROIS,
    ItemColetavel,
    JogadorHeroi,
    MotoqueiroVilao,
    ObstaculoRua,
    Particula,
    TextoFlutuante,
    Zumbi,
)
from sons_arcade import GerenciadorAudio

ARQUIVO_RECORDE = "recorde_arcade.txt"


def carregar_recorde():
    if os.path.exists(ARQUIVO_RECORDE):
        try:
            with open(ARQUIVO_RECORDE, "r", encoding="utf-8") as f:
                return max(0, int(f.read().strip()))
        except Exception:
            return 0
    return 0


def salvar_recorde(valor):
    try:
        with open(ARQUIVO_RECORDE, "w", encoding="utf-8") as f:
            f.write(str(int(valor)))
    except Exception:
        pass


def criar_fonte(tamanho, negrito=True):
    caminho = "fontes/arial.ttf"
    if os.path.exists(caminho):
        try:
            f = pygame.font.Font(caminho, tamanho)
            f.set_bold(negrito)
            return f
        except Exception:
            pass
    return pygame.font.SysFont("arial", tamanho, bold=negrito)


def texto_com_borda(screen, fonte, texto, pos, cor=BRANCO, cor_borda=PRETO, centralizado=False):
    frente = fonte.render(texto, True, cor)
    borda = fonte.render(texto, True, cor_borda)
    rect = frente.get_rect(center=pos) if centralizado else frente.get_rect(topleft=pos)
    for ox, oy in ((-2, 0), (2, 0), (0, -2), (0, 2), (2, 2)):
        screen.blit(borda, (rect.x + ox, rect.y + oy))
    screen.blit(frente, rect)
    return rect


class OndaChoque:
    def __init__(self, x, z, dano, cor=LARANJA):
        self.x = x
        self.z = z
        self.dano = dano
        self.cor = cor
        self.raio = 24.0
        self.raio_max = 260.0
        self.velocidade = 420.0
        self.ativo = True
        self.atingidos = set()

    def update(self, dt):
        self.raio += self.velocidade * dt
        if self.raio >= self.raio_max:
            self.ativo = False

    def draw(self, screen, cam_x):
        sx = int(self.x - cam_x)
        rx = int(self.raio)
        ry = max(8, int(self.raio * 0.28))
        alpha = max(0, int(230 * (1.0 - self.raio / self.raio_max)))
        surf = pygame.Surface((rx * 2 + 8, ry * 2 + 8), pygame.SRCALPHA)
        pygame.draw.ellipse(surf, (*self.cor, alpha), (4, 4, rx * 2, ry * 2), 6)
        pygame.draw.ellipse(surf, (255, 255, 220, alpha), (8, 6, max(1, rx * 2 - 8), max(1, ry * 2 - 4)), 2)
        screen.blit(surf, (sx - rx - 4, int(self.z - ry - 4)))


class JogoCadillacZumbi:
    """Controlador principal: menu, selecao de herois, 1P/2P Co-op, 3 fases, viloes e trilhas."""

    def __init__(self, headless=False):
        if headless:
            os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
            os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

        pygame.init()
        self.tela_cheia = False
        self.flags_janela = pygame.SCALED | pygame.RESIZABLE
        if headless:
            self.screen = pygame.display.set_mode((LARG_TELA, ALT_TELA))
        else:
            self.screen = pygame.display.set_mode((LARG_TELA, ALT_TELA), self.flags_janela)
        pygame.display.set_caption("CADILLAC ZUMBI - Arcade Apocalipse (1P / 2P Co-op)")
        self.clock = pygame.time.Clock()

        self.recursos = CacheRecursos()
        self.audio = GerenciadorAudio()
        self.recorde = carregar_recorde()

        # Fontes
        self.f_titulo = criar_fonte(62, True)
        self.f_sub = criar_fonte(22, True)
        self.f_grande = criar_fonte(34, True)
        self.f_media = criar_fonte(21, True)
        self.f_peq = criar_fonte(15, True)
        self.f_micro = criar_fonte(13, False)
        self.f_timer = criar_fonte(40, True)
        self.fontes_flutuantes = {}

        # Estado de tela
        self.tela = "menu"  # menu, selecao, historia, controles, jogando, pausado, fase_concluida, gameover, vitoria
        self.menu_idx = 0
        self.fase_selecionada = 0
        self.dif_idx = 1  # 0: Facil, 1: Normal, 2: Dificil, 3: Pesadelo
        self.modo_2p = False
        self.sel_p1 = 0
        self.sel_p2 = 1
        self.pronto_p1 = False
        self.pronto_p2 = False
        self.menu_scroll = 0.0
        self.mostrar_ajuda_rodape = True
        self.tempo_global = 0.0
        self.historia_manter_status = False

        # Jogadores e fase
        self.jogadores = [JogadorHeroi(1, "leo")]
        self.fase_idx = 0
        self.fase_cfg = FASES_CONFIG[0]
        self.cam_x = 0.0
        self.arena_travada = False
        self.arena_min_x = 0.0
        self.arena_max_x = 0.0

        self.tempo_restante = 95.0
        self.timer_alerta_som = 0.0
        self.banner_texto = ""
        self.banner_sub = ""
        self.banner_cor = AMARELO
        self.banner_timer = 0.0
        self.go_timer = 0.0

        self.hitstop = 0.0
        self.shake_timer = 0.0
        self.shake_forca = 0.0
        self.ultimo_inimigo = None
        self.ultimo_inimigo_timer = 0.0

        self.obstaculos = []
        self.zumbis = []
        self.motoqueiros = []
        self.bombas = []
        self.boss = None
        self.boss_spawnado = False
        self.projeteis_heroi = []
        self.projeteis_inimigos = []
        self.itens = []
        self.particulas = []
        self.textos = []
        self.ondas = []
        self.cadillac = None
        self.emboscadas_pendentes = []
        self.prox_spawn_zumbi_x = 450.0
        self.prox_spawn_moto_x = 680.0
        self.stats_fase = {}

        self.audio.tocar_musica("menu")

    @property
    def heroi(self):
        return self.jogadores[0]

    def pontos_totais(self):
        return sum(j.pontos for j in self.jogadores)

    def jogadores_vivos(self):
        return [j for j in self.jogadores if j.vivo()]

    def alternar_tela_cheia(self):
        self.tela_cheia = not self.tela_cheia
        if self.tela_cheia:
            self.screen = pygame.display.set_mode((LARG_TELA, ALT_TELA), pygame.SCALED | pygame.FULLSCREEN)
        else:
            self.screen = pygame.display.set_mode((LARG_TELA, ALT_TELA), self.flags_janela)

    def abrir_selecao(self, modo_2p):
        self.modo_2p = modo_2p
        self.pronto_p1 = False
        self.pronto_p2 = False
        if self.sel_p2 == self.sel_p1:
            self.sel_p2 = (self.sel_p1 + 1) % len(HEROIS_CONFIG)
        self.tela = "selecao"
        self.audio.tocar("selecionar")
        self.audio.tocar_musica("menu")

    @property
    def dif_cfg(self):
        return DIFICULDADES_CONFIG[self.dif_idx]

    def iniciar_campanha(self, fase_inicial=0, modo_2p=None, heroi_p1_id=None, heroi_p2_id=None, mostrar_historia=True):
        if modo_2p is not None:
            self.modo_2p = modo_2p
        h1 = heroi_p1_id or HEROIS_CONFIG[self.sel_p1]["id"]
        h2 = heroi_p2_id or HEROIS_CONFIG[self.sel_p2]["id"]
        if self.modo_2p:
            self.jogadores = [JogadorHeroi(1, h1), JogadorHeroi(2, h2)]
        else:
            self.jogadores = [JogadorHeroi(1, h1)]
        if mostrar_historia:
            self.fase_idx = fase_inicial
            self.fase_cfg = FASES_CONFIG[fase_inicial]
            self.historia_manter_status = False
            self.tela = "historia"
            self.audio.tocar_musica("menu")
        else:
            self.carregar_fase(fase_inicial, manter_status=False)
            self.tela = "jogando"

    def carregar_fase(self, idx, manter_status=True):
        self.fase_idx = idx
        self.fase_cfg = FASES_CONFIG[idx]
        dif = self.dif_cfg
        for j in self.jogadores:
            jx = 185.0 if j.player_num == 1 else 125.0
            jz = 465.0 if (len(self.jogadores) > 1 and j.player_num == 1) else (515.0 if j.player_num == 2 else 485.0)
            j.resetar_fase(jx, jz, manter_status=manter_status)
            if not manter_status:
                j.vidas = dif["vidas"]

        self.cam_x = 0.0
        self.arena_travada = False
        self.arena_min_x = 0.0
        self.arena_max_x = self.fase_cfg["comprimento"] + LARG_TELA * 0.55

        self.tempo_restante = max(55.0, float(self.fase_cfg["tempo_limite"]) + dif["tempo_bonus"])
        self.timer_alerta_som = 0.0
        self.go_timer = 1.6
        self.hitstop = 0.0
        self.shake_timer = 0.0

        self.obstaculos = []
        self.zumbis = []
        self.motoqueiros = []
        self.bombas = []
        self.boss = None
        self.boss_spawnado = False
        self.projeteis_heroi = []
        self.projeteis_inimigos = []
        self.itens = []
        self.particulas = []
        self.textos = []
        self.ondas = []
        self.cadillac = None
        self.ultimo_inimigo = None
        self.ultimo_inimigo_timer = 0.0
        self.prox_spawn_zumbi_x = 420.0
        self.prox_spawn_moto_x = 620.0

        self.emboscadas_pendentes = [
            {"x": e["x"], "onda": list(e["onda"]) + ([random.choice(self.fase_cfg["tipos_zumbi"])] if self.modo_2p else []), "ativada": False}
            for e in self.fase_cfg["emboscadas"]
        ]

        self._popular_obstaculos_fase()
        qtd_ini = 4 if self.modo_2p else 3
        for i in range(qtd_ini):
            tipo = random.choice(self.fase_cfg["tipos_zumbi"])
            self.zumbis.append(Zumbi(680 + i * 155, random.uniform(Z_MIN + 20, Z_MAX - 20), tipo, dif_cfg=dif))
        self.motoqueiros.append(MotoqueiroVilao(1060.0, 495.0, direcao=-1, fase_num=self.fase_cfg["numero"], dif_cfg=dif))

        self.audio.tocar_musica("fase")
        self.mostrar_banner(
            f"FASE {self.fase_cfg['numero']}/{len(FASES_CONFIG)}: {self.fase_cfg['nome']}",
            self.fase_cfg["subtitulo"],
            self.fase_cfg["cor_tema"],
            2.6,
        )

    def _popular_obstaculos_fase(self):
        rng = random.Random(101 + self.fase_idx * 37)
        x = 520.0
        limite = self.fase_cfg["comprimento"] - 220.0
        tipos = self.fase_cfg["tipos_obstaculo"]
        while x < limite:
            tipo = rng.choice(tipos)
            z = rng.uniform(Z_MIN + 24, Z_MAX - 20)
            self.obstaculos.append(ObstaculoRua(x, z, tipo))
            if tipo != "barril" and rng.random() < 0.42:
                z2 = Z_MIN + 32 if z > (Z_MIN + Z_MAX) * 0.5 else Z_MAX - 26
                self.obstaculos.append(ObstaculoRua(x + rng.uniform(55, 130), z2, "barril"))
            x += rng.uniform(260, 390)

        barril_boss = ObstaculoRua(self.fase_cfg["comprimento"] - 95, 455.0, "barril")
        barril_boss.explosivo = False
        self.obstaculos.append(barril_boss)

    def mostrar_banner(self, texto, subtitulo="", cor=AMARELO, duracao=2.0):
        self.banner_texto = texto
        self.banner_sub = subtitulo
        self.banner_cor = cor
        self.banner_timer = duracao

    def adicionar_shake(self, forca=8.0, duracao=0.22):
        self.shake_forca = max(self.shake_forca, forca)
        self.shake_timer = max(self.shake_timer, duracao)

    def gerar_particulas(self, x, y, cor, qtd=12, vel=240.0, raio=5):
        for _ in range(qtd):
            ang = random.uniform(0, math.tau)
            spd = random.uniform(vel * 0.35, vel)
            self.particulas.append(
                Particula(
                    x, y, math.cos(ang) * spd, math.sin(ang) * spd - 90.0,
                    cor, raio=random.randint(max(2, raio - 2), raio + 2), vida=random.uniform(0.24, 0.52),
                )
            )

    def _dropar_item(self, x, z, garantido=False):
        if not garantido and random.random() > 0.34:
            return
        vivos = self.jogadores_vivos()
        hp_baixo = any(j.hp < j.hp_max * 0.65 for j in vivos)
        pesos = ["vida", "vida", "vida"] if hp_baixo else ["vida"]
        pesos.extend(["tempo", "tempo", "tempo"] if self.tempo_restante < 45 else ["tempo", "tempo"])
        pesos.extend(["energia", "energia", "cadillac"])
        self.itens.append(ItemColetavel(x, z, random.choice(pesos)))

    def _explodir_barril(self, obs, autor=None):
        self.audio.tocar("explosao")
        self.adicionar_shake(14.0, 0.35)
        self.gerar_particulas(obs.x, obs.z - 28, LARANJA, qtd=24, vel=360.0, raio=8)
        self.gerar_particulas(obs.x, obs.z - 28, AMARELO, qtd=16, vel=280.0, raio=6)
        self.textos.append(TextoFlutuante(obs.x, obs.z - 70, "BOOM!", LARANJA, 34))
        dono = autor or self.jogadores[0]
        for z in self.zumbis:
            if not z.morto and abs(z.x - obs.x) < 165 and abs(z.z - obs.z) < 75:
                dir_x = 1 if z.x >= obs.x else -1
                morreu = z.levar_dano(75, dir_x * 420.0, 290.0)
                self.gerar_particulas(z.x, z.z - 45, VERDE_ACIDO, qtd=10)
                if morreu:
                    self.audio.tocar("zumbi_morte")
                    dono.registrar_acerto(z.pontos)
                    self._dropar_item(z.x, z.z)
        for m in self.motoqueiros:
            if not m.morto and abs(m.x - obs.x) < 175 and abs(m.z - obs.z) < 80:
                dir_x = 1 if m.x >= obs.x else -1
                morreu = m.levar_dano(70, dir_x * 380.0, 220.0)
                self.gerar_particulas(m.x, m.z - 45, VERDE_ACIDO, qtd=12)
                self.textos.append(TextoFlutuante(m.x, m.z - 108, "-70", AMARELO, 28))
                if morreu:
                    self._explodir_morte_motoqueiro(m, dono)
        if self.boss and not self.boss.morto and abs(self.boss.x - obs.x) < 180 and abs(self.boss.z - obs.z) < 85:
            dir_x = 1 if self.boss.x >= obs.x else -1
            morreu = self.boss.levar_dano(65, dir_x * 260.0, 200.0)
            self.textos.append(TextoFlutuante(self.boss.x, self.boss.z - 120, "-65", AMARELO, 30))
            if morreu:
                self._explodir_morte_boss()

    def _explodir_morte_motoqueiro(self, m, dono):
        self.audio.tocar("explosao")
        self.audio.tocar("zumbi_morte")
        self.adicionar_shake(13.0, 0.35)
        self.gerar_particulas(m.x, m.z - 42, LARANJA, qtd=24, vel=360.0, raio=8)
        self.gerar_particulas(m.x, m.z - 42, VERDE_ACIDO, qtd=14, vel=280.0, raio=5)
        self.textos.append(TextoFlutuante(m.x, m.z - 118, f"MOTO DESTRUIDA! +{m.pontos}", AMARELO, 30))
        dono.registrar_acerto(m.pontos)
        self._dropar_item(m.x, m.z, garantido=True)

    def chamar_cadillac(self, jogador=None):
        j = jogador or self.jogadores[0]
        if j.no_carro:
            j.acionar_boost_carro(self.audio)
            self.adicionar_shake(7.0, 0.2)
            return True
        if not j.entrar_no_carro(self.audio, duracao=9.0):
            return False
        self.adicionar_shake(11.0, 0.38)
        self.gerar_particulas(j.x, j.z - 25, CIANO, qtd=16, vel=280.0, raio=6)
        self.mostrar_banner(f"{j.cfg['nome']} NO CADILLAC!", "DIRIJA E ATROPELE OS VILOES!", CIANO, 1.8)
        return True

    def _tratar_morte_jogador(self, j):
        j.vidas -= 1
        self.audio.tocar("morte")
        self.adicionar_shake(12.0, 0.35)
        if j.vidas <= 0:
            j.eliminado = True
            j.hp = 0
            if not self.jogadores_vivos():
                self._game_over()
            else:
                self.mostrar_banner(f"P{j.player_num} ({j.cfg['nome']}) CAIU!", "O PARCEIRO SEGUE NA LUTA!", VERMELHO, 1.8)
            return

        j.hp = j.hp_max
        j.hp_visual = float(j.hp)
        j.invencivel = 2.4
        j.energia = max(j.energia, 60.0)
        self.mostrar_banner(f"P{j.player_num} RESPAWN! VIDAS: {j.vidas}", "NAO DESISTA!", j.cor_tag, 1.6)
        for z in self.zumbis:
            if not z.morto and abs(z.x - j.x) < 220:
                dir_x = 1 if z.x >= j.x else -1
                if z.levar_dano(25, dir_x * 380.0, 240.0):
                    self.audio.tocar("zumbi_morte")

    def _tratar_tempo_esgotado(self):
        self.audio.tocar("morte")
        self.adicionar_shake(14.0, 0.4)
        algum_vivo = False
        for j in self.jogadores:
            if not j.eliminado:
                j.vidas -= 1
                if j.vidas <= 0:
                    j.eliminado = True
                    j.hp = 0
                else:
                    algum_vivo = True
                    j.hp = j.hp_max
                    j.hp_visual = float(j.hp)
                    j.invencivel = 2.2
        if not algum_vivo:
            self._game_over()
        else:
            self.tempo_restante = 45.0
            self.mostrar_banner("TEMPO ESGOTADO! -1 VIDA", "CORRA! +45 SEGUNDOS EXTRA!", VERMELHO, 2.2)

    def _game_over(self):
        self.recorde = max(self.recorde, self.pontos_totais())
        salvar_recorde(self.recorde)
        self.audio.parar_musica()
        self.audio.tocar("gameover")
        self.tela = "gameover"

    def _concluir_fase(self):
        mult = self.dif_cfg["pontos_mult"]
        bonus_tempo = int(self.tempo_restante * 25 * mult)
        bonus_vida = int(sum(j.hp for j in self.jogadores if not j.eliminado) * 10 * mult)
        self.jogadores[0].pontos += bonus_tempo + bonus_vida
        total = self.pontos_totais()
        self.recorde = max(self.recorde, total)
        salvar_recorde(self.recorde)
        self.stats_fase = {
            "fase": self.fase_cfg["numero"],
            "nome": self.fase_cfg["nome"],
            "boss": self.fase_cfg["boss"]["nome"],
            "tempo": int(self.tempo_restante),
            "bonus_tempo": bonus_tempo,
            "bonus_vida": bonus_vida,
            "total": total,
            "dificuldade": self.dif_cfg["nome"],
        }
        self.audio.parar_musica()
        self.audio.tocar("vitoria")
        self.tela = "vitoria" if (self.fase_idx + 1 >= len(FASES_CONFIG)) else "fase_concluida"

    def _explodir_morte_boss(self):
        self.audio.tocar("boss_morte")
        self.adicionar_shake(18.0, 0.65)
        for _ in range(4):
            ox = random.uniform(-60, 60)
            oy = random.uniform(-125, -20)
            self.gerar_particulas(self.boss.x + ox, self.boss.z + oy, LARANJA, qtd=18, vel=380.0, raio=8)
            self.gerar_particulas(self.boss.x + ox, self.boss.z + oy, AMARELO, qtd=12, vel=300.0, raio=6)
        self.mostrar_banner(f"{self.boss.nome} DERROTADO!", "VILAO ELIMINADO! FASE CONCLUIDA!", VERDE, 2.3)
        for z in self.zumbis:
            if not z.morto:
                z.levar_dano(999, 280.0, 260.0)
        for m in self.motoqueiros:
            if not m.morto:
                m.levar_dano(999, 280.0, 260.0)
        self.bombas.clear()

    def _ler_direcao_jogador(self, j, teclas):
        if not self.modo_2p:
            dx = (1 if (teclas[pygame.K_d] or teclas[pygame.K_RIGHT]) else 0) - (1 if (teclas[pygame.K_a] or teclas[pygame.K_LEFT]) else 0)
            dz = (1 if (teclas[pygame.K_s] or teclas[pygame.K_DOWN]) else 0) - (1 if (teclas[pygame.K_w] or teclas[pygame.K_UP]) else 0)
            return dx, dz
        if j.player_num == 1:
            dx = (1 if teclas[pygame.K_d] else 0) - (1 if teclas[pygame.K_a] else 0)
            dz = (1 if teclas[pygame.K_s] else 0) - (1 if teclas[pygame.K_w] else 0)
            return dx, dz
        dx = (1 if teclas[pygame.K_RIGHT] else 0) - (1 if teclas[pygame.K_LEFT] else 0)
        dz = (1 if teclas[pygame.K_DOWN] else 0) - (1 if teclas[pygame.K_UP] else 0)
        return dx, dz

    def atualizar_jogando(self, dt):
        if self.hitstop > 0:
            self.hitstop = max(0.0, self.hitstop - dt)
            return

        if self.shake_timer > 0:
            self.shake_timer = max(0.0, self.shake_timer - dt)
            if self.shake_timer <= 0:
                self.shake_forca = 0.0
        if self.banner_timer > 0:
            self.banner_timer = max(0.0, self.banner_timer - dt)
        if self.go_timer > 0:
            self.go_timer = max(0.0, self.go_timer - dt)
        if self.ultimo_inimigo_timer > 0:
            self.ultimo_inimigo_timer = max(0.0, self.ultimo_inimigo_timer - dt)
            if self.ultimo_inimigo_timer <= 0:
                self.ultimo_inimigo = None

        # 1. Cronometro
        self.tempo_restante = max(0.0, self.tempo_restante - dt)
        if 0 < self.tempo_restante <= 18.0:
            self.timer_alerta_som -= dt
            if self.timer_alerta_som <= 0:
                self.audio.tocar("tempo_alerta")
                self.timer_alerta_som = 1.6 if self.tempo_restante > 8.0 else 0.85
        if self.tempo_restante <= 0:
            self._tratar_tempo_esgotado()
            return

        # 2. Atualiza todos os jogadores
        teclas = pygame.key.get_pressed()
        min_x = self.arena_min_x + 40.0 if self.arena_travada else self.cam_x + 40.0
        max_x = (
            self.arena_max_x - 40.0
            if self.arena_travada
            else (self.cam_x + LARG_TELA - 40.0 if self.modo_2p else self.fase_cfg["comprimento"] + LARG_TELA - 90.0)
        )
        # No modo 2P, permite avancar a direita quando nao travado
        if self.modo_2p and not self.arena_travada:
            max_x = min(self.cam_x + LARG_TELA - 40.0, self.fase_cfg["comprimento"] + LARG_TELA - 90.0)

        for j in self.jogadores:
            if not j.vivo():
                continue
            dx, dz = self._ler_direcao_jogador(j, teclas)
            pousou = j.update(dt, dx, dz, min_x, max_x)
            if pousou:
                self.gerar_particulas(j.x, j.z, (190, 185, 175), qtd=7, vel=110.0, raio=4)

        vivos = self.jogadores_vivos()
        if not vivos:
            self._game_over()
            return

        # Camera segue jogadores vivos
        lider_x = max(j.x for j in vivos)
        if not self.arena_travada:
            if self.modo_2p and len(vivos) > 1:
                media_x = sum(j.x for j in vivos) / len(vivos)
                alvo_cam = max(self.cam_x, media_x - LARG_TELA * 0.42)
                # Nunca deixar o jogador de tras fora da tela
                alvo_cam = min(alvo_cam, min(j.x for j in vivos) - 42.0)
            else:
                alvo_cam = max(self.cam_x, lider_x - LARG_TELA * 0.34)
            alvo_cam = max(self.cam_x, min(alvo_cam, self.fase_cfg["comprimento"]))
            self.cam_x += (alvo_cam - self.cam_x) * min(1.0, dt * 9.0)

        # 3. Spawns, Emboscadas e Boss
        if not self.arena_travada and not self.boss_spawnado:
            dif = self.dif_cfg
            if lider_x > self.prox_spawn_zumbi_x and lider_x < self.fase_cfg["comprimento"] - 250:
                self.prox_spawn_zumbi_x += random.uniform(320, 460)
                limite_z = 8 if self.modo_2p else 6
                if len([z for z in self.zumbis if not z.morto]) < limite_z:
                    for _ in range(random.randint(1, 3 if self.modo_2p else 2)):
                        tipo = random.choice(self.fase_cfg["tipos_zumbi"])
                        sx = self.cam_x + LARG_TELA + random.uniform(40, 180)
                        self.zumbis.append(Zumbi(sx, random.uniform(Z_MIN + 20, Z_MAX - 18), tipo, dif_cfg=dif))

            if lider_x > self.prox_spawn_moto_x and lider_x < self.fase_cfg["comprimento"] - 180:
                self.prox_spawn_moto_x += random.uniform(760, 1080)
                if len([m for m in self.motoqueiros if not m.morto]) < 2:
                    sx = self.cam_x + LARG_TELA + 85
                    self.motoqueiros.append(
                        MotoqueiroVilao(sx, random.uniform(Z_MIN + 24, Z_MAX - 18), direcao=-1, fase_num=self.fase_cfg["numero"], dif_cfg=dif)
                    )
                    self.mostrar_banner("PERIGO! MOTOQUEIRO ZUMBI!", "DESVIE DAS BOMBAS E DESTRUA A MOTO!", LARANJA, 1.6)

            for emb in self.emboscadas_pendentes:
                if not emb["ativada"] and lider_x >= emb["x"]:
                    emb["ativada"] = True
                    self.arena_travada = True
                    self.arena_min_x = self.cam_x
                    self.arena_max_x = self.cam_x + LARG_TELA
                    self.mostrar_banner("EMBOSCADA ZUMBI!", "DERROTE A HORDA E MOTOQUEIROS!", LARANJA, 1.8)
                    for i, tipo in enumerate(emb["onda"]):
                        lado = 1 if i % 3 != 0 else -1
                        sx = (self.arena_max_x + 55 + i * 55) if lado > 0 else (self.arena_min_x - 55 - i * 45)
                        self.zumbis.append(Zumbi(sx, random.uniform(Z_MIN + 20, Z_MAX - 16), tipo, dif_cfg=dif))
                    self.motoqueiros.append(
                        MotoqueiroVilao(self.arena_max_x + 110, random.uniform(Z_MIN + 25, Z_MAX - 20), direcao=-1, fase_num=self.fase_cfg["numero"], dif_cfg=dif)
                    )
                    break

            if lider_x >= self.fase_cfg["comprimento"] - 80:
                self.boss_spawnado = True
                self.arena_travada = True
                self.cam_x = self.fase_cfg["comprimento"] - LARG_TELA * 0.25
                self.arena_min_x = self.cam_x
                self.arena_max_x = self.cam_x + LARG_TELA
                for j in vivos:
                    j.x = max(self.arena_min_x + 55.0, min(self.arena_max_x - 240.0, j.x))
                mult_hp = 1.38 if self.modo_2p else 1.0
                self.boss = ChefaoVilao(self.arena_max_x - 140, 485.0, self.fase_cfg["boss"], mult_hp=mult_hp, dif_cfg=dif)
                self.audio.tocar("boss_alerta")
                self.audio.tocar_musica("boss")
                self.adicionar_shake(10.0, 0.4)
                self.mostrar_banner(f"VILAO: {self.boss.nome}!", self.boss.titulo, VERMELHO, 2.6)

        if self.arena_travada and not self.boss_spawnado and not any(not z.morto for z in self.zumbis) and not any(not m.morto for m in self.motoqueiros):
            self.arena_travada = False
            self.go_timer = 2.8
            self.audio.tocar("ponto")

        # 4A. ATROPELAMENTO COM O CADILLAC DIRIGIVEL (personagem dentro do carro!)
        for j in vivos:
            if not j.no_carro:
                continue
            dano_boost = 14 if j.carro_boost > 0 else 0
            # Atropela Zumbis na hora
            for z in self.zumbis:
                if not z.morto and abs(z.x - j.x) < 120 and abs(z.z - j.z) < 58:
                    morreu = z.levar_dano(999, j.direcao * 620.0, 420.0)
                    j.registrar_acerto(z.pontos)
                    self.ultimo_inimigo = z
                    self.ultimo_inimigo_timer = 3.0
                    self.audio.tocar("zumbi_morte")
                    self.adicionar_shake(6.0, 0.14)
                    self.gerar_particulas(z.x, z.z - 45, VERDE_ACIDO, qtd=14)
                    self.textos.append(TextoFlutuante(z.x, z.z - 95, "ATROPELADO!", CIANO, 28))
                    if morreu:
                        self._dropar_item(z.x, z.z)

            # Bate nos Viloes Motoqueiros tirando sangue a cada batida!
            for m in self.motoqueiros:
                mid = id(m)
                if not m.morto and mid not in j.carro_hit_cd and abs(m.x - j.x) < 130 and abs(m.z - j.z) < 56:
                    j.carro_hit_cd[mid] = 0.36
                    dano_batida = 44 + dano_boost
                    morreu = m.levar_dano(dano_batida, j.direcao * 420.0, 175.0)
                    self.ultimo_inimigo = m
                    self.ultimo_inimigo_timer = 3.5
                    self.audio.tocar("explosao" if morreu else "zumbi_hit")
                    self.adicionar_shake(9.5, 0.20)
                    self.gerar_particulas(m.x, m.z - 45, AMARELO, qtd=12, vel=280.0)
                    self.gerar_particulas(m.x, m.z - 45, VERMELHO, qtd=10, vel=240.0)
                    self.textos.append(TextoFlutuante(m.x, m.z - 108, f"BATIDA! -{dano_batida}", CIANO, 30))
                    if morreu:
                        self._explodir_morte_motoqueiro(m, j)
                    else:
                        j.registrar_acerto(45)

            # Atropela o Chefao com cooldown por batida
            if self.boss and not self.boss.morto and id(self.boss) not in j.carro_hit_cd and abs(self.boss.x - j.x) < 138 and abs(self.boss.z - j.z) < 64:
                j.carro_hit_cd[id(self.boss)] = 0.55
                dano_boss = 40 + dano_boost
                morreu = self.boss.levar_dano(dano_boss, j.direcao * 360.0, 220.0)
                j.registrar_acerto(1200 if morreu else 60)
                self.audio.tocar("explosao")
                self.adicionar_shake(12.0, 0.28)
                self.gerar_particulas(self.boss.x, self.boss.z - 65, AMARELO, qtd=16, vel=300.0)
                self.textos.append(TextoFlutuante(self.boss.x, self.boss.z - 140, f"CADILLAC -{dano_boss}!", CIANO, 32))
                if morreu:
                    self._explodir_morte_boss()

            # Destroi barris e barricadas passando por cima!
            for obs in self.obstaculos:
                if obs.ativo and obs.destrutivel and abs(obs.x - j.x) < 115 and abs(obs.z - j.z) < 55:
                    obs.ativo = False
                    if obs.explosivo:
                        self._explodir_barril(obs, autor=j)
                    else:
                        self.audio.tocar("soco")
                        self.gerar_particulas(obs.x, obs.z - 32, LARANJA, qtd=10)
                        if obs.tipo == "barril":
                            self._dropar_item(obs.x, obs.z, garantido=True)

        # 4B. Hitbox de ataque corpo-a-corpo / Avuadora de cada jogador
        for j in vivos:
            hitbox = j.get_hitbox_ataque()
            if hitbox is None:
                continue
            for z in self.zumbis:
                if z.morto or id(z) in j.atingidos_no_golpe:
                    continue
                if hitbox["x_min"] <= z.x <= hitbox["x_max"] and abs(z.z - hitbox["z"]) <= hitbox["prof"]:
                    j.atingidos_no_golpe.add(id(z))
                    morreu = z.levar_dano(hitbox["dano"], hitbox["empurrao_x"], hitbox["empurrao_y"])
                    j.registrar_acerto(z.pontos if morreu else 25)
                    self.ultimo_inimigo = z
                    self.ultimo_inimigo_timer = 3.0
                    self.audio.tocar("zumbi_morte" if morreu else "zumbi_hit")
                    self.gerar_particulas(z.x, z.z - 52, VERDE_ACIDO, qtd=12)
                    self.gerar_particulas(z.x, z.z - 52, AMARELO, qtd=6, vel=190.0, raio=4)
                    self.textos.append(TextoFlutuante(z.x, z.z - 98, hitbox["label"], hitbox["cor"], 28))
                    if j.acao == "voadora":
                        self.hitstop = 0.038
                        self.adicionar_shake(7.5, 0.16)
                    if morreu:
                        self.textos.append(TextoFlutuante(z.x, z.z - 125, f"+{z.pontos}", VERDE, 22))
                        self._dropar_item(z.x, z.z)

            # Acerta Viloes Motoqueiros (tira sangue a cada golpe ate morrer!)
            for m in self.motoqueiros:
                if m.morto or id(m) in j.atingidos_no_golpe:
                    continue
                if hitbox["x_min"] - 36 <= m.x <= hitbox["x_max"] + 36 and abs(m.z - hitbox["z"]) <= hitbox["prof"] + 12:
                    j.atingidos_no_golpe.add(id(m))
                    morreu = m.levar_dano(hitbox["dano"], hitbox["empurrao_x"], hitbox["empurrao_y"])
                    self.ultimo_inimigo = m
                    self.ultimo_inimigo_timer = 3.5
                    self.gerar_particulas(m.x, m.z - 50, VERMELHO, qtd=10, vel=240.0)
                    self.gerar_particulas(m.x, m.z - 50, AMARELO, qtd=8, vel=220.0, raio=4)
                    self.textos.append(TextoFlutuante(m.x, m.z - 108, f"{hitbox['label']} -{hitbox['dano']}", hitbox["cor"], 28))
                    if j.acao == "voadora":
                        self.hitstop = 0.040
                        self.adicionar_shake(8.5, 0.18)
                    if morreu:
                        self._explodir_morte_motoqueiro(m, j)
                    else:
                        self.audio.tocar("zumbi_hit")
                        j.registrar_acerto(35)

            if self.boss and not self.boss.morto and id(self.boss) not in j.atingidos_no_golpe:
                if hitbox["x_min"] - 35 <= self.boss.x <= hitbox["x_max"] + 35 and abs(self.boss.z - hitbox["z"]) <= hitbox["prof"] + 12:
                    j.atingidos_no_golpe.add(id(self.boss))
                    morreu = self.boss.levar_dano(hitbox["dano"], hitbox["empurrao_x"], hitbox["empurrao_y"])
                    j.registrar_acerto(1200 if morreu else 45)
                    self.audio.tocar("zumbi_hit")
                    self.gerar_particulas(self.boss.x, self.boss.z - 75, self.boss.cor, qtd=14)
                    self.textos.append(TextoFlutuante(self.boss.x, self.boss.z - 130, f"{hitbox['label']} -{hitbox['dano']}", hitbox["cor"], 30))
                    self.hitstop = 0.044 if j.acao == "voadora" else 0.022
                    self.adicionar_shake(9.0 if j.acao == "voadora" else 4.5, 0.18)
                    if morreu:
                        self._explodir_morte_boss()

            for obs in self.obstaculos[:]:
                if not obs.ativo or not obs.destrutivel or id(obs) in j.atingidos_no_golpe:
                    continue
                if hitbox["x_min"] - obs.larg * 0.4 <= obs.x <= hitbox["x_max"] + obs.larg * 0.4 and abs(obs.z - hitbox["z"]) <= obs.prof + 14:
                    j.atingidos_no_golpe.add(id(obs))
                    obs.hp -= hitbox["dano"]
                    obs.flash_timer = 0.12
                    self.audio.tocar("soco")
                    self.gerar_particulas(obs.x, obs.z - 32, LARANJA, qtd=8)
                    if obs.hp <= 0:
                        obs.ativo = False
                        j.pontos += 100
                        if obs.explosivo:
                            self._explodir_barril(obs, autor=j)
                        else:
                            self.textos.append(TextoFlutuante(obs.x, obs.z - 55, "QUEBROU!", AMARELO, 24))
                            if obs.tipo == "barril":
                                self._dropar_item(obs.x, obs.z, garantido=True)

        # 5. Projeteis dos jogadores (Onda Azul / Raio Duplo / Meteoro de Fogo)
        for p in self.projeteis_heroi[:]:
            p.update(dt)
            if p.x < self.cam_x - 100 or p.x > self.cam_x + LARG_TELA + 120:
                p.ativo = False
                continue

            for pi in self.projeteis_inimigos:
                if pi.ativo and abs(pi.x - p.x) < 36 and abs(pi.z - p.z) < 34:
                    pi.ativo = False
                    self.gerar_particulas(pi.x, pi.z - 42, CIANO, qtd=8)

            acertou = any(not z.morto and abs(z.x - p.x) < 48 and abs(z.z - p.z) < 40 for z in self.zumbis)
            if not acertou:
                acertou = any(not m.morto and abs(m.x - p.x) < 68 and abs(m.z - p.z) < 46 for m in self.motoqueiros)
            if not acertou and self.boss and not self.boss.morto:
                if abs(self.boss.x - p.x) < 64 and abs(self.boss.z - p.z) < 48:
                    acertou = True
            if not acertou:
                for obs in self.obstaculos:
                    if obs.ativo and obs.destrutivel and abs(obs.x - p.x) < obs.larg * 0.55 and abs(obs.z - p.z) < obs.prof + 10:
                        obs.hp = 0
                        obs.ativo = False
                        if obs.explosivo:
                            self._explodir_barril(obs, autor=p.dono)
                        elif obs.tipo == "barril":
                            self._dropar_item(obs.x, obs.z, garantido=True)
                        acertou = True
                        break

            if acertou:
                p.ativo = False
                dono = p.dono or self.jogadores[0]
                cor_fx = LARANJA if p.tipo == "fogo" else (AMARELO if p.tipo == "raio" else CIANO)
                txt_fx = "METEORO!" if p.tipo == "fogo" else ("RAIO!" if p.tipo == "raio" else "PODER!")
                self.audio.tocar("explosao")
                self.adicionar_shake(12.0 if p.tipo == "fogo" else 8.0, 0.24)
                self.gerar_particulas(p.x, p.z - 44, cor_fx, qtd=22 if p.tipo == "fogo" else 16, vel=340.0, raio=8 if p.tipo == "fogo" else 6)
                self.textos.append(TextoFlutuante(p.x, p.z - 88, txt_fx, cor_fx, 30))

                dir_x = 1 if p.vx >= 0 else -1
                r_exp = p.raio_explosao
                r_z = r_exp * 0.58
                for z in self.zumbis:
                    if not z.morto and abs(z.x - p.x) < r_exp and abs(z.z - p.z) < r_z:
                        morreu = z.levar_dano(p.dano, dir_x * 400.0, 250.0)
                        dono.registrar_acerto(z.pontos if morreu else 35)
                        self.ultimo_inimigo = z
                        self.ultimo_inimigo_timer = 3.0
                        if morreu:
                            self.audio.tocar("zumbi_morte")
                            self._dropar_item(z.x, z.z)
                for m in self.motoqueiros:
                    if not m.morto and abs(m.x - p.x) < r_exp + 20 and abs(m.z - p.z) < r_z + 15:
                        morreu = m.levar_dano(p.dano, dir_x * 360.0, 210.0)
                        self.ultimo_inimigo = m
                        self.ultimo_inimigo_timer = 3.5
                        self.gerar_particulas(m.x, m.z - 48, VERMELHO, qtd=10)
                        self.textos.append(TextoFlutuante(m.x, m.z - 110, f"-{p.dano}", cor_fx, 28))
                        if morreu:
                            self._explodir_morte_motoqueiro(m, dono)
                        else:
                            dono.registrar_acerto(45)
                if self.boss and not self.boss.morto and abs(self.boss.x - p.x) < r_exp + 15 and abs(self.boss.z - p.z) < r_z + 15:
                    morreu = self.boss.levar_dano(p.dano, dir_x * 260.0, 190.0)
                    dono.registrar_acerto(1200 if morreu else 55)
                    self.textos.append(TextoFlutuante(self.boss.x, self.boss.z - 135, f"-{p.dano}", cor_fx, 30))
                    if morreu:
                        self._explodir_morte_boss()

        self.projeteis_heroi = [p for p in self.projeteis_heroi if p.ativo]

        # 6. Cadillac Turbo
        if self.cadillac is not None:
            self.cadillac.update(dt, self.cam_x)
            dono_cad = self.cadillac.dono or self.jogadores[0]
            for z in self.zumbis:
                if not z.morto and id(z) not in self.cadillac.atingidos:
                    if abs(z.x - self.cadillac.x) < 115 and abs(z.z - self.cadillac.z) < 95:
                        self.cadillac.atingidos.add(id(z))
                        morreu = z.levar_dano(999, 580.0, 420.0)
                        dono_cad.registrar_acerto(z.pontos)
                        self.gerar_particulas(z.x, z.z - 45, VERDE_ACIDO, qtd=14)
                        self.textos.append(TextoFlutuante(z.x, z.z - 95, "ATROPELADO!", CIANO, 28))
                        if morreu:
                            self.audio.tocar("zumbi_morte")
                            self._dropar_item(z.x, z.z)
            if self.boss and not self.boss.morto and id(self.boss) not in self.cadillac.atingidos:
                if abs(self.boss.x - self.cadillac.x) < 130 and abs(self.boss.z - self.cadillac.z) < 105:
                    self.cadillac.atingidos.add(id(self.boss))
                    morreu = self.boss.levar_dano(95, 420.0, 290.0)
                    self.adicionar_shake(14.0, 0.35)
                    self.audio.tocar("explosao")
                    self.textos.append(TextoFlutuante(self.boss.x, self.boss.z - 140, "CADILLAC -95!", CIANO, 34))
                    if morreu:
                        self._explodir_morte_boss()
            for obs in self.obstaculos:
                if obs.ativo and obs.destrutivel and abs(obs.x - self.cadillac.x) < 110 and abs(obs.z - self.cadillac.z) < 85:
                    obs.ativo = False
                    self._explodir_barril(obs, autor=dono_cad)
            if not self.cadillac.ativo:
                self.cadillac = None

        # 7. Obstaculos
        for obs in self.obstaculos:
            if not obs.ativo:
                continue
            obs.update(dt)
            if obs.dano_contato > 0:
                for j in vivos:
                    if abs(j.x - obs.x) < obs.larg * 0.45 + 16 and abs(j.z - obs.z) < obs.prof and j.y < obs.alt - 8 and j.acao != "esquiva":
                        dir_emp = -1 if j.x < obs.x else 1
                        if j.levar_dano(obs.dano_contato, dir_emp, self.audio):
                            self.adicionar_shake(7.0, 0.18)
                            self.textos.append(TextoFlutuante(j.x, j.z - 95, f"-{obs.dano_contato} PULE!", VERMELHO, 24))
                            if not j.vivo():
                                self._tratar_morte_jogador(j)
                                if self.tela == "gameover":
                                    return
        self.obstaculos = [o for o in self.obstaculos if o.ativo and o.x > self.cam_x - 320]

        # 8. Zumbis
        vivos = self.jogadores_vivos()
        for z in self.zumbis:
            ev = z.update(dt, vivos, self.projeteis_inimigos, self.cam_x, self.cam_x + LARG_TELA)
            if ev is not None and ev[0] == "morder":
                _, alvo, dano, dir_atq = ev
                if alvo.levar_dano(dano, dir_atq, self.audio):
                    self.adicionar_shake(6.5, 0.18)
                    self.gerar_particulas(alvo.x, alvo.z - 55, VERMELHO, qtd=8)
                    self.textos.append(TextoFlutuante(alvo.x, alvo.z - 95, f"-{dano}", VERMELHO, 24))
                    if not alvo.vivo():
                        self._tratar_morte_jogador(alvo)
                        if self.tela == "gameover":
                            return
        self.zumbis = [z for z in self.zumbis if z.ativo and z.x > self.cam_x - 420]

        # 8B. Viloes Motoqueiros + Bombas
        vivos = self.jogadores_vivos()
        for m in self.motoqueiros:
            ev = m.update(dt, vivos, self.bombas, self.cam_x, self.cam_x + LARG_TELA)
            if ev is not None:
                if ev[0] == "soltou_bomba":
                    self.audio.tocar("pulo")
                    self.textos.append(TextoFlutuante(ev[1], ev[2] - 115, "BOMBA!", LARANJA, 24))
                elif ev[0] == "atropelou":
                    _, alvo, dano, dir_atq = ev
                    if alvo.levar_dano(dano, dir_atq, self.audio):
                        self.adicionar_shake(8.5, 0.22)
                        self.gerar_particulas(alvo.x, alvo.z - 50, VERMELHO, qtd=10)
                        self.textos.append(TextoFlutuante(alvo.x, alvo.z - 98, f"-{dano} MOTO!", VERMELHO, 25))
                        if not alvo.vivo():
                            self._tratar_morte_jogador(alvo)
                            if self.tela == "gameover":
                                return
        self.motoqueiros = [m for m in self.motoqueiros if m.ativo and m.x > self.cam_x - 480]

        # Bombas lancadas pelos motoqueiros
        for b in self.bombas[:]:
            res = b.update(dt)
            if res == "explodir":
                self.audio.tocar("explosao")
                self.adicionar_shake(12.0, 0.30)
                self.gerar_particulas(b.x, b.z - 20, LARANJA, qtd=22, vel=360.0, raio=8)
                self.gerar_particulas(b.x, b.z - 20, AMARELO, qtd=14, vel=280.0, raio=6)
                self.textos.append(TextoFlutuante(b.x, b.z - 68, "BOOM!", LARANJA, 32))
                for j in self.jogadores_vivos():
                    if abs(j.x - b.x) < b.raio_explosao and abs(j.z - b.z) < b.raio_explosao * 0.55 and j.y < 48:
                        dir_x = 1 if j.x >= b.x else -1
                        if j.no_carro:
                            j.carro_timer = max(0.0, j.carro_timer - 1.3)
                            self.textos.append(TextoFlutuante(j.x, j.z - 108, "BLINDADO!", CIANO, 24))
                        elif j.levar_dano(b.dano, dir_x, self.audio):
                            self.textos.append(TextoFlutuante(j.x, j.z - 98, f"-{b.dano} BOMBA!", VERMELHO, 26))
                            if not j.vivo():
                                self._tratar_morte_jogador(j)
                                if self.tela == "gameover":
                                    return
                # A explosao da bomba tambem machuca zumbis pertinho!
                for z in self.zumbis:
                    if not z.morto and abs(z.x - b.x) < 75 and abs(z.z - b.z) < 42:
                        if z.levar_dano(40, 250.0, 200.0):
                            self.audio.tocar("zumbi_morte")
        self.bombas = [b for b in self.bombas if b.ativo]

        # 9. Boss
        vivos = self.jogadores_vivos()
        if self.boss is not None:
            eventos = self.boss.update(dt, vivos, self.projeteis_inimigos, self.arena_min_x, self.arena_max_x)
            for ev in eventos:
                tipo_ev = ev[0]
                if tipo_ev == "golpe_boss":
                    alvo, dano = ev[1], ev[3]
                    dir_x = 1 if alvo.x >= self.boss.x else -1
                    if alvo.levar_dano(dano, dir_x, self.audio):
                        self.adicionar_shake(11.0, 0.25)
                        self.textos.append(TextoFlutuante(alvo.x, alvo.z - 100, f"-{dano}!", VERMELHO, 28))
                        if not alvo.vivo():
                            self._tratar_morte_jogador(alvo)
                            if self.tela == "gameover":
                                return
                elif tipo_ev == "onda_choque":
                    _, bx, bz, dano = ev
                    self.ondas.append(OndaChoque(bx, bz, dano, self.boss.cor))
                    self.audio.tocar("explosao")
                    self.adicionar_shake(12.0, 0.30)
                    self.textos.append(TextoFlutuante(bx, bz - 110, "PULE A ONDA!", AMARELO, 28))
                elif tipo_ev == "invocar_reforcos":
                    self.mostrar_banner(f"{self.boss.nome} EM FURIA!", "REFORCOS ZUMBIS CHEGANDO!", ROXO, 1.8)
                    self.audio.tocar("boss_alerta")
                    for lado in (-1, 1):
                        sx = self.arena_min_x - 40 if lado < 0 else self.arena_max_x + 40
                        self.zumbis.append(Zumbi(sx, random.uniform(Z_MIN + 25, Z_MAX - 25), random.choice(self.fase_cfg["tipos_zumbi"]), dif_cfg=self.dif_cfg))
                    if self.boss.id == "imperador":
                        self.motoqueiros.append(
                            MotoqueiroVilao(self.arena_max_x + 60, 485.0, direcao=-1, fase_num=5, dif_cfg=self.dif_cfg)
                        )
                elif tipo_ev == "aviso_boss":
                    self.textos.append(TextoFlutuante(ev[1], ev[2] - 135, ev[3], self.boss.cor, 24))

            if self.boss.morto and not self.boss.ativo:
                self._concluir_fase()
                return

        # 10. Ondas de choque
        vivos = self.jogadores_vivos()
        for onda in self.ondas[:]:
            onda.update(dt)
            for j in vivos:
                if id(j) in onda.atingidos:
                    continue
                dist = math.hypot(j.x - onda.x, (j.z - onda.z) * 2.4)
                if abs(dist - onda.raio) < 24 and j.y < 32:
                    onda.atingidos.add(id(j))
                    dir_x = 1 if j.x >= onda.x else -1
                    if j.levar_dano(onda.dano, dir_x, self.audio):
                        self.adicionar_shake(9.0, 0.22)
                        self.textos.append(TextoFlutuante(j.x, j.z - 95, f"-{onda.dano} PULE!", VERMELHO, 26))
                        if not j.vivo():
                            self._tratar_morte_jogador(j)
                            if self.tela == "gameover":
                                return
        self.ondas = [o for o in self.ondas if o.ativo]

        # 11. Projeteis inimigos
        vivos = self.jogadores_vivos()
        for pi in self.projeteis_inimigos[:]:
            res = pi.update(dt)
            if res == "explodir_acido":
                self.gerar_particulas(pi.x, pi.z - 15, VERDE_ACIDO, qtd=14, vel=240.0)
                self.audio.tocar("explosao")
                if len(self.obstaculos) < 28:
                    self.obstaculos.append(ObstaculoRua(pi.x, pi.z, "poca_acida"))
            if pi.ativo:
                for j in vivos:
                    if abs(pi.x - j.x) < 34 and abs(pi.z - j.z) < 30 and j.y < 52:
                        pi.ativo = False
                        dir_x = 1 if pi.vx >= 0 else -1
                        if j.levar_dano(pi.dano, dir_x, self.audio):
                            self.gerar_particulas(j.x, j.z - 50, VERDE_ACIDO, qtd=10)
                            self.textos.append(TextoFlutuante(j.x, j.z - 95, f"-{pi.dano} DESVIE!", VERMELHO, 24))
                            if not j.vivo():
                                self._tratar_morte_jogador(j)
                                if self.tela == "gameover":
                                    return
                        break
        self.projeteis_inimigos = [p for p in self.projeteis_inimigos if p.ativo]

        # 12. Itens coletaveis
        vivos = self.jogadores_vivos()
        for item in self.itens[:]:
            if not item.update(dt):
                self.itens.remove(item)
                continue
            for j in vivos:
                if abs(item.x - j.x) < 42 and abs(item.z - j.z) < 36 and j.y < 42:
                    self.audio.tocar("item")
                    if item.tipo == "vida":
                        j.hp = min(j.hp_max, j.hp + 38)
                        self.textos.append(TextoFlutuante(item.x, item.z - 60, "+38 VIDA!", VERDE, 26))
                    elif item.tipo == "energia":
                        j.energia = min(100.0, j.energia + 45.0)
                        self.textos.append(TextoFlutuante(item.x, item.z - 60, "+PODER!", CIANO, 26))
                    elif item.tipo == "tempo":
                        self.tempo_restante += 15.0
                        self.textos.append(TextoFlutuante(item.x, item.z - 60, "+15 SEGUNDOS!", AMARELO, 28))
                    elif item.tipo == "cadillac":
                        j.cadillac_carga = min(100.0, j.cadillac_carga + 38.0)
                        self.textos.append(TextoFlutuante(item.x, item.z - 60, "+CADILLAC!", CIANO, 26))
                    j.pontos += 150
                    self.gerar_particulas(item.x, item.z - 25, AMARELO, qtd=10, vel=170.0, raio=4)
                    self.itens.remove(item)
                    break

        self.particulas = [p for p in self.particulas if p.update(dt)]
        self.textos = [t for t in self.textos if t.update(dt)]

    def _desenhar_fundo(self, surf_alvo, cam_x, fase_num):
        bg = self.recursos.fundos[fase_num]
        bg_flip = self.recursos.fundos_flip[fase_num]
        ciclo = LARG_TELA * 2
        offset = int(cam_x) % ciclo
        for bloco in range(3):
            x_draw = bloco * LARG_TELA - offset
            if x_draw > LARG_TELA or x_draw + LARG_TELA < 0:
                continue
            surf_alvo.blit(bg if bloco % 2 == 0 else bg_flip, (x_draw, 0))
        neblina = FASES_CONFIG[fase_num - 1]["neblina"]
        tint = pygame.Surface((LARG_TELA, ALT_TELA), pygame.SRCALPHA)
        tint.fill(neblina)
        surf_alvo.blit(tint, (0, 0))

    def _desenhar_painel_jogador_hud(self, screen, j, x_base):
        pack = self.recursos.herois.get(j.heroi_id, self.recursos.herois["leo"])
        pygame.draw.rect(screen, (30, 35, 52), (x_base, 10, 58, 58), border_radius=8)
        screen.blit(pack["retrato"], (x_base + 5, 15))
        pygame.draw.rect(screen, j.cor_tag, (x_base, 10, 58, 58), 3, border_radius=8)

        bx = x_base + 66
        tag = f"P{j.player_num} {j.cfg['nome']}  ♥x{j.vidas}" if not j.eliminado else f"P{j.player_num} {j.cfg['nome']}  CAIU"
        texto_com_borda(screen, self.f_peq, tag, (bx, 8), j.cor_tag if not j.eliminado else VERMELHO)

        # Vida
        bw, bh = 248, 19
        pygame.draw.rect(screen, (35, 18, 22), (bx, 28, bw, bh), border_radius=5)
        w_vis = int(bw * max(0.0, j.hp_visual / j.hp_max))
        pygame.draw.rect(screen, (255, 240, 200), (bx, 28, w_vis, bh), border_radius=5)
        ratio = max(0.0, j.hp / j.hp_max)
        cor_hp = VERDE if ratio > 0.5 else (AMARELO if ratio > 0.25 else VERMELHO)
        pygame.draw.rect(screen, cor_hp, (bx, 28, int(bw * ratio), bh), border_radius=5)
        pygame.draw.rect(screen, BRANCO, (bx, 28, bw, bh), 2, border_radius=5)
        screen.blit(self.f_micro.render(f"HP {j.hp}/{j.hp_max}", True, PRETO), (bx + 9, 31))
        screen.blit(self.f_micro.render(f"HP {j.hp}/{j.hp_max}", True, BRANCO), (bx + 8, 30))

        # Poder
        by2 = 53
        pygame.draw.rect(screen, (18, 28, 48), (bx, by2, 142, 17), border_radius=5)
        pygame.draw.rect(screen, j.cfg["cor"], (bx, by2, int(142 * j.energia / 100.0), 17), border_radius=5)
        pygame.draw.rect(screen, CIANO, (bx, by2, 142, 17), 2, border_radius=5)
        screen.blit(self.f_micro.render(j.cfg["poder_nome"][:11], True, PRETO), (bx + 8, by2 + 2))
        screen.blit(self.f_micro.render(j.cfg["poder_nome"][:11], True, BRANCO), (bx + 7, by2 + 1))

        # Cadillac
        cx = bx + 148
        pronto = j.cadillac_carga >= 100.0
        pygame.draw.rect(screen, (22, 34, 38), (cx, by2, 100, 17), border_radius=5)
        cor_cad = AMARELO if (pronto and int(self.tempo_global * 8) % 2 == 0) else CIANO
        pygame.draw.rect(screen, cor_cad, (cx, by2, int(100 * j.cadillac_carga / 100.0), 17), border_radius=5)
        pygame.draw.rect(screen, AMARELO if pronto else BRANCO, (cx, by2, 100, 17), 2, border_radius=5)
        txt_cad = "TURBO!" if pronto else "CADILLAC"
        cor_tc = PRETO if (pronto and cor_cad == AMARELO) else BRANCO
        if cor_tc == BRANCO:
            screen.blit(self.f_micro.render(txt_cad, True, PRETO), (cx + 8, by2 + 2))
        screen.blit(self.f_micro.render(txt_cad, True, cor_tc), (cx + 7, by2 + 1))

        if j.combo_count >= 2:
            texto_com_borda(screen, self.f_peq, f"COMBO x{j.combo_count}!", (bx, 73), AMARELO)

    def desenhar_hud(self, screen):
        hud_bg = pygame.Surface((LARG_TELA, 96), pygame.SRCALPHA)
        pygame.draw.rect(hud_bg, (10, 12, 20, 205), (0, 0, LARG_TELA, 96))
        pygame.draw.line(hud_bg, self.fase_cfg["cor_tema"], (0, 94), (LARG_TELA, 94), 3)
        screen.blit(hud_bg, (0, 0))

        # P1 na esquerda
        self._desenhar_painel_jogador_hud(screen, self.jogadores[0], 14)

        # Centro: Fase + Dificuldade + Cronometro + Progresso
        texto_com_borda(
            screen, self.f_peq, f"FASE {self.fase_cfg['numero']}/{len(FASES_CONFIG)} - {self.fase_cfg['nome']}  [{self.dif_cfg['nome']}]",
            (LARG_TELA // 2, 15), self.fase_cfg["cor_tema"], centralizado=True,
        )
        tempo_int = int(math.ceil(self.tempo_restante))
        critico = self.tempo_restante <= 18.0
        cor_tempo = VERMELHO if (critico and int(self.tempo_global * 7) % 2 == 0) else (LARANJA if critico else AMARELO)
        pygame.draw.rect(screen, (22, 18, 30), (LARG_TELA // 2 - 56, 26, 112, 42), border_radius=8)
        pygame.draw.rect(screen, cor_tempo, (LARG_TELA // 2 - 56, 26, 112, 42), 3, border_radius=8)
        texto_com_borda(screen, self.f_timer, f"{tempo_int:02d}", (LARG_TELA // 2, 47), cor_tempo, centralizado=True)

        vivos = self.jogadores_vivos()
        lider_x = max((j.x for j in vivos), default=0.0)
        px, py, pw = LARG_TELA // 2 - 120, 76, 240
        prog = max(0.0, min(1.0, lider_x / self.fase_cfg["comprimento"]))
        pygame.draw.rect(screen, (38, 42, 56), (px, py, pw, 9), border_radius=4)
        pygame.draw.rect(screen, self.fase_cfg["cor_tema"], (px, py, int(pw * prog), 9), border_radius=4)
        pygame.draw.circle(screen, AMARELO, (px + int(pw * prog), py + 4), 5)
        pygame.draw.circle(screen, VERMELHO, (px + pw, py + 4), 6)

        # Direita: P2 (no modo 2P) OU Pontos+Combo+Inimigo (no modo 1P)
        if self.modo_2p and len(self.jogadores) > 1:
            self._desenhar_painel_jogador_hud(screen, self.jogadores[1], LARG_TELA - 332)
            texto_com_borda(screen, self.f_micro, f"PTS: {self.pontos_totais():06d}", (LARG_TELA // 2 + 68, 40), BRANCO)
        else:
            texto_com_borda(screen, self.f_media, f"PONTOS: {self.pontos_totais():06d}", (LARG_TELA - 280, 10), BRANCO)
            texto_com_borda(screen, self.f_peq, f"RECORDE: {max(self.recorde, self.pontos_totais()):06d}", (LARG_TELA - 280, 36), CINZA)
            if self.jogadores[0].combo_count >= 2:
                cor_c = CIANO if self.jogadores[0].combo_count >= 6 else AMARELO
                texto_com_borda(screen, self.f_grande, f"COMBO x{self.jogadores[0].combo_count}!", (LARG_TELA - 275, 58), cor_c)
            elif self.ultimo_inimigo is not None and not self.boss_spawnado:
                z = self.ultimo_inimigo
                texto_com_borda(screen, self.f_micro, z.nome, (LARG_TELA - 280, 58), VERDE_ACIDO)
                pygame.draw.rect(screen, (35, 20, 25), (LARG_TELA - 280, 74, 240, 11), border_radius=4)
                pygame.draw.rect(screen, VERMELHO, (LARG_TELA - 280, 74, int(240 * max(0, z.hp / z.hp_max)), 11), border_radius=4)
                pygame.draw.rect(screen, BRANCO, (LARG_TELA - 280, 74, 240, 11), 1, border_radius=4)

        # Barra do Chefao
        if self.boss is not None and self.boss.ativo:
            bw_b = 580
            bx_b = LARG_TELA // 2 - bw_b // 2
            by_b = 104
            pygame.draw.rect(screen, (18, 12, 24), (bx_b - 6, by_b - 4, bw_b + 12, 42), border_radius=10)
            pygame.draw.rect(screen, self.boss.cor, (bx_b - 6, by_b - 4, bw_b + 12, 42), 2, border_radius=10)
            texto_com_borda(screen, self.f_peq, f"VILAO: {self.boss.nome}  ({self.boss.hp}/{self.boss.hp_max})", (LARG_TELA // 2, by_b + 8), self.boss.cor, centralizado=True)
            ratio_b = max(0.0, self.boss.hp / self.boss.hp_max)
            pygame.draw.rect(screen, (48, 16, 22), (bx_b, by_b + 20, bw_b, 13), border_radius=5)
            pygame.draw.rect(screen, VERMELHO if not self.boss.furia else ROXO, (bx_b, by_b + 20, int(bw_b * ratio_b), 13), border_radius=5)
            pygame.draw.rect(screen, BRANCO, (bx_b, by_b + 20, bw_b, 13), 2, border_radius=5)

        if self.go_timer > 0 and not self.arena_travada and int(self.tempo_global * 6) % 2 == 0:
            gx, gy = LARG_TELA - 145, 165
            pts = [(gx, gy - 24), (gx + 68, gy - 24), (gx + 68, gy - 42), (gx + 115, gy), (gx + 68, gy + 42), (gx + 68, gy + 24), (gx, gy + 24)]
            pygame.draw.polygon(screen, AMARELO, pts)
            pygame.draw.polygon(screen, PRETO, pts, 3)
            texto_com_borda(screen, self.f_grande, "GO!", (gx + 38, gy), VERMELHO, centralizado=True)

        if critico and int(self.tempo_global * 5) % 2 == 0:
            texto_com_borda(screen, self.f_media, "TEMPO ACABANDO! CORRA!", (LARG_TELA // 2, 162 if self.boss else 118), VERMELHO, centralizado=True)

        if self.banner_timer > 0:
            faixa = pygame.Surface((LARG_TELA, 92), pygame.SRCALPHA)
            faixa.fill((0, 0, 0, 165))
            screen.blit(faixa, (0, 210))
            pygame.draw.line(screen, self.banner_cor, (0, 210), (LARG_TELA, 210), 3)
            pygame.draw.line(screen, self.banner_cor, (0, 302), (LARG_TELA, 302), 3)
            texto_com_borda(screen, self.f_grande, self.banner_texto, (LARG_TELA // 2, 240), self.banner_cor, centralizado=True)
            if self.banner_sub:
                texto_com_borda(screen, self.f_media, self.banner_sub, (LARG_TELA // 2, 278), BRANCO, centralizado=True)

        if self.mostrar_ajuda_rodape:
            rodape = pygame.Surface((LARG_TELA, 26), pygame.SRCALPHA)
            rodape.fill((8, 10, 16, 190))
            screen.blit(rodape, (0, ALT_TELA - 26))
            if self.modo_2p:
                dica = "P1: WASD | Espaco:Pular | LShift:Desvio | F:Soco | G:Voadora | H:Poder | R:Turbo   ||   P2: Setas | Enter:Pular | RShift:Desvio | J:Soco | K:Voadora | L:Poder | U:Turbo"
            else:
                dica = "WASD/Setas: Mover & Desviar | ESPACO: Pular | SHIFT: Esquiva | Z: Combo | C: AVUADORA | X: Poder | F: Cadillac | P: Pausa | M: Som"
            texto_com_borda(screen, self.f_micro, dica, (LARG_TELA // 2, ALT_TELA - 13), (220, 228, 240), centralizado=True)

    def desenhar_mundo(self):
        ox = int(random.uniform(-self.shake_forca, self.shake_forca)) if self.shake_timer > 0 else 0
        oy = int(random.uniform(-self.shake_forca, self.shake_forca)) if self.shake_timer > 0 else 0
        cam_efetiva = self.cam_x - ox

        self._desenhar_fundo(self.screen, cam_efetiva, self.fase_cfg["numero"])

        for onda in self.ondas:
            onda.draw(self.screen, cam_efetiva)

        fila = []
        for obs in self.obstaculos:
            fila.append((obs.z, "obs", obs))
        for item in self.itens:
            fila.append((item.z, "item", item))
        for z in self.zumbis:
            fila.append((z.z, "zumbi", z))
        for m in self.motoqueiros:
            fila.append((m.z, "moto", m))
        for b in self.bombas:
            fila.append((b.z + 1, "bomba", b))
        if self.boss is not None and self.boss.ativo:
            fila.append((self.boss.z, "boss", self.boss))
        for j in self.jogadores:
            if not j.eliminado:
                fila.append((j.z, "heroi", j))
        if self.cadillac is not None:
            fila.append((self.cadillac.z + 2, "cadillac", self.cadillac))
        for p in self.projeteis_heroi:
            fila.append((p.z + 1, "proj", p))
        for p in self.projeteis_inimigos:
            fila.append((p.z + 1, "proj", p))

        fila.sort(key=lambda item: item[0])
        for _, tipo, obj in fila:
            if tipo in ("obs", "item", "proj", "bomba"):
                obj.draw(self.screen, cam_efetiva)
            elif tipo in ("zumbi", "moto", "boss", "cadillac"):
                obj.draw(self.screen, cam_efetiva, self.recursos)
            elif tipo == "heroi":
                obj.draw(self.screen, cam_efetiva, self.recursos, mostrar_tag=self.modo_2p, fonte_tag=self.f_peq)

        for p in self.particulas:
            p.draw(self.screen, cam_efetiva)
        for t in self.textos:
            t.draw(self.screen, cam_efetiva, self.fontes_flutuantes)

        if oy != 0:
            self.screen.scroll(0, oy)
        self.desenhar_hud(self.screen)

    def desenhar_menu(self):
        self._desenhar_fundo(self.screen, self.menu_scroll, self.fase_selecionada + 1)
        overlay = pygame.Surface((LARG_TELA, ALT_TELA), pygame.SRCALPHA)
        overlay.fill((8, 10, 18, 155))
        self.screen.blit(overlay, (0, 0))

        bob = int(math.sin(self.tempo_global * 4.0) * 6)
        self.screen.blit(self.recursos.cadillac, (42, 438 + bob // 2))
        self.screen.blit(self.recursos.herois["leo"]["poses_dir"]["chute"], (145, 305 - bob))
        self.screen.blit(self.recursos.herois["kira"]["poses_dir"]["chute"], (38, 250 + bob // 2))
        self.screen.blit(self.recursos.herois["brutus"]["poses_esq"]["poder"], (LARG_TELA - 230, 385 - bob // 2))

        texto_com_borda(self.screen, self.f_titulo, "CADILLAC ZUMBI", (LARG_TELA // 2, 68), AMARELO, centralizado=True)
        texto_com_borda(
            self.screen, self.f_sub,
            "5 FASES COM HISTORIA  •  3 HEROIS & FINAIS UNICOS  •  1P & 2P CO-OP",
            (LARG_TELA // 2, 114), CIANO, centralizado=True,
        )

        card = pygame.Rect(LARG_TELA // 2 - 275, 144, 550, 362)
        pygame.draw.rect(self.screen, (16, 20, 34), card, border_radius=14)
        pygame.draw.rect(self.screen, AMARELO, card, 3, border_radius=14)

        fase_nome = f"FASE {self.fase_selecionada + 1}/5: {FASES_CONFIG[self.fase_selecionada]['nome']}"
        dif_nome = f"DIFICULDADE: {self.dif_cfg['nome']}"
        opcoes = [
            "1 JOGADOR  (MODO HISTORIA)",
            "2 JOGADORES  (CO-OP LOCAL)",
            f"<  {dif_nome}  >",
            f"<  {fase_nome}  >",
            "CONTROLES E GOLPES (1P / 2P)",
            "SAIR",
        ]
        self.menu_rects = []
        for idx, texto in enumerate(opcoes):
            sel = idx == self.menu_idx
            y = 180 + idx * 52
            if sel:
                destaque = pygame.Rect(card.x + 22, y - 19, card.width - 44, 40)
                pygame.draw.rect(self.screen, (48, 56, 88), destaque, border_radius=8)
                pygame.draw.rect(self.screen, CIANO, destaque, 2, border_radius=8)
            cor_txt = self.dif_cfg["cor"] if idx == 2 else (AMARELO if sel else BRANCO)
            texto_com_borda(
                self.screen, self.f_media, (f"►  {texto}" if sel else texto),
                (LARG_TELA // 2, y), cor_txt, centralizado=True,
            )
            self.menu_rects.append(pygame.Rect(card.x + 22, y - 20, card.width - 44, 42))

        texto_com_borda(
            self.screen, self.f_micro, self.dif_cfg["desc"],
            (LARG_TELA // 2, 488), self.dif_cfg["cor"], centralizado=True,
        )
        texto_com_borda(
            self.screen, self.f_peq,
            f"RECORDE ARCADE: {self.recorde:06d}   |   SETAS + ENTER ou CLIQUE   |   M: Musica   |   F11: Tela Cheia",
            (LARG_TELA // 2, ALT_TELA - 26), (225, 232, 245), centralizado=True,
        )

    def desenhar_historia(self):
        """Cutscene de historia antes de cada fase (estilo arcade anos 90!)."""
        cfg = self.fase_cfg
        self._desenhar_fundo(self.screen, self.menu_scroll * 0.4, cfg["numero"])
        overlay = pygame.Surface((LARG_TELA, ALT_TELA), pygame.SRCALPHA)
        overlay.fill((6, 8, 16, 205))
        self.screen.blit(overlay, (0, 0))

        card = pygame.Rect(90, 56, LARG_TELA - 180, ALT_TELA - 112)
        pygame.draw.rect(self.screen, (16, 20, 34), card, border_radius=16)
        pygame.draw.rect(self.screen, cfg["cor_tema"], card, 3, border_radius=16)

        texto_com_borda(self.screen, self.f_peq, f"FASE {cfg['numero']} DE {len(FASES_CONFIG)}   •   DIFICULDADE: {self.dif_cfg['nome']}", (LARG_TELA // 2, 92), self.dif_cfg["cor"], centralizado=True)
        texto_com_borda(self.screen, self.f_grande, cfg["capitulo"], (LARG_TELA // 2, 134), cfg["cor_tema"], centralizado=True)
        texto_com_borda(self.screen, self.f_media, cfg["nome"], (LARG_TELA // 2, 170), AMARELO, centralizado=True)

        # Heroi(s) na esquerda + Boss na direita (sem tocar o texto central)
        for idx, j in enumerate(self.jogadores):
            sp_h = self.recursos.herois[j.heroi_id]["poses_dir"]["poder"]
            alt_h = 128 if len(self.jogadores) == 1 else 112
            sp_h = pygame.transform.smoothscale(sp_h, (max(1, int(sp_h.get_width() * alt_h / sp_h.get_height())), alt_h))
            self.screen.blit(sp_h, (112 + idx * 62, 224))

        boss_sp = self.recursos.bosses_esq[cfg["boss"]["id"]]
        boss_sp = pygame.transform.smoothscale(boss_sp, (max(1, int(boss_sp.get_width() * 148 / boss_sp.get_height())), 148))
        self.screen.blit(boss_sp, (LARG_TELA - boss_sp.get_width() - 110, 206))

        # Caixa narrativa centralizada entre Heroi e Chefao
        narr_box = pygame.Rect(272, 212, LARG_TELA - 544, 132)
        pygame.draw.rect(self.screen, (22, 28, 48), narr_box, border_radius=12)
        pygame.draw.rect(self.screen, (75, 92, 130), narr_box, 2, border_radius=12)
        y_txt = 256 if len(cfg["historia"]) == 2 else 242
        for linha in cfg["historia"]:
            texto_com_borda(self.screen, self.f_peq, linha, (LARG_TELA // 2, y_txt), BRANCO, centralizado=True)
            y_txt += 34

        # Caixa de fala do Vilao Chefao
        fala_box = pygame.Rect(140, 382, LARG_TELA - 280, 68)
        pygame.draw.rect(self.screen, (32, 14, 24), fala_box, border_radius=10)
        pygame.draw.rect(self.screen, cfg["boss"]["cor"], fala_box, 2, border_radius=10)
        texto_com_borda(self.screen, self.f_peq, cfg["fala_boss"], (LARG_TELA // 2, 416), cfg["boss"]["cor"], centralizado=True)

        piscar = int(self.tempo_global * 4) % 2 == 0
        texto_com_borda(
            self.screen, self.f_media,
            "►  Pressione ENTER, ESPACO ou CLIQUE para iniciar a fase!",
            (LARG_TELA // 2, 496), AMARELO if piscar else CIANO, centralizado=True,
        )

    def desenhar_selecao(self):
        self._desenhar_fundo(self.screen, self.menu_scroll, self.fase_selecionada + 1)
        overlay = pygame.Surface((LARG_TELA, ALT_TELA), pygame.SRCALPHA)
        overlay.fill((10, 12, 22, 195))
        self.screen.blit(overlay, (0, 0))

        titulo = "ESCOLHAM SEUS HEROIS! (2 JOGADORES CO-OP)" if self.modo_2p else "ESCOLHA SEU HEROI!"
        texto_com_borda(self.screen, self.f_grande, titulo, (LARG_TELA // 2, 48), AMARELO, centralizado=True)

        self.sel_rects = []
        larg_card = 340
        gap = 30
        x_ini = (LARG_TELA - (larg_card * 3 + gap * 2)) // 2

        for idx, h in enumerate(HEROIS_CONFIG):
            cx = x_ini + idx * (larg_card + gap)
            card = pygame.Rect(cx, 92, larg_card, 405)
            self.sel_rects.append(card)

            p1_aqui = self.sel_p1 == idx
            p2_aqui = self.modo_2p and self.sel_p2 == idx

            pygame.draw.rect(self.screen, (20, 25, 42), card, border_radius=14)
            cor_borda = AMARELO if p1_aqui else (CIANO if p2_aqui else (70, 80, 105))
            pygame.draw.rect(self.screen, cor_borda, card, 4 if (p1_aqui or p2_aqui) else 2, border_radius=14)
            if p1_aqui and p2_aqui:
                pygame.draw.rect(self.screen, CIANO, card.inflate(-8, -8), 3, border_radius=12)

            # Badges P1 / P2
            if p1_aqui:
                txt = "P1 PRONTO!" if self.pronto_p1 else "P1"
                pygame.draw.rect(self.screen, AMARELO, (cx + 12, 102, 105 if self.pronto_p1 else 44, 24), border_radius=6)
                texto_com_borda(screen=self.screen, fonte=self.f_peq, texto=txt, pos=(cx + 18, 105), cor=PRETO, cor_borda=AMARELO)
            if p2_aqui:
                txt = "P2 PRONTO!" if self.pronto_p2 else "P2"
                bw = 105 if self.pronto_p2 else 44
                pygame.draw.rect(self.screen, CIANO, (cx + larg_card - bw - 12, 102, bw, 24), border_radius=6)
                texto_com_borda(screen=self.screen, fonte=self.f_peq, texto=txt, pos=(cx + larg_card - bw - 6, 105), cor=PRETO, cor_borda=CIANO)

            # Sprite animado do personagem
            pack = self.recursos.herois[h["id"]]
            sp = pack["poses_dir"]["poder"] if (p1_aqui or p2_aqui) else pack["run_dir"][0]
            bob = int(math.sin(self.tempo_global * 6.0 + idx) * 5) if (p1_aqui or p2_aqui) else 0
            alt_show = 148
            sp_show = pygame.transform.smoothscale(sp, (max(1, int(sp.get_width() * alt_show / sp.get_height())), alt_show))
            self.screen.blit(sp_show, sp_show.get_rect(midbottom=(cx + larg_card // 2, 266 + bob)))

            # Nome + Titulo
            texto_com_borda(self.screen, self.f_grande, h["nome"], (cx + larg_card // 2, 290), h["cor"], centralizado=True)
            texto_com_borda(self.screen, self.f_peq, h["titulo"], (cx + larg_card // 2, 318), BRANCO, centralizado=True)

            # Barras de atributos
            y_bar = 340
            for label, chave, cor_b in (("VIDA", "vida", VERDE), ("VELOC.", "vel", CIANO), ("FORCA", "forca", LARANJA), ("PODER", "poder", ROXO)):
                texto_com_borda(self.screen, self.f_micro, label, (cx + 20, y_bar - 2), BRANCO)
                pygame.draw.rect(self.screen, (36, 42, 60), (cx + 84, y_bar, 232, 11), border_radius=4)
                pygame.draw.rect(self.screen, cor_b, (cx + 84, y_bar, int(232 * h["barras"][chave] / 100.0), 11), border_radius=4)
                y_bar += 20

            # Habilidade Especial
            pygame.draw.rect(self.screen, (14, 18, 30), (cx + 14, 424, larg_card - 28, 60), border_radius=8)
            texto_com_borda(self.screen, self.f_peq, f"PODER: {h['poder_nome']}", (cx + larg_card // 2, 439), AMARELO, centralizado=True)
            texto_com_borda(self.screen, self.f_micro, h["poder_desc"], (cx + larg_card // 2, 464), (215, 224, 240), centralizado=True)

        # Rodape de instrucoes
        if self.modo_2p:
            inst = "P1: A/D escolhe + ESPACO/F confirma   |   P2: SETAS escolhe + ENTER/J confirma   |   ESC: Voltar"
        else:
            inst = "A/D ou SETAS para escolher (ou clique no card)   |   ENTER/ESPACO para iniciar   |   ESC: Voltar"
        texto_com_borda(self.screen, self.f_media, inst, (LARG_TELA // 2, 542), CIANO, centralizado=True)

    def desenhar_controles(self):
        self._desenhar_fundo(self.screen, self.menu_scroll, 1)
        overlay = pygame.Surface((LARG_TELA, ALT_TELA), pygame.SRCALPHA)
        overlay.fill((10, 12, 22, 215))
        self.screen.blit(overlay, (0, 0))

        card = pygame.Rect(70, 42, LARG_TELA - 140, ALT_TELA - 84)
        pygame.draw.rect(self.screen, (18, 22, 36), card, border_radius=16)
        pygame.draw.rect(self.screen, CIANO, card, 3, border_radius=16)
        texto_com_borda(self.screen, self.f_grande, "CONTROLES: 1 JOGADOR & 2 JOGADORES CO-OP", (LARG_TELA // 2, 82), AMARELO, centralizado=True)

        # Coluna 1: 1 JOGADOR
        texto_com_borda(self.screen, self.f_media, "MODO 1 JOGADOR (SOLO)", (115, 126), VERDE)
        solo = [
            ("WASD ou Setas", "Mover & mudar de faixa"),
            ("ESPACO ou K", "Pular obstaculos/ondas"),
            ("SHIFT ou L", "Esquiva com invencibilidade"),
            ("Z ou J", "Combo 3 golpes / barris"),
            ("C (ou Z no ar)", "AVUADORA / Voadora"),
            ("X ou U", "Soltar Poder do Heroi"),
            ("F ou V", "Chamar Cadillac Turbo"),
        ]
        y = 164
        for t, d in solo:
            texto_com_borda(self.screen, self.f_peq, t, (115, y), AMARELO)
            texto_com_borda(self.screen, self.f_peq, d, (265, y), BRANCO)
            y += 38

        # Coluna 2: 2 JOGADORES CO-OP
        texto_com_borda(self.screen, self.f_media, "MODO 2 JOGADORES CO-OP", (615, 126), CIANO)
        coop = [
            ("P1 Mover / Pular", "W A S D  /  ESPACO"),
            ("P1 Desvio / Soco", "SHIFT Esq.  /  F"),
            ("P1 Voadora / Poder", "G  /  H   (Turbo: R)"),
            ("P2 Mover / Pular", "SETAS  /  ENTER ou NUM 0"),
            ("P2 Desvio / Soco", "SHIFT Dir.  /  J ou NUM 1"),
            ("P2 Voadora / Poder", "K ou NUM 2  /  L ou NUM 3"),
            ("P2 Cadillac Turbo", "U ou NUM 5"),
        ]
        y = 164
        for t, d in coop:
            texto_com_borda(self.screen, self.f_peq, t, (615, y), AMARELO if "P1" in t else CIANO)
            texto_com_borda(self.screen, self.f_peq, d, (815, y), BRANCO)
            y += 38

        texto_com_borda(self.screen, self.f_media, "M: Ligar/Desligar Musica e Sons   |   P: Pausa   |   F11: Tela Cheia", (LARG_TELA // 2, 466), LARANJA, centralizado=True)
        texto_com_borda(self.screen, self.f_media, "Pressione ESC ou ENTER para voltar ao Menu", (LARG_TELA // 2, 514), CIANO, centralizado=True)

    def desenhar_overlay_estado(self):
        camada = pygame.Surface((LARG_TELA, ALT_TELA), pygame.SRCALPHA)
        camada.fill((8, 10, 18, 180))
        self.screen.blit(camada, (0, 0))

        if self.tela == "pausado":
            texto_com_borda(self.screen, self.f_titulo, "JOGO PAUSADO", (LARG_TELA // 2, 210), AMARELO, centralizado=True)
            texto_com_borda(self.screen, self.f_media, "P / ESC: Continuar   |   R: Reiniciar Fase   |   Q: Menu Principal", (LARG_TELA // 2, 290), BRANCO, centralizado=True)
        elif self.tela == "fase_concluida":
            s = self.stats_fase
            card = pygame.Rect(LARG_TELA // 2 - 300, 120, 600, 355)
            pygame.draw.rect(self.screen, (18, 24, 38), card, border_radius=14)
            pygame.draw.rect(self.screen, VERDE, card, 3, border_radius=14)
            texto_com_borda(self.screen, self.f_grande, f"FASE {s['fase']} CONCLUIDA!", (LARG_TELA // 2, 162), VERDE, centralizado=True)
            texto_com_borda(self.screen, self.f_media, f"Vilao derrotado: {s['boss']}", (LARG_TELA // 2, 210), AMARELO, centralizado=True)
            texto_com_borda(self.screen, self.f_media, f"Tempo restante ({s['tempo']}s):  +{s['bonus_tempo']} pts", (LARG_TELA // 2, 265), BRANCO, centralizado=True)
            texto_com_borda(self.screen, self.f_media, f"Bonus de vida:  +{s['bonus_vida']} pts", (LARG_TELA // 2, 305), BRANCO, centralizado=True)
            texto_com_borda(self.screen, self.f_grande, f"TOTAL: {s['total']:06d}", (LARG_TELA // 2, 362), CIANO, centralizado=True)
            texto_com_borda(self.screen, self.f_media, "Pressione ENTER ou ESPACO para a proxima fase!", (LARG_TELA // 2, 432), AMARELO, centralizado=True)
        elif self.tela == "gameover":
            texto_com_borda(self.screen, self.f_titulo, "FIM DE JOGO", (LARG_TELA // 2, 200), VERMELHO, centralizado=True)
            texto_com_borda(self.screen, self.f_media, f"Pontuacao Final: {self.pontos_totais():06d}   |   Recorde: {self.recorde:06d}", (LARG_TELA // 2, 275), AMARELO, centralizado=True)
            texto_com_borda(self.screen, self.f_media, "ENTER / R: Tentar Novamente   |   ESC: Menu Principal", (LARG_TELA // 2, 340), BRANCO, centralizado=True)
        elif self.tela == "vitoria":
            # FINAL EXCLUSIVO PARA CADA PERSONAGEM (OU FINAL CO-OP!)
            chave_final = "coop" if self.modo_2p else self.jogadores[0].heroi_id
            final = FINAIS_HEROIS.get(chave_final, FINAIS_HEROIS["leo"])
            total = self.pontos_totais()
            rank = "S" if total >= 28000 else ("A" if total >= 18000 else ("B" if total >= 10000 else "C"))

            card = pygame.Rect(85, 36, LARG_TELA - 170, ALT_TELA - 72)
            pygame.draw.rect(self.screen, (14, 18, 34), card, border_radius=18)
            pygame.draw.rect(self.screen, final["cor"], card, 4, border_radius=18)

            texto_com_borda(self.screen, self.f_grande, final["titulo"], (LARG_TELA // 2, 76), final["cor"], centralizado=True)
            texto_com_borda(self.screen, self.f_media, final["subtitulo"], (LARG_TELA // 2, 112), AMARELO, centralizado=True)

            # Ilustracao do(s) heroi(s) + Cadillac vitorioso na esquerda
            cad_mini = pygame.transform.smoothscale(self.recursos.cadillac, (235, int(self.recursos.cadillac.get_height() * 235 / self.recursos.cadillac.get_width())))
            self.screen.blit(cad_mini, (112, 345))
            for idx, j in enumerate(self.jogadores):
                sp = self.recursos.herois[j.heroi_id]["poses_dir"]["poder"]
                sp = pygame.transform.smoothscale(sp, (max(1, int(sp.get_width() * 145 / sp.get_height())), 145))
                self.screen.blit(sp, (150 + idx * 82, 192))

            # Epilogo exclusivo do personagem na direita
            y_ep = 166
            for linha in final["linhas"]:
                if linha:
                    texto_com_borda(self.screen, self.f_peq, linha, (385, y_ep), BRANCO)
                y_ep += 25

            # Caixa de Rank + Pontuacao + Dificuldade
            caixa_res = pygame.Rect(385, 386, 690, 84)
            pygame.draw.rect(self.screen, (24, 30, 52), caixa_res, border_radius=12)
            pygame.draw.rect(self.screen, AMARELO, caixa_res, 2, border_radius=12)
            pygame.draw.line(self.screen, (75, 90, 125), (868, 398), (868, 458), 2)
            texto_com_borda(self.screen, self.f_peq, f"PONTUACAO: {total:06d}   |   RECORDE: {self.recorde:06d}", (408, 404), CIANO)
            texto_com_borda(self.screen, self.f_peq, f"DIFICULDADE: {self.dif_cfg['nome']}   |   5/5 FASES COMPLETAS!", (408, 436), self.dif_cfg["cor"])
            texto_com_borda(self.screen, self.f_grande, f"RANK {rank}", (972, 428), AMARELO, centralizado=True)

            texto_com_borda(self.screen, self.f_media, "ENTER: Jogar Novamente   |   ESC: Menu Principal (teste outro heroi!)", (LARG_TELA // 2, 522), BRANCO, centralizado=True)

    def _confirmar_menu(self):
        if self.menu_idx == 0:
            self.abrir_selecao(modo_2p=False)
        elif self.menu_idx == 1:
            self.abrir_selecao(modo_2p=True)
        elif self.menu_idx == 2:
            self.dif_idx = (self.dif_idx + 1) % len(DIFICULDADES_CONFIG)
            self.audio.tocar("selecionar")
        elif self.menu_idx == 3:
            self.abrir_selecao(modo_2p=False)
        elif self.menu_idx == 4:
            self.tela = "controles"
        elif self.menu_idx == 5:
            return False
        return True

    def processar_evento(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_F11:
                self.alternar_tela_cheia()
                return True
            if event.key == pygame.K_m and self.tela != "selecao":
                self.audio.alternar_mudo()
                return True

        if self.tela == "menu":
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_UP, pygame.K_w):
                    self.menu_idx = (self.menu_idx - 1) % 6
                    self.audio.tocar("soco")
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    self.menu_idx = (self.menu_idx + 1) % 6
                    self.audio.tocar("soco")
                elif event.key in (pygame.K_LEFT, pygame.K_a) and self.menu_idx == 2:
                    self.dif_idx = (self.dif_idx - 1) % len(DIFICULDADES_CONFIG)
                    self.audio.tocar("selecionar")
                elif event.key in (pygame.K_RIGHT, pygame.K_d) and self.menu_idx == 2:
                    self.dif_idx = (self.dif_idx + 1) % len(DIFICULDADES_CONFIG)
                    self.audio.tocar("selecionar")
                elif event.key in (pygame.K_LEFT, pygame.K_a) and self.menu_idx == 3:
                    self.fase_selecionada = (self.fase_selecionada - 1) % len(FASES_CONFIG)
                    self.audio.tocar("pulo")
                elif event.key in (pygame.K_RIGHT, pygame.K_d) and self.menu_idx == 3:
                    self.fase_selecionada = (self.fase_selecionada + 1) % len(FASES_CONFIG)
                    self.audio.tocar("pulo")
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    return self._confirmar_menu()
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mx, my = event.pos
                for idx, r in enumerate(getattr(self, "menu_rects", [])):
                    if r.collidepoint(mx, my):
                        self.menu_idx = idx
                        if idx == 2:
                            self.dif_idx = (self.dif_idx + 1) % len(DIFICULDADES_CONFIG)
                            self.audio.tocar("selecionar")
                        elif idx == 3:
                            self.fase_selecionada = (self.fase_selecionada + 1) % len(FASES_CONFIG)
                            self.audio.tocar("pulo")
                        else:
                            return self._confirmar_menu()
            return True

        if self.tela == "historia":
            if (event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_ESCAPE)) or (
                event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
            ):
                self.carregar_fase(self.fase_idx, manter_status=self.historia_manter_status)
                self.tela = "jogando"
            return True

        if self.tela == "selecao":
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.tela = "menu"
                    return True
                if not self.modo_2p:
                    if event.key in (pygame.K_LEFT, pygame.K_a):
                        self.sel_p1 = (self.sel_p1 - 1) % len(HEROIS_CONFIG)
                        self.audio.tocar("selecionar")
                    elif event.key in (pygame.K_RIGHT, pygame.K_d):
                        self.sel_p1 = (self.sel_p1 + 1) % len(HEROIS_CONFIG)
                        self.audio.tocar("selecionar")
                    elif event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_z):
                        self.audio.tocar("item")
                        self.iniciar_campanha(self.fase_selecionada, modo_2p=False)
                else:
                    # P1 seleciona
                    if not self.pronto_p1:
                        if event.key == pygame.K_a:
                            self.sel_p1 = (self.sel_p1 - 1) % len(HEROIS_CONFIG)
                            self.audio.tocar("selecionar")
                        elif event.key == pygame.K_d:
                            self.sel_p1 = (self.sel_p1 + 1) % len(HEROIS_CONFIG)
                            self.audio.tocar("selecionar")
                        elif event.key in (pygame.K_SPACE, pygame.K_f):
                            self.pronto_p1 = True
                            self.audio.tocar("item")
                    # P2 seleciona
                    if not self.pronto_p2:
                        if event.key == pygame.K_LEFT:
                            self.sel_p2 = (self.sel_p2 - 1) % len(HEROIS_CONFIG)
                            self.audio.tocar("selecionar")
                        elif event.key == pygame.K_RIGHT:
                            self.sel_p2 = (self.sel_p2 + 1) % len(HEROIS_CONFIG)
                            self.audio.tocar("selecionar")
                        elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_j, pygame.K_KP0):
                            self.pronto_p2 = True
                            self.audio.tocar("item")
                    if self.pronto_p1 and self.pronto_p2:
                        self.iniciar_campanha(self.fase_selecionada, modo_2p=True)
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and not self.modo_2p:
                mx, my = event.pos
                for idx, r in enumerate(getattr(self, "sel_rects", [])):
                    if r.collidepoint(mx, my):
                        if self.sel_p1 == idx:
                            self.audio.tocar("item")
                            self.iniciar_campanha(self.fase_selecionada, modo_2p=False)
                        else:
                            self.sel_p1 = idx
                            self.audio.tocar("selecionar")
            return True

        if self.tela == "controles":
            if event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_SPACE):
                self.tela = "menu"
            return True

        if self.tela == "jogando":
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_p, pygame.K_ESCAPE):
                    self.tela = "pausado"
                    return True
                teclas = pygame.key.get_pressed()
                p1 = self.jogadores[0]

                if not self.modo_2p:
                    if event.key == pygame.K_h:
                        self.mostrar_ajuda_rodape = not self.mostrar_ajuda_rodape
                    elif event.key in (pygame.K_SPACE, pygame.K_k):
                        p1.iniciar_pulo(self.audio)
                    elif event.key in (pygame.K_LSHIFT, pygame.K_RSHIFT, pygame.K_l):
                        dx, dz = self._ler_direcao_jogador(p1, teclas)
                        p1.iniciar_esquiva(dx, dz, self.audio)
                    elif event.key == pygame.K_c:
                        p1.iniciar_voadora(self.audio)
                    elif event.key in (pygame.K_z, pygame.K_j):
                        p1.iniciar_soco(self.audio)
                    elif event.key in (pygame.K_x, pygame.K_u):
                        p1.iniciar_poder(self.projeteis_heroi, self.audio)
                    elif event.key in (pygame.K_f, pygame.K_v):
                        self.chamar_cadillac(p1)
                else:
                    p2 = self.jogadores[1]
                    # Acoes P1
                    if event.key == pygame.K_SPACE:
                        p1.iniciar_pulo(self.audio)
                    elif event.key == pygame.K_LSHIFT:
                        dx, dz = self._ler_direcao_jogador(p1, teclas)
                        p1.iniciar_esquiva(dx, dz, self.audio)
                    elif event.key == pygame.K_f:
                        p1.iniciar_soco(self.audio)
                    elif event.key == pygame.K_g:
                        p1.iniciar_voadora(self.audio)
                    elif event.key == pygame.K_h:
                        p1.iniciar_poder(self.projeteis_heroi, self.audio)
                    elif event.key == pygame.K_r:
                        self.chamar_cadillac(p1)
                    # Acoes P2
                    elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_KP0):
                        p2.iniciar_pulo(self.audio)
                    elif event.key in (pygame.K_RSHIFT, pygame.K_KP_PERIOD):
                        dx, dz = self._ler_direcao_jogador(p2, teclas)
                        p2.iniciar_esquiva(dx, dz, self.audio)
                    elif event.key in (pygame.K_j, pygame.K_KP1):
                        p2.iniciar_soco(self.audio)
                    elif event.key in (pygame.K_k, pygame.K_KP2):
                        p2.iniciar_voadora(self.audio)
                    elif event.key in (pygame.K_l, pygame.K_KP3):
                        p2.iniciar_poder(self.projeteis_heroi, self.audio)
                    elif event.key in (pygame.K_u, pygame.K_KP5):
                        self.chamar_cadillac(p2)
            return True

        if self.tela == "pausado":
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_p, pygame.K_ESCAPE):
                    self.tela = "jogando"
                elif event.key == pygame.K_r:
                    self.carregar_fase(self.fase_idx, manter_status=False)
                    self.tela = "jogando"
                elif event.key == pygame.K_q:
                    self.tela = "menu"
                    self.audio.tocar_musica("menu")
            return True

        if self.tela == "fase_concluida":
            if event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self.fase_idx += 1
                self.fase_cfg = FASES_CONFIG[self.fase_idx]
                self.historia_manter_status = True
                self.tela = "historia"
                self.audio.tocar_musica("menu")
            return True

        if self.tela in ("gameover", "vitoria"):
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_RETURN, pygame.K_r):
                    self.iniciar_campanha(0 if self.tela == "vitoria" else self.fase_idx, modo_2p=self.modo_2p)
                elif event.key == pygame.K_ESCAPE:
                    self.tela = "menu"
                    self.audio.tocar_musica("menu")
            return True

        return True

    def passo_frame(self, dt):
        self.tempo_global += dt
        if self.tela in ("menu", "selecao", "historia", "controles"):
            self.menu_scroll += dt * 75.0
            if self.tela == "menu":
                self.desenhar_menu()
            elif self.tela == "selecao":
                self.desenhar_selecao()
            elif self.tela == "historia":
                self.desenhar_historia()
            else:
                self.desenhar_controles()
        elif self.tela == "jogando":
            self.atualizar_jogando(dt)
            self.desenhar_mundo()
        else:
            self.desenhar_mundo()
            self.desenhar_overlay_estado()

    def executar(self):
        rodando = True
        while rodando:
            dt = min(0.05, self.clock.tick(60) / 1000.0)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    rodando = False
                    break
                if not self.processar_evento(event):
                    rodando = False
                    break
            if not rodando:
                break
            self.passo_frame(dt)
            pygame.display.flip()

        self.audio.parar_musica()
        pygame.quit()
        sys.exit()


def main():
    jogo = JogoCadillacZumbi(headless=False)
    jogo.executar()


if __name__ == "__main__":
    main()
