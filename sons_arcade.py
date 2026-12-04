"""Trilhas sonoras arcade (Menu, Fase e Chefao) + efeitos sonoros sintetizados em memoria."""

import os

import numpy as np
import pygame


class _SomMudo:
    def play(self, *args, **kwargs):
        return None

    def stop(self):
        return None

    def set_volume(self, vol):
        return None


def _para_sound(onda, volume=0.45):
    """Converte vetor float [-1, 1] em pygame.mixer.Sound estereo int16."""
    onda = np.clip(onda, -1.0, 1.0) * volume
    pcm = (onda * 32767.0).astype(np.int16)
    estereo = np.column_stack((pcm, pcm))
    return pygame.sndarray.make_sound(estereo)


def _sintetizar_sweep(duracao, f_ini, f_fim, tipo="square", ruido=0.0, decay=4.0, sr=22050):
    n = max(1, int(duracao * sr))
    t = np.linspace(0.0, duracao, n, endpoint=False)
    freqs = np.linspace(f_ini, f_fim, n)
    fase = 2.0 * np.pi * np.cumsum(freqs) / sr
    if tipo == "sine":
        sinal = np.sin(fase)
    elif tipo == "saw":
        sinal = 2.0 * ((fase / (2.0 * np.pi)) % 1.0) - 1.0
    else:
        sinal = np.sign(np.sin(fase))
    if ruido > 0.0:
        rng = np.random.default_rng(42)
        sinal = sinal * (1.0 - ruido) + rng.uniform(-1.0, 1.0, n) * ruido
    env = np.exp(-decay * t / max(duracao, 0.001))
    fade = min(120, n // 5)
    if fade > 1:
        env[:fade] *= np.linspace(0.0, 1.0, fade)
        env[-fade:] *= np.linspace(1.0, 0.0, fade)
    return sinal * env


def _sintetizar_arpejo(notas_hz, dur_nota=0.065, tipo="square", sr=22050):
    return np.concatenate(
        [_sintetizar_sweep(dur_nota, f, f * 1.01, tipo=tipo, decay=3.2, sr=sr) for f in notas_hz]
    )


def _sintetizar_explosao(duracao=0.42, sr=22050, seed=99):
    n = max(1, int(duracao * sr))
    t = np.linspace(0.0, duracao, n, endpoint=False)
    rng = np.random.default_rng(seed)
    ruido = rng.uniform(-1.0, 1.0, n)
    kernel = np.ones(14) / 14.0
    filtrado = np.convolve(ruido, kernel, mode="same")
    sub = np.sin(2.0 * np.pi * np.cumsum(np.linspace(115.0, 26.0, n)) / sr)
    env = np.exp(-5.0 * t / duracao)
    return (filtrado * 0.75 + sub * 0.68) * env


def _sintetizar_zumbi_morte(sr=22050):
    """Grunhido zumbi descendente + impacto visceral ao morrer."""
    dur = 0.44
    n = int(dur * sr)
    t = np.linspace(0.0, dur, n, endpoint=False)
    rng = np.random.default_rng(13)
    # Vibrato grotesco caindo de 185Hz para 48Hz
    f_base = np.linspace(185.0, 48.0, n) + 14.0 * np.sin(2.0 * np.pi * 22.0 * t)
    fase = 2.0 * np.pi * np.cumsum(np.maximum(20.0, f_base)) / sr
    grunhido = 0.65 * (2.0 * ((fase / (2.0 * np.pi)) % 1.0) - 1.0) + 0.35 * np.sin(fase * 0.5)
    crunch = rng.uniform(-1.0, 1.0, n) * np.exp(-16.0 * t / dur)
    env = np.minimum(1.0, t / 0.025) * np.exp(-3.4 * t / dur)
    return (grunhido * 0.72 + crunch * 0.42) * env


def _sintetizar_boss_morte(sr=22050):
    """Derrota epica de Vilao Chefao: rugido grave caindo + 3 explosoes em cascata."""
    dur = 1.45
    n = int(dur * sr)
    t = np.linspace(0.0, dur, n, endpoint=False)
    mix = np.zeros(n, dtype=np.float32)

    # Rugido dramatico distorcido caindo
    f_roar = np.linspace(240.0, 34.0, n) + 18.0 * np.sin(2.0 * np.pi * 16.0 * t)
    fase = 2.0 * np.pi * np.cumsum(np.maximum(20.0, f_roar)) / sr
    roar = np.tanh(2.4 * (2.0 * ((fase / (2.0 * np.pi)) % 1.0) - 1.0))
    mix += 0.55 * roar * np.exp(-2.1 * t / dur)

    # 3 explosoes em cascata (0.05s, 0.42s, 0.80s)
    for idx, inicio in enumerate((0.05, 0.42, 0.80)):
        exp_wave = _sintetizar_explosao(0.48 if idx < 2 else 0.62, sr=sr, seed=200 + idx)
        i0 = int(inicio * sr)
        i1 = min(n, i0 + len(exp_wave))
        mix[i0:i1] += 0.68 * exp_wave[: i1 - i0]

    return np.clip(mix, -1.0, 1.0)


def _sintetizar_cadillac(sr=22050):
    """Ronco de motor V8 + buzina dupla estilo fliperama."""
    dur = 0.75
    n = int(dur * sr)
    t = np.linspace(0.0, dur, n, endpoint=False)
    f_motor = np.linspace(52.0, 138.0, n)
    fase = 2.0 * np.pi * np.cumsum(f_motor) / sr
    motor = 0.55 * (2.0 * ((fase / (2.0 * np.pi)) % 1.0) - 1.0) + 0.35 * np.sin(fase * 2.0)
    buzina = np.zeros(n)
    for inicio, fim in ((0.12, 0.24), (0.30, 0.48)):
        i0, i1 = int(inicio * sr), int(fim * sr)
        tt = np.linspace(0.0, fim - inicio, i1 - i0, endpoint=False)
        buzina[i0:i1] = 0.45 * (np.sin(2 * np.pi * 440 * tt) + np.sin(2 * np.pi * 554 * tt))
    env = np.minimum(1.0, t / 0.06) * np.minimum(1.0, (dur - t) / 0.12)
    return (motor * 0.6 + buzina * 0.5) * env


def _sintetizar_trilha(bpm, baixo_notas, lead_notas, acordes_hz, bateria_intensa=True, sr=22050):
    """Sintetiza uma trilha sonora arcade em loop continuo com baixo, melodia, acordes e bateria."""
    step = 60.0 / bpm / 2.0
    n_step = int(step * sr)
    total = n_step * len(baixo_notas)
    mix = np.zeros(total, dtype=np.float32)
    rng = np.random.default_rng(int(bpm))

    for i, (fb, fl) in enumerate(zip(baixo_notas, lead_notas)):
        i0 = i * n_step
        i1 = i0 + n_step
        t = np.linspace(0.0, step, n_step, endpoint=False)

        # Baixo synth pulsante
        if fb > 0:
            env_b = np.exp(-5.2 * t / step)
            saw_b = 2.0 * ((fb * t) % 1.0) - 1.0
            sub_b = np.sin(2.0 * np.pi * fb * 0.5 * t)
            mix[i0:i1] += (0.34 * saw_b + 0.16 * sub_b) * env_b

        # Melodia arcade lead com brilho
        if fl > 0:
            env_l = np.exp(-3.8 * t / step)
            sq_l = np.sign(np.sin(2.0 * np.pi * fl * t))
            tri_l = np.sin(2.0 * np.pi * fl * 2.0 * t) * 0.25
            mix[i0:i1] += 0.18 * (sq_l + tri_l) * env_l

        # Acorde pad a cada 8 steps
        acorde = acordes_hz[(i // 8) % len(acordes_hz)]
        if acorde:
            pad = np.zeros(n_step, dtype=np.float32)
            for fa in acorde:
                pad += np.sin(2.0 * np.pi * fa * t)
            mix[i0:i1] += 0.065 * pad

        # Bateria arcade
        if i % 4 == 0:
            f_kick = np.linspace(130.0, 36.0, n_step)
            kick = np.sin(2.0 * np.pi * np.cumsum(f_kick) / sr) * np.exp(-14.0 * t / step)
            mix[i0:i1] += (0.44 if bateria_intensa else 0.30) * kick
        elif i % 4 == 2:
            snare = rng.uniform(-1.0, 1.0, n_step) * np.exp(-13.0 * t / step)
            mix[i0:i1] += (0.24 if bateria_intensa else 0.14) * snare
        else:
            hat = rng.uniform(-1.0, 1.0, n_step) * np.exp(-26.0 * t / step)
            mix[i0:i1] += (0.09 if bateria_intensa else 0.05) * hat

    return np.clip(mix, -1.0, 1.0)


def _trilha_menu(sr=22050):
    baixo = [
        73.42, 0, 73.42, 87.31, 98.00, 0, 110.00, 98.00,
        65.41, 0, 65.41, 73.42, 82.41, 0, 98.00, 82.41,
    ] * 2
    lead = [
        293.66, 0, 349.23, 440.00, 392.00, 0, 349.23, 329.63,
        261.63, 0, 329.63, 392.00, 440.00, 0, 392.00, 0,
        293.66, 0, 349.23, 440.00, 523.25, 0, 440.00, 392.00,
        349.23, 0, 329.63, 293.66, 261.63, 0, 293.66, 0,
    ]
    acordes = [(146.83, 174.61, 220.0), (130.81, 164.81, 196.0)]
    return _sintetizar_trilha(116.0, baixo, lead, acordes, bateria_intensa=False, sr=sr)


def _trilha_fase(sr=22050):
    baixo = [
        82.41, 82.41, 98.00, 82.41, 110.00, 82.41, 123.47, 110.00,
        82.41, 82.41, 98.00, 82.41, 130.81, 123.47, 110.00, 98.00,
        65.41, 65.41, 82.41, 65.41, 98.00, 82.41, 73.42, 65.41,
        73.42, 73.42, 82.41, 98.00, 110.00, 98.00, 82.41, 73.42,
    ]
    lead = [
        329.63, 0, 392.00, 329.63, 440.00, 0, 493.88, 440.00,
        392.00, 0, 329.63, 293.66, 329.63, 392.00, 440.00, 0,
        261.63, 0, 329.63, 392.00, 440.00, 0, 392.00, 329.63,
        293.66, 329.63, 392.00, 440.00, 493.88, 440.00, 392.00, 0,
    ]
    acordes = [
        (164.81, 196.00, 246.94),
        (164.81, 196.00, 246.94),
        (130.81, 164.81, 196.00),
        (146.83, 185.00, 220.00),
    ]
    return _sintetizar_trilha(136.0, baixo, lead, acordes, bateria_intensa=True, sr=sr)


def _trilha_boss(sr=22050):
    baixo = [
        73.42, 73.42, 77.78, 73.42, 87.31, 73.42, 98.00, 87.31,
        73.42, 73.42, 110.00, 103.83, 98.00, 87.31, 77.78, 73.42,
        65.41, 65.41, 73.42, 65.41, 87.31, 82.41, 77.78, 73.42,
        73.42, 87.31, 98.00, 110.00, 116.54, 110.00, 98.00, 87.31,
    ]
    lead = [
        293.66, 311.13, 293.66, 0, 349.23, 0, 440.00, 415.30,
        392.00, 0, 349.23, 311.13, 293.66, 0, 261.63, 293.66,
        349.23, 392.00, 440.00, 0, 466.16, 440.00, 392.00, 349.23,
        440.00, 0, 466.16, 523.25, 587.33, 0, 440.00, 0,
    ]
    acordes = [
        (146.83, 174.61, 220.00),
        (146.83, 185.00, 233.08),
        (130.81, 155.56, 196.00),
        (146.83, 174.61, 233.08),
    ]
    return _sintetizar_trilha(154.0, baixo, lead, acordes, bateria_intensa=True, sr=sr)


class GerenciadorAudio:
    """Gerencia trilhas sonoras dinamicas (menu/fase/boss) e efeitos arcade sintetizados."""

    def __init__(self):
        self.habilitado = False
        self.mutado = False
        self.sons = {}
        self.trilhas = {}
        self.trilhas_arquivos = {
            "menu": "sons/Select Your Weapon.mp3",
            "fase": "sons/Nightmare on Main St.mp3",
            "boss": "sons/Mutant Zombie Boss.mp3",
        }
        self.usando_mp3 = False
        self.trilha_atual = None
        self.canal_musica = None

        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
            pygame.mixer.set_num_channels(16)
            self.habilitado = True
        except Exception:
            self.habilitado = False

        nomes = [
            "pulo", "soco", "voadora", "poder", "poder_raio", "poder_fogo",
            "explosao", "desvio", "dano", "morte", "item", "ponto",
            "tempo_alerta", "boss_alerta", "cadillac", "vitoria", "gameover",
            "zumbi_hit", "zumbi_morte", "boss_morte", "selecionar",
        ]
        for nome in nomes:
            self.sons[nome] = _SomMudo()
        for tema in ("menu", "fase", "boss"):
            self.trilhas[tema] = _SomMudo()

        if not self.habilitado:
            return

        originais = {
            "pulo": "sons/pulo.wav",
            "morte": "sons/morte.wav",
            "ponto": "sons/ponto.wav",
        }
        for chave, caminho in originais.items():
            if os.path.exists(caminho):
                try:
                    s = pygame.mixer.Sound(caminho)
                    s.set_volume(0.45)
                    self.sons[chave] = s
                except Exception:
                    pass

        try:
            if isinstance(self.sons["pulo"], _SomMudo):
                self.sons["pulo"] = _para_sound(_sintetizar_sweep(0.14, 220, 560, "square", decay=4.5), volume=0.35)
            self.sons["soco"] = _para_sound(_sintetizar_sweep(0.09, 260, 75, "square", ruido=0.35, decay=7.0), volume=0.42)
            self.sons["zumbi_hit"] = _para_sound(_sintetizar_sweep(0.12, 180, 55, "saw", ruido=0.45, decay=6.5), volume=0.40)
            self.sons["zumbi_morte"] = _para_sound(_sintetizar_zumbi_morte(), volume=0.52)
            self.sons["boss_morte"] = _para_sound(_sintetizar_boss_morte(), volume=0.62)
            self.sons["voadora"] = _para_sound(_sintetizar_sweep(0.24, 520, 110, "saw", ruido=0.30, decay=3.8), volume=0.48)
            self.sons["poder"] = _para_sound(_sintetizar_sweep(0.28, 760, 190, "saw", ruido=0.15, decay=3.2), volume=0.46)
            self.sons["poder_raio"] = _para_sound(_sintetizar_sweep(0.24, 1180, 320, "square", ruido=0.22, decay=3.8), volume=0.44)
            self.sons["poder_fogo"] = _para_sound(_sintetizar_sweep(0.36, 360, 75, "saw", ruido=0.38, decay=2.8), volume=0.50)
            self.sons["explosao"] = _para_sound(_sintetizar_explosao(0.42), volume=0.52)
            self.sons["desvio"] = _para_sound(_sintetizar_sweep(0.13, 420, 160, "sine", ruido=0.45, decay=5.0), volume=0.34)
            self.sons["dano"] = _para_sound(_sintetizar_sweep(0.22, 190, 55, "saw", ruido=0.25, decay=4.0), volume=0.50)
            self.sons["item"] = _para_sound(_sintetizar_arpejo([523.25, 659.25, 783.99, 1046.5], 0.055), volume=0.40)
            self.sons["selecionar"] = _para_sound(_sintetizar_arpejo([440.0, 659.25], 0.045), volume=0.36)
            self.sons["tempo_alerta"] = _para_sound(_sintetizar_arpejo([880.0, 660.0], 0.06, tipo="square"), volume=0.36)
            self.sons["boss_alerta"] = _para_sound(_sintetizar_arpejo([220.0, 277.18, 220.0, 277.18, 196.0], 0.11, tipo="saw"), volume=0.46)
            self.sons["cadillac"] = _para_sound(_sintetizar_cadillac(), volume=0.52)
            self.sons["vitoria"] = _para_sound(_sintetizar_arpejo([523.25, 659.25, 783.99, 1046.5, 1318.5], 0.095), volume=0.45)
            self.sons["gameover"] = _para_sound(_sintetizar_arpejo([392.0, 349.23, 329.63, 261.63, 196.0], 0.13, tipo="saw"), volume=0.45)

            # So sintetiza trilhas fallback para os temas que nao tiverem MP3 em sons/
            if not os.path.exists(self.trilhas_arquivos["menu"]):
                self.trilhas["menu"] = _para_sound(_trilha_menu(), volume=0.20)
            if not os.path.exists(self.trilhas_arquivos["fase"]):
                self.trilhas["fase"] = _para_sound(_trilha_fase(), volume=0.22)
            if not os.path.exists(self.trilhas_arquivos["boss"]):
                self.trilhas["boss"] = _para_sound(_trilha_boss(), volume=0.24)
        except Exception:
            pass

    def tocar(self, nome):
        if not self.habilitado or self.mutado:
            return
        som = self.sons.get(nome)
        if som is not None:
            try:
                som.play()
            except Exception:
                pass

    def tocar_musica(self, tema="fase"):
        if not self.habilitado:
            return
        if self.trilha_atual == tema:
            if self.usando_mp3 and pygame.mixer.music.get_busy():
                return
            if (not self.usando_mp3) and self.canal_musica is not None and self.canal_musica.get_busy():
                return
        self.trilha_atual = tema
        if self.mutado:
            return
        caminho_mp3 = self.trilhas_arquivos.get(tema)
        if caminho_mp3 and os.path.exists(caminho_mp3):
            try:
                if self.canal_musica is not None:
                    self.canal_musica.stop()
                pygame.mixer.music.load(caminho_mp3)
                pygame.mixer.music.set_volume(0.45 if tema != "boss" else 0.52)
                pygame.mixer.music.play(-1)
                self.usando_mp3 = True
                return
            except Exception:
                self.usando_mp3 = False
        try:
            pygame.mixer.music.stop()
            if self.canal_musica is not None:
                self.canal_musica.stop()
            trilha = self.trilhas.get(tema)
            if trilha is not None:
                self.canal_musica = trilha.play(loops=-1)
                self.usando_mp3 = False
        except Exception:
            pass

    def iniciar_musica(self):
        self.tocar_musica(self.trilha_atual or "fase")

    def parar_musica(self):
        try:
            pygame.mixer.music.stop()
        except Exception:
            pass
        try:
            if self.canal_musica is not None:
                self.canal_musica.stop()
        except Exception:
            pass

    def alternar_mudo(self):
        self.mutado = not self.mutado
        if self.mutado:
            self.parar_musica()
        else:
            self.tocar_musica(self.trilha_atual or "menu")
        return self.mutado
