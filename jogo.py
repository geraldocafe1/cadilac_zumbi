"""Motor 2.5D estilo Cadillacs & Dinossauros com 3 herois unicos e suporte a 2P Co-op."""

import math
import os
import random

import pygame

# Dimensoes da Tela
LARG_TELA = 1200
ALT_TELA = 600

# Limites da Rua 2.5D
Z_MIN = 402.0
Z_MAX = 568.0
PROFUNDIDADE_COLISAO = 34.0

# Paleta Arcade
BRANCO = (255, 255, 255)
PRETO = (15, 15, 20)
CINZA = (130, 136, 150)
VERMELHO = (235, 52, 52)
VERDE = (62, 224, 96)
AZUL = (50, 175, 255)
AMARELO = (255, 215, 45)
LARANJA = (255, 128, 36)
ROXO = (182, 72, 255)
CIANO = (64, 240, 255)
VERDE_ACIDO = (130, 255, 55)


# 3 Personagens Jogaveis com Habilidades Unicas!
HEROIS_CONFIG = [
    {
        "id": "leo",
        "nome": "LEO",
        "titulo": "O Equilibrado",
        "cor": (55, 185, 255),
        "hp": 100,
        "vel_x": 330.0,
        "vel_z": 220.0,
        "pulo": 545.0,
        "soco_dano": 16,
        "chute_dano": 26,
        "voadora_dano": 34,
        "voadora_vel": 470.0,
        "cd_soco": 0.20,
        "cd_voadora": 0.50,
        "cd_esquiva": 0.60,
        "poder_tipo": "poder",
        "poder_nome": "ONDA AZUL",
        "poder_desc": "Esfera energetica explosiva e recarga rapida",
        "poder_dano": 44,
        "poder_custo": 25.0,
        "poder_som": "poder",
        "poder_raio": 115.0,
        "barras": {"vida": 70, "vel": 75, "forca": 72, "poder": 80},
    },
    {
        "id": "kira",
        "nome": "KIRA",
        "titulo": "A Relampago",
        "cor": (245, 72, 92),
        "hp": 85,
        "vel_x": 410.0,
        "vel_z": 270.0,
        "pulo": 615.0,
        "soco_dano": 14,
        "chute_dano": 24,
        "voadora_dano": 38,
        "voadora_vel": 555.0,
        "cd_soco": 0.14,
        "cd_voadora": 0.36,
        "cd_esquiva": 0.40,
        "poder_tipo": "raio",
        "poder_nome": "RAIO DUPLO",
        "poder_desc": "Dispara 2 laminas eletricas velozes em leque",
        "poder_dano": 34,
        "poder_custo": 24.0,
        "poder_som": "poder_raio",
        "poder_raio": 95.0,
        "barras": {"vida": 58, "vel": 100, "forca": 68, "poder": 92},
    },
    {
        "id": "brutus",
        "nome": "BRUTUS",
        "titulo": "O Tanque",
        "cor": (255, 138, 38),
        "hp": 145,
        "vel_x": 280.0,
        "vel_z": 195.0,
        "pulo": 505.0,
        "soco_dano": 24,
        "chute_dano": 40,
        "voadora_dano": 48,
        "voadora_vel": 440.0,
        "cd_soco": 0.25,
        "cd_voadora": 0.56,
        "cd_esquiva": 0.68,
        "poder_tipo": "fogo",
        "poder_nome": "METEORO",
        "poder_desc": "Bola de fogo gigante com explosao devastadora",
        "poder_dano": 68,
        "poder_custo": 32.0,
        "poder_som": "poder_fogo",
        "poder_raio": 165.0,
        "barras": {"vida": 100, "vel": 58, "forca": 100, "poder": 88},
    },
]

HEROIS_POR_ID = {h["id"]: h for h in HEROIS_CONFIG}


# Niveis de Dificuldade (afetam vidas, HP/dano/velocidade de inimigos, tempo e pontuacao!)
DIFICULDADES_CONFIG = [
    {
        "id": "facil",
        "nome": "FACIL",
        "cor": (62, 224, 96),
        "vidas": 4,
        "hp_mult": 0.75,
        "dano_mult": 0.75,
        "vel_mult": 0.90,
        "boss_cd_mult": 1.25,
        "tempo_bonus": 20.0,
        "pontos_mult": 0.85,
        "desc": "4 vidas, inimigos mais leves e +20s no relogio",
    },
    {
        "id": "normal",
        "nome": "NORMAL",
        "cor": (255, 215, 45),
        "vidas": 3,
        "hp_mult": 1.0,
        "dano_mult": 1.0,
        "vel_mult": 1.0,
        "boss_cd_mult": 1.0,
        "tempo_bonus": 0.0,
        "pontos_mult": 1.0,
        "desc": "Equilibrio classico de fliperama anos 90",
    },
    {
        "id": "dificil",
        "nome": "DIFICIL",
        "cor": (255, 128, 36),
        "vidas": 3,
        "hp_mult": 1.28,
        "dano_mult": 1.25,
        "vel_mult": 1.12,
        "boss_cd_mult": 0.82,
        "tempo_bonus": -10.0,
        "pontos_mult": 1.35,
        "desc": "Viloes resistentes, chefes agressivos e pontos x1.35",
    },
    {
        "id": "pesadelo",
        "nome": "PESADELO",
        "cor": (235, 52, 85),
        "vidas": 2,
        "hp_mult": 1.55,
        "dano_mult": 1.45,
        "vel_mult": 1.22,
        "boss_cd_mult": 0.68,
        "tempo_bonus": -15.0,
        "pontos_mult": 1.75,
        "desc": "Desafio extremo! 2 vidas, chefes furiosos e pontos x1.75",
    },
]


# Finais exclusivos ao zerar as 5 fases com cada heroi!
FINAIS_HEROIS = {
    "leo": {
        "titulo": "FINAL DO LEO — O GUARDIAO DAS RUAS",
        "subtitulo": "A Cidade do Sol volta a ver o amanhecer!",
        "cor": (55, 185, 255),
        "linhas": [
            "Com o Imperador Omega derrotado, Leo desativa o nucleo do Reator nos ultimos",
            "segundos e escapa acelerando o Cadillac pelas ruinas sob o primeiro nascer do sol.",
            "",
            "Semanas depois, a cidade volta a respirar. Leo funda a Guarda da Aurora ao lado",
            "dos sobreviventes, reconstruindo as avenidas que antes pertenciam a horda.",
            "",
            "Sempre que um sinal de perigo ecoa no horizonte, o ronco de um V8 turquesa",
            "anuncia que as ruas ainda tem um protetor!",
        ],
    },
    "kira": {
        "titulo": "FINAL DA KIRA — A CENTELHA DA CURA",
        "subtitulo": "Na velocidade de um raio, a esperanca renasce!",
        "cor": (245, 72, 92),
        "linhas": [
            "Usando a sobrecarga eletrica de suas luvas, Kira inverte a polaridade do Reator",
            "Omega e libera um pulso azul que neutraliza o virus Lazaro em toda a atmosfera!",
            "",
            "Os cientistas sobreviventes usam os dados coletados por Kira para criar a primeira",
            "vacina definitiva contra a praga. O nome dela vira simbolo de liberdade.",
            "",
            "Sem perder um segundo, Kira ajusta a jaqueta vermelha e parte em alta velocidade",
            "rumo as outras cidades sobreviventes — levando a cura como um relampago!",
        ],
    },
    "brutus": {
        "titulo": "FINAL DO BRUTUS — A LENDA DE FERRO",
        "subtitulo": "O homem que venceu o apocalipse na base do punho!",
        "cor": (255, 138, 38),
        "linhas": [
            "Com um ultimo Meteoro de Fogo e um golpe brutal de sua manopla blindada, Brutus",
            "arremessa o Imperador Omega no abismo do reator, encerrando o pesadelo de vez!",
            "",
            "Entre fumaca e explosoes, seus oculos escuros sairam sem um unico arranhao.",
            "Ele sai dirigindo o Cadillac pelos escombros sob aplausos de todos os sobreviventes.",
            "",
            "Hoje, nas rodovias do mundo inteiro, todos contam a lenda do gigante de ferro",
            "que encarou o fim do mundo de frente... e venceu no soco!",
        ],
    },
    "coop": {
        "titulo": "FINAL CO-OP — OS HEROIS DO APOCALIPSE",
        "subtitulo": "Nenhuma horda resiste a uma dupla invencivel!",
        "cor": (255, 215, 45),
        "linhas": [
            "Lado a lado no coracao do Reator Omega, a dupla derruba o Imperador Omega com",
            "uma combinacao lendaria de poderes e foge acelerando no Cadillac blindado!",
            "",
            "Juntos, os dois herois desligaram o Projeto Lazaro para sempre e libertaram",
            "a Cidade do Sol da escuridao zumbi antes do colapso final.",
            "",
            "Suas marcas ficaram gravadas no asfalto — para sempre lembrados como os",
            "verdadeiros campeoes do fliperama apocaliptico!",
        ],
    },
}


# Configuracao das 5 Fases com Historia + Viloes Progressivamente Mais Dificeis!
FASES_CONFIG = [
    {
        "numero": 1,
        "capitulo": "CAPITULO 1: O SURTO NA CIDADE DO SOL",
        "nome": "AVENIDA EM RUINAS",
        "subtitulo": "Rompa a quarentena e derrote o Dr. Necro-Toxico!",
        "historia": [
            "Ano 2036. O vazamento do Projeto Lazaro transformou a metropole em zona morta.",
            "Um sinal de socorro veio do Reator Omega — o Cadillac blindado e nossa unica chance!",
        ],
        "fala_boss": "DR. NECRO: 'Ninguem passa da minha quarentena! Provem minha formula!'",
        "fundo": "imagens/cidade_apocalipse.png",
        "comprimento": 3000.0,
        "tempo_limite": 95.0,
        "cor_tema": (255, 140, 60),
        "neblina": (255, 120, 40, 16),
        "tipos_zumbi": ["andarilho", "corredor"],
        "tipos_obstaculo": ["barricada", "barril", "carro", "barril", "barricada"],
        "emboscadas": [
            {"x": 920.0, "onda": ["andarilho", "andarilho", "corredor", "andarilho"]},
            {"x": 1950.0, "onda": ["andarilho", "corredor", "corredor", "andarilho", "andarilho"]},
        ],
        "boss": {
            "id": "necro",
            "nome": "DR. NECRO-TOXICO",
            "titulo": "Bio-Cientista Mutante  [Nivel 1]",
            "hp": 340,
            "sprite": "imagens/boss_necro.png",
            "altura": 146,
            "velocidade": 152.0,
            "cor": (120, 255, 70),
        },
    },
    {
        "numero": 2,
        "capitulo": "CAPITULO 2: A ESTRADA DA MORTE",
        "nome": "RODOVIA TOXICA",
        "subtitulo": "Desvie do acido e encare o Carniceiro Blindado!",
        "historia": [
            "O primeiro bloqueio caiu! A rodovia esta coberta por gas toxico e motoqueiros.",
            "No fim do viaduto espera o Carniceiro Blindado — o terror das estradas!",
        ],
        "fala_boss": "CARNICEIRO: 'Esta rodovia e minha! Vou amassar voce e esse Cadillac!'",
        "fundo": "imagens/fase2_rodovia.png",
        "comprimento": 3400.0,
        "tempo_limite": 100.0,
        "cor_tema": (75, 245, 130),
        "neblina": (40, 220, 110, 18),
        "tipos_zumbi": ["andarilho", "corredor", "cuspidor"],
        "tipos_obstaculo": ["poca_acida", "barril", "barricada", "carro", "poca_acida"],
        "emboscadas": [
            {"x": 1000.0, "onda": ["andarilho", "corredor", "cuspidor", "andarilho", "corredor"]},
            {"x": 2200.0, "onda": ["corredor", "cuspidor", "andarilho", "corredor", "cuspidor", "andarilho"]},
        ],
        "boss": {
            "id": "carniceiro",
            "nome": "CARNICEIRO BLINDADO",
            "titulo": "Brutamontes da Rodovia  [Nivel 2]",
            "hp": 470,
            "sprite": "imagens/boss_carniceiro.png",
            "altura": 168,
            "velocidade": 172.0,
            "cor": (255, 110, 50),
        },
    },
    {
        "numero": 3,
        "capitulo": "CAPITULO 3: O NAVIO FANTASMA",
        "nome": "PORTO INFERNAL",
        "subtitulo": "Impeca o Capitao Praga de espalhar o virus pelo mar!",
        "historia": [
            "Os arquivos do Dr. Necro revelaram que a praga chegou em conteineres no Porto!",
            "O Capitao Praga prepara o ultimo cargueiro em chamas — pare-o no cais!",
        ],
        "fala_boss": "CAPITAO PRAGA: 'Minha ancora vai afundar sua alma neste cais maldito!'",
        "fundo": "imagens/fase3_porto.png",
        "comprimento": 3600.0,
        "tempo_limite": 105.0,
        "cor_tema": (255, 175, 55),
        "neblina": (190, 95, 30, 18),
        "tipos_zumbi": ["andarilho", "corredor", "cuspidor"],
        "tipos_obstaculo": ["barril", "espinhos", "barricada", "carro", "poca_acida"],
        "emboscadas": [
            {"x": 960.0, "onda": ["corredor", "cuspidor", "andarilho", "corredor", "cuspidor"]},
            {"x": 2300.0, "onda": ["corredor", "corredor", "cuspidor", "andarilho", "corredor", "cuspidor"]},
        ],
        "boss": {
            "id": "capitao",
            "nome": "CAPITAO PRAGA",
            "titulo": "Corsario Mutante do Cais  [Nivel 3]",
            "hp": 580,
            "sprite": "imagens/boss_capitao.png",
            "altura": 166,
            "velocidade": 186.0,
            "cor": (255, 195, 65),
        },
    },
    {
        "numero": 4,
        "capitulo": "CAPITULO 4: A INVASAO DA FORTALEZA",
        "nome": "FORTALEZA DO APOCALIPSE",
        "subtitulo": "Venca o Lorde Zumbi Ciborgue nos portoes da base!",
        "historia": [
            "O porto foi purificado! Agora invadimos a Fortaleza Militar da Corporacao Omega.",
            "Nos portoes blindados, o Lorde Zumbi Ciborgue comanda as tropas da horda!",
        ],
        "fala_boss": "LORDE CIBORGUE: 'Carne e obsoleta! Meus circuitos vao apagar voces!'",
        "fundo": "imagens/fase3_laboratorio.png",
        "comprimento": 3850.0,
        "tempo_limite": 115.0,
        "cor_tema": (255, 65, 95),
        "neblina": (220, 35, 55, 20),
        "tipos_zumbi": ["andarilho", "corredor", "cuspidor"],
        "tipos_obstaculo": ["espinhos", "barril", "barricada", "carro", "poca_acida", "espinhos"],
        "emboscadas": [
            {"x": 920.0, "onda": ["corredor", "corredor", "cuspidor", "andarilho", "corredor"]},
            {"x": 1950.0, "onda": ["cuspidor", "corredor", "andarilho", "cuspidor", "corredor", "andarilho"]},
            {"x": 2880.0, "onda": ["corredor", "cuspidor", "corredor", "cuspidor", "andarilho", "corredor"]},
        ],
        "boss": {
            "id": "ciborgue",
            "nome": "LORDE ZUMBI CIBORGUE",
            "titulo": "General Cibernetico  [Nivel 4]",
            "hp": 700,
            "sprite": "imagens/boss_ciborgue.png",
            "altura": 162,
            "velocidade": 202.0,
            "cor": (190, 90, 255),
        },
    },
    {
        "numero": 5,
        "capitulo": "CAPITULO FINAL: O COLAPSO DO REATOR",
        "nome": "REATOR OMEGA",
        "subtitulo": "Batalha final contra o IMPERADOR OMEGA!",
        "historia": [
            "O momento decisivo! No nucleo do Reator Omega desperta o Projeto Genese:",
            "o IMPERADOR OMEGA — a mente suprema da praga. Destrua-o antes do colapso!",
        ],
        "fala_boss": "IMPERADOR OMEGA: 'EU SOU O NOVO MUNDO! AJOELHEM-SE PERANTE O FIM!'",
        "fundo": "imagens/fase5_reator.png",
        "comprimento": 4100.0,
        "tempo_limite": 125.0,
        "cor_tema": (205, 85, 255),
        "neblina": (125, 30, 195, 20),
        "tipos_zumbi": ["corredor", "cuspidor", "andarilho"],
        "tipos_obstaculo": ["espinhos", "barril", "poca_acida", "barricada", "carro", "espinhos"],
        "emboscadas": [
            {"x": 980.0, "onda": ["corredor", "cuspidor", "corredor", "cuspidor", "andarilho", "corredor"]},
            {"x": 2080.0, "onda": ["cuspidor", "corredor", "cuspidor", "corredor", "corredor", "cuspidor"]},
            {"x": 3080.0, "onda": ["corredor", "cuspidor", "corredor", "cuspidor", "corredor", "andarilho"]},
        ],
        "boss": {
            "id": "imperador",
            "nome": "IMPERADOR OMEGA",
            "titulo": "Tita Bio-Mecanico Supremo  [FINAL]",
            "hp": 900,
            "sprite": "imagens/boss_imperador.png",
            "altura": 182,
            "velocidade": 218.0,
            "cor": (255, 190, 55),
        },
    },
]


def _carregar_imagem_escalada(caminho, altura_alvo, fallback_cor=(120, 120, 120)):
    if os.path.exists(caminho):
        try:
            img = pygame.image.load(caminho).convert_alpha()
            rect = img.get_bounding_rect(min_alpha=15)
            if rect.width and rect.height:
                img = img.subsurface(rect).copy()
            larg = max(1, round(img.get_width() * altura_alvo / img.get_height()))
            return pygame.transform.smoothscale(img, (larg, altura_alvo))
        except Exception:
            pass
    surf = pygame.Surface((int(altura_alvo * 0.65), altura_alvo), pygame.SRCALPHA)
    pygame.draw.rect(surf, fallback_cor, surf.get_rect(), border_radius=12)
    pygame.draw.rect(surf, PRETO, surf.get_rect(), 3, border_radius=12)
    return surf


def _criar_flash_branco(surface):
    flash = surface.copy()
    flash.fill((255, 255, 255, 0), special_flags=pygame.BLEND_RGBA_MAX)
    return flash


def _desenhar_sombra(screen, cx, z, raio_x, y_alt=0.0):
    fator = max(0.45, 1.0 - y_alt / 260.0)
    rx = max(12, int(raio_x * fator))
    ry = max(5, int(rx * 0.28))
    surf = pygame.Surface((rx * 2, ry * 2), pygame.SRCALPHA)
    pygame.draw.ellipse(surf, (0, 0, 0, int(115 * fator)), (0, 0, rx * 2, ry * 2))
    screen.blit(surf, (int(cx - rx), int(z - ry)))


class CacheRecursos:
    """Carrega e armazena todos os sprites (3 herois, zumbis, chefes, fundos e Cadillac)."""

    def __init__(self):
        self.herois = {}  # id -> {"run_dir", "run_esq", "poses_dir", "poses_esq", "retrato"}
        self.zumbis_dir = {}
        self.zumbis_esq = {}
        self.zumbis_flash_dir = {}
        self.zumbis_flash_esq = {}
        self.bosses_dir = {}
        self.bosses_esq = {}
        self.bosses_flash_dir = {}
        self.bosses_flash_esq = {}
        self.fundos = {}
        self.fundos_flip = {}
        self.cadillac = None
        self.cadillac_esq = None
        self.motoqueiro_dir = None
        self.motoqueiro_esq = None
        self.motoqueiro_flash_dir = None
        self.motoqueiro_flash_esq = None
        self._carregar()

    def _recortar_retrato(self, sprite):
        w, h = sprite.get_size()
        rect = pygame.Rect(int(w * 0.25), 0, int(w * 0.68), int(h * 0.54))
        rect.clamp_ip(sprite.get_rect())
        return pygame.transform.smoothscale(sprite.subsurface(rect).copy(), (48, 48))

    def _carregar_leo(self):
        altura_heroi = 108
        run_dir, run_esq = [], []
        if os.path.exists("imagens/corredor_sprites.png"):
            folha = pygame.image.load("imagens/corredor_sprites.png").convert_alpha()
            lw = folha.get_width() // 3
            for i in range(3):
                sub = folha.subsurface(pygame.Rect(i * lw, 0, lw, folha.get_height())).copy()
                r = sub.get_bounding_rect(min_alpha=15)
                if r.width and r.height:
                    sub = sub.subsurface(r).copy()
                w = max(1, round(sub.get_width() * altura_heroi / sub.get_height()))
                s = pygame.transform.smoothscale(sub, (w, altura_heroi))
                run_dir.append(s)
                run_esq.append(pygame.transform.flip(s, True, False))
        else:
            s = _carregar_imagem_escalada("", altura_heroi, AZUL)
            run_dir = [s, s, s]
            run_esq = [s, s, s]

        poses_dir, poses_esq = {}, {}
        if os.path.exists("imagens/corredor_acoes.png"):
            folha = pygame.image.load("imagens/corredor_acoes.png").convert_alpha()
            lw = folha.get_width() // 3
            for i, nome in enumerate(("abaixar", "chute", "poder")):
                sub = folha.subsurface(pygame.Rect(i * lw, 0, lw, folha.get_height())).copy()
                r = sub.get_bounding_rect(min_alpha=15)
                if r.width and r.height:
                    sub = sub.subsurface(r).copy()
                alt = 86 if nome == "abaixar" else (112 if nome == "chute" else 110)
                w = max(1, round(sub.get_width() * alt / sub.get_height()))
                s = pygame.transform.smoothscale(sub, (w, alt))
                poses_dir[nome] = s
                poses_esq[nome] = pygame.transform.flip(s, True, False)
        else:
            for nome in ("abaixar", "chute", "poder"):
                poses_dir[nome] = run_dir[0]
                poses_esq[nome] = run_esq[0]

        self.herois["leo"] = {
            "run_dir": run_dir,
            "run_esq": run_esq,
            "poses_dir": poses_dir,
            "poses_esq": poses_esq,
            "retrato": self._recortar_retrato(run_dir[0]),
        }

    def _carregar_heroi_novo(self, hid, prefixo, alt_base, cor_fb):
        run = _carregar_imagem_escalada(f"imagens/{prefixo}_run.png", alt_base, cor_fb)
        chute = _carregar_imagem_escalada(f"imagens/{prefixo}_chute.png", int(alt_base * 1.04), cor_fb)
        poder = _carregar_imagem_escalada(f"imagens/{prefixo}_poder.png", int(alt_base * 1.02), cor_fb)
        # Cria pose de esquiva abaixada compacta + 3 quadros dinamicos de corrida a partir do sprite
        abaixar = pygame.transform.smoothscale(run, (int(run.get_width() * 1.06), int(run.get_height() * 0.78)))
        run_f1 = pygame.transform.rotate(run, -4)
        run_f2 = pygame.transform.rotate(run, 4)

        run_dir = [run, run_f1, run_f2]
        run_esq = [pygame.transform.flip(s, True, False) for s in run_dir]
        poses_dir = {"abaixar": abaixar, "chute": chute, "poder": poder}
        poses_esq = {k: pygame.transform.flip(v, True, False) for k, v in poses_dir.items()}

        self.herois[hid] = {
            "run_dir": run_dir,
            "run_esq": run_esq,
            "poses_dir": poses_dir,
            "poses_esq": poses_esq,
            "retrato": self._recortar_retrato(run),
        }

    def _carregar(self):
        self._carregar_leo()
        self._carregar_heroi_novo("kira", "kira", 104, (245, 72, 92))
        self._carregar_heroi_novo("brutus", "brutus", 122, (255, 138, 38))

        # Zumbis
        specs_zumbi = {
            "andarilho": ("imagens/zumbi_andarilho.png", 104, (90, 155, 85)),
            "corredor": ("imagens/zumbi_corredor.png", 100, (195, 65, 65)),
            "cuspidor": ("imagens/zumbi_cuspidor.png", 106, (215, 200, 50)),
        }
        for tipo, (caminho, alt, cor_fb) in specs_zumbi.items():
            s_dir = _carregar_imagem_escalada(caminho, alt, cor_fb)
            s_esq = pygame.transform.flip(s_dir, True, False)
            self.zumbis_dir[tipo] = s_dir
            self.zumbis_esq[tipo] = s_esq
            self.zumbis_flash_dir[tipo] = _criar_flash_branco(s_dir)
            self.zumbis_flash_esq[tipo] = _criar_flash_branco(s_esq)

        # Bosses e Fundos
        for cfg in FASES_CONFIG:
            b = cfg["boss"]
            s_dir = _carregar_imagem_escalada(b["sprite"], b["altura"], b["cor"])
            s_esq = pygame.transform.flip(s_dir, True, False)
            self.bosses_dir[b["id"]] = s_dir
            self.bosses_esq[b["id"]] = s_esq
            self.bosses_flash_dir[b["id"]] = _criar_flash_branco(s_dir)
            self.bosses_flash_esq[b["id"]] = _criar_flash_branco(s_esq)

            caminho_bg = cfg["fundo"]
            if os.path.exists(caminho_bg):
                bg = pygame.image.load(caminho_bg).convert()
                bg_esc = pygame.transform.smoothscale(bg, (LARG_TELA, ALT_TELA))
            else:
                bg_esc = pygame.Surface((LARG_TELA, ALT_TELA))
                bg_esc.fill((45, 38, 52))
            self.fundos[cfg["numero"]] = bg_esc
            self.fundos_flip[cfg["numero"]] = pygame.transform.flip(bg_esc, True, False)

        self.cadillac = _carregar_imagem_escalada("imagens/cadillac_turbo.png", 122, (40, 210, 200))
        self.cadillac_esq = pygame.transform.flip(self.cadillac, True, False)

        self.motoqueiro_dir = _carregar_imagem_escalada("imagens/motoqueiro_vilao.png", 118, (180, 45, 45))
        self.motoqueiro_esq = pygame.transform.flip(self.motoqueiro_dir, True, False)
        self.motoqueiro_flash_dir = _criar_flash_branco(self.motoqueiro_dir)
        self.motoqueiro_flash_esq = _criar_flash_branco(self.motoqueiro_esq)


class Particula:
    def __init__(self, x, y, vx, vy, cor, raio=5, vida=0.38, gravidade=420.0):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.cor = cor
        self.raio = raio
        self.vida = vida
        self.vida_max = vida
        self.gravidade = gravidade

    def update(self, dt):
        self.vida -= dt
        self.vy += self.gravidade * dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        return self.vida > 0

    def draw(self, screen, cam_x):
        alpha = max(0, min(255, int(255 * (self.vida / self.vida_max))))
        r = max(1, int(self.raio * (0.4 + 0.6 * self.vida / self.vida_max)))
        sx = int(self.x - cam_x)
        sy = int(self.y)
        if -30 <= sx <= LARG_TELA + 30:
            surf = pygame.Surface((r * 2 + 2, r * 2 + 2), pygame.SRCALPHA)
            pygame.draw.circle(surf, (*self.cor, alpha), (r + 1, r + 1), r)
            screen.blit(surf, (sx - r - 1, sy - r - 1))


class TextoFlutuante:
    def __init__(self, x, y, texto, cor=AMARELO, tamanho=26, vida=0.75):
        self.x = x
        self.y = y
        self.texto = texto
        self.cor = cor
        self.tamanho = tamanho
        self.vida = vida
        self.vida_max = vida

    def update(self, dt):
        self.vida -= dt
        self.y -= 58.0 * dt
        return self.vida > 0

    def draw(self, screen, cam_x, fontes_cache):
        fonte = fontes_cache.get(self.tamanho)
        if fonte is None:
            fonte = pygame.font.Font(None, self.tamanho)
            fontes_cache[self.tamanho] = fonte
        sx = int(self.x - cam_x)
        sy = int(self.y)
        sombra = fonte.render(self.texto, True, PRETO)
        frente = fonte.render(self.texto, True, self.cor)
        alpha = max(0, min(255, int(255 * min(1.0, self.vida / (self.vida_max * 0.45)))))
        sombra.set_alpha(alpha)
        frente.set_alpha(alpha)
        rect = frente.get_rect(center=(sx, sy))
        screen.blit(sombra, (rect.x + 2, rect.y + 2))
        screen.blit(frente, rect)


class ItemColetavel:
    def __init__(self, x, z, tipo):
        self.x = x
        self.z = max(Z_MIN + 12, min(Z_MAX - 10, z))
        self.y = 18.0
        self.vy = 220.0
        self.tipo = tipo
        self.tempo = 0.0
        self.vida_restante = 14.0

    def update(self, dt):
        self.tempo += dt
        self.vida_restante -= dt
        if self.y > 0 or self.vy > 0:
            self.vy -= 920.0 * dt
            self.y += self.vy * dt
            if self.y <= 0:
                self.y = 0.0
                self.vy = -self.vy * 0.35 if abs(self.vy) > 90 else 0.0
        return self.vida_restante > 0

    def draw(self, screen, cam_x):
        if self.vida_restante < 3.0 and int(self.tempo * 12) % 2 == 0:
            return
        sx = int(self.x - cam_x)
        if sx < -60 or sx > LARG_TELA + 60:
            return
        flutua = math.sin(self.tempo * 6.5) * 4.0 if self.y <= 1 else 0.0
        sy = int(self.z - self.y - 18 + flutua)
        _desenhar_sombra(screen, sx, self.z, 18, self.y)

        cores = {
            "vida": (255, 160, 65),
            "energia": (55, 195, 255),
            "tempo": (255, 235, 70),
            "cadillac": (60, 245, 225),
        }
        cor = cores.get(self.tipo, AMARELO)
        halo = pygame.Surface((48, 48), pygame.SRCALPHA)
        pygame.draw.circle(halo, (*cor, 65), (24, 24), 22)
        screen.blit(halo, (sx - 24, sy - 24))

        if self.tipo == "vida":
            pygame.draw.ellipse(screen, (215, 118, 42), (sx - 15, sy - 11, 24, 18))
            pygame.draw.ellipse(screen, PRETO, (sx - 15, sy - 11, 24, 18), 2)
            pygame.draw.rect(screen, (245, 240, 225), (sx + 6, sy - 4, 11, 6), border_radius=2)
            pygame.draw.circle(screen, (245, 240, 225), (sx + 16, sy - 4), 4)
            pygame.draw.circle(screen, (245, 240, 225), (sx + 16, sy + 2), 4)
            pygame.draw.ellipse(screen, (255, 185, 95), (sx - 10, sy - 8, 10, 6))
        elif self.tipo == "energia":
            pygame.draw.rect(screen, (30, 120, 230), (sx - 11, sy - 14, 22, 26), border_radius=5)
            pygame.draw.rect(screen, CIANO, (sx - 7, sy - 9, 14, 16), border_radius=3)
            pygame.draw.rect(screen, PRETO, (sx - 11, sy - 14, 22, 26), 2, border_radius=5)
            pygame.draw.rect(screen, (210, 225, 240), (sx - 5, sy - 18, 10, 5), border_radius=2)
        elif self.tipo == "tempo":
            pygame.draw.circle(screen, AMARELO, (sx, sy), 14)
            pygame.draw.circle(screen, BRANCO, (sx, sy), 10)
            pygame.draw.circle(screen, PRETO, (sx, sy), 14, 2)
            pygame.draw.line(screen, PRETO, (sx, sy), (sx, sy - 7), 2)
            pygame.draw.line(screen, VERMELHO, (sx, sy), (sx + 6, sy + 2), 2)
            pygame.draw.rect(screen, LARANJA, (sx - 4, sy - 18, 8, 4))
        elif self.tipo == "cadillac":
            pts = [(sx, sy - 16), (sx + 14, sy), (sx, sy + 16), (sx - 14, sy)]
            pygame.draw.polygon(screen, (55, 235, 220), pts)
            pygame.draw.polygon(screen, PRETO, pts, 2)
            pygame.draw.circle(screen, AMARELO, (sx, sy), 5)


class ObstaculoRua:
    def __init__(self, x, z, tipo):
        self.x = x
        self.z = max(Z_MIN + 14, min(Z_MAX - 10, z))
        self.y = 0.0
        self.tipo = tipo
        self.tempo = random.uniform(0.0, 5.0)
        self.ativo = True
        self.flash_timer = 0.0

        if tipo == "barril":
            self.larg, self.alt, self.prof, self.hp = 46, 56, 28, 30
            self.destrutivel, self.explosivo, self.dano_contato = True, random.random() < 0.45, 0
        elif tipo == "barricada":
            self.larg, self.alt, self.prof, self.hp = 76, 44, 30, 45
            self.destrutivel, self.explosivo, self.dano_contato = True, False, 12
        elif tipo == "carro":
            self.larg, self.alt, self.prof, self.hp = 148, 62, 34, 999
            self.destrutivel, self.explosivo, self.dano_contato = False, False, 14
        elif tipo == "poca_acida":
            self.larg, self.alt, self.prof, self.hp = 92, 18, 28, 999
            self.destrutivel, self.explosivo, self.dano_contato = False, False, 14
        else:
            self.larg, self.alt, self.prof, self.hp = 72, 26, 26, 999
            self.destrutivel, self.explosivo, self.dano_contato = False, False, 16

    def update(self, dt):
        self.tempo += dt
        if self.flash_timer > 0:
            self.flash_timer = max(0.0, self.flash_timer - dt)

    def draw(self, screen, cam_x):
        sx = int(self.x - cam_x)
        if sx < -180 or sx > LARG_TELA + 180:
            return
        z = int(self.z)
        flashing = self.flash_timer > 0

        if self.tipo == "barril":
            _desenhar_sombra(screen, sx, z, 26)
            cor_corpo = BRANCO if flashing else ((215, 55, 42) if self.explosivo else (215, 145, 38))
            cor_faixa = (255, 225, 65) if self.explosivo else (80, 90, 105)
            rect = pygame.Rect(sx - 21, z - 56, 42, 54)
            pygame.draw.rect(screen, cor_corpo, rect, border_radius=8)
            pygame.draw.rect(screen, cor_faixa, (sx - 21, z - 38, 42, 14))
            pygame.draw.ellipse(screen, (90, 95, 105), (sx - 20, z - 60, 40, 10))
            pygame.draw.rect(screen, PRETO, rect, 3, border_radius=8)
            pygame.draw.ellipse(screen, PRETO, (sx - 20, z - 60, 40, 10), 2)
            if self.explosivo:
                pygame.draw.polygon(screen, VERMELHO, [(sx, z - 36), (sx + 7, z - 26), (sx - 7, z - 26)])
        elif self.tipo == "barricada":
            _desenhar_sombra(screen, sx, z, 40)
            pygame.draw.line(screen, (70, 74, 82), (sx - 30, z), (sx - 24, z - 44), 6)
            pygame.draw.line(screen, (70, 74, 82), (sx + 30, z), (sx + 24, z - 44), 6)
            prancha = pygame.Rect(sx - 38, z - 42, 76, 24)
            pygame.draw.rect(screen, BRANCO if flashing else (240, 140, 28), prancha, border_radius=4)
            for ox in (-24, 0, 24):
                pygame.draw.polygon(
                    screen,
                    (25, 25, 30),
                    [(sx + ox - 8, z - 18), (sx + ox, z - 42), (sx + ox + 10, z - 42), (sx + ox + 2, z - 18)],
                )
            pygame.draw.rect(screen, PRETO, prancha, 3, border_radius=4)
            cor_luz = (255, 65, 50) if int(self.tempo * 5) % 2 == 0 else (120, 35, 30)
            pygame.draw.circle(screen, cor_luz, (sx, z - 47), 6)
            pygame.draw.circle(screen, PRETO, (sx, z - 47), 6, 2)
        elif self.tipo == "carro":
            _desenhar_sombra(screen, sx, z, 74)
            corpo = pygame.Rect(sx - 72, z - 44, 144, 34)
            teto = pygame.Rect(sx - 44, z - 66, 84, 28)
            pygame.draw.rect(screen, (112, 54, 48), corpo, border_radius=10)
            pygame.draw.rect(screen, (148, 74, 58), (sx - 68, z - 41, 136, 12), border_radius=6)
            pygame.draw.rect(screen, (132, 66, 54), teto, border_radius=9)
            pygame.draw.rect(screen, (68, 96, 112), (sx - 36, z - 60, 30, 17), border_radius=4)
            pygame.draw.rect(screen, (68, 96, 112), (sx + 2, z - 60, 30, 17), border_radius=4)
            pygame.draw.line(screen, (205, 225, 235), (sx - 28, z - 58), (sx - 16, z - 46), 2)
            pygame.draw.line(screen, (205, 225, 235), (sx + 10, z - 57), (sx + 22, z - 47), 2)
            pygame.draw.rect(screen, (165, 172, 182), (sx - 76, z - 24, 12, 10), border_radius=3)
            pygame.draw.rect(screen, (165, 172, 182), (sx + 64, z - 24, 12, 10), border_radius=3)
            pygame.draw.rect(screen, PRETO, corpo, 3, border_radius=10)
            pygame.draw.rect(screen, PRETO, teto, 3, border_radius=9)
            for wx in (sx - 44, sx + 44):
                pygame.draw.circle(screen, (25, 27, 32), (wx, z - 8), 14)
                pygame.draw.circle(screen, (150, 155, 165), (wx, z - 8), 6)
                pygame.draw.circle(screen, PRETO, (wx, z - 8), 14, 2)
            chama = 8 + int(abs(math.sin(self.tempo * 12)) * 8)
            pygame.draw.polygon(screen, LARANJA, [(sx - 56, z - 44), (sx - 48, z - 52 - chama), (sx - 40, z - 44)])
            pygame.draw.polygon(screen, AMARELO, [(sx - 52, z - 44), (sx - 48, z - 44 - chama), (sx - 44, z - 44)])
        elif self.tipo == "poca_acida":
            surf = pygame.Surface((112, 34), pygame.SRCALPHA)
            pygame.draw.ellipse(surf, (40, 155, 30, 210), (4, 6, 104, 24))
            pygame.draw.ellipse(surf, (135, 255, 65, 225), (14, 10, 84, 16))
            pygame.draw.ellipse(surf, (20, 60, 20, 240), (4, 6, 104, 24), 2)
            screen.blit(surf, (sx - 56, z - 16))
            for b in range(3):
                fase = (self.tempo * 2.2 + b * 0.37) % 1.0
                pygame.draw.circle(screen, VERDE_ACIDO, (sx - 28 + b * 28, z - 4 - int(fase * 18)), max(2, int(5 * (1 - fase))))
        else:
            _desenhar_sombra(screen, sx, z, 36)
            pygame.draw.rect(screen, (55, 58, 66), (sx - 36, z - 8, 72, 10), border_radius=3)
            for ox in (-28, -14, 0, 14, 28):
                pts = [(sx + ox - 7, z - 6), (sx + ox, z - 28), (sx + ox + 7, z - 6)]
                pygame.draw.polygon(screen, (195, 202, 215), pts)
                pygame.draw.polygon(screen, PRETO, pts, 2)


class Projetil:
    """Projeteis 2.5D: poder azul (Leo), raio duplo (Kira), meteoro de fogo (Brutus), acido e plasma."""

    def __init__(self, x, z, y, vx, vz, dano, origem, tipo="poder", dono=None, raio_explosao=115.0):
        self.x = x
        self.z = z
        self.y = y
        self.vx = vx
        self.vz = vz
        self.dano = dano
        self.origem = origem
        self.tipo = tipo  # poder, raio, fogo, acido, frasco, plasma
        self.dono = dono
        self.raio_explosao = raio_explosao
        self.tempo = 0.0
        self.ativo = True
        self.vy = 230.0 if tipo == "frasco" else 0.0
        self.raio = 28 if tipo == "fogo" else (22 if tipo == "poder" else (18 if tipo in ("raio", "plasma") else 14))

    def update(self, dt):
        self.tempo += dt
        self.x += self.vx * dt
        self.z = max(Z_MIN, min(Z_MAX, self.z + self.vz * dt))
        if self.tipo == "frasco":
            self.vy -= 620.0 * dt
            self.y += self.vy * dt
            if self.y <= 0:
                self.y = 0
                self.ativo = False
                return "explodir_acido"
        if self.tempo > 2.4:
            self.ativo = False
        return None

    def draw(self, screen, cam_x):
        sx = int(self.x - cam_x)
        if sx < -80 or sx > LARG_TELA + 80:
            return
        sy = int(self.z - self.y - 46)
        _desenhar_sombra(screen, sx, self.z, self.raio * 0.85, self.y + 30)
        direc = 1 if self.vx >= 0 else -1

        if self.tipo == "poder":
            pulso = int(abs(math.sin(self.tempo * 24)) * 6)
            for i in range(1, 5):
                r = max(4, 18 - i * 3)
                surf = pygame.Surface((r * 2 + 4, r * 2 + 4), pygame.SRCALPHA)
                pygame.draw.circle(surf, (45, 195, 255, max(30, 170 - i * 35)), (r + 2, r + 2), r)
                screen.blit(surf, (sx - direc * i * 14 - r - 2, sy - r - 2))
            pygame.draw.circle(screen, (35, 160, 255), (sx, sy), 21 + pulso)
            pygame.draw.circle(screen, CIANO, (sx, sy), 14 + pulso // 2)
            pygame.draw.circle(screen, BRANCO, (sx, sy), 8)
            pygame.draw.circle(screen, PRETO, (sx, sy), 21 + pulso, 2)
        elif self.tipo == "raio":
            # Lamina eletrica dourada/ciano de Kira
            pts = [
                (sx + direc * 26, sy),
                (sx + direc * 4, sy - 11),
                (sx - direc * 24, sy - 5),
                (sx - direc * 12, sy),
                (sx - direc * 24, sy + 5),
                (sx + direc * 4, sy + 11),
            ]
            pygame.draw.polygon(screen, AMARELO, pts)
            pygame.draw.polygon(screen, CIANO, pts, 3)
            pygame.draw.circle(screen, BRANCO, (sx + direc * 8, sy), 6)
        elif self.tipo == "fogo":
            # Meteoro de fogo gigante de Brutus
            pulso = int(abs(math.sin(self.tempo * 22)) * 7)
            for i in range(1, 5):
                r = max(6, 24 - i * 4)
                surf = pygame.Surface((r * 2 + 4, r * 2 + 4), pygame.SRCALPHA)
                pygame.draw.circle(surf, (255, 95, 25, max(40, 185 - i * 35)), (r + 2, r + 2), r)
                screen.blit(surf, (sx - direc * i * 16 - r - 2, sy - r - 2))
            pygame.draw.circle(screen, (235, 58, 22), (sx, sy), 27 + pulso)
            pygame.draw.circle(screen, LARANJA, (sx, sy), 19 + pulso // 2)
            pygame.draw.circle(screen, AMARELO, (sx, sy), 11)
            pygame.draw.circle(screen, PRETO, (sx, sy), 27 + pulso, 2)
        elif self.tipo in ("acido", "frasco"):
            r = 14 if self.tipo == "frasco" else 11
            pygame.draw.circle(screen, (55, 195, 45), (sx, sy), r + 3)
            pygame.draw.circle(screen, VERDE_ACIDO, (sx, sy), r)
            pygame.draw.circle(screen, (230, 255, 195), (sx - 3, sy - 3), 4)
            pygame.draw.circle(screen, PRETO, (sx, sy), r + 3, 2)
        else:
            pulso = int(abs(math.sin(self.tempo * 26)) * 5)
            pygame.draw.circle(screen, (145, 40, 245), (sx, sy), 16 + pulso)
            pygame.draw.circle(screen, (255, 120, 255), (sx, sy), 9)
            pygame.draw.circle(screen, BRANCO, (sx, sy), 4)
            pygame.draw.circle(screen, PRETO, (sx, sy), 16 + pulso, 2)


class BombaMotoqueiro:
    """Bomba lancada pelo Vilao Motoqueiro: quica no asfalto, pisca alerta e explode!"""

    def __init__(self, x, z, vx, vz):
        self.x = x
        self.z = max(Z_MIN + 10, min(Z_MAX - 10, z))
        self.y = 58.0
        self.vx = vx
        self.vz = vz
        self.vy = 180.0
        self.pavio = 1.25
        self.tempo = 0.0
        self.ativo = True
        self.dano = 20
        self.raio_explosao = 96.0

    def update(self, dt):
        self.tempo += dt
        self.pavio -= dt
        self.x += self.vx * dt
        self.z = max(Z_MIN + 8, min(Z_MAX - 8, self.z + self.vz * dt))
        if self.y > 0 or self.vy > 0:
            self.vy -= 760.0 * dt
            self.y += self.vy * dt
            if self.y <= 0:
                self.y = 0.0
                if abs(self.vy) > 95:
                    self.vy = -self.vy * 0.38
                    self.vx *= 0.55
                    self.vz *= 0.55
                else:
                    self.vy = 0.0
                    self.vx *= 0.2
                    self.vz *= 0.2
        else:
            self.vx *= max(0.0, 1.0 - dt * 6.0)
            self.vz *= max(0.0, 1.0 - dt * 6.0)

        if self.pavio <= 0:
            self.ativo = False
            return "explodir"
        return None

    def draw(self, screen, cam_x):
        sx = int(self.x - cam_x)
        if sx < -80 or sx > LARG_TELA + 80:
            return
        sy = int(self.z - self.y - 16)
        _desenhar_sombra(screen, sx, self.z, 16, self.y)

        # Anel vermelho de alerta no chao antes de explodir
        urgente = self.pavio < 0.55
        if urgente or int(self.tempo * 8) % 2 == 0:
            rx = int(self.raio_explosao * 0.72)
            ry = max(8, int(rx * 0.28))
            surf = pygame.Surface((rx * 2 + 6, ry * 2 + 6), pygame.SRCALPHA)
            alpha = 185 if urgente else 95
            pygame.draw.ellipse(surf, (255, 45, 45, alpha), (3, 3, rx * 2, ry * 2), 3)
            screen.blit(surf, (sx - rx - 3, int(self.z - ry - 3)))

        # Corpo da bomba piscando quando prestes a detonar
        cor_bomba = (255, 65, 50) if (urgente and int(self.tempo * 20) % 2 == 0) else (32, 34, 42)
        pygame.draw.circle(screen, cor_bomba, (sx, sy), 14)
        pygame.draw.circle(screen, (95, 100, 118), (sx - 4, sy - 5), 4)
        pygame.draw.circle(screen, PRETO, (sx, sy), 14, 2)
        # Pavio e faisca
        pygame.draw.line(screen, (185, 155, 105), (sx + 4, sy - 12), (sx + 11, sy - 22), 3)
        cor_f = AMARELO if int(self.tempo * 24) % 2 == 0 else LARANJA
        pygame.draw.circle(screen, cor_f, (sx + 12, sy - 23), 5)


class MotoqueiroVilao:
    """Vilao Motoqueiro Zumbi: cruza a rua soltando bombas e perde sangue a cada batida ate explodir!"""

    def __init__(self, x, z, direcao=-1, fase_num=1, dif_cfg=None):
        self.x = x
        self.z = max(Z_MIN + 14, min(Z_MAX - 12, z))
        self.y = 0.0
        self.vx = 0.0
        self.vy = 0.0
        self.direcao = direcao
        self.tempo = random.uniform(0.0, 5.0)
        self.ativo = True
        self.morto = False
        self.morte_timer = 0.0
        self.hit_flash = 0.0
        self.stun_timer = 0.0
        self.nome = "Motoqueiro Bomba"
        hp_m = dif_cfg["hp_mult"] if dif_cfg else 1.0
        vel_m = dif_cfg["vel_mult"] if dif_cfg else 1.0
        dano_m = dif_cfg["dano_mult"] if dif_cfg else 1.0
        self.hp_max = int((120 + (fase_num - 1) * 24) * hp_m)
        self.hp = self.hp_max
        self.velocidade = (260.0 + (fase_num - 1) * 20.0) * vel_m
        self.dano_moto = max(10, int(16 * dano_m))
        self.pontos = 450
        self.bomba_cooldown = random.uniform(1.1, 1.9)
        self.contato_cooldown = 0.0
        self.alvo_z = self.z

    def levar_dano(self, dano, empurrao_x, empurrao_y=0.0):
        if self.morto:
            return False
        self.hp = max(0, self.hp - dano)
        self.hit_flash = 0.16
        self.stun_timer = 0.18
        self.vx = empurrao_x * 0.65
        if empurrao_y > 140:
            self.vy = min(220.0, empurrao_y * 0.65)
        if self.hp <= 0:
            self.hp = 0
            self.morto = True
            self.morte_timer = 0.75
            self.vy = 290.0
            self.vx = empurrao_x * 0.85
            return True
        return False

    def update(self, dt, jogadores_vivos, bombas, cam_min_x, cam_max_x):
        self.tempo += dt
        if self.hit_flash > 0:
            self.hit_flash = max(0.0, self.hit_flash - dt)
        if self.contato_cooldown > 0:
            self.contato_cooldown = max(0.0, self.contato_cooldown - dt)

        if self.y > 0 or self.vy > 0:
            self.vy -= 920.0 * dt
            self.y += self.vy * dt
            self.x += self.vx * dt
            if self.y <= 0:
                self.y = 0.0
                self.vy = 0.0
                self.vx *= 0.3
        elif abs(self.vx) > 6.0:
            self.x += self.vx * dt
            self.vx *= max(0.0, 1.0 - dt * 6.5)

        if self.morto:
            self.morte_timer -= dt
            if self.morte_timer <= 0:
                self.ativo = False
            return None

        if self.stun_timer > 0:
            self.stun_timer = max(0.0, self.stun_timer - dt)
            return None

        if not jogadores_vivos:
            return None

        # Patrulha veloz ida-e-volta pela tela para provocar combates e soltar bombas!
        self.x += self.direcao * self.velocidade * dt
        if self.x < cam_min_x + 70:
            self.direcao = 1
            self.alvo_z = random.uniform(Z_MIN + 22, Z_MAX - 18)
        elif self.x > cam_max_x - 70:
            self.direcao = -1
            self.alvo_z = random.uniform(Z_MIN + 22, Z_MAX - 18)

        alvo = min(jogadores_vivos, key=lambda j: abs(j.x - self.x))
        # Oscila suavemente em Z aproximando da faixa do jogador
        dz_alvo = (alvo.z if abs(alvo.x - self.x) < 420 else self.alvo_z) - self.z
        if abs(dz_alvo) > 10:
            self.z += math.copysign(min(abs(dz_alvo), 125.0 * dt), dz_alvo)
        self.z = max(Z_MIN + 14, min(Z_MAX - 12, self.z))

        # Solta bomba!
        self.bomba_cooldown -= dt
        if self.bomba_cooldown <= 0 and cam_min_x + 30 <= self.x <= cam_max_x - 30:
            self.bomba_cooldown = random.uniform(1.85, 2.75)
            dx_jog = alvo.x - self.x
            vx_bomba = max(-240.0, min(240.0, dx_jog * 0.65))
            vz_bomba = max(-90.0, min(90.0, (alvo.z - self.z) * 0.7))
            bombas.append(BombaMotoqueiro(self.x - self.direcao * 24, self.z, vx_bomba, vz_bomba))
            return ("soltou_bomba", self.x, self.z)

        # Atropelamento no jogador a pe
        if self.contato_cooldown <= 0:
            for j in jogadores_vivos:
                if not j.no_carro and abs(j.x - self.x) < 74 and abs(j.z - self.z) < 32 and j.y < 42:
                    self.contato_cooldown = 1.0
                    return ("atropelou", j, self.dano_moto, self.direcao)
        return None

    def draw(self, screen, cam_x, recursos):
        sx = int(self.x - cam_x)
        if sx < -200 or sx > LARG_TELA + 200:
            return
        if self.morto and int(self.morte_timer * 18) % 2 == 0:
            return

        if self.hit_flash > 0:
            sprite = recursos.motoqueiro_flash_dir if self.direcao > 0 else recursos.motoqueiro_flash_esq
        else:
            sprite = recursos.motoqueiro_dir if self.direcao > 0 else recursos.motoqueiro_esq

        bob = int(math.sin(self.tempo * 28.0) * 2.5)
        ang = (-4.0 * self.direcao) if not self.morto else (55.0 * (-self.direcao))
        desenho = pygame.transform.rotate(sprite, ang)
        _desenhar_sombra(screen, sx, self.z, 62, self.y)
        rect = desenho.get_rect(midbottom=(sx, int(self.z - self.y + 6 + bob)))
        screen.blit(desenho, rect)

        # Fumaca do escapamento (e faiscas de avaria quando sangue < 50%)
        esc_x = sx - self.direcao * 56
        esc_y = int(self.z - self.y - 22)
        pygame.draw.circle(screen, (95, 95, 105), (esc_x, esc_y), 6)
        if not self.morto and self.hp < self.hp_max * 0.5:
            pygame.draw.circle(screen, LARANJA if int(self.tempo * 16) % 2 == 0 else AMARELO, (sx + self.direcao * 22, esc_y - 16), 7)

        # Barra de SANGUE sempre visivel acima do motoqueiro!
        if not self.morto:
            bw, bh = 84, 10
            bx, by = sx - bw // 2, rect.top - 16
            pygame.draw.rect(screen, PRETO, (bx - 2, by - 2, bw + 4, bh + 4), border_radius=4)
            ratio = max(0.0, self.hp / self.hp_max)
            cor_hp = (235, 38, 45) if ratio > 0.35 else (255, 120, 30)
            pygame.draw.rect(screen, (55, 14, 18), (bx, by, bw, bh), border_radius=3)
            pygame.draw.rect(screen, cor_hp, (bx, by, int(bw * ratio), bh), border_radius=3)
            pygame.draw.rect(screen, BRANCO, (bx, by, bw, bh), 1, border_radius=3)


class CadillacEspecial:
    def __init__(self, cam_x, z_inicial, dono=None):
        self.x = cam_x - 220.0
        self.z = max(Z_MIN + 40, min(Z_MAX - 25, z_inicial))
        self.y = 0.0
        self.dono = dono
        self.velocidade = 980.0
        self.tempo = 0.0
        self.ativo = True
        self.atingidos = set()

    def update(self, dt, cam_x):
        self.tempo += dt
        self.x += self.velocidade * dt
        if self.x - cam_x > LARG_TELA + 360:
            self.ativo = False

    def draw(self, screen, cam_x, recursos):
        sx = int(self.x - cam_x)
        sprite = recursos.cadillac
        bob = int(math.sin(self.tempo * 36) * 2.5)
        _desenhar_sombra(screen, sx, self.z, sprite.get_width() * 0.44)
        for i in range(1, 5):
            r = 26 - i * 4
            tx = sx - sprite.get_width() // 2 - i * 24
            ty = int(self.z - 34 + bob)
            surf = pygame.Surface((r * 2 + 4, r * 2 + 4), pygame.SRCALPHA)
            pygame.draw.circle(surf, (45, 220, 255, max(35, 180 - i * 38)), (r + 2, r + 2), r)
            screen.blit(surf, (tx - r - 2, ty - r - 2))
        screen.blit(sprite, (sx - sprite.get_width() // 2, int(self.z - sprite.get_height() + 10 + bob)))


class Zumbi:
    def __init__(self, x, z, tipo="andarilho", dif_cfg=None):
        self.x = x
        self.z = max(Z_MIN + 10, min(Z_MAX - 10, z))
        self.y = 0.0
        self.vx = 0.0
        self.vy = 0.0
        self.tipo = tipo
        self.direcao = -1
        self.tempo = random.uniform(0.0, 6.0)
        self.ativo = True
        self.hit_flash = 0.0
        self.stun_timer = 0.0
        self.derrubado = False
        self.ataque_cooldown = random.uniform(0.5, 1.3)
        self.ataque_anim = 0.0
        self.morte_timer = 0.0
        self.morto = False

        hp_m = dif_cfg["hp_mult"] if dif_cfg else 1.0
        dano_m = dif_cfg["dano_mult"] if dif_cfg else 1.0
        vel_m = dif_cfg["vel_mult"] if dif_cfg else 1.0

        if tipo == "corredor":
            self.nome, self.hp_max, self.velocidade, self.dano, self.alcance, self.pontos = (
                "Zumbi Corredor", int(52 * hp_m), 195.0 * vel_m, max(6, int(11 * dano_m)), 62, 180
            )
        elif tipo == "cuspidor":
            self.nome, self.hp_max, self.velocidade, self.dano, self.alcance, self.pontos = (
                "Zumbi Toxico", int(68 * hp_m), 112.0 * vel_m, max(7, int(13 * dano_m)), 380, 230
            )
        else:
            self.nome, self.hp_max, self.velocidade, self.dano, self.alcance, self.pontos = (
                "Zumbi Andarilho", int(74 * hp_m), 108.0 * vel_m, max(6, int(12 * dano_m)), 64, 140
            )
        self.hp = self.hp_max

    def levar_dano(self, dano, empurrao_x, empurrao_y=0.0):
        if self.morto:
            return False
        self.hp -= dano
        self.hit_flash = 0.14
        self.stun_timer = 0.24
        self.vx = empurrao_x
        if empurrao_y > 0:
            self.vy = empurrao_y
            self.derrubado = True
        if self.hp <= 0:
            self.hp = 0
            self.morto = True
            self.morte_timer = 0.55
            self.vy = max(self.vy, 230.0)
            return True
        return False

    def update(self, dt, jogadores_vivos, projeteis_inimigos, cam_min_x, cam_max_x):
        self.tempo += dt
        if self.hit_flash > 0:
            self.hit_flash = max(0.0, self.hit_flash - dt)
        if self.ataque_anim > 0:
            self.ataque_anim = max(0.0, self.ataque_anim - dt)

        if self.y > 0 or self.vy > 0:
            self.vy -= 950.0 * dt
            self.y += self.vy * dt
            self.x += self.vx * dt
            if self.y <= 0:
                self.y = 0.0
                self.vy = 0.0
                self.vx *= 0.25
                if not self.morto:
                    self.derrubado = False
                    self.stun_timer = max(self.stun_timer, 0.22)
        elif abs(self.vx) > 5.0:
            self.x += self.vx * dt
            self.vx *= max(0.0, 1.0 - dt * 8.5)

        if self.morto:
            self.morte_timer -= dt
            if self.morte_timer <= 0:
                self.ativo = False
            return None

        if self.stun_timer > 0:
            self.stun_timer = max(0.0, self.stun_timer - dt)
            return None

        if not jogadores_vivos:
            return None

        alvo = min(jogadores_vivos, key=lambda j: abs(j.x - self.x) + abs(j.z - self.z) * 1.4)
        dx = alvo.x - self.x
        dz = alvo.z - self.z
        self.direcao = 1 if dx >= 0 else -1
        dist_x = abs(dx)
        dist_z = abs(dz)
        self.ataque_cooldown = max(0.0, self.ataque_cooldown - dt)

        if self.tipo == "cuspidor":
            if dist_x > 330:
                self.x += self.direcao * self.velocidade * dt
            elif dist_x < 170:
                self.x -= self.direcao * self.velocidade * 0.75 * dt
            if dist_z > 14:
                self.z += math.copysign(min(dist_z, self.velocidade * 0.65 * dt), dz)
            if dist_x <= self.alcance and dist_z <= 28 and self.ataque_cooldown <= 0:
                self.ataque_cooldown = random.uniform(2.0, 2.9)
                self.ataque_anim = 0.30
                projeteis_inimigos.append(
                    Projetil(self.x + self.direcao * 30, self.z, 22.0, self.direcao * 410.0, 0.0, self.dano, "inimigo", tipo="acido")
                )
        else:
            if dist_x > self.alcance - 8:
                self.x += self.direcao * self.velocidade * dt
            if dist_z > 12:
                self.z += math.copysign(min(dist_z, self.velocidade * 0.62 * dt), dz)
            if dist_x <= self.alcance and dist_z <= 28 and self.ataque_cooldown <= 0:
                self.ataque_cooldown = 1.05 if self.tipo == "corredor" else 1.25
                self.ataque_anim = 0.24
                if alvo.y < 36:
                    return ("morder", alvo, self.dano, self.direcao)

        self.z = max(Z_MIN + 8, min(Z_MAX - 8, self.z))
        self.x = max(cam_min_x - 240, min(cam_max_x + 360, self.x))
        return None

    def draw(self, screen, cam_x, recursos):
        sx = int(self.x - cam_x)
        if sx < -140 or sx > LARG_TELA + 140:
            return
        if self.morto and int(self.morte_timer * 20) % 2 == 0:
            return
        if self.hit_flash > 0:
            sprite = recursos.zumbis_flash_dir[self.tipo] if self.direcao > 0 else recursos.zumbis_flash_esq[self.tipo]
        else:
            sprite = recursos.zumbis_dir[self.tipo] if self.direcao > 0 else recursos.zumbis_esq[self.tipo]

        freq = 12.0 if self.tipo == "corredor" else 7.5
        bob = abs(math.sin(self.tempo * freq)) * (7.0 if self.tipo == "corredor" else 4.5)
        angulo = math.sin(self.tempo * freq) * (5.5 if self.tipo == "corredor" else 3.5)
        if self.ataque_anim > 0:
            angulo = -12.0 * self.direcao
        if self.derrubado or self.morto:
            angulo = 58.0 * (-self.direcao)

        desenho = pygame.transform.rotate(sprite, angulo)
        _desenhar_sombra(screen, sx, self.z, 28, self.y)
        rect = desenho.get_rect(midbottom=(sx, int(self.z - self.y - bob + 4)))
        screen.blit(desenho, rect)

        if not self.morto and self.hp < self.hp_max:
            bw, bh = 54, 7
            bx, by = sx - bw // 2, rect.top - 12
            pygame.draw.rect(screen, PRETO, (bx - 1, by - 1, bw + 2, bh + 2), border_radius=3)
            ratio = max(0.0, self.hp / self.hp_max)
            cor_hp = VERDE if ratio > 0.5 else (AMARELO if ratio > 0.25 else VERMELHO)
            pygame.draw.rect(screen, cor_hp, (bx, by, int(bw * ratio), bh), border_radius=2)


class ChefaoVilao:
    def __init__(self, x, z, boss_cfg, mult_hp=1.0, dif_cfg=None):
        self.cfg = boss_cfg
        self.id = boss_cfg["id"]
        self.nome = boss_cfg["nome"]
        self.titulo = boss_cfg["titulo"]
        self.cor = boss_cfg["cor"]
        hp_d = dif_cfg["hp_mult"] if dif_cfg else 1.0
        self.dano_mult = dif_cfg["dano_mult"] if dif_cfg else 1.0
        self.cd_mult = dif_cfg["boss_cd_mult"] if dif_cfg else 1.0
        vel_d = dif_cfg["vel_mult"] if dif_cfg else 1.0

        self.hp_max = int(boss_cfg["hp"] * mult_hp * hp_d)
        self.hp = self.hp_max
        self.velocidade = boss_cfg["velocidade"] * vel_d

        self.x = x
        self.z = z
        self.y = 0.0
        self.vx = 0.0
        self.vy = 0.0
        self.direcao = -1
        self.tempo = 0.0
        self.ativo = True
        self.morto = False
        self.morte_timer = 0.0
        self.hit_flash = 0.0
        self.stun_timer = 0.0

        self.estado = "perseguir"
        self.estado_timer = 0.0
        self.acao_cooldown = 1.8 * self.cd_mult
        self.melee_cooldown = 0.8
        self.invocou_reforco = False
        self.furia = False

    def levar_dano(self, dano, empurrao_x, empurrao_y=0.0):
        if self.morto:
            return False
        self.hp -= dano
        self.hit_flash = 0.14
        if self.estado != "investida":
            self.vx = empurrao_x * 0.45
            if empurrao_y > 180:
                self.stun_timer = 0.12
        if self.hp <= self.hp_max * 0.5:
            self.furia = True
        if self.hp <= 0:
            self.hp = 0
            self.morto = True
            self.morte_timer = 1.65
            self.vy = 280.0
            self.vx = empurrao_x * 0.7
            return True
        return False

    def update(self, dt, jogadores_vivos, projeteis_inimigos, arena_min_x, arena_max_x):
        eventos = []
        self.tempo += dt
        if self.hit_flash > 0:
            self.hit_flash = max(0.0, self.hit_flash - dt)

        if self.y > 0 or self.vy > 0:
            self.vy -= 920.0 * dt
            self.y += self.vy * dt
            self.x += self.vx * dt
            if self.y <= 0:
                self.y = 0.0
                caiu = self.estado == "salto_choque"
                self.vy = 0.0
                self.vx = 0.0
                if caiu and not self.morto:
                    self.estado = "perseguir"
                    self.acao_cooldown = (1.45 if self.furia else 2.1) * self.cd_mult
                    dano_o = int(22 * self.dano_mult)
                    eventos.append(("onda_choque", self.x, self.z, dano_o))
                    if self.id == "imperador":
                        # Imperador Omega cria onda dupla + explosao extra!
                        eventos.append(("onda_choque", self.x + self.direcao * 90, self.z, dano_o))
        elif abs(self.vx) > 5.0 and self.estado != "investida":
            self.x += self.vx * dt
            self.vx *= max(0.0, 1.0 - dt * 8.0)

        if self.morto:
            self.morte_timer -= dt
            if self.morte_timer <= 0:
                self.ativo = False
            return eventos

        if self.stun_timer > 0 or not jogadores_vivos:
            self.stun_timer = max(0.0, self.stun_timer - dt)
            return eventos

        if self.furia and not self.invocou_reforco:
            self.invocou_reforco = True
            eventos.append(("invocar_reforcos", self.x, self.z, 0))

        alvo = min(jogadores_vivos, key=lambda j: abs(j.x - self.x) + abs(j.z - self.z))
        dx = alvo.x - self.x
        dz = alvo.z - self.z
        if self.estado == "perseguir":
            self.direcao = 1 if dx >= 0 else -1

        self.acao_cooldown = max(0.0, self.acao_cooldown - dt)
        self.melee_cooldown = max(0.0, self.melee_cooldown - dt)
        vel = self.velocidade * (1.22 if self.furia else 1.0)

        if self.estado == "perseguir":
            if abs(dx) > 85:
                self.x += self.direcao * vel * dt
            if abs(dz) > 12:
                self.z += math.copysign(min(abs(dz), vel * 0.68 * dt), dz)

            if self.melee_cooldown <= 0:
                for j in jogadores_vivos:
                    if abs(j.x - self.x) < 96 and abs(j.z - self.z) < 36 and j.y < 48:
                        self.melee_cooldown = (0.95 if self.furia else 1.28) * self.cd_mult
                        eventos.append(("golpe_boss", j, self.z, int(18 * self.dano_mult)))
                        break

            if self.acao_cooldown <= 0:
                escolha = random.random()
                if self.id == "necro":
                    if escolha < 0.55:
                        self.estado, self.estado_timer = "atirar", 0.45
                    else:
                        self.estado, self.estado_timer = "preparar_investida", 0.58
                elif self.id == "carniceiro":
                    if escolha < 0.52:
                        self.estado = "salto_choque"
                        self.vy = 470.0
                        self.vx = max(-280.0, min(280.0, dx * 0.85))
                        eventos.append(("aviso_boss", self.x, self.z, "SALTO ESMAGADOR!"))
                    else:
                        self.estado, self.estado_timer = "preparar_investida", 0.52
                elif self.id == "capitao":
                    if escolha < 0.36:
                        self.estado, self.estado_timer = "atirar", 0.42
                    elif escolha < 0.68:
                        self.estado = "salto_choque"
                        self.vy = 485.0
                        self.vx = max(-300.0, min(300.0, dx * 0.88))
                        eventos.append(("aviso_boss", self.x, self.z, "ANCORA ESMAGADORA!"))
                    else:
                        self.estado, self.estado_timer = "preparar_investida", 0.48
                elif self.id == "ciborgue":
                    if escolha < 0.48:
                        self.estado, self.estado_timer = "atirar", 0.40
                    elif escolha < 0.78:
                        self.estado, self.estado_timer = "preparar_investida", 0.44
                    else:
                        self.estado = "salto_choque"
                        self.vy = 490.0
                        self.vx = max(-310.0, min(310.0, dx * 0.9))
                        eventos.append(("aviso_boss", self.x, self.z, "IMPACTO CIBORGUE!"))
                else:  # IMPERADOR OMEGA (Nivel Final!)
                    if escolha < 0.42:
                        self.estado, self.estado_timer = "atirar", 0.36
                    elif escolha < 0.72:
                        self.estado, self.estado_timer = "preparar_investida", 0.38
                    else:
                        self.estado = "salto_choque"
                        self.vy = 520.0
                        self.vx = max(-340.0, min(340.0, dx * 0.95))
                        eventos.append(("aviso_boss", self.x, self.z, "COLAPSO OMEGA!"))

        elif self.estado == "preparar_investida":
            self.direcao = 1 if dx >= 0 else -1
            self.estado_timer -= dt
            if self.estado_timer <= 0:
                self.estado = "investida"
                self.estado_timer = 0.72 if self.id == "imperador" else 0.68
                vel_inv = 640.0 if self.id == "imperador" else (560.0 if self.furia else 470.0)
                self.vx = self.direcao * vel_inv
                eventos.append(("aviso_boss", self.x, self.z, "INVESTIDA! DESVIE!"))

        elif self.estado == "investida":
            self.estado_timer -= dt
            self.x += self.vx * dt
            for j in jogadores_vivos:
                if abs(j.x - self.x) < 78 and abs(j.z - self.z) < 35 and j.y < 52:
                    eventos.append(("golpe_boss", j, self.z, int(22 * self.dano_mult)))
            if self.estado_timer <= 0:
                self.estado, self.vx = "perseguir", 0.0
                self.acao_cooldown = (1.35 if self.furia else 2.0) * self.cd_mult

        elif self.estado == "atirar":
            self.direcao = 1 if dx >= 0 else -1
            self.estado_timer -= dt
            if self.estado_timer <= 0:
                dano_p = int(17 * self.dano_mult)
                if self.id in ("necro", "capitao"):
                    qtd = (4 if self.id == "capitao" else 3) if self.furia else (3 if self.id == "capitao" else 2)
                    for i in range(qtd):
                        vz = (i - (qtd - 1) / 2.0) * 58.0
                        projeteis_inimigos.append(
                            Projetil(self.x + self.direcao * 40, self.z, 52.0, self.direcao * (350.0 + i * 52.0), vz, dano_p, "inimigo", tipo="frasco")
                        )
                    eventos.append(("aviso_boss", self.x, self.z, "CHUVA ACIDA!" if self.id == "capitao" else "BOMBA TOXICA!"))
                elif self.id == "imperador":
                    # Rajada quintupla de plasma supremo!
                    leque = (-135.0, -68.0, 0.0, 68.0, 135.0) if self.furia else (-100.0, -50.0, 0.0, 50.0, 100.0)
                    for vz in leque:
                        projeteis_inimigos.append(
                            Projetil(self.x + self.direcao * 46, self.z, 36.0, self.direcao * 510.0, vz, int(20 * self.dano_mult), "inimigo", tipo="plasma")
                        )
                    eventos.append(("aviso_boss", self.x, self.z, "TEMPESTADE OMEGA!"))
                else:
                    for vz in (-85.0, 0.0, 85.0):
                        projeteis_inimigos.append(
                            Projetil(self.x + self.direcao * 44, self.z, 36.0, self.direcao * 470.0, vz, dano_p, "inimigo", tipo="plasma")
                        )
                    eventos.append(("aviso_boss", self.x, self.z, "PLASMA NEGRO!"))
                self.estado = "perseguir"
                self.acao_cooldown = (1.45 if self.furia else 2.15) * self.cd_mult

        self.z = max(Z_MIN + 14, min(Z_MAX - 10, self.z))
        self.x = max(arena_min_x + 48, min(arena_max_x - 48, self.x))
        return eventos

    def draw(self, screen, cam_x, recursos):
        sx = int(self.x - cam_x)
        if self.morto and int(self.morte_timer * 18) % 2 == 0:
            return
        if self.hit_flash > 0:
            sprite = recursos.bosses_flash_dir[self.id] if self.direcao > 0 else recursos.bosses_flash_esq[self.id]
        else:
            sprite = recursos.bosses_dir[self.id] if self.direcao > 0 else recursos.bosses_esq[self.id]

        if self.estado in ("preparar_investida", "atirar"):
            halo = pygame.Surface((150, 150), pygame.SRCALPHA)
            pulso = 48 + int(abs(math.sin(self.tempo * 26)) * 22)
            pygame.draw.circle(halo, (*self.cor, 95), (75, 75), pulso)
            screen.blit(halo, (sx - 75, int(self.z - self.y - 105)))

        bob = abs(math.sin(self.tempo * 8.5)) * 5.0
        ang = math.sin(self.tempo * 8.5) * 3.0
        if self.estado == "investida":
            ang = -14.0 * self.direcao
        elif self.morto:
            ang = 65.0 * (-self.direcao)

        desenho = pygame.transform.rotate(sprite, ang)
        _desenhar_sombra(screen, sx, self.z, 46, self.y)
        rect = desenho.get_rect(midbottom=(sx, int(self.z - self.y - bob + 6)))
        screen.blit(desenho, rect)


class JogadorHeroi:
    """Personagem jogavel com habilidades especificas (Leo, Kira ou Brutus) e suporte a P1/P2."""

    def __init__(self, player_num=1, heroi_id="leo"):
        self.player_num = player_num  # 1 ou 2
        self.heroi_id = heroi_id
        self.cfg = HEROIS_POR_ID.get(heroi_id, HEROIS_CONFIG[0])
        self.cor_tag = AMARELO if player_num == 1 else CIANO
        self.resetar_fase(180.0 if player_num == 1 else 130.0, 465.0 if player_num == 1 else 515.0, manter_status=False)

    def definir_heroi(self, heroi_id):
        self.heroi_id = heroi_id
        self.cfg = HEROIS_POR_ID.get(heroi_id, HEROIS_CONFIG[0])

    def resetar_fase(self, x, z, manter_status=False):
        self.x = x
        self.z = z
        self.y = 0.0
        self.vx = 0.0
        self.vy = 0.0
        self.vz_esquiva = 0.0
        self.direcao = 1

        self.hp_max = self.cfg["hp"]
        if not manter_status:
            self.hp = self.hp_max
            self.vidas = 3
            self.energia = 100.0
            self.cadillac_carga = 75.0
            self.pontos = 0
            self.eliminado = False
        else:
            if self.eliminado:
                self.eliminado = False
                self.vidas = 1
                self.hp = self.hp_max
            else:
                self.hp = min(self.hp_max, self.hp + int(self.hp_max * 0.45))
            self.energia = max(self.energia, 60.0)

        self.hp_visual = float(self.hp)
        self.combo_count = 0
        self.combo_timer = 0.0
        self.passo_combo = 0
        self.frame = 0
        self.timer_frame = 0.0
        self.andando = False

        self.acao = None
        self.acao_timer = 0.0
        self.hitbox_ativa = False
        self.atingidos_no_golpe = set()

        self.cd_soco = 0.0
        self.cd_voadora = 0.0
        self.cd_poder = 0.0
        self.cd_esquiva = 0.0
        self.invencivel = 0.0
        self.fantasmas = []
        # Estado dirigindo o Cadillac (igual Cadillacs & Dinossauros!)
        self.no_carro = False
        self.carro_timer = 0.0
        self.carro_duracao = 9.0
        self.carro_boost = 0.0
        self.carro_hit_cd = {}  # id_alvo -> tempo restante para bater de novo

    def vivo(self):
        return (not self.eliminado) and self.hp > 0

    def registrar_acerto(self, pontos_ganhos=25):
        self.combo_count += 1
        self.combo_timer = 2.6
        self.energia = min(100.0, self.energia + (9.0 if self.heroi_id == "leo" else 7.5))
        self.cadillac_carga = min(100.0, self.cadillac_carga + 6.5)
        self.pontos += pontos_ganhos * max(1, min(5, 1 + self.combo_count // 4))

    def entrar_no_carro(self, audio, duracao=9.0):
        if not self.vivo() or self.no_carro or self.cadillac_carga < 100.0:
            return False
        self.cadillac_carga = 0.0
        self.no_carro = True
        self.carro_duracao = duracao
        self.carro_timer = duracao
        self.carro_boost = 0.28
        self.carro_hit_cd.clear()
        self.acao = None
        self.acao_timer = 0.0
        self.hitbox_ativa = False
        self.y = 0.0
        self.vy = 0.0
        audio.tocar("cadillac")
        return True

    def sair_do_carro(self, audio=None):
        if not self.no_carro:
            return
        self.no_carro = False
        self.carro_timer = 0.0
        self.carro_boost = 0.0
        self.y = 14.0
        self.vy = 320.0
        self.invencivel = max(self.invencivel, 1.5)
        if audio is not None:
            audio.tocar("pulo")

    def acionar_boost_carro(self, audio):
        if not self.no_carro or self.carro_boost > 0:
            return False
        self.carro_boost = 0.34
        self.vx = self.direcao * 780.0
        audio.tocar("cadillac")
        return True

    def iniciar_pulo(self, audio):
        if not self.vivo():
            return False
        if self.no_carro:
            if self.y <= 1.0:
                self.y = 1.0
                self.vy = 460.0
                audio.tocar("pulo")
                return True
            return False
        if self.y <= 1.0 and self.acao not in ("esquiva", "dano"):
            self.y = 1.0
            self.vy = self.cfg["pulo"]
            self.acao = None
            audio.tocar("pulo")
            return True
        return False

    def iniciar_esquiva(self, dx_input, dz_input, audio):
        if not self.vivo():
            return False
        if self.no_carro:
            self.sair_do_carro(audio)
            return True
        if self.cd_esquiva > 0 or self.acao == "dano":
            return False
        self.acao = "esquiva"
        self.acao_timer = 0.30 if self.heroi_id == "kira" else 0.34
        self.cd_esquiva = self.cfg["cd_esquiva"]
        self.invencivel = max(self.invencivel, 0.44 if self.heroi_id == "kira" else 0.40)
        dir_x = dx_input if dx_input != 0 else self.direcao
        self.vx = dir_x * (540.0 if self.heroi_id == "kira" else 470.0)
        self.vz_esquiva = dz_input * 255.0
        audio.tocar("desvio")
        return True

    def iniciar_voadora(self, audio):
        if not self.vivo():
            return False
        if self.no_carro:
            return self.acionar_boost_carro(audio)
        if self.cd_voadora > 0 or self.acao in ("esquiva", "dano"):
            return False
        self.acao = "voadora"
        self.acao_timer = 0.40 if self.heroi_id == "kira" else 0.44
        self.cd_voadora = self.cfg["cd_voadora"]
        self.hitbox_ativa = True
        self.atingidos_no_golpe.clear()
        if self.y <= 5.0:
            self.y = 6.0
            self.vy = 395.0 if self.heroi_id == "kira" else 365.0
        else:
            self.vy = max(self.vy, 180.0)
        self.vx = self.direcao * self.cfg["voadora_vel"]
        audio.tocar("voadora")
        return True

    def iniciar_soco(self, audio):
        if not self.vivo():
            return False
        if self.no_carro:
            return self.acionar_boost_carro(audio)
        if self.y > 14.0:
            return self.iniciar_voadora(audio)
        if self.cd_soco > 0 or self.acao in ("esquiva", "voadora", "dano"):
            return False
        self.passo_combo = (self.passo_combo % 3) + 1
        self.acao = "soco"
        self.acao_timer = 0.19 if (self.heroi_id == "kira" and self.passo_combo < 3) else (0.22 if self.passo_combo < 3 else 0.30)
        self.cd_soco = self.cfg["cd_soco"] if self.passo_combo < 3 else (self.cfg["cd_soco"] + 0.12)
        self.hitbox_ativa = True
        self.atingidos_no_golpe.clear()
        self.vx = self.direcao * (115.0 if self.passo_combo < 3 else 220.0)
        audio.tocar("soco" if self.passo_combo < 3 else "voadora")
        return True

    def iniciar_poder(self, projeteis_heroi, audio):
        if self.no_carro:
            return self.acionar_boost_carro(audio)
        custo = self.cfg["poder_custo"]
        if not self.vivo() or self.cd_poder > 0 or self.energia < custo or self.acao in ("esquiva", "dano"):
            return False
        self.energia -= custo
        self.acao = "poder"
        self.acao_timer = 0.32
        self.cd_poder = 0.38 if self.heroi_id == "kira" else 0.44
        tipo = self.cfg["poder_tipo"]
        dano = self.cfg["poder_dano"]
        raio_exp = self.cfg["poder_raio"]

        if tipo == "raio":
            # Kira: dispara 2 laminas eletricas velozes em leque!
            for vz in (-88.0, 88.0):
                projeteis_heroi.append(
                    Projetil(
                        self.x + self.direcao * 46,
                        self.z,
                        self.y + 10.0,
                        self.direcao * 840.0,
                        vz,
                        dano,
                        "heroi",
                        tipo="raio",
                        dono=self,
                        raio_explosao=raio_exp,
                    )
                )
        elif tipo == "fogo":
            # Brutus: meteoro de fogo gigante!
            projeteis_heroi.append(
                Projetil(
                    self.x + self.direcao * 52,
                    self.z,
                    self.y + 8.0,
                    self.direcao * 620.0,
                    0.0,
                    dano,
                    "heroi",
                    tipo="fogo",
                    dono=self,
                    raio_explosao=raio_exp,
                )
            )
        else:
            # Leo: onda azul equilibrada
            projeteis_heroi.append(
                Projetil(
                    self.x + self.direcao * 46,
                    self.z,
                    self.y + 8.0,
                    self.direcao * 720.0,
                    0.0,
                    dano,
                    "heroi",
                    tipo="poder",
                    dono=self,
                    raio_explosao=raio_exp,
                )
            )

        audio.tocar(self.cfg["poder_som"])
        return True

    def levar_dano(self, dano, direcao_empurrao, audio):
        if self.no_carro:
            # Blindagem do Cadillac protege o motorista!
            self.carro_timer = max(0.0, self.carro_timer - 0.9)
            audio.tocar("soco")
            return False
        if self.invencivel > 0 or not self.vivo():
            return False
        # Brutus tem pele dura: reduz 15% de dano recebido
        dano_real = max(4, int(dano * 0.85)) if self.heroi_id == "brutus" else dano
        self.hp = max(0, self.hp - dano_real)
        self.invencivel = 1.05
        self.acao = "dano"
        self.acao_timer = 0.28
        self.hitbox_ativa = False
        self.vx = direcao_empurrao * (190.0 if self.heroi_id == "brutus" else 240.0)
        self.vy = 180.0
        self.combo_count = 0
        audio.tocar("dano")
        return True

    def update(self, dt, dx, dz, min_x, max_x):
        if self.eliminado:
            return False

        self.cd_soco = max(0.0, self.cd_soco - dt)
        self.cd_voadora = max(0.0, self.cd_voadora - dt)
        self.cd_poder = max(0.0, self.cd_poder - dt)
        self.cd_esquiva = max(0.0, self.cd_esquiva - dt)
        self.invencivel = max(0.0, self.invencivel - dt)
        self.energia = min(100.0, self.energia + dt * (8.0 if self.heroi_id == "leo" else 6.5))
        self.hp_visual += (self.hp - self.hp_visual) * min(1.0, dt * 8.0)

        if self.combo_timer > 0:
            self.combo_timer -= dt
            if self.combo_timer <= 0:
                self.combo_count = 0

        self.fantasmas = [(fx, fz, fy, fdir, fpose, ft - dt) for (fx, fz, fy, fdir, fpose, ft) in self.fantasmas if ft - dt > 0]

        if self.no_carro:
            self.carro_timer -= dt
            self.carro_boost = max(0.0, self.carro_boost - dt)
            self.carro_hit_cd = {k: v - dt for k, v in self.carro_hit_cd.items() if v - dt > 0}
            if dx != 0:
                self.direcao = 1 if dx > 0 else -1
            if self.carro_boost > 0:
                self.x += self.direcao * 760.0 * dt
            else:
                self.x += dx * 560.0 * dt
            self.z += dz * 290.0 * dt
            self.andando = True

            pousou = False
            if self.y > 0 or self.vy > 0:
                self.vy -= 1380.0 * dt
                self.y += self.vy * dt
                if self.y <= 0:
                    self.y = 0.0
                    self.vy = 0.0
                    pousou = True
            self.z = max(Z_MIN + 14, min(Z_MAX - 8, self.z))
            self.x = max(min_x + 40, min(max_x - 40, self.x))
            if self.carro_timer <= 0:
                self.sair_do_carro()
            return pousou

        if self.acao_timer > 0:
            self.acao_timer -= dt
            if self.acao == "esquiva":
                self.x += self.vx * dt
                self.z += self.vz_esquiva * dt
                if int(self.acao_timer * 60) % 2 == 0:
                    self.fantasmas.append((self.x, self.z, self.y, self.direcao, "abaixar", 0.16))
            elif self.acao == "voadora":
                self.x += self.vx * dt
                self.z += dz * 130.0 * dt
                if int(self.acao_timer * 60) % 2 == 0:
                    self.fantasmas.append((self.x, self.z, self.y, self.direcao, "chute", 0.16))
            elif self.acao == "soco":
                self.x += self.vx * dt
                self.vx *= max(0.0, 1.0 - dt * 10.0)
            elif self.acao == "dano":
                self.x += self.vx * dt
                self.vx *= max(0.0, 1.0 - dt * 6.0)
            if self.acao_timer <= 0:
                self.acao = None
                self.hitbox_ativa = False
        else:
            if dx != 0:
                self.direcao = 1 if dx > 0 else -1
            self.x += dx * self.cfg["vel_x"] * dt
            self.z += dz * self.cfg["vel_z"] * dt
            self.andando = dx != 0 or dz != 0

        pousou = False
        if self.y > 0 or self.vy > 0:
            grav = 1120.0 if self.acao == "voadora" else 1420.0
            self.vy -= grav * dt
            self.y += self.vy * dt
            if self.y <= 0:
                self.y = 0.0
                self.vy = 0.0
                pousou = True
                if self.acao == "voadora":
                    self.acao = None
                    self.hitbox_ativa = False

        self.z = max(Z_MIN, min(Z_MAX, self.z))
        self.x = max(min_x, min(max_x, self.x))

        if self.andando and self.y <= 1.0 and self.acao is None:
            self.timer_frame += dt
            if self.timer_frame >= (0.075 if self.heroi_id == "kira" else 0.095):
                self.frame = (self.frame + 1) % 3
                self.timer_frame = 0.0
        elif self.y <= 1.0 and self.acao is None:
            self.frame = 0
            self.timer_frame = 0.0

        return pousou

    def get_hitbox_ataque(self):
        if not self.hitbox_ativa or self.eliminado:
            return None
        if self.acao == "voadora":
            alc = 114 if self.heroi_id == "brutus" else 104
            return {
                "x_min": self.x + (10 if self.direcao > 0 else -alc),
                "x_max": self.x + (alc if self.direcao > 0 else -10),
                "z": self.z,
                "prof": 46.0 if self.heroi_id == "brutus" else 42.0,
                "dano": self.cfg["voadora_dano"],
                "empurrao_x": self.direcao * (490.0 if self.heroi_id == "brutus" else 415.0),
                "empurrao_y": 310.0 if self.heroi_id == "brutus" else 270.0,
                "label": "ESMAGA!" if self.heroi_id == "brutus" else ("RELAMPAGO!" if self.heroi_id == "kira" else "VOADORA!"),
                "cor": self.cfg["cor"] if self.heroi_id != "leo" else AMARELO,
            }
        if self.acao == "soco":
            pesado = self.passo_combo == 3
            alc = 98 if pesado else 80
            return {
                "x_min": self.x + (8 if self.direcao > 0 else -alc),
                "x_max": self.x + (alc if self.direcao > 0 else -8),
                "z": self.z,
                "prof": 38.0,
                "dano": self.cfg["chute_dano"] if pesado else self.cfg["soco_dano"],
                "empurrao_x": self.direcao * (360.0 if pesado else 135.0),
                "empurrao_y": 230.0 if pesado else 0.0,
                "label": "CHUTAO!" if pesado else "POW!",
                "cor": LARANJA if pesado else BRANCO,
            }
        return None

    def _get_sprite(self, recursos, pose_override=None, direcao_override=None):
        pack = recursos.herois.get(self.heroi_id, recursos.herois["leo"])
        direc = self.direcao if direcao_override is None else direcao_override
        poses = pack["poses_dir"] if direc > 0 else pack["poses_esq"]
        corrida = pack["run_dir"] if direc > 0 else pack["run_esq"]
        pose = pose_override
        if pose is None:
            if self.acao == "esquiva":
                pose = "abaixar"
            elif self.acao == "voadora" or (self.acao == "soco" and self.passo_combo == 3):
                pose = "chute"
            elif self.acao == "poder":
                pose = "poder"
        if pose in poses:
            return poses[pose]
        if self.y > 10:
            return corrida[1]
        if self.acao == "soco":
            return corrida[2]
        return corrida[self.frame % len(corrida)]

    def draw(self, screen, cam_x, recursos, mostrar_tag=False, fonte_tag=None):
        if self.eliminado:
            return
        sx = int(self.x - cam_x)

        if self.no_carro:
            cad_sp = recursos.cadillac if self.direcao > 0 else recursos.cadillac_esq
            bob = int(math.sin(pygame.time.get_ticks() * 0.032) * 2.5)
            _desenhar_sombra(screen, sx, self.z, cad_sp.get_width() * 0.44, self.y)

            # Chamas turbo atras do escapamento
            qtd_chama = 5 if self.carro_boost > 0 else 3
            for i in range(1, qtd_chama + 1):
                r = (30 if self.carro_boost > 0 else 20) - i * 3
                tx = sx - self.direcao * (cad_sp.get_width() // 2 + i * 20)
                ty = int(self.z - self.y - 32 + bob)
                surf = pygame.Surface((max(2, r * 2 + 4), max(2, r * 2 + 4)), pygame.SRCALPHA)
                cor_c = (255, 195, 45) if (self.carro_boost > 0 and i <= 2) else (45, 220, 255)
                pygame.draw.circle(surf, (*cor_c, max(35, 195 - i * 32)), (r + 2, r + 2), max(1, r))
                screen.blit(surf, (tx - r - 2, ty - r - 2))

            # Desenha o Cadillac e o heroi sentado DENTRO do cockpit (busto visivel acima da porta!)
            rect_cad = cad_sp.get_rect(midbottom=(sx, int(self.z - self.y + 10 + bob)))
            screen.blit(cad_sp, rect_cad)

            pack = recursos.herois.get(self.heroi_id, recursos.herois["leo"])
            piloto_base = pack["retrato"] if self.direcao > 0 else pygame.transform.flip(pack["retrato"], True, False)
            piloto_esc = pygame.transform.smoothscale(piloto_base, (46, 46))
            # Recorta so cabeca e ombros acima da porta do conversivel para ficar sentado DENTRO do carro
            piloto_busto = piloto_esc.subsurface(pygame.Rect(0, 0, 46, 36)).copy()
            piloto_x = sx + (6 if self.direcao > 0 else -52)
            piloto_y = int(rect_cad.top + 8)
            screen.blit(piloto_busto, (piloto_x, piloto_y))

            # Barra de tempo restante do Cadillac em cima do carro
            bw, bh = 110, 9
            bx, by = sx - bw // 2, rect_cad.top - 16
            pygame.draw.rect(screen, PRETO, (bx - 2, by - 2, bw + 4, bh + 4), border_radius=4)
            ratio = max(0.0, self.carro_timer / max(0.1, self.carro_duracao))
            pygame.draw.rect(screen, AMARELO if ratio > 0.3 else LARANJA, (bx, by, int(bw * ratio), bh), border_radius=3)
            pygame.draw.rect(screen, BRANCO, (bx, by, bw, bh), 1, border_radius=3)

            if mostrar_tag and fonte_tag is not None:
                tag = f"P{self.player_num}"
                f_t = fonte_tag.render(tag, True, self.cor_tag)
                screen.blit(f_t, (sx - f_t.get_width() // 2, by - 20))
            return

        sx = int(self.x - cam_x)

        if self.no_carro:
            cad_sp = recursos.cadillac if self.direcao > 0 else recursos.cadillac_esq
            bob = int(math.sin(pygame.time.get_ticks() * 0.032) * 2.5)
            _desenhar_sombra(screen, sx, self.z, cad_sp.get_width() * 0.44, self.y)

            # Chamas turbo atras do escapamento
            qtd_chama = 5 if self.carro_boost > 0 else 3
            for i in range(1, qtd_chama + 1):
                r = (30 if self.carro_boost > 0 else 20) - i * 3
                tx = sx - self.direcao * (cad_sp.get_width() // 2 + i * 20)
                ty = int(self.z - self.y - 32 + bob)
                surf = pygame.Surface((max(2, r * 2 + 4), max(2, r * 2 + 4)), pygame.SRCALPHA)
                cor_c = (255, 195, 45) if (self.carro_boost > 0 and i <= 2) else (45, 220, 255)
                pygame.draw.circle(surf, (*cor_c, max(35, 195 - i * 32)), (r + 2, r + 2), max(1, r))
                screen.blit(surf, (tx - r - 2, ty - r - 2))

            # Desenha o Cadillac e o heroi sentado DENTRO do cockpit (busto visivel acima da porta!)
            rect_cad = cad_sp.get_rect(midbottom=(sx, int(self.z - self.y + 10 + bob)))
            screen.blit(cad_sp, rect_cad)

            pack = recursos.herois.get(self.heroi_id, recursos.herois["leo"])
            piloto_base = pack["retrato"] if self.direcao > 0 else pygame.transform.flip(pack["retrato"], True, False)
            piloto_esc = pygame.transform.smoothscale(piloto_base, (46, 46))
            # Recorta so cabeca e ombros acima da porta do conversivel para ficar sentado DENTRO do carro
            piloto_busto = piloto_esc.subsurface(pygame.Rect(0, 0, 46, 36)).copy()
            piloto_x = sx + (6 if self.direcao > 0 else -52)
            piloto_y = int(rect_cad.top + 8)
            screen.blit(piloto_busto, (piloto_x, piloto_y))

            # Barra de tempo restante do Cadillac em cima do carro
            bw, bh = 110, 9
            bx, by = sx - bw // 2, rect_cad.top - 16
            pygame.draw.rect(screen, PRETO, (bx - 2, by - 2, bw + 4, bh + 4), border_radius=4)
            ratio = max(0.0, self.carro_timer / max(0.1, self.carro_duracao))
            pygame.draw.rect(screen, AMARELO if ratio > 0.3 else LARANJA, (bx, by, int(bw * ratio), bh), border_radius=3)
            pygame.draw.rect(screen, BRANCO, (bx, by, bw, bh), 1, border_radius=3)

            if mostrar_tag and fonte_tag is not None:
                tag = f"P{self.player_num}"
                f_t = fonte_tag.render(tag, True, self.cor_tag)
                screen.blit(f_t, (sx - f_t.get_width() // 2, by - 20))
            return

        for fx, fz, fy, fdir, fpose, ft in self.fantasmas:
            sp = self._get_sprite(recursos, pose_override=fpose, direcao_override=fdir).copy()
            sp.set_alpha(int(135 * (ft / 0.16)))
            rect = sp.get_rect(midbottom=(int(fx - cam_x), int(fz - fy + 4)))
            screen.blit(sp, rect)

        _desenhar_sombra(screen, sx, self.z, 34 if self.heroi_id == "brutus" else 30, self.y)

        if self.invencivel > 0 and self.acao != "esquiva" and int(self.invencivel * 18) % 2 == 0:
            return

        sprite = self._get_sprite(recursos)
        desenho = sprite
        if self.acao == "dano":
            desenho = pygame.transform.rotate(sprite, -16 * self.direcao)
        elif self.acao == "voadora":
            desenho = pygame.transform.rotate(sprite, -6 * self.direcao)

        rect = desenho.get_rect(midbottom=(sx, int(self.z - self.y + 4)))
        screen.blit(desenho, rect)

        # Tag P1 / P2 sobre a cabeca no modo 2 jogadores
        if mostrar_tag and fonte_tag is not None:
            tag = f"P{self.player_num}"
            ty = rect.top - 16
            pygame.draw.polygon(screen, self.cor_tag, [(sx, ty + 12), (sx - 7, ty + 3), (sx + 7, ty + 3)])
            pygame.draw.polygon(screen, PRETO, [(sx, ty + 12), (sx - 7, ty + 3), (sx + 7, ty + 3)], 2)
            s_t = fonte_tag.render(tag, True, PRETO)
            f_t = fonte_tag.render(tag, True, self.cor_tag)
            screen.blit(s_t, (sx - f_t.get_width() // 2 + 1, ty - 14 + 1))
            screen.blit(f_t, (sx - f_t.get_width() // 2, ty - 14))

        if self.acao == "voadora":
            ponta_x = sx + self.direcao * 48
            ponta_y = int(self.z - self.y - 48)
            cor_linha = self.cfg["cor"] if self.heroi_id != "leo" else AMARELO
            for off in (-10, 0, 10):
                pygame.draw.line(screen, cor_linha, (ponta_x - self.direcao * 32, ponta_y + off), (ponta_x + self.direcao * 10, ponta_y + off), 3)
        elif self.acao == "soco" and self.passo_combo < 3:
            ponta_x = sx + self.direcao * 42
            ponta_y = int(self.z - self.y - 62)
            pygame.draw.circle(screen, self.cfg["cor"], (ponta_x, ponta_y), 11, 3)
        elif self.acao == "esquiva":
            pygame.draw.ellipse(screen, CIANO, (sx - 26, int(self.z - 12), 52, 14), 2)
