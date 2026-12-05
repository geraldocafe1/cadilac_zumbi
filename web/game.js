/* CADILLAC ZUMBI WEB - Motor 2.5D Completo 60 FPS (HTML5 Canvas) */

(function () {
  "use strict";

  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const rand = (a, b) => a + Math.random() * (b - a);
  const randChoice = (arr) => arr[Math.floor(Math.random() * arr.length)];
  const fmt6 = (n) => String(Math.max(0, Math.floor(n))).padStart(6, "0");

  // ==================== CARREGADOR DE SPRITES ====================
  const sprites = {};
  const spritesFlip = {};

  function criarFlip(img) {
    const c = document.createElement("canvas");
    c.width = img.naturalWidth || img.width;
    c.height = img.naturalHeight || img.height;
    const g = c.getContext("2d");
    g.translate(c.width, 0);
    g.scale(-1, 1);
    g.drawImage(img, 0, 0);
    return c;
  }

  function carregarTodosSprites(onProgress) {
    const entries = Object.entries(SPRITE_MANIFEST);
    let carregados = 0;
    return new Promise((resolve) => {
      entries.forEach(([key, url]) => {
        const img = new Image();
        img.onload = () => {
          sprites[key] = img;
          spritesFlip[key] = criarFlip(img);
          carregados++;
          onProgress(carregados, entries.length, key);
          if (carregados >= entries.length) resolve();
        };
        img.onerror = () => {
          carregados++;
          onProgress(carregados, entries.length, key);
          if (carregados >= entries.length) resolve();
        };
        img.src = url;
      });
    });
  }

  // ==================== ENTIDADES ====================
  class Particula {
    constructor(x, y, vx, vy, cor, raio, vida, grav = 700) {
      this.x = x; this.y = y; this.vx = vx; this.vy = vy;
      this.cor = cor; this.raio = raio; this.vida = vida; this.vidaMax = vida; this.grav = grav;
    }
    update(dt) {
      this.vida -= dt;
      this.vy += this.grav * dt;
      this.x += this.vx * dt;
      this.y += this.vy * dt;
      return this.vida > 0;
    }
  }

  class TextoFlutuante {
    constructor(x, y, texto, cor, tam = 22) {
      this.x = x; this.y = y; this.texto = texto; this.cor = cor; this.tam = tam;
      this.vida = 0.95; this.vidaMax = 0.95;
    }
    update(dt) {
      this.vida -= dt;
      this.y -= 56 * dt;
      return this.vida > 0;
    }
  }

  class OndaChoque {
    constructor(x, z, dano, cor = COR.LARANJA) {
      this.x = x; this.z = z; this.dano = dano; this.cor = cor;
      this.raio = 24; this.raioMax = 260; this.vel = 420;
      this.ativo = true;
      this.atingidos = new Set();
    }
    update(dt) {
      this.raio += this.vel * dt;
      if (this.raio >= this.raioMax) this.ativo = false;
    }
  }

  class ItemColetavel {
    constructor(x, z, tipo) {
      this.x = x; this.z = z; this.y = 18; this.vy = 260;
      this.tipo = tipo;
      this.tempo = 0; this.vida = 14;
    }
    update(dt) {
      this.tempo += dt;
      this.vida -= dt;
      if (this.y > 0 || this.vy > 0) {
        this.vy -= GRAVIDADE * 0.7 * dt;
        this.y += this.vy * dt;
        if (this.y < 0) { this.y = 0; this.vy = 0; }
      }
      return this.vida > 0;
    }
  }

  class ObstaculoRua {
    constructor(x, z, tipo) {
      this.x = x; this.z = z; this.tipo = tipo;
      this.quebravel = tipo === "barril";
      this.hp = tipo === "barril" ? 20 : 9999;
      this.destruido = false;
      this.hitFlash = 0;
      const dim = {
        barril: [42, 54, 48],
        carro: [120, 62, 54],
        barricada: [78, 56, 52],
        poca_acida: [90, 26, 16],
        espinhos: [66, 36, 32],
      }[tipo] || [50, 40, 40];
      this.larg = dim[0]; this.prof = dim[1]; this.alturaPulo = dim[2];
    }
    update(dt) {
      if (this.hitFlash > 0) this.hitFlash = Math.max(0, this.hitFlash - dt);
    }
    levarDano(dano) {
      if (!this.quebravel || this.destruido) return false;
      this.hp -= dano; this.hitFlash = 0.14;
      if (this.hp <= 0) { this.destruido = true; return true; }
      return false;
    }
  }

  class Projetil {
    constructor(x, z, y, vx, vz, dono, tipo, dano) {
      this.x = x; this.z = z; this.y = y; this.vx = vx; this.vz = vz;
      this.dono = dono; this.tipo = tipo; this.dano = dano;
      this.tempo = 0; this.vida = 2.6; this.ativo = true;
      this.vy = tipo === "acido" ? 310 : 0;
      this.raio = tipo === "meteoro_fogo" ? 28 : (tipo === "onda_azul" ? 20 : 15);
    }
    update(dt) {
      this.tempo += dt; this.vida -= dt;
      this.x += this.vx * dt; this.z += this.vz * dt;
      if (this.tipo === "acido") {
        this.vy -= 980 * dt;
        this.y += this.vy * dt;
        if (this.y <= 0) { this.ativo = false; return "explodir_acido"; }
      }
      if (this.vida <= 0) this.ativo = false;
      return null;
    }
  }

  class BombaMotoqueiro {
    constructor(x, z, vx, vz, dano = 24) {
      this.x = x; this.z = z; this.y = 42;
      this.vx = vx; this.vz = vz; this.vy = 260;
      this.dano = dano; this.tempo = 0; this.fuse = 1.15; this.ativo = true;
    }
    update(dt) {
      this.tempo += dt; this.fuse -= dt;
      this.x += this.vx * dt;
      this.z = clamp(this.z + this.vz * dt, Z_MIN + 10, Z_MAX - 10);
      if (this.y > 0 || this.vy > 0) {
        this.vy -= 1150 * dt;
        this.y += this.vy * dt;
        if (this.y <= 0) { this.y = 0; this.vy = -this.vy * 0.35; this.vx *= 0.55; if (Math.abs(this.vy) < 40) this.vy = 0; }
      }
      if (this.fuse <= 0) { this.ativo = false; return "explodir"; }
      return null;
    }
  }

  class MotoqueiroVilao {
    constructor(x, z, direcao = -1, faseNum = 1, difCfg = DIFICULDADES_CONFIG[1]) {
      this.x = x; this.z = z; this.y = 0; this.direcao = direcao;
      this.hpMax = Math.round((95 + faseNum * 22) * difCfg.hpMult);
      this.hp = this.hpMax;
      this.velX = (255 + faseNum * 20) * difCfg.velMult;
      this.danoMult = difCfg.danoMult;
      this.tempo = 0; this.morto = false; this.ativo = true;
      this.morteTimer = 0; this.hitFlash = 0; this.cdBomba = rand(0.75, 1.35);
      this.cdColisao = 0; this.zAlvo = z;
      this.nome = "MOTOQUEIRO BOMBA";
    }
    levarDano(dano, empX) {
      if (this.morto) return false;
      this.hp = Math.max(0, this.hp - dano);
      this.hitFlash = 0.14;
      this.x += empX * 0.28;
      if (this.hp <= 0) { this.morto = true; this.morteTimer = 0.55; return true; }
      return false;
    }
    update(dt, alvos, minX, maxX) {
      this.tempo += dt;
      if (this.hitFlash > 0) this.hitFlash = Math.max(0, this.hitFlash - dt);
      if (this.cdColisao > 0) this.cdColisao = Math.max(0, this.cdColisao - dt);
      if (this.morto) {
        this.morteTimer -= dt;
        if (this.morteTimer <= 0) this.ativo = false;
        return null;
      }
      this.x += this.direcao * this.velX * dt;
      if (Math.abs(this.z - this.zAlvo) < 8 && alvos.length) {
        const alvo = alvos[0];
        this.zAlvo = clamp(alvo.z + rand(-48, 48), Z_MIN + 18, Z_MAX - 16);
      }
      this.z += Math.sign(this.zAlvo - this.z) * Math.min(Math.abs(this.zAlvo - this.z), 120 * dt);
      if (this.x < minX - 60) this.direcao = 1;
      if (this.x > maxX + 60) this.direcao = -1;

      this.cdBomba -= dt;
      if (this.cdBomba <= 0 && alvos.length) {
        this.cdBomba = rand(1.45, 2.25);
        return {
          tipo: "bomba",
          bomba: new BombaMotoqueiro(
            this.x - this.direcao * 24,
            this.z,
            -this.direcao * rand(75, 145),
            rand(-30, 30),
            Math.round(22 * this.danoMult)
          ),
        };
      }
      return null;
    }
  }

  class Zumbi {
    constructor(x, z, tipo, difCfg = DIFICULDADES_CONFIG[1]) {
      this.x = x; this.z = z; this.y = 0; this.vx = 0; this.vy = 0;
      this.tipo = tipo; this.direcao = -1; this.tempo = rand(0, 4);
      const base = {
        andarilho: { nome: "Zumbi Andarilho", hp: 48, vel: 112, dano: 11, pts: 120, sp: "zumbi_andarilho" },
        corredor:  { nome: "Zumbi Corredor",  hp: 36, vel: 192, dano: 14, pts: 160, sp: "zumbi_corredor" },
        cuspidor:  { nome: "Zumbi Cuspidor",  hp: 58, vel: 95,  dano: 15, pts: 190, sp: "zumbi_cuspidor" },
      }[tipo] || { nome: "Zumbi", hp: 48, vel: 112, dano: 11, pts: 120, sp: "zumbi_andarilho" };
      this.nome = base.nome;
      this.spriteKey = base.sp;
      this.hpMax = Math.max(15, Math.round(base.hp * difCfg.hpMult));
      this.hp = this.hpMax;
      this.vel = base.vel * difCfg.velMult;
      this.dano = Math.max(6, Math.round(base.dano * difCfg.danoMult));
      this.pontos = base.pts;
      this.ativo = true; this.morto = false; this.morteTimer = 0;
      this.hitFlash = 0; this.stun = 0; this.cdAtaque = rand(0.6, 1.2);
    }
    levarDano(dano, empX, empY = 0) {
      if (this.morto) return false;
      this.hp = Math.max(0, this.hp - dano);
      this.hitFlash = 0.14; this.stun = 0.24;
      this.vx = empX;
      if (empY > 0) this.vy = empY;
      if (this.hp <= 0) { this.morto = true; this.morteTimer = 0.5; this.vy = Math.max(this.vy, 240); return true; }
      return false;
    }
    update(dt, alvos, minX, maxX) {
      this.tempo += dt;
      if (this.hitFlash > 0) this.hitFlash = Math.max(0, this.hitFlash - dt);
      if (this.cdAtaque > 0) this.cdAtaque = Math.max(0, this.cdAtaque - dt);
      if (this.y > 0 || this.vy > 0) {
        this.vy -= GRAVIDADE * dt;
        this.y += this.vy * dt;
        if (this.y < 0) { this.y = 0; this.vy = 0; }
      }
      if (this.morto) {
        this.x += this.vx * dt; this.vx *= Math.pow(0.08, dt);
        this.morteTimer -= dt;
        if (this.morteTimer <= 0) this.ativo = false;
        return null;
      }
      if (this.stun > 0) {
        this.stun -= dt;
        this.x = clamp(this.x + this.vx * dt, minX - 180, maxX + 180);
        this.vx *= Math.pow(0.04, dt);
        return null;
      }
      if (!alvos.length) return null;
      let alvo = alvos[0];
      let melhor = Math.hypot(alvo.x - this.x, (alvo.z - this.z) * 2);
      for (let i = 1; i < alvos.length; i++) {
        const d = Math.hypot(alvos[i].x - this.x, (alvos[i].z - this.z) * 2);
        if (d < melhor) { melhor = d; alvo = alvos[i]; }
      }
      const dx = alvo.x - this.x;
      const dz = alvo.z - this.z;
      this.direcao = dx >= 0 ? 1 : -1;

      if (this.tipo === "cuspidor" && Math.abs(dx) > 190 && Math.abs(dx) < 520 && Math.abs(dz) < 38 && this.cdAtaque <= 0) {
        this.cdAtaque = rand(2.1, 3.0);
        return {
          tipo: "projetil",
          proj: new Projetil(this.x + this.direcao * 26, this.z, 54, this.direcao * 350, dz * 0.45, "inimigo", "acido", this.dano),
        };
      }

      if (Math.abs(dx) < 62 && Math.abs(dz) < 28 && this.cdAtaque <= 0 && alvo.y < 36) {
        this.cdAtaque = 1.05;
        return { tipo: "melee", alvo, dano: this.dano, dir: this.direcao };
      }

      const distAlvo = this.tipo === "cuspidor" ? 260 : 52;
      if (Math.abs(dx) > distAlvo) this.x += Math.sign(dx) * this.vel * dt;
      if (Math.abs(dz) > 12) this.z += Math.sign(dz) * (this.vel * 0.65) * dt;
      this.z = clamp(this.z, Z_MIN, Z_MAX);
      return null;
    }
  }

  class ChefaoVilao {
    constructor(x, z, bossCfg, multHp = 1.0, difCfg = DIFICULDADES_CONFIG[1]) {
      this.cfg = bossCfg;
      this.id = bossCfg.id;
      this.nome = bossCfg.nome;
      this.titulo = bossCfg.titulo;
      this.cor = bossCfg.cor;
      this.spriteKey = bossCfg.spriteKey;
      this.hpMax = Math.round(bossCfg.hp * multHp * difCfg.hpMult);
      this.hp = this.hpMax;
      this.vel = bossCfg.velocidade * difCfg.velMult;
      this.danoMult = difCfg.danoMult;
      this.cdMult = difCfg.bossCdMult;

      this.x = x; this.z = z; this.y = 0; this.vx = 0; this.vy = 0;
      this.direcao = -1; this.tempo = 0;
      this.ativo = true; this.morto = false; this.morteTimer = 0;
      this.hitFlash = 0; this.stun = 0;
      this.estado = "perseguir"; this.estadoTimer = 0;
      this.acaoCd = 1.6 * this.cdMult;
      this.meleeCd = 0.8;
      this.furia = false; this.invocouReforco = false;
    }
    levarDano(dano, empX) {
      if (this.morto) return false;
      this.hp = Math.max(0, this.hp - dano);
      this.hitFlash = 0.14;
      if (this.estado === "perseguir") this.x += empX * 0.25;
      if (!this.furia && this.hp <= this.hpMax * 0.5) {
        this.furia = true;
        this.vel *= 1.18;
      }
      if (this.hp <= 0) { this.morto = true; this.morteTimer = 1.1; return true; }
      return false;
    }
    update(dt, alvos, minX, maxX) {
      this.tempo += dt;
      const evs = [];
      if (this.hitFlash > 0) this.hitFlash = Math.max(0, this.hitFlash - dt);
      if (this.meleeCd > 0) this.meleeCd = Math.max(0, this.meleeCd - dt);

      if (this.morto) {
        this.morteTimer -= dt;
        if (this.morteTimer <= 0) this.ativo = false;
        return evs;
      }

      if (this.furia && !this.invocouReforco) {
        this.invocouReforco = true;
        evs.push({ tipo: "reforcos", x: this.x, z: this.z });
      }

      if (!alvos.length) return evs;
      let alvo = alvos[0];
      let md = Math.hypot(alvo.x - this.x, alvo.z - this.z);
      for (let i = 1; i < alvos.length; i++) {
        const d = Math.hypot(alvos[i].x - this.x, alvos[i].z - this.z);
        if (d < md) { md = d; alvo = alvos[i]; }
      }
      const dx = alvo.x - this.x;
      const dz = alvo.z - this.z;

      if (this.estado === "perseguir") {
        this.direcao = dx >= 0 ? 1 : -1;
        if (Math.abs(dx) > 78) this.x += Math.sign(dx) * this.vel * dt;
        if (Math.abs(dz) > 14) this.z += Math.sign(dz) * (this.vel * 0.65) * dt;
        this.z = clamp(this.z, Z_MIN + 8, Z_MAX - 6);
        this.x = clamp(this.x, minX + 60, maxX - 60);

        if (Math.abs(dx) < 85 && Math.abs(dz) < 34 && this.meleeCd <= 0 && alvo.y < 42) {
          this.meleeCd = 0.95;
          evs.push({ tipo: "melee", alvo, dano: Math.round(20 * this.danoMult), dir: this.direcao });
        }

        this.acaoCd -= dt;
        if (this.acaoCd <= 0) {
          const fator = (this.furia ? 0.72 : 1.0) * this.cdMult;
          if (this.id === "necro") {
            if (Math.random() < 0.62) {
              const n = this.furia ? 3 : 2;
              for (let i = 0; i < n; i++) {
                evs.push({
                  tipo: "projetil",
                  proj: new Projetil(this.x + this.direcao * 30, this.z, 76, this.direcao * (290 + i * 85), (i - 1) * 40, "inimigo", "acido", Math.round(18 * this.danoMult)),
                });
              }
              evs.push({ tipo: "aviso", texto: "CHUVA ACIDA!" });
              this.acaoCd = 2.4 * fator;
            } else {
              this.estado = "investida"; this.estadoTimer = 0.82;
              this.vx = this.direcao * 450;
              evs.push({ tipo: "aviso", texto: "INVESTIDA MUTANTE!" });
              this.acaoCd = 2.5 * fator;
            }
          } else if (this.id === "carniceiro") {
            if (Math.random() < 0.55) {
              this.estado = "salto"; this.vy = 820; this.vx = this.direcao * 240;
              evs.push({ tipo: "aviso", texto: "SALTO ESMAGADOR! PULE!" });
              this.acaoCd = 2.6 * fator;
            } else {
              this.estado = "investida"; this.estadoTimer = 0.88;
              this.vx = this.direcao * 510;
              evs.push({ tipo: "aviso", texto: "CARGA FURIOSA!" });
              this.acaoCd = 2.4 * fator;
            }
          } else if (this.id === "capitao") {
            const r = Math.random();
            if (r < 0.42) {
              const n = this.furia ? 4 : 3;
              for (let i = 0; i < n; i++) {
                evs.push({
                  tipo: "projetil",
                  proj: new Projetil(this.x + this.direcao * 32, this.z, 84, this.direcao * (270 + i * 75), (i - 1.5) * 42, "inimigo", "acido", Math.round(20 * this.danoMult)),
                });
              }
              evs.push({ tipo: "aviso", texto: "BARRAGEM DE PRAGA!" });
              this.acaoCd = 2.2 * fator;
            } else if (r < 0.75) {
              this.estado = "salto"; this.vy = 860; this.vx = this.direcao * 270;
              evs.push({ tipo: "aviso", texto: "ANCORA DO ABISMO! PULE!" });
              this.acaoCd = 2.4 * fator;
            } else {
              this.estado = "investida"; this.estadoTimer = 0.86;
              this.vx = this.direcao * 530;
              evs.push({ tipo: "aviso", texto: "AVANCO CORSARIO!" });
              this.acaoCd = 2.2 * fator;
            }
          } else if (this.id === "ciborgue") {
            const r = Math.random();
            if (r < 0.48) {
              [-95, 0, 95].forEach((vz) => {
                evs.push({
                  tipo: "projetil",
                  proj: new Projetil(this.x + this.direcao * 40, this.z, 76, this.direcao * 470, vz, "inimigo", "plasma", Math.round(22 * this.danoMult)),
                });
              });
              evs.push({ tipo: "aviso", texto: "RAJADA DE PLASMA!" });
              this.acaoCd = 2.1 * fator;
            } else if (r < 0.78) {
              this.estado = "salto"; this.vy = 880; this.vx = this.direcao * 280;
              evs.push({ tipo: "aviso", texto: "IMPACTO CIBORGUE! PULE!" });
              this.acaoCd = 2.3 * fator;
            } else {
              this.estado = "investida"; this.estadoTimer = 0.85;
              this.vx = this.direcao * 560;
              evs.push({ tipo: "aviso", texto: "TURBO CIBORGUE!" });
              this.acaoCd = 2.1 * fator;
            }
          } else {
            // IMPERADOR OMEGA (Chefe Final!)
            const r = Math.random();
            if (r < 0.46) {
              const raj = this.furia ? [-135, -68, 0, 68, 135] : [-100, -50, 0, 50, 100];
              raj.forEach((vz) => {
                evs.push({
                  tipo: "projetil",
                  proj: new Projetil(this.x + this.direcao * 44, this.z, 84, this.direcao * (this.furia ? 540 : 475), vz, "inimigo", "plasma", Math.round(25 * this.danoMult)),
                });
              });
              evs.push({ tipo: "aviso", texto: "TEMPESTADE OMEGA!" });
              this.acaoCd = 1.95 * fator;
            } else if (r < 0.78) {
              this.estado = "salto"; this.vy = 940; this.vx = this.direcao * 310;
              evs.push({ tipo: "aviso", texto: "COLAPSO OMEGA! PULE!" });
              this.acaoCd = 2.15 * fator;
            } else {
              this.estado = "investida"; this.estadoTimer = 0.85;
              this.vx = this.direcao * (this.furia ? 645 : 590);
              evs.push({ tipo: "aviso", texto: "CARGA SUPERSONICA!" });
              this.acaoCd = 1.9 * fator;
            }
          }
        }
      } else if (this.estado === "investida") {
        this.estadoTimer -= dt;
        this.x = clamp(this.x + this.vx * dt, minX + 55, maxX - 55);
        alvos.forEach((a) => {
          if (Math.abs(a.x - this.x) < 68 && Math.abs(a.z - this.z) < 34 && a.y < 52 && this.meleeCd <= 0) {
            this.meleeCd = 0.65;
            evs.push({ tipo: "melee", alvo: a, dano: Math.round(24 * this.danoMult), dir: Math.sign(this.vx) || 1 });
          }
        });
        if (this.estadoTimer <= 0) { this.estado = "perseguir"; this.vx = 0; }
      } else if (this.estado === "salto") {
        this.x = clamp(this.x + this.vx * dt, minX + 55, maxX - 55);
        this.vy -= GRAVIDADE * dt;
        this.y += this.vy * dt;
        if (this.y <= 0) {
          this.y = 0; this.vy = 0; this.vx = 0; this.estado = "perseguir";
          evs.push({ tipo: "onda", x: this.x, z: this.z, dano: Math.round(24 * this.danoMult), cor: this.cor });
          if (this.id === "imperador") {
            evs.push({ tipo: "onda", x: this.x, z: clamp(this.z + 24, Z_MIN, Z_MAX), dano: Math.round(24 * this.danoMult), cor: COR.CIANO });
          }
        }
      }
      return evs;
    }
  }

  class JogadorHeroi {
    constructor(playerNum, heroiId, vidasIni = 3) {
      this.playerNum = playerNum;
      this.cfg = HEROIS_CONFIG.find((h) => h.id === heroiId) || HEROIS_CONFIG[0];
      this.heroiId = this.cfg.id;
      this.vidas = vidasIni;
      this.pontos = 0;
      this.resetarParaFase(140 + (playerNum - 1) * 55, 462 + (playerNum - 1) * 34, true);
    }
    resetarParaFase(x, z, resetHp = true) {
      this.x = x; this.z = z; this.y = 0; this.vx = 0; this.vy = 0;
      this.direcao = 1;
      this.hpMax = this.cfg.hpMax;
      if (resetHp) this.hp = this.hpMax;
      else this.hp = Math.min(this.hpMax, this.hp + 25);
      this.energia = 100;
      this.cadillacCarga = 45;
      this.noCarro = false; this.carroTimer = 0; this.carroBoost = 0; this.carroHitCd = 0;
      this.estado = "idle"; this.estadoTimer = 0; this.comboEtapa = 0; this.comboCount = 0; this.comboTimer = 0;
      this.invencivel = 0; this.hitFlash = 0; this.animTempo = 0; this.ataqueAcertou = new Set();
    }
    vivo() { return this.hp > 0; }
    sairDoCarro() {
      if (!this.noCarro) return;
      this.noCarro = false; this.carroTimer = 0; this.carroBoost = 0; this.invencivel = Math.max(this.invencivel, 0.7);
    }
    iniciarPulo(audio) {
      if (!this.vivo() || this.y > 0) return;
      if (this.noCarro) {
        this.vy = 590;
        audio.tocar("cadillac");
        return;
      }
      this.vy = this.cfg.pulo;
      this.estado = "pulo";
      audio.tocar("pulo");
    }
    iniciarEsquiva(dx, dz, audio) {
      if (!this.vivo()) return;
      if (this.noCarro) { this.sairDoCarro(); audio.tocar("esquiva"); return; }
      if (this.estado === "esquiva") return;
      this.estado = "esquiva"; this.estadoTimer = 0.34;
      this.invencivel = Math.max(this.invencivel, 0.38);
      this.vx = (dx !== 0 ? Math.sign(dx) : this.direcao) * (this.cfg.velX * 1.65);
      if (dz !== 0) this.z = clamp(this.z + Math.sign(dz) * 44, Z_MIN, Z_MAX);
      audio.tocar("esquiva");
    }
    iniciarSoco(audio) {
      if (!this.vivo()) return;
      if (this.noCarro) { this.carroBoost = 0.65; audio.tocar("cadillac"); return; }
      if (this.y > 12) { this.iniciarVoadora(audio); return; }
      if (this.estado === "soco" && this.estadoTimer > 0.08) return;
      this.comboEtapa = (this.comboEtapa % 3) + 1;
      this.estado = "soco"; this.estadoTimer = 0.24;
      this.ataqueAcertou = new Set();
      audio.tocar("soco");
    }
    iniciarVoadora(audio) {
      if (!this.vivo()) return;
      if (this.noCarro) { this.carroBoost = 0.65; audio.tocar("cadillac"); return; }
      if (this.estado === "voadora") return;
      this.estado = "voadora"; this.estadoTimer = 0.44;
      if (this.y < 14) this.vy = 470;
      this.vx = this.direcao * (this.cfg.velX * 1.75);
      this.ataqueAcertou = new Set();
      audio.tocar("voadora");
    }
    iniciarPoder(projeteis, audio) {
      if (!this.vivo()) return false;
      if (this.noCarro) { this.carroBoost = 0.75; audio.tocar("cadillac"); return true; }
      if (this.energia < this.cfg.poderCusto) return false;
      this.energia -= this.cfg.poderCusto;
      this.estado = "poder"; this.estadoTimer = 0.32;
      const px = this.x + this.direcao * 48;
      if (this.cfg.poderTipo === "raio_duplo") {
        projeteis.push(new Projetil(px, this.z - 12, this.y + 55, this.direcao * 700, -34, this.playerNum, "raio_duplo", this.cfg.danoPoder));
        projeteis.push(new Projetil(px, this.z + 12, this.y + 55, this.direcao * 700, 34, this.playerNum, "raio_duplo", this.cfg.danoPoder));
      } else if (this.cfg.poderTipo === "meteoro_fogo") {
        projeteis.push(new Projetil(px, this.z, this.y + 58, this.direcao * 560, 0, this.playerNum, "meteoro_fogo", this.cfg.danoPoder));
      } else {
        projeteis.push(new Projetil(px, this.z, this.y + 56, this.direcao * 650, 0, this.playerNum, "onda_azul", this.cfg.danoPoder));
      }
      audio.tocar("poder");
      return true;
    }
    entrarNoCadillac(audio) {
      if (!this.vivo() || this.noCarro || this.cadillacCarga < 100) return false;
      this.cadillacCarga = 0;
      this.noCarro = true;
      this.carroTimer = 9.0;
      this.carroBoost = 0.8;
      this.invencivel = 0.9;
      audio.tocar("cadillac");
      return true;
    }
    levarDano(dano, dirX, audio) {
      if (!this.vivo() || this.invencivel > 0) return false;
      if (this.noCarro) {
        this.carroTimer = Math.max(0.3, this.carroTimer - 1.1);
        this.invencivel = 0.5; this.hitFlash = 0.14;
        audio.tocar("hit");
        return false;
      }
      const real = Math.max(4, Math.round(dano * this.cfg.resistencia));
      this.hp = Math.max(0, this.hp - real);
      this.invencivel = 0.95; this.hitFlash = 0.22;
      this.vx = dirX * 260; this.vy = 220;
      this.comboCount = 0;
      audio.tocar("dano");
      return true;
    }
    update(dt, ix, iz, minX, maxX) {
      this.animTempo += dt;
      if (this.invencivel > 0) this.invencivel = Math.max(0, this.invencivel - dt);
      if (this.hitFlash > 0) this.hitFlash = Math.max(0, this.hitFlash - dt);
      if (this.carroHitCd > 0) this.carroHitCd = Math.max(0, this.carroHitCd - dt);
      if (this.comboTimer > 0) { this.comboTimer -= dt; if (this.comboTimer <= 0) this.comboCount = 0; }
      this.energia = Math.min(100, this.energia + this.cfg.regenEnergia * dt);
      if (!this.noCarro) this.cadillacCarga = Math.min(100, this.cadillacCarga + 2.8 * dt);

      if (this.y > 0 || this.vy > 0) {
        this.vy -= GRAVIDADE * dt;
        this.y += this.vy * dt;
        if (this.y < 0) { this.y = 0; this.vy = 0; if (this.estado === "pulo") this.estado = "idle"; }
      }

      if (this.noCarro) {
        this.carroTimer -= dt;
        if (this.carroBoost > 0) this.carroBoost = Math.max(0, this.carroBoost - dt);
        const velC = this.carroBoost > 0 ? 640 : 475;
        if (ix !== 0) this.direcao = ix > 0 ? 1 : -1;
        this.x = clamp(this.x + ix * velC * dt, minX + 75, maxX - 75);
        this.z = clamp(this.z + iz * 240 * dt, Z_MIN + 8, Z_MAX - 6);
        if (this.carroTimer <= 0) this.sairDoCarro();
        return;
      }

      if (this.estadoTimer > 0) {
        this.estadoTimer -= dt;
        if (this.estado === "voadora" || this.estado === "esquiva") {
          this.x = clamp(this.x + this.vx * dt, minX + 35, maxX - 35);
        }
        if (this.estadoTimer <= 0) { this.estado = this.y > 0 ? "pulo" : "idle"; this.vx = 0; }
      } else {
        if (ix !== 0) this.direcao = ix > 0 ? 1 : -1;
        this.x = clamp(this.x + ix * this.cfg.velX * dt, minX + 35, maxX - 35);
        this.z = clamp(this.z + iz * this.cfg.velZ * dt, Z_MIN, Z_MAX);
        if (this.y <= 0) this.estado = (ix !== 0 || iz !== 0) ? "correndo" : "idle";
      }
    }
  }

  // ==================== MOTOR PRINCIPAL DO JOGO ====================
  class JogoWeb {
    constructor(canvas) {
      this.canvas = canvas;
      this.ctx = canvas.getContext("2d");
      this.audio = new ArcadeAudio();
      this.recorde = parseInt(localStorage.getItem("cadillac_zumbi_recorde") || "0", 10) || 0;

      this.tela = "menu"; // menu, selecao, historia, controles, jogando, pausado, fase_concluida, gameover, vitoria
      this.menuIdx = 0;
      this.difIdx = 1;
      this.faseSel = 0;
      this.modo2p = false;
      this.selP1 = 0;
      this.selP2 = 1;
      this.prontoP1 = false;
      this.prontoP2 = false;
      this.historiaManterStatus = false;

      this.tempoGlobal = 0;
      this.menuScroll = 0;

      this.jogadores = [new JogadorHeroi(1, "leo", 3)];
      this.faseIdx = 0;
      this.faseCfg = FASES_CONFIG[0];
      this.camX = 0;
      this.arenaTravada = false;
      this.arenaMinX = 0;
      this.arenaMaxX = LARG_TELA;

      this.tempoRestante = 95;
      this.timerAlerta = 0;
      this.bannerTexto = ""; this.bannerSub = ""; this.bannerCor = COR.AMARELO; this.bannerTimer = 0;
      this.goTimer = 0;
      this.hitstop = 0;
      this.shakeTimer = 0; this.shakeForca = 0;

      this.obstaculos = [];
      this.zumbis = [];
      this.motoqueiros = [];
      this.bombas = [];
      this.boss = null;
      this.bossSpawnado = false;
      this.projHeroi = [];
      this.projInimigo = [];
      this.itens = [];
      this.particulas = [];
      this.textos = [];
      this.ondas = [];
      this.emboscadas = [];
      this.proxSpawnZumbi = 450;
      this.proxSpawnMoto = 680;
      this.statsFase = {};

      // Input estado
      this.teclas = new Set();
      this.touchJoy = { x: 0, z: 0 };
      this.menuRects = [];
      this.selRects = [];

      this._vincularEventos();
    }

    get difCfg() { return DIFICULDADES_CONFIG[this.difIdx]; }
    get heroi() { return this.jogadores[0]; }
    pontosTotais() { return this.jogadores.reduce((s, j) => s + j.pontos, 0); }
    vivos() { return this.jogadores.filter((j) => j.vivo()); }

    salvarRecorde() {
      const p = this.pontosTotais();
      if (p > this.recorde) {
        this.recorde = p;
        try { localStorage.setItem("cadillac_zumbi_recorde", String(this.recorde)); } catch (_) {}
      }
    }

    mostrarBanner(txt, sub, cor = COR.AMARELO, dur = 2.0) {
      this.bannerTexto = txt; this.bannerSub = sub; this.bannerCor = cor; this.bannerTimer = dur;
    }

    shake(forca, dur) {
      this.shakeForca = Math.max(this.shakeForca, forca);
      this.shakeTimer = Math.max(this.shakeTimer, dur);
    }

    particulasBurst(x, y, cor, qtd = 10, vel = 240, raio = 4.5) {
      for (let i = 0; i < qtd; i++) {
        const ang = rand(0, Math.PI * 2);
        const sp = rand(vel * 0.35, vel);
        this.particulas.push(new Particula(x, y, Math.cos(ang) * sp, Math.sin(ang) * sp - 90, cor, rand(raio * 0.6, raio * 1.25), rand(0.28, 0.58)));
      }
    }

    abrirSelecao(modo2p) {
      this.modo2p = modo2p;
      this.prontoP1 = false; this.prontoP2 = false;
      if (this.selP2 === this.selP1) this.selP2 = (this.selP1 + 1) % HEROIS_CONFIG.length;
      this.tela = "selecao";
      this.audio.tocar("selecionar");
      this.audio.tocarMusica("menu");
    }

    iniciarCampanha(faseInicial = 0, mostrarHistoria = true) {
      const vidas = this.difCfg.vidas;
      const h1 = HEROIS_CONFIG[this.selP1].id;
      const h2 = HEROIS_CONFIG[this.selP2].id;
      this.jogadores = this.modo2p
        ? [new JogadorHeroi(1, h1, vidas), new JogadorHeroi(2, h2, vidas)]
        : [new JogadorHeroi(1, h1, vidas)];
      this.faseIdx = faseInicial;
      this.faseCfg = FASES_CONFIG[this.faseIdx];
      this.historiaManterStatus = false;
      if (mostrarHistoria) {
        this.tela = "historia";
        this.audio.tocarMusica("menu");
      } else {
        this.carregarFase(faseInicial, false);
        this.tela = "jogando";
      }
    }

    carregarFase(idx, manterStatus = false) {
      this.faseIdx = idx;
      this.faseCfg = FASES_CONFIG[idx];
      this.camX = 0;
      this.arenaTravada = false;
      this.arenaMinX = 0;
      this.arenaMaxX = LARG_TELA;
      this.tempoRestante = Math.max(55, this.faseCfg.tempoLimite + this.difCfg.tempoBonus);
      this.timerAlerta = 0;
      this.goTimer = 2.4;

      this.jogadores.forEach((j, i) => {
        j.resetarParaFase(140 + i * 55, 462 + i * 36, !manterStatus);
        if (manterStatus && !j.vivo()) j.hp = Math.round(j.hpMax * 0.6);
      });

      this.obstaculos = [];
      this.zumbis = [];
      this.motoqueiros = [];
      this.bombas = [];
      this.boss = null;
      this.bossSpawnado = false;
      this.projHeroi = [];
      this.projInimigo = [];
      this.itens = [];
      this.particulas = [];
      this.textos = [];
      this.ondas = [];
      this.emboscadas = this.faseCfg.emboscadas.map((e) => ({ x: e.x, onda: [...e.onda], ativada: false }));
      this.proxSpawnZumbi = 430;
      this.proxSpawnMoto = 720;

      // Popula obstaculos e barris pela rua
      const tiposObs = this.faseCfg.numero === 1
        ? ["barril", "carro", "barricada"]
        : ["barril", "carro", "barricada", "poca_acida", "espinhos"];
      for (let x = 390; x < this.faseCfg.comprimento - 300; x += rand(250, 390)) {
        const tipo = Math.random() < 0.38 ? "barril" : randChoice(tiposObs);
        this.obstaculos.push(new ObstaculoRua(x, rand(Z_MIN + 14, Z_MAX - 14), tipo));
      }

      this.audio.tocarMusica("fase");
      this.mostrarBanner(`FASE ${this.faseCfg.numero}: ${this.faseCfg.nome}`, this.faseCfg.subtitulo, this.faseCfg.corTema, 2.5);
    }

    ganharPontos(j, base) {
      j.pontos += Math.round(base * this.difCfg.pontosMult);
      this.salvarRecorde();
    }

    droparItem(x, z) {
      const r = Math.random();
      const tipo = r < 0.34 ? "vida" : (r < 0.62 ? "energia" : (r < 0.84 ? "tempo" : "cadillac"));
      this.itens.push(new ItemColetavel(x, z, tipo));
    }

    tratarDanoHeroi(j, dano, dirX, msg = null) {
      if (j.levarDano(dano, dirX, this.audio)) {
        this.shake(7, 0.2);
        this.particulasBurst(j.x, j.z - 50, COR.VERMELHO, 10, 230);
        this.textos.push(new TextoFlutuante(j.x, j.z - 96, msg || `-${dano}`, COR.VERMELHO, 24));
        if (!j.vivo()) {
          if (j.vidas > 1) {
            j.vidas -= 1;
            j.hp = j.hpMax;
            j.invencivel = 2.0;
            this.textos.push(new TextoFlutuante(j.x, j.z - 125, `P${j.playerNum} RETORNOU! (${j.vidas} VIDAS)`, COR.AMARELO, 24));
          } else if (this.vivos().length === 0) {
            this.salvarRecorde();
            this.tela = "gameover";
            this.audio.pararMusica();
            this.audio.tocar("gameover");
          }
        }
      }
    }

    concluirFase() {
      const tempoInt = Math.max(0, Math.ceil(this.tempoRestante));
      const bonusTempo = Math.round(tempoInt * 35 * this.difCfg.pontosMult);
      const bonusVida = Math.round(this.vivos().reduce((s, j) => s + j.hp, 0) * 12 * this.difCfg.pontosMult);
      this.heroi.pontos += bonusTempo + bonusVida;
      this.salvarRecorde();
      this.statsFase = {
        fase: this.faseCfg.numero,
        boss: this.faseCfg.boss.nome,
        tempo: tempoInt,
        bonusTempo,
        bonusVida,
        total: this.pontosTotais(),
      };
      this.audio.tocar("vitoria");
      if (this.faseIdx + 1 >= FASES_CONFIG.length) {
        this.tela = "vitoria";
        this.audio.tocarMusica("menu");
      } else {
        this.tela = "fase_concluida";
      }
    }

    // ==================== UPDATE PRINCIPAL ====================
    atualizarJogando(dt) {
      if (this.hitstop > 0) { this.hitstop -= dt; return; }
      if (this.shakeTimer > 0) this.shakeTimer = Math.max(0, this.shakeTimer - dt);
      if (this.bannerTimer > 0) this.bannerTimer = Math.max(0, this.bannerTimer - dt);
      if (this.goTimer > 0) this.goTimer = Math.max(0, this.goTimer - dt);

      // Cronometro
      this.tempoRestante -= dt;
      if (this.tempoRestante <= 18 && this.tempoRestante > 0) {
        this.timerAlerta -= dt;
        if (this.timerAlerta <= 0) { this.timerAlerta = 1.0; this.audio.tocar("tempo_alerta"); }
      }
      if (this.tempoRestante <= 0) {
        this.tempoRestante = 0;
        this.salvarRecorde();
        this.tela = "gameover";
        this.audio.pararMusica();
        this.audio.tocar("gameover");
        return;
      }

      const vivos = this.vivos();
      if (!vivos.length) return;

      const minX = this.arenaTravada ? this.arenaMinX : this.camX;
      const maxX = this.arenaTravada ? this.arenaMaxX : Math.min(this.camX + LARG_TELA, this.faseCfg.comprimento + 480);

      // 1. Movimento dos jogadores
      vivos.forEach((j) => {
        let ix = 0, iz = 0;
        if (!this.modo2p) {
          if (this.teclas.has("KeyA") || this.teclas.has("ArrowLeft")) ix -= 1;
          if (this.teclas.has("KeyD") || this.teclas.has("ArrowRight")) ix += 1;
          if (this.teclas.has("KeyW") || this.teclas.has("ArrowUp")) iz -= 1;
          if (this.teclas.has("KeyS") || this.teclas.has("ArrowDown")) iz += 1;
          if (Math.abs(this.touchJoy.x) > 0.12) ix = this.touchJoy.x;
          if (Math.abs(this.touchJoy.z) > 0.12) iz = this.touchJoy.z;
        } else if (j.playerNum === 1) {
          if (this.teclas.has("KeyA")) ix -= 1;
          if (this.teclas.has("KeyD")) ix += 1;
          if (this.teclas.has("KeyW")) iz -= 1;
          if (this.teclas.has("KeyS")) iz += 1;
        } else {
          if (this.teclas.has("ArrowLeft")) ix -= 1;
          if (this.teclas.has("ArrowRight")) ix += 1;
          if (this.teclas.has("ArrowUp")) iz -= 1;
          if (this.teclas.has("ArrowDown")) iz += 1;
        }
        j.update(dt, ix, iz, minX, maxX);
      });

      // 2. Camera
      const liderX = Math.max(...vivos.map((j) => j.x));
      if (!this.arenaTravada) {
        let alvoCam = this.modo2p && vivos.length > 1
          ? Math.min(Math.max(this.camX, (vivos[0].x + vivos[1].x) * 0.5 - LARG_TELA * 0.42), Math.min(...vivos.map((j) => j.x)) - 42)
          : Math.max(this.camX, liderX - LARG_TELA * 0.34);
        alvoCam = clamp(alvoCam, this.camX, this.faseCfg.comprimento);
        this.camX += (alvoCam - this.camX) * Math.min(1, dt * 9);
      }

      // 3. Spawns, Emboscadas e Boss
      if (!this.arenaTravada && !this.bossSpawnado) {
        if (liderX > this.proxSpawnZumbi && liderX < this.faseCfg.comprimento - 250) {
          this.proxSpawnZumbi += rand(320, 460);
          const vivosZ = this.zumbis.filter((z) => !z.morto).length;
          if (vivosZ < (this.modo2p ? 8 : 6)) {
            const qtd = this.modo2p ? 2 : (Math.random() < 0.55 ? 2 : 1);
            for (let k = 0; k < qtd; k++) {
              this.zumbis.push(new Zumbi(this.camX + LARG_TELA + rand(40, 170), rand(Z_MIN + 18, Z_MAX - 16), randChoice(this.faseCfg.tiposZumbi), this.difCfg));
            }
          }
        }
        if (liderX > this.proxSpawnMoto && liderX < this.faseCfg.comprimento - 180) {
          this.proxSpawnMoto += rand(760, 1080);
          if (this.motoqueiros.filter((m) => !m.morto).length < 2) {
            this.motoqueiros.push(new MotoqueiroVilao(this.camX + LARG_TELA + 85, rand(Z_MIN + 22, Z_MAX - 18), -1, this.faseCfg.numero, this.difCfg));
            this.mostrarBanner("PERIGO! MOTOQUEIRO ZUMBI!", "DESVIE DAS BOMBAS E DESTRUA A MOTO!", COR.LARANJA, 1.5);
          }
        }
        for (const emb of this.emboscadas) {
          if (!emb.ativada && liderX >= emb.x) {
            emb.ativada = true;
            this.arenaTravada = true;
            this.arenaMinX = this.camX;
            this.arenaMaxX = this.camX + LARG_TELA;
            this.mostrarBanner("EMBOSCADA ZUMBI!", "DERROTE A HORDA E MOTOQUEIROS!", COR.LARANJA, 1.8);
            emb.onda.forEach((tp, i) => {
              const lado = i % 3 === 0 ? -1 : 1;
              const sx = lado > 0 ? this.arenaMaxX + 55 + i * 50 : this.arenaMinX - 55 - i * 42;
              this.zumbis.push(new Zumbi(sx, rand(Z_MIN + 18, Z_MAX - 16), tp, this.difCfg));
            });
            this.motoqueiros.push(new MotoqueiroVilao(this.arenaMaxX + 100, rand(Z_MIN + 22, Z_MAX - 20), -1, this.faseCfg.numero, this.difCfg));
            break;
          }
        }
        if (liderX >= this.faseCfg.comprimento - 80) {
          this.bossSpawnado = true;
          this.arenaTravada = true;
          this.camX = this.faseCfg.comprimento - LARG_TELA * 0.25;
          this.arenaMinX = this.camX;
          this.arenaMaxX = this.camX + LARG_TELA;
          vivos.forEach((j) => { j.x = clamp(j.x, this.arenaMinX + 55, this.arenaMaxX - 240); });
          const multHp = this.modo2p ? 1.38 : 1.0;
          this.boss = new ChefaoVilao(this.arenaMaxX - 140, 485, this.faseCfg.boss, multHp, this.difCfg);
          this.audio.tocar("boss_alerta");
          this.audio.tocarMusica("boss");
          this.shake(10, 0.4);
          this.mostrarBanner(`VILAO: ${this.boss.nome}!`, this.boss.titulo, COR.VERMELHO, 2.5);
        }
      }

      if (this.arenaTravada && !this.bossSpawnado && !this.zumbis.some((z) => !z.morto) && !this.motoqueiros.some((m) => !m.morto)) {
        this.arenaTravada = false;
        this.goTimer = 2.8;
        this.audio.tocar("ponto");
      }

      // 4. Ataques corpo-a-corpo e atropelamento no Cadillac
      vivos.forEach((j) => {
        if (j.noCarro) {
          const dano = j.carroBoost > 0 ? 48 : 34;
          if (j.carroHitCd <= 0) {
            this.zumbis.forEach((z) => {
              if (!z.morto && Math.abs(z.x - j.x) < 115 && Math.abs(z.z - j.z) < 42) {
                const matou = z.levarDano(dano, j.direcao * 420, 280);
                this.particulasBurst(z.x, z.z - 45, COR.CIANO, 9, 250);
                this.audio.tocar(matou ? "zumbi_morte" : "hit");
                if (matou) { this.ganharPontos(j, z.pontos); this.textos.push(new TextoFlutuante(z.x, z.z - 80, "ATROPELADO!", COR.CIANO, 22)); }
              }
            });
            this.motoqueiros.forEach((m) => {
              if (!m.morto && Math.abs(m.x - j.x) < 120 && Math.abs(m.z - j.z) < 44) {
                const matou = m.levarDano(dano, j.direcao * 260);
                j.carroHitCd = 0.22;
                this.particulasBurst(m.x, m.z - 45, COR.LARANJA, 12, 280);
                this.shake(6, 0.14);
                this.audio.tocar(matou ? "explosao" : "hit");
                if (matou) { this.ganharPontos(j, 420); this.droparItem(m.x, m.z); this.textos.push(new TextoFlutuante(m.x, m.z - 90, "MOTO DESTRUIDA!", COR.AMARELO, 24)); }
              }
            });
            if (this.boss && !this.boss.morto && Math.abs(this.boss.x - j.x) < 125 && Math.abs(this.boss.z - j.z) < 48) {
              const matou = this.boss.levarDano(dano, j.direcao * 260);
              j.carroHitCd = 0.30;
              this.particulasBurst(this.boss.x, this.boss.z - 60, COR.AMARELO, 14, 300);
              this.shake(8, 0.16);
              this.audio.tocar(matou ? "boss_morte" : "hit");
              if (matou) { this.ganharPontos(j, 1500); this.particulasBurst(this.boss.x, this.boss.z - 70, COR.VERMELHO, 32, 380); }
            }
            this.obstaculos.forEach((o) => {
              if (o.quebravel && !o.destruido && Math.abs(o.x - j.x) < 105 && Math.abs(o.z - j.z) < 38) {
                if (o.levarDano(99)) { this.droparItem(o.x, o.z); this.particulasBurst(o.x, o.z - 30, COR.LARANJA, 10); }
              }
            });
          }
          return;
        }

        if (j.estado === "soco" || j.estado === "voadora") {
          const alcanceX = j.estado === "voadora" ? 94 : 82;
          const dano = j.estado === "voadora" ? j.cfg.danoVoadora : j.cfg.danoSoco + (j.comboEtapa === 3 ? 10 : 0);
          const emp = j.direcao * (j.estado === "voadora" ? 390 : 210);
          const empY = j.estado === "voadora" || j.comboEtapa === 3 ? 250 : 0;

          const acertar = (alvo, idAlvo, onHit) => {
            if (j.ataqueAcertou.has(idAlvo)) return;
            const dx = alvo.x - j.x;
            if (dx * j.direcao > -22 && Math.abs(dx) < alcanceX && Math.abs(alvo.z - j.z) < 38) {
              j.ataqueAcertou.add(idAlvo);
              j.comboCount += 1; j.comboTimer = 2.6;
              j.cadillacCarga = Math.min(100, j.cadillacCarga + 6.5);
              this.hitstop = 0.032;
              onHit();
            }
          };

          this.zumbis.forEach((z, idx) => {
            if (!z.morto) acertar(z, `z_${idx}`, () => {
              const matou = z.levarDano(dano, emp, empY);
              this.particulasBurst(z.x, z.z - 55, COR.VERDE_ACIDO, 8, 220);
              this.audio.tocar(matou ? "zumbi_morte" : "hit");
              this.textos.push(new TextoFlutuante(z.x, z.z - 88, matou ? "K.O.!" : `-${dano}`, matou ? COR.AMARELO : COR.BRANCO, 22));
              if (matou) { this.ganharPontos(j, z.pontos); if (Math.random() < 0.24) this.droparItem(z.x, z.z); }
            });
          });

          this.motoqueiros.forEach((m, idx) => {
            if (!m.morto) acertar(m, `m_${idx}`, () => {
              const matou = m.levarDano(dano, emp);
              this.particulasBurst(m.x, m.z - 45, COR.LARANJA, 10, 260);
              this.audio.tocar(matou ? "explosao" : "hit");
              this.textos.push(new TextoFlutuante(m.x, m.z - 88, matou ? "BOOM! +420" : `-${dano}`, COR.AMARELO, 23));
              if (matou) { this.ganharPontos(j, 420); this.droparItem(m.x, m.z); this.shake(9, 0.25); }
            });
          });

          if (this.boss && !this.boss.morto) {
            acertar(this.boss, "boss", () => {
              const matou = this.boss.levarDano(dano, emp);
              this.particulasBurst(this.boss.x, this.boss.z - 65, this.boss.cor, 12, 260);
              this.shake(5, 0.1);
              this.audio.tocar(matou ? "boss_morte" : "hit");
              this.textos.push(new TextoFlutuante(this.boss.x, this.boss.z - 110, matou ? "CHEFE DERROTADO!" : `-${dano}`, COR.AMARELO, 25));
              if (matou) { this.ganharPontos(j, 1500); this.particulasBurst(this.boss.x, this.boss.z - 70, COR.VERMELHO, 32, 380); }
            });
          }

          this.obstaculos.forEach((o, idx) => {
            if (o.quebravel && !o.destruido) acertar(o, `o_${idx}`, () => {
              if (o.levarDano(dano)) {
                this.audio.tocar("explosao");
                this.particulasBurst(o.x, o.z - 30, COR.LARANJA, 12);
                this.droparItem(o.x, o.z);
              }
            });
          });
        }
      });

      // 5. Projeteis dos herois
      this.projHeroi.forEach((p) => {
        p.update(dt);
        if (!p.ativo) return;
        const jDono = this.jogadores.find((j) => j.playerNum === p.dono) || this.heroi;
        const hitR = p.raio + 26;
        for (const z of this.zumbis) {
          if (!z.morto && Math.abs(z.x - p.x) < hitR && Math.abs(z.z - p.z) < 34) {
            const matou = z.levarDano(p.dano, Math.sign(p.vx) * 320, 200);
            if (p.tipo !== "meteoro_fogo") p.ativo = false;
            this.particulasBurst(z.x, z.z - 55, COR.CIANO, 10, 240);
            this.audio.tocar(matou ? "zumbi_morte" : "hit");
            if (matou) { this.ganharPontos(jDono, z.pontos); if (Math.random() < 0.22) this.droparItem(z.x, z.z); }
            if (!p.ativo) break;
          }
        }
        if (p.ativo) {
          for (const m of this.motoqueiros) {
            if (!m.morto && Math.abs(m.x - p.x) < hitR + 14 && Math.abs(m.z - p.z) < 38) {
              const matou = m.levarDano(p.dano, Math.sign(p.vx) * 260);
              p.ativo = false;
              this.particulasBurst(m.x, m.z - 45, COR.LARANJA, 12, 260);
              this.audio.tocar(matou ? "explosao" : "hit");
              if (matou) { this.ganharPontos(jDono, 420); this.droparItem(m.x, m.z); }
              break;
            }
          }
        }
        if (p.ativo && this.boss && !this.boss.morto && Math.abs(this.boss.x - p.x) < hitR + 24 && Math.abs(this.boss.z - p.z) < 42) {
          const matou = this.boss.levarDano(p.dano, Math.sign(p.vx) * 240);
          p.ativo = false;
          this.particulasBurst(this.boss.x, this.boss.z - 65, this.boss.cor, 14, 280);
          this.audio.tocar(matou ? "boss_morte" : "hit");
          if (matou) { this.ganharPontos(jDono, 1500); this.particulasBurst(this.boss.x, this.boss.z - 70, COR.VERMELHO, 32, 380); }
        }
      });
      this.projHeroi = this.projHeroi.filter((p) => p.ativo && p.x > this.camX - 150 && p.x < this.camX + LARG_TELA + 220);

      // 6. Obstaculos da rua (dano se nao pular / desviar!)
      this.obstaculos.forEach((o) => {
        o.update(dt);
        if (o.destruido || o.quebravel) return;
        vivos.forEach((j) => {
          if (j.noCarro) return;
          if (Math.abs(j.x - o.x) < o.larg * 0.45 && Math.abs(j.z - o.z) < o.prof * 0.45 && j.y < o.alturaPulo) {
            const danoObs = Math.round((o.tipo === "poca_acida" || o.tipo === "espinhos" ? 16 : 12) * this.difCfg.danoMult);
            this.tratarDanoHeroi(j, danoObs, j.x < o.x ? -1 : 1, `-${danoObs} PULE!`);
          }
        });
      });
      this.obstaculos = this.obstaculos.filter((o) => !o.destruido);

      // 7. Zumbis
      this.zumbis.forEach((z) => {
        const res = z.update(dt, vivos, minX, maxX);
        if (!res) return;
        if (res.tipo === "melee") this.tratarDanoHeroi(res.alvo, res.dano, res.dir);
        else if (res.tipo === "projetil") this.projInimigo.push(res.proj);
      });
      this.zumbis = this.zumbis.filter((z) => z.ativo);

      // 8. Motoqueiros & Bombas
      this.motoqueiros.forEach((m) => {
        const res = m.update(dt, vivos, this.camX, this.camX + LARG_TELA);
        if (res && res.tipo === "bomba") this.bombas.push(res.bomba);
        if (!m.morto && m.cdColisao <= 0) {
          vivos.forEach((j) => {
            if (!j.noCarro && Math.abs(j.x - m.x) < 62 && Math.abs(j.z - m.z) < 32 && j.y < 42) {
              m.cdColisao = 0.8;
              this.tratarDanoHeroi(j, Math.round(18 * this.difCfg.danoMult), m.direcao, "MOTO!");
            }
          });
        }
      });
      this.motoqueiros = this.motoqueiros.filter((m) => m.ativo);

      this.bombas.forEach((b) => {
        const res = b.update(dt);
        if (res === "explodir") {
          this.audio.tocar("explosao");
          this.shake(8, 0.22);
          this.particulasBurst(b.x, b.z - 12, COR.LARANJA, 18, 300, 6);
          vivos.forEach((j) => {
            if (Math.hypot(j.x - b.x, (j.z - b.z) * 1.8) < 92 && j.y < 52) {
              this.tratarDanoHeroi(j, b.dano, j.x >= b.x ? 1 : -1, `-${b.dano} BOMBA!`);
            }
          });
        }
      });
      this.bombas = this.bombas.filter((b) => b.ativo);

      // 9. Chefao
      if (this.boss) {
        const evs = this.boss.update(dt, vivos, this.arenaMinX, this.arenaMaxX);
        evs.forEach((ev) => {
          if (ev.tipo === "melee") this.tratarDanoHeroi(ev.alvo, ev.dano, ev.dir);
          else if (ev.tipo === "projetil") this.projInimigo.push(ev.proj);
          else if (ev.tipo === "onda") { this.ondas.push(new OndaChoque(ev.x, ev.z, ev.dano, ev.cor)); this.audio.tocar("explosao"); this.shake(9, 0.22); }
          else if (ev.tipo === "aviso") this.textos.push(new TextoFlutuante(this.boss.x, this.boss.z - 138, ev.texto, this.boss.cor, 24));
          else if (ev.tipo === "reforcos") {
            this.mostrarBanner(`${this.boss.nome} EM FURIA!`, "REFORCOS ZUMBIS CHEGANDO!", COR.ROXO, 2.0);
            [-1, 1].forEach((lado) => {
              const sx = lado < 0 ? this.arenaMinX - 40 : this.arenaMaxX + 40;
              this.zumbis.push(new Zumbi(sx, rand(Z_MIN + 22, Z_MAX - 22), randChoice(this.faseCfg.tiposZumbi), this.difCfg));
            });
            if (this.boss.id === "imperador") {
              this.motoqueiros.push(new MotoqueiroVilao(this.arenaMaxX + 60, 485, -1, 5, this.difCfg));
            }
          }
        });
        if (this.boss.morto && !this.boss.ativo) { this.concluirFase(); return; }
      }

      // 10. Ondas de choque & projeteis inimigos
      this.ondas.forEach((o) => {
        o.update(dt);
        vivos.forEach((j) => {
          if (!o.atingidos.has(j.playerNum)) {
            const dist = Math.hypot(j.x - o.x, (j.z - o.z) * 2.4);
            if (Math.abs(dist - o.raio) < 24 && j.y < 32) {
              o.atingidos.add(j.playerNum);
              this.tratarDanoHeroi(j, o.dano, j.x >= o.x ? 1 : -1, `-${o.dano} PULE!`);
            }
          }
        });
      });
      this.ondas = this.ondas.filter((o) => o.ativo);

      this.projInimigo.forEach((pi) => {
        const res = pi.update(dt);
        if (res === "explodir_acido") {
          this.particulasBurst(pi.x, pi.z - 12, COR.VERDE_ACIDO, 10, 200);
          this.audio.tocar("explosao");
          if (this.obstaculos.length < 28) this.obstaculos.push(new ObstaculoRua(pi.x, pi.z, "poca_acida"));
        }
        if (pi.ativo) {
          vivos.forEach((j) => {
            if (Math.abs(pi.x - j.x) < 34 && Math.abs(pi.z - j.z) < 30 && j.y < 52) {
              pi.ativo = false;
              this.tratarDanoHeroi(j, pi.dano, pi.vx >= 0 ? 1 : -1, `-${pi.dano} DESVIE!`);
            }
          });
        }
      });
      this.projInimigo = this.projInimigo.filter((p) => p.ativo && p.x > this.camX - 180 && p.x < this.camX + LARG_TELA + 180);

      // 11. Itens coletaveis
      this.itens = this.itens.filter((it) => {
        if (!it.update(dt)) return false;
        for (const j of vivos) {
          if (Math.abs(it.x - j.x) < 46 && Math.abs(it.z - j.z) < 36 && j.y < 46) {
            this.audio.tocar("item");
            if (it.tipo === "vida") { j.hp = Math.min(j.hpMax, j.hp + 38); this.textos.push(new TextoFlutuante(it.x, it.z - 55, "+38 VIDA!", COR.VERDE, 24)); }
            else if (it.tipo === "energia") { j.energia = Math.min(100, j.energia + 45); this.textos.push(new TextoFlutuante(it.x, it.z - 55, "+PODER!", COR.CIANO, 24)); }
            else if (it.tipo === "tempo") { this.tempoRestante += 15; this.textos.push(new TextoFlutuante(it.x, it.z - 55, "+15 SEGUNDOS!", COR.AMARELO, 25)); }
            else { j.cadillacCarga = Math.min(100, j.cadillacCarga + 40); this.textos.push(new TextoFlutuante(it.x, it.z - 55, "+CADILLAC!", COR.CIANO, 24)); }
            this.ganharPontos(j, 150);
            this.particulasBurst(it.x, it.z - 25, COR.AMARELO, 8, 160);
            return false;
          }
        }
        return true;
      });

      this.particulas = this.particulas.filter((p) => p.update(dt));
      this.textos = this.textos.filter((t) => t.update(dt));
    }

    // ==================== DESENHO HELPER ====================
    texto(txt, x, y, tam = 20, cor = COR.BRANCO, center = false, alpha = 1) {
      const ctx = this.ctx;
      ctx.save();
      ctx.globalAlpha = alpha;
      ctx.font = `900 ${tam}px "Segoe UI", Arial, sans-serif`;
      ctx.textAlign = center ? "center" : "left";
      ctx.textBaseline = "middle";
      ctx.lineWidth = Math.max(3, tam * 0.16);
      ctx.strokeStyle = COR.PRETO;
      ctx.strokeText(txt, x, y);
      ctx.fillStyle = cor;
      ctx.fillText(txt, x, y);
      ctx.restore();
    }

    roundRect(x, y, w, h, r, fill = null, stroke = null, lw = 2) {
      const ctx = this.ctx;
      ctx.beginPath();
      ctx.roundRect(x, y, w, h, r);
      if (fill) { ctx.fillStyle = fill; ctx.fill(); }
      if (stroke) { ctx.strokeStyle = stroke; ctx.lineWidth = lw; ctx.stroke(); }
    }

    desenharFundo(scrollX, faseNum) {
      const cfg = FASES_CONFIG[faseNum - 1] || FASES_CONFIG[0];
      const bg = sprites[cfg.bgKey];
      const bgFlip = spritesFlip[cfg.bgKey] || bg;
      if (bg) {
        const ciclo = LARG_TELA * 2;
        const off = ((Math.floor(scrollX) % ciclo) + ciclo) % ciclo;
        for (let b = 0; b <= 2; b++) {
          const xd = b * LARG_TELA - off;
          if (xd > LARG_TELA || xd + LARG_TELA < 0) continue;
          this.ctx.drawImage(b % 2 === 0 ? bg : bgFlip, xd, 0, LARG_TELA, ALT_TELA);
        }
      } else {
        this.ctx.fillStyle = "#101424";
        this.ctx.fillRect(0, 0, LARG_TELA, ALT_TELA);
      }
      this.ctx.fillStyle = cfg.neblinaCor;
      this.ctx.fillRect(0, 0, LARG_TELA, ALT_TELA);
    }

    desenharSombra(cx, z, rx, yAlt = 0) {
      const f = Math.max(0.45, 1 - yAlt / 260);
      this.ctx.save();
      this.ctx.fillStyle = `rgba(0,0,0,${(0.45 * f).toFixed(2)})`;
      this.ctx.beginPath();
      this.ctx.ellipse(cx, z, Math.max(12, rx * f), Math.max(5, rx * f * 0.28), 0, 0, Math.PI * 2);
      this.ctx.fill();
      this.ctx.restore();
    }

    desenharSpritePes(key, dir, cx, baseY, altAlvo, alpha = 1) {
      const img = dir >= 0 ? sprites[key] : spritesFlip[key];
      if (!img) return;
      const esc = altAlvo / img.height;
      const w = img.width * esc;
      const h = altAlvo;
      this.ctx.save();
      this.ctx.globalAlpha = alpha;
      this.ctx.drawImage(img, cx - w / 2, baseY - h, w, h);
      this.ctx.restore();
    }

    // ==================== DESENHO DO MUNDO ====================
    desenharMundo() {
      const ctx = this.ctx;
      const ox = this.shakeTimer > 0 ? rand(-this.shakeForca, this.shakeForca) : 0;
      const oy = this.shakeTimer > 0 ? rand(-this.shakeForca, this.shakeForca) : 0;
      const cam = this.camX - ox;

      ctx.save();
      ctx.translate(0, oy);
      this.desenharFundo(cam, this.faseCfg.numero);

      // Ondas de choque
      this.ondas.forEach((o) => {
        const sx = o.x - cam;
        const alpha = clamp(1 - o.raio / o.raioMax, 0, 1);
        ctx.save();
        ctx.globalAlpha = alpha;
        ctx.strokeStyle = o.cor;
        ctx.lineWidth = 6;
        ctx.beginPath();
        ctx.ellipse(sx, o.z, o.raio, Math.max(8, o.raio * 0.28), 0, 0, Math.PI * 2);
        ctx.stroke();
        ctx.restore();
      });

      // Fila ordenada por profundidade Z
      const fila = [];
      this.obstaculos.forEach((o) => fila.push([o.z, () => this._desenharObstaculo(o, cam)]));
      this.itens.forEach((it) => fila.push([it.z, () => this._desenharItem(it, cam)]));
      this.zumbis.forEach((z) => fila.push([z.z, () => this._desenharZumbi(z, cam)]));
      this.motoqueiros.forEach((m) => fila.push([m.z, () => this._desenharMotoqueiro(m, cam)]));
      this.bombas.forEach((b) => fila.push([b.z + 1, () => this._desenharBomba(b, cam)]));
      if (this.boss && this.boss.ativo) fila.push([this.boss.z, () => this._desenharBoss(this.boss, cam)]);
      this.jogadores.forEach((j) => { if (j.vivo()) fila.push([j.z, () => this._desenharHeroi(j, cam)]); });
      this.projHeroi.forEach((p) => fila.push([p.z + 1, () => this._desenharProjetil(p, cam)]));
      this.projInimigo.forEach((p) => fila.push([p.z + 1, () => this._desenharProjetil(p, cam)]));

      fila.sort((a, b) => a[0] - b[0]);
      fila.forEach((f) => f[1]());

      // Particulas e textos flutuantes
      this.particulas.forEach((p) => {
        const sx = p.x - cam;
        if (sx < -30 || sx > LARG_TELA + 30) return;
        ctx.save();
        ctx.globalAlpha = clamp(p.vida / p.vidaMax, 0, 1);
        ctx.fillStyle = p.cor;
        ctx.beginPath();
        ctx.arc(sx, p.y, Math.max(1.5, p.raio * (p.vida / p.vidaMax)), 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();
      });

      this.textos.forEach((t) => {
        const sx = t.x - cam;
        this.texto(t.texto, sx, t.y, t.tam, t.cor, true, clamp(t.vida / t.vidaMax, 0, 1));
      });

      ctx.restore();
      this._desenharHUD();
    }

    _desenharObstaculo(o, cam) {
      const sx = o.x - cam;
      if (sx < -160 || sx > LARG_TELA + 160) return;
      const ctx = this.ctx;
      if (o.tipo === "barril") {
        this.desenharSombra(sx, o.z, 22);
        this.roundRect(sx - 18, o.z - 52, 36, 52, 7, o.hitFlash > 0 ? COR.BRANCO : "#d97706", COR.PRETO, 2.5);
        ctx.fillStyle = "#334155";
        ctx.fillRect(sx - 18, o.z - 38, 36, 10);
        ctx.fillRect(sx - 18, o.z - 16, 36, 8);
      } else if (o.tipo === "carro") {
        this.desenharSombra(sx, o.z, 62);
        this.roundRect(sx - 56, o.z - 46, 112, 34, 8, "#7f1d1d", COR.PRETO, 2.5);
        this.roundRect(sx - 34, o.z - 64, 64, 24, 6, "#991b1b", COR.PRETO, 2);
        ctx.fillStyle = "#0f172a";
        ctx.beginPath(); ctx.arc(sx - 32, o.z - 10, 12, 0, Math.PI * 2); ctx.arc(sx + 32, o.z - 10, 12, 0, Math.PI * 2); ctx.fill();
      } else if (o.tipo === "barricada") {
        this.desenharSombra(sx, o.z, 40);
        this.roundRect(sx - 38, o.z - 44, 76, 18, 4, COR.AMARELO, COR.PRETO, 2);
        ctx.fillStyle = COR.PRETO;
        for (let i = -30; i <= 20; i += 20) ctx.fillRect(sx + i, o.z - 44, 8, 18);
        ctx.fillStyle = "#64748b";
        ctx.fillRect(sx - 30, o.z - 26, 8, 26); ctx.fillRect(sx + 22, o.z - 26, 8, 26);
      } else if (o.tipo === "poca_acida") {
        ctx.save();
        ctx.fillStyle = "rgba(130,255,55,0.72)";
        ctx.strokeStyle = "#365314"; ctx.lineWidth = 2;
        ctx.beginPath(); ctx.ellipse(sx, o.z, 44, 13, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
        ctx.restore();
      } else {
        // espinhos
        ctx.fillStyle = "#94a3b8"; ctx.strokeStyle = COR.PRETO; ctx.lineWidth = 2;
        for (let i = -24; i <= 24; i += 16) {
          ctx.beginPath(); ctx.moveTo(sx + i - 8, o.z); ctx.lineTo(sx + i, o.z - 28); ctx.lineTo(sx + i + 8, o.z); ctx.closePath(); ctx.fill(); ctx.stroke();
        }
      }
    }

    _desenharItem(it, cam) {
      const sx = it.x - cam;
      const sy = it.z - it.y - 24 + Math.sin(it.tempo * 7) * 5;
      this.desenharSombra(sx, it.z, 16, it.y);
      const map = {
        vida: [COR.VERDE, "+HP"],
        energia: [COR.CIANO, "PWR"],
        tempo: [COR.AMARELO, "+15s"],
        cadillac: [COR.ROXO, "V8"],
      }[it.tipo];
      this.roundRect(sx - 20, sy - 16, 40, 32, 8, map[0], COR.BRANCO, 2);
      this.texto(map[1], sx, sy, 13, COR.PRETO, true);
    }

    _desenharZumbi(z, cam) {
      const sx = z.x - cam;
      if (sx < -140 || sx > LARG_TELA + 140) return;
      this.desenharSombra(sx, z.z, 26, z.y);
      const bob = z.morto ? 0 : Math.abs(Math.sin(z.tempo * 9)) * 4;
      const alpha = z.morto ? clamp(z.morteTimer / 0.5, 0, 1) : 1;
      this.desenharSpritePes(z.spriteKey, z.direcao, sx, z.z - z.y - bob, 114, alpha);
      if (!z.morto && z.hp < z.hpMax) {
        this.roundRect(sx - 24, z.z - z.y - 124, 48, 6, 3, COR.PRETO);
        this.roundRect(sx - 23, z.z - z.y - 123, 46 * (z.hp / z.hpMax), 4, 2, COR.VERDE_ACIDO);
      }
    }

    _desenharMotoqueiro(m, cam) {
      const sx = m.x - cam;
      if (sx < -180 || sx > LARG_TELA + 180) return;
      this.desenharSombra(sx, m.z, 54);
      const bob = Math.sin(m.tempo * 18) * 2.5;
      const alpha = m.morto ? clamp(m.morteTimer / 0.55, 0, 1) : 1;
      // O sprite original olha para a esquerda, entao invertemos o sinal de direcao
      this.desenharSpritePes("motoqueiro_vilao", -m.direcao, sx, m.z - bob, 118, alpha);
      if (!m.morto) {
        const ratio = clamp(m.hp / m.hpMax, 0, 1);
        const corHp = ratio > 0.5 ? COR.VERMELHO : (ratio > 0.25 ? COR.LARANJA : COR.AMARELO);
        this.roundRect(sx - 38, m.z - 128, 76, 9, 4, COR.PRETO, COR.BRANCO, 1.5);
        this.roundRect(sx - 36, m.z - 126, 72 * ratio, 5, 2, corHp);
        if (ratio < 0.55 && Math.random() < 0.35) {
          this.particulas.push(new Particula(m.x, m.z - 42, rand(-35, 35), rand(-110, -50), "#94a3b8", 6, 0.45, -40));
        }
      }
    }

    _desenharBomba(b, cam) {
      const sx = b.x - cam;
      const ctx = this.ctx;
      // Alerta no chao
      const p = 1 - clamp(b.fuse / 1.15, 0, 1);
      ctx.save();
      ctx.strokeStyle = p > 0.65 ? COR.VERMELHO : COR.AMARELO;
      ctx.lineWidth = 2.5;
      ctx.beginPath();
      ctx.ellipse(sx, b.z, 26 + p * 20, 9 + p * 7, 0, 0, Math.PI * 2);
      ctx.stroke();
      ctx.fillStyle = "#111827";
      ctx.beginPath(); ctx.arc(sx, b.z - b.y - 12, 12, 0, Math.PI * 2); ctx.fill();
      ctx.strokeStyle = COR.BRANCO; ctx.lineWidth = 1.5; ctx.stroke();
      ctx.fillStyle = Math.floor(b.tempo * 16) % 2 === 0 ? COR.AMARELO : COR.VERMELHO;
      ctx.beginPath(); ctx.arc(sx + 6, b.z - b.y - 24, 5, 0, Math.PI * 2); ctx.fill();
      ctx.restore();
    }

    _desenharBoss(b, cam) {
      const sx = b.x - cam;
      this.desenharSombra(sx, b.z, 54, b.y);
      if (b.furia) {
        const ctx = this.ctx;
        ctx.save();
        ctx.fillStyle = "rgba(255, 190, 45, 0.28)";
        ctx.beginPath(); ctx.ellipse(sx, b.z - 12, 66, 26, 0, 0, Math.PI * 2); ctx.fill();
        ctx.restore();
      }
      const alpha = b.morto ? clamp(b.morteTimer / 1.1, 0, 1) : (b.hitFlash > 0 ? 0.72 : 1);
      const alt = b.id === "imperador" ? 186 : 166;
      this.desenharSpritePes(b.spriteKey, b.direcao, sx, b.z - b.y, alt, alpha);
    }

    _desenharHeroi(j, cam) {
      const sx = j.x - cam;
      const alpha = (j.invencivel > 0 && Math.floor(this.tempoGlobal * 18) % 2 === 0) ? 0.45 : 1;

      if (j.noCarro) {
        // Desenha o Cadillac COM O PERSONAGEM DENTRO DO BANCO DO MOTORISTA!
        this.desenharSombra(sx, j.z, 92, j.y);
        const bob = Math.sin(this.tempoGlobal * 26) * 2;
        const baseY = j.z - j.y - bob;

        // 1. Torso e cabeca do heroi sentado no conversivel (atras da lateral do carro)
        const spHeroiKey = j.cfg.sprites.run[0];
        const spHeroi = j.direcao >= 0 ? sprites[spHeroiKey] : spritesFlip[spHeroiKey];
        if (spHeroi) {
          this.ctx.save();
          this.ctx.beginPath();
          this.ctx.rect(sx - 50, baseY - 110, 100, 56);
          this.ctx.clip();
          const esc = 92 / spHeroi.height;
          const hw = spHeroi.width * esc;
          this.ctx.drawImage(spHeroi, sx - j.direcao * 8 - hw / 2, baseY - 104, hw, 92);
          this.ctx.restore();
        }
        // 2. Cadillac por cima (com chamas de boost!)
        if (j.carroBoost > 0) {
          this.ctx.save();
          this.ctx.fillStyle = COR.CIANO;
          this.ctx.beginPath();
          this.ctx.ellipse(sx - j.direcao * 108, baseY - 24, 24, 9, 0, 0, Math.PI * 2);
          this.ctx.fill();
          this.ctx.restore();
        }
        this.desenharSpritePes("cadillac_turbo", j.direcao, sx, baseY + 6, 102, alpha);
        this.texto(`P${j.playerNum} V8 (${Math.ceil(j.carroTimer)}s)`, sx, baseY - 114, 15, COR.CIANO, true);
        return;
      }

      this.desenharSombra(sx, j.z, 26, j.y);
      let key = j.cfg.sprites.run[0];
      if (j.estado === "voadora" || j.estado === "soco") key = j.cfg.sprites.chute;
      else if (j.estado === "poder") key = j.cfg.sprites.poder;
      else if (j.estado === "esquiva") key = j.cfg.sprites.agachar;
      else if (j.estado === "correndo" && j.cfg.sprites.run.length > 1) {
        key = j.cfg.sprites.run[Math.floor(j.animTempo * 10) % j.cfg.sprites.run.length];
      }
      const alt = j.heroiId === "brutus" ? 128 : (j.estado === "esquiva" ? 84 : 116);
      this.desenharSpritePes(key, j.direcao, sx, j.z - j.y, alt, alpha);

      if (this.modo2p) {
        const corTag = j.playerNum === 1 ? COR.AMARELO : COR.CIANO;
        this.texto(`P${j.playerNum} ${j.cfg.nome}`, sx, j.z - j.y - alt - 10, 14, corTag, true);
      }
    }

    _desenharProjetil(p, cam) {
      const sx = p.x - cam;
      const sy = p.z - p.y;
      const ctx = this.ctx;
      ctx.save();
      if (p.tipo === "meteoro_fogo") {
        ctx.fillStyle = COR.VERMELHO; ctx.beginPath(); ctx.arc(sx, sy, 28, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = COR.LARANJA; ctx.beginPath(); ctx.arc(sx, sy, 20, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = COR.AMARELO; ctx.beginPath(); ctx.arc(sx, sy, 11, 0, Math.PI * 2); ctx.fill();
      } else if (p.tipo === "raio_duplo") {
        ctx.fillStyle = COR.CIANO;
        ctx.beginPath(); ctx.ellipse(sx, sy, 24, 10, 0, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = COR.BRANCO;
        ctx.beginPath(); ctx.ellipse(sx, sy, 14, 5, 0, 0, Math.PI * 2); ctx.fill();
      } else if (p.tipo === "onda_azul") {
        ctx.fillStyle = COR.AZUL; ctx.beginPath(); ctx.arc(sx, sy, 21, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = COR.CIANO; ctx.beginPath(); ctx.arc(sx, sy, 13, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = COR.BRANCO; ctx.beginPath(); ctx.arc(sx, sy, 6, 0, Math.PI * 2); ctx.fill();
      } else if (p.tipo === "acido") {
        ctx.fillStyle = COR.VERDE_ACIDO; ctx.beginPath(); ctx.arc(sx, sy, 13, 0, Math.PI * 2); ctx.fill();
        ctx.strokeStyle = "#14532d"; ctx.lineWidth = 2; ctx.stroke();
      } else {
        ctx.fillStyle = COR.ROXO; ctx.beginPath(); ctx.arc(sx, sy, 16, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = COR.BRANCO; ctx.beginPath(); ctx.arc(sx, sy, 7, 0, Math.PI * 2); ctx.fill();
      }
      ctx.restore();
    }

    // ==================== HUD ====================
    _desenharHUD() {
      const ctx = this.ctx;
      ctx.fillStyle = "rgba(10, 14, 26, 0.84)";
      ctx.fillRect(0, 0, LARG_TELA, 94);
      ctx.fillStyle = this.faseCfg.corTema;
      ctx.fillRect(0, 92, LARG_TELA, 3);

      // Bloco P1 (e P2 se 2P)
      this.jogadores.forEach((j, idx) => {
        const bx = idx === 0 ? 18 : LARG_TELA - 302;
        const corTag = idx === 0 ? COR.AMARELO : COR.CIANO;
        this.texto(`P${j.playerNum} ${j.cfg.nome}  ♥x${j.vidas}`, bx, 18, 16, corTag);
        this.roundRect(bx, 30, 250, 18, 5, "#2b141a", COR.BRANCO, 1.5);
        this.roundRect(bx + 1, 31, 248 * clamp(j.hp / j.hpMax, 0, 1), 16, 4, j.hp > j.hpMax * 0.3 ? COR.VERDE : COR.VERMELHO);
        this.texto(`HP ${j.hp}/${j.hpMax}`, bx + 8, 39, 13, COR.BRANCO);

        this.roundRect(bx, 54, 142, 16, 4, "#121c30", COR.CIANO, 1.5);
        this.roundRect(bx + 1, 55, 140 * clamp(j.energia / 100, 0, 1), 14, 3, j.cfg.cor);
        this.texto(j.cfg.poderNome.slice(0, 11), bx + 6, 62, 11, COR.BRANCO);

        const pronto = j.cadillacCarga >= 100;
        const corCad = pronto && Math.floor(this.tempoGlobal * 8) % 2 === 0 ? COR.AMARELO : COR.CIANO;
        this.roundRect(bx + 148, 54, 102, 16, 4, "#162226", pronto ? COR.AMARELO : COR.BRANCO, 1.5);
        this.roundRect(bx + 149, 55, 100 * clamp(j.cadillacCarga / 100, 0, 1), 14, 3, corCad);
        this.texto(pronto ? "TURBO!" : "CADILLAC", bx + 154, 62, 11, COR.BRANCO);
      });

      // Centro: Fase + Dificuldade + Cronometro + Progresso
      this.texto(`FASE ${this.faseCfg.numero}/${FASES_CONFIG.length} - ${this.faseCfg.nome}  [${this.difCfg.nome}]`, LARG_TELA / 2, 16, 15, this.faseCfg.corTema, true);
      const tInt = Math.ceil(this.tempoRestante);
      const crit = this.tempoRestante <= 18;
      const corT = crit && Math.floor(this.tempoGlobal * 7) % 2 === 0 ? COR.VERMELHO : (crit ? COR.LARANJA : COR.AMARELO);
      this.roundRect(LARG_TELA / 2 - 54, 27, 108, 42, 8, "#16121e", corT, 2.5);
      this.texto(String(tInt).padStart(2, "0"), LARG_TELA / 2, 49, 32, corT, true);

      const prog = clamp(Math.max(...this.jogadores.map((j) => j.x)) / this.faseCfg.comprimento, 0, 1);
      this.roundRect(LARG_TELA / 2 - 120, 76, 240, 8, 4, "#262a38");
      this.roundRect(LARG_TELA / 2 - 120, 76, 240 * prog, 8, 4, this.faseCfg.corTema);

      // Pontos no canto direito (se 1P)
      if (!this.modo2p) {
        this.texto(`PONTOS: ${fmt6(this.pontosTotais())}`, LARG_TELA - 265, 24, 21, COR.BRANCO);
        this.texto(`RECORDE: ${fmt6(Math.max(this.recorde, this.pontosTotais()))}`, LARG_TELA - 265, 48, 15, "#afb6c4");
        if (this.heroi.comboCount >= 2) {
          this.texto(`COMBO x${this.heroi.comboCount}!`, LARG_TELA - 260, 74, 26, this.heroi.comboCount >= 6 ? COR.CIANO : COR.AMARELO);
        }
      }

      // Barra do Chefao
      if (this.boss && this.boss.ativo) {
        const bw = 560, bx = LARG_TELA / 2 - bw / 2, by = 104;
        this.roundRect(bx - 8, by - 4, bw + 16, 40, 10, "rgba(18,12,24,0.88)", this.boss.cor, 2);
        this.texto(`VILAO: ${this.boss.nome} (${this.boss.hp}/${this.boss.hpMax})`, LARG_TELA / 2, by + 10, 15, this.boss.cor, true);
        this.roundRect(bx, by + 20, bw, 12, 5, "#301016");
        this.roundRect(bx, by + 20, bw * clamp(this.boss.hp / this.boss.hpMax, 0, 1), 12, 5, this.boss.furia ? COR.ROXO : COR.VERMELHO);
      }

      // Seta GO!
      if (this.goTimer > 0 && !this.arenaTravada && Math.floor(this.tempoGlobal * 6) % 2 === 0) {
        this.roundRect(LARG_TELA - 140, 155, 112, 46, 10, COR.AMARELO, COR.PRETO, 3);
        this.texto("GO! >>>", LARG_TELA - 84, 179, 24, COR.VERMELHO, true);
      }

      // Banner dramatico
      if (this.bannerTimer > 0) {
        ctx.fillStyle = "rgba(0,0,0,0.68)";
        ctx.fillRect(0, 208, LARG_TELA, 90);
        ctx.fillStyle = this.bannerCor;
        ctx.fillRect(0, 208, LARG_TELA, 3);
        ctx.fillRect(0, 295, LARG_TELA, 3);
        this.texto(this.bannerTexto, LARG_TELA / 2, 240, 34, this.bannerCor, true);
        if (this.bannerSub) this.texto(this.bannerSub, LARG_TELA / 2, 276, 20, COR.BRANCO, true);
      }
    }

    // ==================== TELAS: MENU / SELECAO / HISTORIA / CONTROLES / OVERLAY ====================
    desenharMenu() {
      this.desenharFundo(this.menuScroll, this.faseSel + 1);
      this.ctx.fillStyle = "rgba(8, 10, 18, 0.62)";
      this.ctx.fillRect(0, 0, LARG_TELA, ALT_TELA);

      const bob = Math.sin(this.tempoGlobal * 4) * 6;
      this.desenharSpritePes("cadillac_turbo", 1, 225, 558 + bob * 0.4, 115);
      this.desenharSpritePes("heroi_chute", 1, 210, 412 - bob, 118);
      this.desenharSpritePes("kira_chute", 1, 105, 365 + bob * 0.5, 112);
      this.desenharSpritePes("brutus_poder", -1, LARG_TELA - 145, 505 - bob * 0.5, 132);

      this.texto("CADILLAC ZUMBI", LARG_TELA / 2, 68, 60, COR.AMARELO, true);
      this.texto("5 FASES COM HISTORIA  •  3 HEROIS & FINAIS UNICOS  •  1P & 2P CO-OP", LARG_TELA / 2, 116, 20, COR.CIANO, true);

      this.roundRect(326, 146, 548, 358, 16, "rgba(16, 20, 34, 0.94)", COR.AMARELO, 3);

      const itens = [
        { label: "►  1 JOGADOR  (MODO HISTORIA)", cor: COR.AMARELO },
        { label: "2 JOGADORES  (CO-OP LOCAL)", cor: COR.BRANCO },
        { label: `<  DIFICULDADE: ${this.difCfg.nome}  >`, cor: this.difCfg.cor },
        { label: `<  FASE ${this.faseSel + 1}/5: ${FASES_CONFIG[this.faseSel].nome}  >`, cor: COR.BRANCO },
        { label: "CONTROLES E GOLPES (1P / 2P)", cor: COR.BRANCO },
      ];
      this.menuRects = [];
      itens.forEach((it, i) => {
        const y = 166 + i * 56;
        const r = { x: 350, y, w: 500, h: 46, idx: i };
        this.menuRects.push(r);
        if (this.menuIdx === i) {
          this.roundRect(r.x, r.y, r.w, r.h, 10, "#243052", COR.CIANO, 2.5);
        }
        this.texto(it.label, LARG_TELA / 2, y + 23, 21, this.menuIdx === i ? COR.AMARELO : it.cor, true);
      });

      this.texto(this.difCfg.desc, LARG_TELA / 2, 480, 14, this.difCfg.cor, true);
      this.texto(`RECORDE ARCADE: ${fmt6(this.recorde)}   |   SETAS + ENTER ou CLIQUE   |   M: Musica`, LARG_TELA / 2, ALT_TELA - 26, 16, "#dce3f0", true);
    }

    desenharSelecao() {
      this.desenharFundo(this.menuScroll, this.faseSel + 1);
      this.ctx.fillStyle = "rgba(10, 12, 22, 0.78)";
      this.ctx.fillRect(0, 0, LARG_TELA, ALT_TELA);

      const tit = this.modo2p ? "ESCOLHAM SEUS HEROIS! (2 JOGADORES CO-OP)" : "ESCOLHA SEU HEROI!";
      this.texto(tit, LARG_TELA / 2, 46, 34, COR.AMARELO, true);

      this.selRects = [];
      const wCard = 340, gap = 30, x0 = (LARG_TELA - (wCard * 3 + gap * 2)) / 2;
      HEROIS_CONFIG.forEach((h, i) => {
        const cx = x0 + i * (wCard + gap);
        const r = { x: cx, y: 88, w: wCard, h: 408, idx: i };
        this.selRects.push(r);
        const p1 = this.selP1 === i;
        const p2 = this.modo2p && this.selP2 === i;
        const corB = p1 ? COR.AMARELO : (p2 ? COR.CIANO : "#475569");
        this.roundRect(r.x, r.y, r.w, r.h, 14, p1 || p2 ? "#1c2440" : "#121626", corB, p1 || p2 ? 4 : 2);

        if (p1) {
          this.roundRect(cx + 12, 98, this.prontoP1 ? 105 : 44, 24, 6, COR.AMARELO);
          this.texto(this.prontoP1 ? "P1 PRONTO" : "P1", cx + (this.prontoP1 ? 64 : 34), 110, 13, COR.PRETO, true);
        }
        if (p2) {
          const bw = this.prontoP2 ? 105 : 44;
          this.roundRect(cx + wCard - bw - 12, 98, bw, 24, 6, COR.CIANO);
          this.texto(this.prontoP2 ? "P2 PRONTO" : "P2", cx + wCard - bw / 2 - 12, 110, 13, COR.PRETO, true);
        }

        const bob = (p1 || p2) ? Math.sin(this.tempoGlobal * 6 + i) * 5 : 0;
        const spKey = (p1 || p2) ? h.sprites.poder : h.sprites.run[0];
        this.desenharSpritePes(spKey, 1, cx + wCard / 2, 260 + bob, 140);

        this.texto(h.nome, cx + wCard / 2, 286, 30, h.cor, true);
        this.texto(h.titulo, cx + wCard / 2, 312, 15, COR.BRANCO, true);

        const bars = [
          ["VIDA", h.barras.vida, COR.VERDE],
          ["VELOC.", h.barras.vel, COR.CIANO],
          ["FORCA", h.barras.forca, COR.LARANJA],
          ["PODER", h.barras.poder, COR.ROXO],
        ];
        bars.forEach(([lbl, val, c], bi) => {
          const yb = 336 + bi * 20;
          this.texto(lbl, cx + 18, yb + 5, 12, COR.BRANCO);
          this.roundRect(cx + 82, yb, 234, 10, 4, "#242a3c");
          this.roundRect(cx + 82, yb, 234 * (val / 100), 10, 4, c);
        });

        this.roundRect(cx + 14, 422, wCard - 28, 60, 8, "#0e121e");
        this.texto(`PODER: ${h.poderNome}`, cx + wCard / 2, 440, 15, COR.AMARELO, true);
        this.texto(h.poderDesc, cx + wCard / 2, 464, 12, "#d7e0f0", true);
      });

      const inst = this.modo2p
        ? "P1: A/D + ESPACO/F confirma   |   P2: SETAS + ENTER/J confirma   |   ESC: Voltar"
        : "A/D ou CLIQUE no card para escolher   |   ENTER / ESPACO para jogar   |   ESC: Voltar";
      this.texto(inst, LARG_TELA / 2, 546, 18, COR.CIANO, true);
    }

    desenharHistoria() {
      const cfg = this.faseCfg;
      this.desenharFundo(this.menuScroll * 0.4, cfg.numero);
      this.ctx.fillStyle = "rgba(6, 8, 16, 0.80)";
      this.ctx.fillRect(0, 0, LARG_TELA, ALT_TELA);

      this.roundRect(88, 52, LARG_TELA - 176, ALT_TELA - 104, 16, "#101422", cfg.corTema, 3);
      this.texto(`FASE ${cfg.numero} DE ${FASES_CONFIG.length}   •   DIFICULDADE: ${this.difCfg.nome}`, LARG_TELA / 2, 88, 16, this.difCfg.cor, true);
      this.texto(cfg.capitulo, LARG_TELA / 2, 130, 32, cfg.corTema, true);
      this.texto(cfg.nome, LARG_TELA / 2, 166, 21, COR.AMARELO, true);

      // Heroi(s) na esquerda + Boss na direita
      this.jogadores.forEach((j, idx) => {
        this.desenharSpritePes(j.cfg.sprites.poder, 1, 175 + idx * 55, 344, this.jogadores.length === 1 ? 128 : 110);
      });
      this.desenharSpritePes(cfg.boss.spriteKey, -1, LARG_TELA - 175, 352, 148);

      // Caixa narrativa centralizada (zero sobreposicao!)
      this.roundRect(272, 206, LARG_TELA - 544, 132, 12, "#161c30", "#4b5c82", 2);
      cfg.historia.forEach((l, i) => {
        this.texto(l, LARG_TELA / 2, 254 + i * 34, 16, COR.BRANCO, true);
      });

      this.roundRect(136, 378, LARG_TELA - 272, 68, 10, "#200e18", cfg.boss.cor, 2);
      this.texto(cfg.falaBoss, LARG_TELA / 2, 412, 16, cfg.boss.cor, true);

      const corGo = Math.floor(this.tempoGlobal * 4) % 2 === 0 ? COR.AMARELO : COR.CIANO;
      this.texto("►  Pressione ENTER, ESPACO ou CLIQUE para iniciar a fase!", LARG_TELA / 2, 496, 21, corGo, true);
    }

    desenharControles() {
      this.desenharFundo(this.menuScroll, 1);
      this.ctx.fillStyle = "rgba(10, 12, 22, 0.85)";
      this.ctx.fillRect(0, 0, LARG_TELA, ALT_TELA);
      this.roundRect(70, 42, LARG_TELA - 140, ALT_TELA - 84, 16, "#121624", COR.CIANO, 3);
      this.texto("CONTROLES: 1 JOGADOR & 2 JOGADORES CO-OP", LARG_TELA / 2, 82, 32, COR.AMARELO, true);

      this.texto("MODO 1 JOGADOR (SOLO)", 115, 128, 20, COR.VERDE);
      [
        ["WASD ou Setas", "Mover & mudar de faixa"],
        ["ESPACO ou K", "Pular obstaculos/ondas"],
        ["SHIFT ou L", "Esquiva com invencibilidade"],
        ["Z ou J", "Combo 3 golpes / barris"],
        ["C (ou Z no ar)", "AVUADORA / Voadora"],
        ["X ou U", "Soltar Poder do Heroi"],
        ["F ou V", "Entrar no Cadillac / Boost"],
      ].forEach(([t, d], i) => {
        this.texto(t, 115, 168 + i * 38, 15, COR.AMARELO);
        this.texto(d, 270, 168 + i * 38, 15, COR.BRANCO);
      });

      this.texto("MODO 2 JOGADORES CO-OP", 620, 128, 20, COR.CIANO);
      [
        ["P1 Mover / Pular", "W A S D  /  ESPACO"],
        ["P1 Desvio / Soco", "SHIFT Esq.  /  F"],
        ["P1 Voadora / Poder", "G  /  H   (Turbo: R)"],
        ["P2 Mover / Pular", "SETAS  /  ENTER ou NUM 0"],
        ["P2 Desvio / Soco", "SHIFT Dir.  /  J ou NUM 1"],
        ["P2 Voadora / Poder", "K ou NUM 2  /  L ou NUM 3"],
        ["P2 Cadillac Turbo", "U ou NUM 5"],
      ].forEach(([t, d], i) => {
        this.texto(t, 620, 168 + i * 38, 15, t.includes("P1") ? COR.AMARELO : COR.CIANO);
        this.texto(d, 825, 168 + i * 38, 15, COR.BRANCO);
      });

      this.texto("M: Musica/Som   |   P: Pausa   |   CLIQUE ou ESC para voltar", LARG_TELA / 2, 504, 19, COR.CIANO, true);
    }

    desenharOverlayEstado() {
      this.ctx.fillStyle = "rgba(8, 10, 18, 0.72)";
      this.ctx.fillRect(0, 0, LARG_TELA, ALT_TELA);

      if (this.tela === "pausado") {
        this.texto("JOGO PAUSADO", LARG_TELA / 2, 210, 56, COR.AMARELO, true);
        this.texto("P / ESC: Continuar   |   R: Reiniciar Fase   |   Q: Menu Principal", LARG_TELA / 2, 290, 21, COR.BRANCO, true);
      } else if (this.tela === "fase_concluida") {
        const s = this.statsFase;
        this.roundRect(LARG_TELA / 2 - 300, 120, 600, 355, 14, "#121826", COR.VERDE, 3);
        this.texto(`FASE ${s.fase} CONCLUIDA!`, LARG_TELA / 2, 164, 34, COR.VERDE, true);
        this.texto(`Vilao derrotado: ${s.boss}`, LARG_TELA / 2, 212, 21, COR.AMARELO, true);
        this.texto(`Tempo restante (${s.tempo}s): +${s.bonusTempo} pts`, LARG_TELA / 2, 265, 20, COR.BRANCO, true);
        this.texto(`Bonus de vida: +${s.bonusVida} pts`, LARG_TELA / 2, 305, 20, COR.BRANCO, true);
        this.texto(`TOTAL: ${fmt6(s.total)}`, LARG_TELA / 2, 362, 34, COR.CIANO, true);
        this.texto("ENTER, ESPACO ou CLIQUE para a proxima fase!", LARG_TELA / 2, 432, 20, COR.AMARELO, true);
      } else if (this.tela === "gameover") {
        this.texto("FIM DE JOGO", LARG_TELA / 2, 200, 58, COR.VERMELHO, true);
        this.texto(`Pontuacao Final: ${fmt6(this.pontosTotais())}   |   Recorde: ${fmt6(this.recorde)}`, LARG_TELA / 2, 275, 22, COR.AMARELO, true);
        this.texto("ENTER / R / CLIQUE: Tentar Novamente   |   ESC: Menu Principal", LARG_TELA / 2, 340, 20, COR.BRANCO, true);
      } else if (this.tela === "vitoria") {
        const chave = this.modo2p ? "coop" : this.heroi.heroiId;
        const fin = FINAIS_HEROIS[chave] || FINAIS_HEROIS.leo;
        const total = this.pontosTotais();
        const rank = total >= 28000 ? "S" : (total >= 18000 ? "A" : (total >= 10000 ? "B" : "C"));

        this.roundRect(80, 34, LARG_TELA - 160, ALT_TELA - 68, 18, "#0e1222", fin.cor, 4);
        this.texto(fin.titulo, LARG_TELA / 2, 74, 32, fin.cor, true);
        this.texto(fin.subtitulo, LARG_TELA / 2, 110, 20, COR.AMARELO, true);

        this.desenharSpritePes("cadillac_turbo", 1, 225, 430, 100);
        this.jogadores.forEach((j, idx) => {
          this.desenharSpritePes(j.cfg.sprites.poder, 1, 195 + idx * 65, 336, 138);
        });

        fin.linhas.forEach((l, i) => {
          if (l) this.texto(l, 385, 166 + i * 25, 15, COR.BRANCO);
        });

        this.roundRect(385, 384, 690, 84, 12, "#181e34", COR.AMARELO, 2);
        this.ctx.strokeStyle = "#4b5a7d"; this.ctx.lineWidth = 2;
        this.ctx.beginPath(); this.ctx.moveTo(868, 396); this.ctx.lineTo(868, 456); this.ctx.stroke();
        this.texto(`PONTUACAO: ${fmt6(total)}   |   RECORDE: ${fmt6(this.recorde)}`, 408, 408, 16, COR.CIANO);
        this.texto(`DIFICULDADE: ${this.difCfg.nome}   |   5/5 FASES COMPLETAS!`, 408, 440, 15, this.difCfg.cor);
        this.texto(`RANK ${rank}`, 972, 426, 34, COR.AMARELO, true);

        this.texto("ENTER / CLIQUE: Jogar Novamente   |   ESC: Menu Principal (teste outro heroi!)", LARG_TELA / 2, 520, 19, COR.BRANCO, true);
      }
    }

    // ==================== INPUT TECLADO / MOUSE / TOUCH ====================
    _confirmarMenu() {
      if (this.menuIdx === 0) this.abrirSelecao(false);
      else if (this.menuIdx === 1) this.abrirSelecao(true);
      else if (this.menuIdx === 2) { this.difIdx = (this.difIdx + 1) % DIFICULDADES_CONFIG.length; this.audio.tocar("selecionar"); }
      else if (this.menuIdx === 3) { this.faseSel = (this.faseSel + 1) % FASES_CONFIG.length; this.audio.tocar("pulo"); }
      else if (this.menuIdx === 4) { this.tela = "controles"; this.audio.tocar("soco"); }
    }

    dispararAcaoTouch(act) {
      this.audio.desbloquear();
      if (this.tela !== "jogando") return;
      const h = this.heroi;
      if (act === "pular") h.iniciarPulo(this.audio);
      else if (act === "esquiva") h.iniciarEsquiva(this.touchJoy.x, this.touchJoy.z, this.audio);
      else if (act === "soco") h.iniciarSoco(this.audio);
      else if (act === "voadora") h.iniciarVoadora(this.audio);
      else if (act === "poder") h.iniciarPoder(this.projHeroi, this.audio);
      else if (act === "cadillac") {
        if (h.entrarNoCadillac(this.audio)) this.mostrarBanner("CADILLAC V8 ATIVADO!", "ATROPELE TODOS OS VILOES!", COR.CIANO, 1.5);
      }
    }

    _vincularEventos() {
      const bloquearScroll = new Set(["ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight", "Space"]);

      window.addEventListener("keydown", (e) => {
        if (bloquearScroll.has(e.code)) e.preventDefault();
        this.audio.desbloquear();
        const repetida = this.teclas.has(e.code);
        this.teclas.add(e.code);
        if (repetida) return;

        if (e.code === "KeyM") { this.audio.alternarMudo(); return; }

        if (this.tela === "menu") {
          if (e.code === "ArrowUp" || e.code === "KeyW") { this.menuIdx = (this.menuIdx + 4) % 5; this.audio.tocar("selecionar"); }
          else if (e.code === "ArrowDown" || e.code === "KeyS") { this.menuIdx = (this.menuIdx + 1) % 5; this.audio.tocar("selecionar"); }
          else if (e.code === "ArrowLeft" || e.code === "KeyA") {
            if (this.menuIdx === 2) { this.difIdx = (this.difIdx + DIFICULDADES_CONFIG.length - 1) % DIFICULDADES_CONFIG.length; this.audio.tocar("selecionar"); }
            else if (this.menuIdx === 3) { this.faseSel = (this.faseSel + FASES_CONFIG.length - 1) % FASES_CONFIG.length; this.audio.tocar("pulo"); }
          } else if (e.code === "ArrowRight" || e.code === "KeyD") {
            if (this.menuIdx === 2) { this.difIdx = (this.difIdx + 1) % DIFICULDADES_CONFIG.length; this.audio.tocar("selecionar"); }
            else if (this.menuIdx === 3) { this.faseSel = (this.faseSel + 1) % FASES_CONFIG.length; this.audio.tocar("pulo"); }
          } else if (e.code === "Enter" || e.code === "Space") this._confirmarMenu();
          return;
        }

        if (this.tela === "selecao") {
          if (e.code === "Escape") { this.tela = "menu"; return; }
          if (!this.modo2p) {
            if (e.code === "KeyA" || e.code === "ArrowLeft") { this.selP1 = (this.selP1 + 2) % 3; this.audio.tocar("selecionar"); }
            else if (e.code === "KeyD" || e.code === "ArrowRight") { this.selP1 = (this.selP1 + 1) % 3; this.audio.tocar("selecionar"); }
            else if (e.code === "Enter" || e.code === "Space") { this.audio.tocar("item"); this.iniciarCampanha(this.faseSel, true); }
          } else {
            if (e.code === "KeyA" && !this.prontoP1) { this.selP1 = (this.selP1 + 2) % 3; this.audio.tocar("selecionar"); }
            else if (e.code === "KeyD" && !this.prontoP1) { this.selP1 = (this.selP1 + 1) % 3; this.audio.tocar("selecionar"); }
            else if (e.code === "Space" || e.code === "KeyF") { this.prontoP1 = !this.prontoP1; this.audio.tocar("item"); }
            else if (e.code === "ArrowLeft" && !this.prontoP2) { this.selP2 = (this.selP2 + 2) % 3; this.audio.tocar("selecionar"); }
            else if (e.code === "ArrowRight" && !this.prontoP2) { this.selP2 = (this.selP2 + 1) % 3; this.audio.tocar("selecionar"); }
            else if (e.code === "Enter" || e.code === "KeyJ") { this.prontoP2 = !this.prontoP2; this.audio.tocar("item"); }
            if (this.prontoP1 && this.prontoP2) this.iniciarCampanha(this.faseSel, true);
          }
          return;
        }

        if (this.tela === "historia") {
          if (e.code === "Enter" || e.code === "Space") {
            this.carregarFase(this.faseIdx, this.historiaManterStatus);
            this.tela = "jogando";
          } else if (e.code === "Escape") { this.tela = "menu"; }
          return;
        }

        if (this.tela === "controles") {
          if (e.code === "Escape" || e.code === "Enter" || e.code === "Space") this.tela = "menu";
          return;
        }

        if (this.tela === "pausado") {
          if (e.code === "KeyP" || e.code === "Escape") this.tela = "jogando";
          else if (e.code === "KeyR") { this.carregarFase(this.faseIdx, false); this.tela = "jogando"; }
          else if (e.code === "KeyQ") { this.tela = "menu"; this.audio.tocarMusica("menu"); }
          return;
        }

        if (this.tela === "fase_concluida") {
          if (e.code === "Enter" || e.code === "Space") {
            this.faseIdx += 1;
            this.faseCfg = FASES_CONFIG[this.faseIdx];
            this.historiaManterStatus = true;
            this.tela = "historia";
            this.audio.tocarMusica("menu");
          }
          return;
        }

        if (this.tela === "gameover" || this.tela === "vitoria") {
          if (e.code === "Enter" || e.code === "KeyR") {
            this.iniciarCampanha(this.tela === "vitoria" ? 0 : this.faseIdx, true);
          } else if (e.code === "Escape") {
            this.tela = "menu";
            this.audio.tocarMusica("menu");
          }
          return;
        }

        // Gameplay 1P / 2P
        if (this.tela === "jogando") {
          if (e.code === "KeyP" || e.code === "Escape") { this.tela = "pausado"; return; }
          const p1 = this.jogadores[0];
          if (!this.modo2p) {
            if (e.code === "Space" || e.code === "KeyK") p1.iniciarPulo(this.audio);
            else if (e.code === "ShiftLeft" || e.code === "ShiftRight" || e.code === "KeyL") p1.iniciarEsquiva(0, 0, this.audio);
            else if (e.code === "KeyZ" || e.code === "KeyJ") p1.iniciarSoco(this.audio);
            else if (e.code === "KeyC") p1.iniciarVoadora(this.audio);
            else if (e.code === "KeyX" || e.code === "KeyU") p1.iniciarPoder(this.projHeroi, this.audio);
            else if (e.code === "KeyF" || e.code === "KeyV") {
              if (p1.entrarNoCadillac(this.audio)) this.mostrarBanner("CADILLAC V8 ATIVADO!", "ATROPELE TODOS OS VILOES!", COR.CIANO, 1.5);
              else if (p1.noCarro) { p1.carroBoost = 0.65; this.audio.tocar("cadillac"); }
            }
          } else {
            const p2 = this.jogadores[1];
            if (e.code === "Space") p1.iniciarPulo(this.audio);
            else if (e.code === "ShiftLeft") p1.iniciarEsquiva(0, 0, this.audio);
            else if (e.code === "KeyF") p1.iniciarSoco(this.audio);
            else if (e.code === "KeyG") p1.iniciarVoadora(this.audio);
            else if (e.code === "KeyH") p1.iniciarPoder(this.projHeroi, this.audio);
            else if (e.code === "KeyR") { if (p1.entrarNoCadillac(this.audio)) this.mostrarBanner("P1 NO CADILLAC V8!", "ATROPELE A HORDA!", COR.AMARELO, 1.4); }
            if (p2) {
              if (e.code === "Enter" || e.code === "Numpad0") p2.iniciarPulo(this.audio);
              else if (e.code === "ShiftRight" || e.code === "NumpadDecimal") p2.iniciarEsquiva(0, 0, this.audio);
              else if (e.code === "KeyJ" || e.code === "Numpad1") p2.iniciarSoco(this.audio);
              else if (e.code === "KeyK" || e.code === "Numpad2") p2.iniciarVoadora(this.audio);
              else if (e.code === "KeyL" || e.code === "Numpad3") p2.iniciarPoder(this.projHeroi, this.audio);
              else if (e.code === "KeyU" || e.code === "Numpad5") { if (p2.entrarNoCadillac(this.audio)) this.mostrarBanner("P2 NO CADILLAC V8!", "ATROPELE A HORDA!", COR.CIANO, 1.4); }
            }
          }
        }
      });

      window.addEventListener("keyup", (e) => { this.teclas.delete(e.code); });

      // Clique / toque no canvas para menus, selecao, historia, transicao
      this.canvas.addEventListener("pointerdown", (e) => {
        this.audio.desbloquear();
        const rect = this.canvas.getBoundingClientRect();
        const vx = ((e.clientX - rect.left) / rect.width) * LARG_TELA;
        const vy = ((e.clientY - rect.top) / rect.height) * ALT_TELA;

        if (this.tela === "menu") {
          for (const r of this.menuRects) {
            if (vx >= r.x && vx <= r.x + r.w && vy >= r.y && vy <= r.y + r.h) {
              this.menuIdx = r.idx;
              if ((r.idx === 2 || r.idx === 3) && vx < r.x + 110) {
                if (r.idx === 2) { this.difIdx = (this.difIdx + DIFICULDADES_CONFIG.length - 1) % DIFICULDADES_CONFIG.length; this.audio.tocar("selecionar"); }
                else { this.faseSel = (this.faseSel + FASES_CONFIG.length - 1) % FASES_CONFIG.length; this.audio.tocar("pulo"); }
              } else {
                this._confirmarMenu();
              }
              return;
            }
          }
        } else if (this.tela === "selecao") {
          for (const r of this.selRects) {
            if (vx >= r.x && vx <= r.x + r.w && vy >= r.y && vy <= r.y + r.h) {
              if (!this.modo2p) {
                if (this.selP1 === r.idx) { this.audio.tocar("item"); this.iniciarCampanha(this.faseSel, true); }
                else { this.selP1 = r.idx; this.audio.tocar("selecionar"); }
              } else {
                if (!this.prontoP1) { this.selP1 = r.idx; this.prontoP1 = true; this.audio.tocar("item"); }
                else { this.selP2 = r.idx; this.prontoP2 = true; this.audio.tocar("item"); this.iniciarCampanha(this.faseSel, true); }
              }
              return;
            }
          }
        } else if (this.tela === "historia") {
          this.carregarFase(this.faseIdx, this.historiaManterStatus);
          this.tela = "jogando";
        } else if (this.tela === "controles") {
          this.tela = "menu";
        } else if (this.tela === "fase_concluida") {
          this.faseIdx += 1; this.faseCfg = FASES_CONFIG[this.faseIdx];
          this.historiaManterStatus = true; this.tela = "historia"; this.audio.tocarMusica("menu");
        } else if (this.tela === "gameover" || this.tela === "vitoria") {
          this.iniciarCampanha(this.tela === "vitoria" ? 0 : this.faseIdx, true);
        } else if (this.tela === "pausado") {
          this.tela = "jogando";
        }
      });
    }

    frame(dt) {
      this.tempoGlobal += dt;
      if (this.tela === "menu" || this.tela === "selecao" || this.tela === "historia" || this.tela === "controles") {
        this.menuScroll += dt * 75;
        if (this.tela === "menu") this.desenharMenu();
        else if (this.tela === "selecao") this.desenharSelecao();
        else if (this.tela === "historia") this.desenharHistoria();
        else this.desenharControles();
      } else if (this.tela === "jogando") {
        this.atualizarJogando(dt);
        this.desenharMundo();
      } else {
        this.desenharMundo();
        this.desenharOverlayEstado();
      }
    }
  }

  // ==================== INICIALIZACAO DA PAGINA ====================
  window.addEventListener("DOMContentLoaded", async () => {
    const canvas = document.getElementById("game-canvas");
    const bar = document.getElementById("loading-bar");
    const status = document.getElementById("loading-status");
    const overlay = document.getElementById("loading-overlay");

    await carregarTodosSprites((ok, total, key) => {
      const pct = Math.round((ok / total) * 100);
      if (bar) bar.style.width = `${pct}%`;
      if (status) status.textContent = `Carregando ${key}... (${ok}/${total})`;
    });

    const jogo = new JogoWeb(canvas);
    window.__CADILLAC_GAME__ = jogo;

    // Botoes da barra superior
    const btnSound = document.getElementById("btn-sound");
    if (btnSound) btnSound.addEventListener("click", () => jogo.audio.alternarMudo());

    const touchLayer = document.getElementById("touch-layer");
    const btnTouch = document.getElementById("btn-touch");
    const ehTouch = ("ontouchstart" in window) || (navigator.maxTouchPoints > 0);
    if (ehTouch && touchLayer) {
      touchLayer.classList.remove("hidden");
      if (btnTouch) btnTouch.classList.add("active");
    }
    if (btnTouch && touchLayer) {
      btnTouch.addEventListener("click", () => {
        touchLayer.classList.toggle("hidden");
        btnTouch.classList.toggle("active");
      });
    }

    const btnFull = document.getElementById("btn-fullscreen");
    const frameEl = document.getElementById("canvas-frame");
    if (btnFull && frameEl) {
      btnFull.addEventListener("click", () => {
        if (!document.fullscreenElement) frameEl.requestFullscreen?.().catch(() => {});
        else document.exitFullscreen?.().catch(() => {});
      });
    }

    // Joystick e botoes multi-touch
    const joyBase = document.getElementById("joy-base");
    const joyKnob = document.getElementById("joy-knob");
    let joyPid = null;
    if (joyBase && joyKnob) {
      const moverJoy = (cx, cy) => {
        const r = joyBase.getBoundingClientRect();
        const dx = cx - (r.left + r.width / 2);
        const dy = cy - (r.top + r.height / 2);
        const maxR = r.width * 0.42;
        const dist = Math.hypot(dx, dy);
        const cl = Math.min(dist, maxR);
        const nx = dist > 6 ? (dx / dist) * (cl / maxR) : 0;
        const ny = dist > 6 ? (dy / dist) * (cl / maxR) : 0;
        jogo.touchJoy.x = nx; jogo.touchJoy.z = ny;
        joyKnob.style.transform = `translate(calc(-50% + ${nx * maxR}px), calc(-50% + ${ny * maxR}px))`;
      };
      joyBase.addEventListener("pointerdown", (e) => {
        e.stopPropagation();
        joyBase.setPointerCapture(e.pointerId);
        joyPid = e.pointerId;
        moverJoy(e.clientX, e.clientY);
      });
      joyBase.addEventListener("pointermove", (e) => { if (e.pointerId === joyPid) moverJoy(e.clientX, e.clientY); });
      const soltarJoy = (e) => {
        if (e.pointerId !== joyPid) return;
        joyPid = null; jogo.touchJoy.x = 0; jogo.touchJoy.z = 0;
        joyKnob.style.transform = "translate(-50%, -50%)";
      };
      joyBase.addEventListener("pointerup", soltarJoy);
      joyBase.addEventListener("pointercancel", soltarJoy);
    }

    document.querySelectorAll(".t-btn").forEach((btn) => {
      btn.addEventListener("pointerdown", (e) => {
        e.stopPropagation();
        btn.classList.add("pressed");
        jogo.dispararAcaoTouch(btn.dataset.act);
      });
      const off = () => btn.classList.remove("pressed");
      btn.addEventListener("pointerup", off);
      btn.addEventListener("pointercancel", off);
      btn.addEventListener("pointerleave", off);
    });

    if (overlay) overlay.classList.add("done");

    // Loop 60 FPS
    let ultimo = performance.now();
    function loop(agora) {
      const dt = Math.min(0.05, Math.max(0.001, (agora - ultimo) / 1000));
      ultimo = agora;
      jogo.frame(dt);
      requestAnimationFrame(loop);
    }
    requestAnimationFrame(loop);
  });
})();
