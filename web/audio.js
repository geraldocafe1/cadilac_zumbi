/* CADILLAC ZUMBI WEB - Motor de Audio: 3 Trilhas MP3 + Efeitos Arcade Web Audio API */

class ArcadeAudio {
  constructor() {
    this.mutado = false;
    this.ctx = null;
    this.musicaAtual = null;
    this.musicaDesejada = "menu";
    this.desbloqueado = false;

    this.tracks = {
      menu: this._criarAudio("music/menu.mp3", 0.42),
      fase: this._criarAudio("music/fase.mp3", 0.45),
      boss: this._criarAudio("music/boss.mp3", 0.50),
    };
  }

  _criarAudio(src, vol) {
    const a = new Audio(src);
    a.loop = true;
    a.preload = "auto";
    a.volume = vol;
    return a;
  }

  desbloquear() {
    if (!this.ctx) {
      const AudioCtx = window.AudioContext || window.webkitAudioContext;
      if (AudioCtx) this.ctx = new AudioCtx();
    }
    if (this.ctx && this.ctx.state === "suspended") {
      this.ctx.resume().catch(() => {});
    }
    if (!this.desbloqueado) {
      this.desbloqueado = true;
      if (!this.mutado && this.musicaDesejada) {
        this._iniciarFaixa(this.musicaDesejada);
      }
    }
  }

  alternarMudo() {
    this.mutado = !this.mutado;
    if (this.mutado) {
      this.pararMusica();
    } else {
      this.desbloquear();
      if (this.musicaDesejada) this._iniciarFaixa(this.musicaDesejada);
    }
    const btn = document.getElementById("btn-sound");
    if (btn) btn.textContent = this.mutado ? "🔇 MUDO" : "🔊 SOM";
    return this.mutado;
  }

  tocarMusica(nome) {
    this.musicaDesejada = nome;
    if (this.mutado || !this.desbloqueado) return;
    if (this.musicaAtual === nome && this.tracks[nome] && !this.tracks[nome].paused) return;
    this._iniciarFaixa(nome);
  }

  _iniciarFaixa(nome) {
    this.pararMusica();
    const tr = this.tracks[nome];
    if (!tr) return;
    this.musicaAtual = nome;
    try {
      tr.currentTime = 0;
      tr.play().catch(() => {});
    } catch (_) {}
  }

  pararMusica() {
    Object.values(this.tracks).forEach((a) => {
      try { a.pause(); } catch (_) {}
    });
    this.musicaAtual = null;
  }

  tocar(nome) {
    if (this.mutado || !this.ctx) return;
    const now = this.ctx.currentTime;
    try {
      switch (nome) {
        case "pulo":
          this._sweep(220, 560, 0.14, "square", 0.14, now);
          break;
        case "esquiva":
          this._sweep(480, 190, 0.11, "triangle", 0.12, now);
          break;
        case "soco":
          this._noise(0.08, 0.16, now);
          this._sweep(240, 85, 0.08, "sawtooth", 0.14, now);
          break;
        case "voadora":
          this._sweep(300, 680, 0.10, "sawtooth", 0.16, now);
          this._noise(0.14, 0.14, now + 0.03);
          break;
        case "poder":
          this._sweep(260, 960, 0.24, "sawtooth", 0.18, now);
          this._sweep(520, 1280, 0.24, "triangle", 0.12, now + 0.04);
          break;
        case "hit":
          this._sweep(190, 65, 0.09, "square", 0.20, now);
          this._noise(0.06, 0.18, now);
          break;
        case "dano":
          this._sweep(170, 55, 0.22, "sawtooth", 0.22, now);
          this._noise(0.16, 0.18, now);
          break;
        case "zumbi_morte":
          this._sweep(260, 62, 0.34, "sawtooth", 0.22, now);
          this._sweep(180, 48, 0.36, "square", 0.15, now + 0.04);
          this._noise(0.18, 0.14, now + 0.06);
          break;
        case "boss_morte":
          for (let i = 0; i < 4; i++) {
            this._noise(0.24, 0.22, now + i * 0.16);
            this._sweep(280 - i * 45, 36, 0.32, "sawtooth", 0.22, now + i * 0.16);
          }
          break;
        case "explosao":
          this._noise(0.32, 0.26, now);
          this._sweep(140, 32, 0.32, "sawtooth", 0.22, now);
          break;
        case "cadillac":
          this._sweep(85, 220, 0.22, "sawtooth", 0.22, now);
          this._sweep(220, 130, 0.22, "sawtooth", 0.18, now + 0.22);
          break;
        case "item":
          this._tone(523, 0.09, "triangle", 0.16, now);
          this._tone(659, 0.09, "triangle", 0.16, now + 0.08);
          this._tone(784, 0.14, "triangle", 0.18, now + 0.16);
          break;
        case "ponto":
          this._tone(660, 0.08, "square", 0.12, now);
          this._tone(990, 0.12, "square", 0.14, now + 0.08);
          break;
        case "selecionar":
          this._tone(540, 0.07, "square", 0.11, now);
          break;
        case "boss_alerta":
          for (let i = 0; i < 3; i++) {
            this._sweep(440, 720, 0.16, "sawtooth", 0.16, now + i * 0.2);
          }
          break;
        case "tempo_alerta":
          this._tone(880, 0.07, "square", 0.12, now);
          break;
        case "gameover":
          [392, 349, 311, 261].forEach((f, i) => this._tone(f, 0.22, "sawtooth", 0.16, now + i * 0.2));
          break;
        case "vitoria":
          [523, 659, 784, 1046].forEach((f, i) => this._tone(f, 0.2, "triangle", 0.18, now + i * 0.14));
          break;
      }
    } catch (_) {}
  }

  _tone(freq, dur, type, vol, start) {
    const osc = this.ctx.createOscillator();
    const g = this.ctx.createGain();
    osc.type = type;
    osc.frequency.setValueAtTime(freq, start);
    g.gain.setValueAtTime(vol, start);
    g.gain.exponentialRampToValueAtTime(0.001, start + dur);
    osc.connect(g);
    g.connect(this.ctx.destination);
    osc.start(start);
    osc.stop(start + dur);
  }

  _sweep(f1, f2, dur, type, vol, start) {
    const osc = this.ctx.createOscillator();
    const g = this.ctx.createGain();
    osc.type = type;
    osc.frequency.setValueAtTime(f1, start);
    osc.frequency.exponentialRampToValueAtTime(Math.max(20, f2), start + dur);
    g.gain.setValueAtTime(vol, start);
    g.gain.exponentialRampToValueAtTime(0.001, start + dur);
    osc.connect(g);
    g.connect(this.ctx.destination);
    osc.start(start);
    osc.stop(start + dur);
  }

  _noise(dur, vol, start) {
    const sr = this.ctx.sampleRate;
    const len = Math.max(1, Math.floor(sr * dur));
    const buf = this.ctx.createBuffer(1, len, sr);
    const data = buf.getChannelData(0);
    for (let i = 0; i < len; i++) data[i] = Math.random() * 2 - 1;
    const src = this.ctx.createBufferSource();
    src.buffer = buf;
    const g = this.ctx.createGain();
    g.gain.setValueAtTime(vol, start);
    g.gain.exponentialRampToValueAtTime(0.001, start + dur);
    src.connect(g);
    g.connect(this.ctx.destination);
    src.start(start);
    src.stop(start + dur);
  }
}
