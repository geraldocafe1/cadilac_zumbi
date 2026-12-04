package com.cadillaczumbi.arcade

import android.graphics.Color
import kotlin.math.abs
import kotlin.math.max
import kotlin.math.min
import kotlin.math.sign
import kotlin.random.Random

const val VIRTUAL_W = 1200
const val VIRTUAL_H = 600
const val Z_MIN = 402f
const val Z_MAX = 566f

data class HeroiConfig(
  val id: String,
  val nome: String,
  val titulo: String,
  val cor: Int,
  val hp: Int,
  val velX: Float,
  val velZ: Float,
  val pulo: Float,
  val socoDano: Int,
  val chuteDano: Int,
  val voadoraDano: Int,
  val voadoraVel: Float,
  val cdSoco: Float,
  val cdVoadora: Float,
  val cdEsquiva: Float,
  val poderTipo: String,
  val poderNome: String,
  val poderDesc: String,
  val poderDano: Int,
  val poderCusto: Float,
  val poderSom: String,
  val poderRaio: Float,
  val barVida: Int,
  val barVel: Int,
  val barForca: Int,
  val barPoder: Int
)

val HEROIS_CONFIG = listOf(
  HeroiConfig(
    id = "leo",
    nome = "LEO",
    titulo = "O Equilibrado",
    cor = Color.rgb(55, 185, 255),
    hp = 100, velX = 330f, velZ = 220f, pulo = 545f,
    socoDano = 16, chuteDano = 26, voadoraDano = 34, voadoraVel = 470f,
    cdSoco = 0.20f, cdVoadora = 0.50f, cdEsquiva = 0.60f,
    poderTipo = "poder", poderNome = "ONDA AZUL",
    poderDesc = "Esfera explosiva e recarga rapida",
    poderDano = 44, poderCusto = 25f, poderSom = "poder", poderRaio = 115f,
    barVida = 70, barVel = 75, barForca = 72, barPoder = 80
  ),
  HeroiConfig(
    id = "kira",
    nome = "KIRA",
    titulo = "A Relampago",
    cor = Color.rgb(245, 72, 92),
    hp = 85, velX = 410f, velZ = 270f, pulo = 615f,
    socoDano = 14, chuteDano = 24, voadoraDano = 38, voadoraVel = 555f,
    cdSoco = 0.14f, cdVoadora = 0.36f, cdEsquiva = 0.40f,
    poderTipo = "raio", poderNome = "RAIO DUPLO",
    poderDesc = "2 laminas eletricas velozes em leque",
    poderDano = 34, poderCusto = 24f, poderSom = "poder_raio", poderRaio = 95f,
    barVida = 58, barVel = 100, barForca = 68, barPoder = 92
  ),
  HeroiConfig(
    id = "brutus",
    nome = "BRUTUS",
    titulo = "O Tanque",
    cor = Color.rgb(255, 138, 38),
    hp = 145, velX = 280f, velZ = 195f, pulo = 505f,
    socoDano = 24, chuteDano = 40, voadoraDano = 48, voadoraVel = 440f,
    cdSoco = 0.25f, cdVoadora = 0.56f, cdEsquiva = 0.68f,
    poderTipo = "fogo", poderNome = "METEORO FOGO",
    poderDesc = "Bola de fogo gigante e devastadora",
    poderDano = 68, poderCusto = 32f, poderSom = "poder_fogo", poderRaio = 165f,
    barVida = 100, barVel = 58, barForca = 100, barPoder = 88
  )
)

data class EmboscadaConfig(val x: Float, val onda: List<String>, var ativada: Boolean = false)

data class BossConfig(
  val id: String,
  val nome: String,
  val titulo: String,
  val hp: Int,
  val spriteAsset: String,
  val altura: Int,
  val velocidade: Float,
  val cor: Int
)

data class FaseConfig(
  val numero: Int,
  val nome: String,
  val subtitulo: String,
  val fundoAsset: String,
  val comprimento: Float,
  val tempoLimite: Float,
  val corTema: Int,
  val neblinaCor: Int,
  val tiposZumbi: List<String>,
  val tiposObstaculo: List<String>,
  val emboscadas: List<Pair<Float, List<String>>>,
  val boss: BossConfig
)

val FASES_CONFIG = listOf(
  FaseConfig(
    numero = 1,
    nome = "AVENIDA EM RUINAS",
    subtitulo = "Sobreviva a horda e derrote o Dr. Necro-Toxico!",
    fundoAsset = "sprites/bg_fase1.png",
    comprimento = 3200f,
    tempoLimite = 95f,
    corTema = Color.rgb(255, 140, 60),
    neblinaCor = Color.argb(18, 255, 120, 40),
    tiposZumbi = listOf("andarilho", "corredor"),
    tiposObstaculo = listOf("barricada", "barril", "carro", "barril", "barricada"),
    emboscadas = listOf(
      950f to listOf("andarilho", "andarilho", "corredor", "andarilho"),
      2050f to listOf("andarilho", "corredor", "corredor", "andarilho", "andarilho")
    ),
    boss = BossConfig(
      id = "necro", nome = "DR. NECRO-TOXICO", titulo = "Bio-Cientista Mutante",
      hp = 340, spriteAsset = "sprites/boss_necro.png", altura = 148, velocidade = 155f,
      cor = Color.rgb(120, 255, 70)
    )
  ),
  FaseConfig(
    numero = 2,
    nome = "RODOVIA TOXICA",
    subtitulo = "Desvie do acido e encare o Carniceiro Blindado!",
    fundoAsset = "sprites/bg_fase2.png",
    comprimento = 3600f,
    tempoLimite = 100f,
    corTema = Color.rgb(75, 245, 130),
    neblinaCor = Color.argb(20, 40, 220, 110),
    tiposZumbi = listOf("andarilho", "corredor", "cuspidor"),
    tiposObstaculo = listOf("poca_acida", "barril", "barricada", "carro", "poca_acida"),
    emboscadas = listOf(
      1050f to listOf("andarilho", "corredor", "cuspidor", "andarilho", "corredor"),
      2300f to listOf("corredor", "cuspidor", "andarilho", "corredor", "cuspidor", "andarilho")
    ),
    boss = BossConfig(
      id = "carniceiro", nome = "CARNICEIRO BLINDADO", titulo = "Brutamontes da Rodovia",
      hp = 460, spriteAsset = "sprites/boss_carniceiro.png", altura = 168, velocidade = 175f,
      cor = Color.rgb(255, 110, 50)
    )
  ),
  FaseConfig(
    numero = 3,
    nome = "FORTALEZA DO APOCALIPSE",
    subtitulo = "Ataque final contra o Lorde Zumbi Ciborgue!",
    fundoAsset = "sprites/bg_fase3.png",
    comprimento = 4000f,
    tempoLimite = 115f,
    corTema = Color.rgb(255, 65, 95),
    neblinaCor = Color.argb(22, 220, 35, 55),
    tiposZumbi = listOf("andarilho", "corredor", "cuspidor"),
    tiposObstaculo = listOf("espinhos", "barril", "barricada", "carro", "poca_acida", "espinhos"),
    emboscadas = listOf(
      950f to listOf("corredor", "corredor", "cuspidor", "andarilho", "corredor"),
      2050f to listOf("cuspidor", "corredor", "andarilho", "cuspidor", "corredor", "andarilho"),
      3000f to listOf("corredor", "cuspidor", "corredor", "cuspidor", "andarilho", "corredor")
    ),
    boss = BossConfig(
      id = "ciborgue", nome = "LORDE ZUMBI CIBORGUE", titulo = "Soberano da Horda",
      hp = 600, spriteAsset = "sprites/boss_ciborgue.png", altura = 158, velocidade = 195f,
      cor = Color.rgb(190, 90, 255)
    )
  )
)

data class Particula(
  var x: Float, var y: Float, var vx: Float, var vy: Float,
  val cor: Int, val raio: Float = 5f, var vida: Float = 0.38f,
  val vidaMax: Float = 0.38f, val gravidade: Float = 420f
)

data class TextoFlutuante(
  var x: Float, var y: Float, val texto: String, val cor: Int,
  val tamanho: Float = 26f, var vida: Float = 0.75f, val vidaMax: Float = 0.75f
)

data class FantasmaRastro(
  val x: Float, val z: Float, val y: Float,
  val direcao: Int, val pose: String, var vida: Float = 0.16f
)

data class HitboxAtaque(
  val xMin: Float, val xMax: Float, val z: Float, val prof: Float,
  val dano: Int, val empurraoX: Float, val empurraoY: Float,
  val label: String, val cor: Int
)

class ItemColetavel(var x: Float, zInicial: Float, val tipo: String) {
  var z: Float = zInicial.coerceIn(Z_MIN + 12f, Z_MAX - 10f)
  var y: Float = 18f
  var vy: Float = 220f
  var tempo: Float = 0f
  var vidaRestante: Float = 14f

  fun update(dt: Float): Boolean {
    tempo += dt
    vidaRestante -= dt
    if (y > 0f || vy > 0f) {
      vy -= 920f * dt
      y += vy * dt
      if (y <= 0f) {
        y = 0f
        vy = if (abs(vy) > 90f) -vy * 0.35f else 0f
      }
    }
    return vidaRestante > 0f
  }
}

class ObstaculoRua(var x: Float, zInicial: Float, val tipo: String, rng: Random = Random.Default) {
  var z: Float = zInicial.coerceIn(Z_MIN + 14f, Z_MAX - 10f)
  var tempo: Float = rng.nextFloat() * 5f
  var ativo: Boolean = true
  var flashTimer: Float = 0f

  val larg: Float
  val alt: Float
  val prof: Float
  var hp: Int
  val destrutivel: Boolean
  var explosivo: Boolean
  val danoContato: Int

  init {
    when (tipo) {
      "barril" -> {
        larg = 46f; alt = 56f; prof = 28f; hp = 30
        destrutivel = true; explosivo = rng.nextFloat() < 0.45f; danoContato = 0
      }
      "barricada" -> {
        larg = 76f; alt = 44f; prof = 30f; hp = 45
        destrutivel = true; explosivo = false; danoContato = 12
      }
      "carro" -> {
        larg = 148f; alt = 62f; prof = 34f; hp = 999
        destrutivel = false; explosivo = false; danoContato = 14
      }
      "poca_acida" -> {
        larg = 92f; alt = 18f; prof = 28f; hp = 999
        destrutivel = false; explosivo = false; danoContato = 14
      }
      else -> {
        larg = 72f; alt = 26f; prof = 26f; hp = 999
        destrutivel = false; explosivo = false; danoContato = 16
      }
    }
  }
}

class Projetil(
  var x: Float, var z: Float, var y: Float,
  var vx: Float, var vz: Float,
  val dano: Int, val origem: String, val tipo: String,
  val raioExplosao: Float = 115f
) {
  var tempo: Float = 0f
  var ativo: Boolean = true
  var vy: Float = if (tipo == "frasco") 230f else 0f
  val raio: Float = when (tipo) {
    "fogo" -> 28f
    "poder" -> 22f
    "raio", "plasma" -> 18f
    else -> 14f
  }

  fun update(dt: Float): String? {
    tempo += dt
    x += vx * dt
    z = (z + vz * dt).coerceIn(Z_MIN, Z_MAX)
    if (tipo == "frasco") {
      vy -= 620f * dt
      y += vy * dt
      if (y <= 0f) {
        y = 0f
        ativo = false
        return "explodir_acido"
      }
    }
    if (tempo > 2.4f) ativo = false
    return null
  }
}

class BombaMotoqueiro(var x: Float, zInicial: Float, var vx: Float, var vz: Float) {
  var z: Float = zInicial.coerceIn(Z_MIN + 10f, Z_MAX - 10f)
  var y: Float = 58f
  var vy: Float = 180f
  var pavio: Float = 1.25f
  var tempo: Float = 0f
  var ativo: Boolean = true
  val dano: Int = 20
  val raioExplosao: Float = 96f

  fun update(dt: Float): String? {
    tempo += dt
    pavio -= dt
    x += vx * dt
    z = (z + vz * dt).coerceIn(Z_MIN + 8f, Z_MAX - 8f)
    if (y > 0f || vy > 0f) {
      vy -= 760f * dt
      y += vy * dt
      if (y <= 0f) {
        y = 0f
        if (abs(vy) > 95f) {
          vy = -vy * 0.38f; vx *= 0.55f; vz *= 0.55f
        } else {
          vy = 0f; vx *= 0.2f; vz *= 0.2f
        }
      }
    } else {
      vx *= max(0f, 1f - dt * 6f)
      vz *= max(0f, 1f - dt * 6f)
    }
    if (pavio <= 0f) {
      ativo = false
      return "explodir"
    }
    return null
  }
}

class MotoqueiroVilao(var x: Float, zInicial: Float, var direcao: Int = -1, faseNum: Int = 1) {
  var z: Float = zInicial.coerceIn(Z_MIN + 14f, Z_MAX - 12f)
  var y = 0f; var vx = 0f; var vy = 0f
  var tempo = Random.nextFloat() * 5f
  var ativo = true; var morto = false; var morteTimer = 0f
  var hitFlash = 0f; var stunTimer = 0f
  val nome = "Motoqueiro Bomba"
  val hpMax = 120 + (faseNum - 1) * 28
  var hp = hpMax
  val velocidade = 265f + (faseNum - 1) * 25f
  val pontos = 450
  var bombaCooldown = 1.1f + Random.nextFloat() * 0.8f
  var contatoCooldown = 0f
  var alvoZ = z

  fun levarDano(d: Int, empX: Float, empY: Float = 0f): Boolean {
    if (morto) return false
    hp = max(0, hp - d)
    hitFlash = 0.16f; stunTimer = 0.18f; vx = empX * 0.65f
    if (empY > 140f) vy = min(220f, empY * 0.65f)
    if (hp <= 0) {
      hp = 0; morto = true; morteTimer = 0.75f; vy = 290f; vx = empX * 0.85f
      return true
    }
    return false
  }

  fun update(
    dt: Float,
    heroi: JogadorHeroi,
    bombas: MutableList<BombaMotoqueiro>,
    camMinX: Float,
    camMaxX: Float
  ): String? {
    tempo += dt
    if (hitFlash > 0f) hitFlash = max(0f, hitFlash - dt)
    if (contatoCooldown > 0f) contatoCooldown = max(0f, contatoCooldown - dt)

    if (y > 0f || vy > 0f) {
      vy -= 920f * dt; y += vy * dt; x += vx * dt
      if (y <= 0f) { y = 0f; vy = 0f; vx *= 0.3f }
    } else if (abs(vx) > 6f) {
      x += vx * dt; vx *= max(0f, 1f - dt * 6.5f)
    }

    if (morto) {
      morteTimer -= dt
      if (morteTimer <= 0f) ativo = false
      return null
    }
    if (stunTimer > 0f) { stunTimer = max(0f, stunTimer - dt); return null }

    x += direcao * velocidade * dt
    if (x < camMinX + 70f) {
      direcao = 1; alvoZ = Z_MIN + 22f + Random.nextFloat() * (Z_MAX - Z_MIN - 40f)
    } else if (x > camMaxX - 70f) {
      direcao = -1; alvoZ = Z_MIN + 22f + Random.nextFloat() * (Z_MAX - Z_MIN - 40f)
    }

    val dzAlvo = (if (abs(heroi.x - x) < 420f) heroi.z else alvoZ) - z
    if (abs(dzAlvo) > 10f) z += sign(dzAlvo) * min(abs(dzAlvo), 125f * dt)
    z = z.coerceIn(Z_MIN + 14f, Z_MAX - 12f)

    bombaCooldown -= dt
    if (bombaCooldown <= 0f && x in (camMinX + 30f)..(camMaxX - 30f) && heroi.vivo()) {
      bombaCooldown = 1.85f + Random.nextFloat() * 0.9f
      val vxB = ((heroi.x - x) * 0.65f).coerceIn(-240f, 240f)
      val vzB = ((heroi.z - z) * 0.7f).coerceIn(-90f, 90f)
      bombas.add(BombaMotoqueiro(x - direcao * 24f, z, vxB, vzB))
      return "soltou_bomba"
    }

    if (contatoCooldown <= 0f && !heroi.noCarro && heroi.vivo() && abs(heroi.x - x) < 74f && abs(heroi.z - z) < 32f && heroi.y < 42f) {
      contatoCooldown = 1.0f
      return "atropelou"
    }
    return null
  }
}

class CadillacEspecial(camX: Float, zInicial: Float) {
  var x: Float = camX - 220f
  var z: Float = zInicial.coerceIn(Z_MIN + 40f, Z_MAX - 25f)
  var tempo: Float = 0f
  var ativo: Boolean = true
  val atingidos = HashSet<Int>()

  fun update(dt: Float, camX: Float) {
    tempo += dt
    x += 980f * dt
    if (x - camX > VIRTUAL_W + 360f) ativo = false
  }
}

class OndaChoque(val x: Float, val z: Float, val dano: Int, val cor: Int) {
  var raio: Float = 24f
  val raioMax: Float = 260f
  var ativo: Boolean = true
  var acertouHeroi: Boolean = false

  fun update(dt: Float) {
    raio += 420f * dt
    if (raio >= raioMax) ativo = false
  }
}

class Zumbi(var x: Float, zInicial: Float, val tipo: String) {
  var z: Float = zInicial.coerceIn(Z_MIN + 10f, Z_MAX - 10f)
  var y = 0f; var vx = 0f; var vy = 0f
  var direcao = -1
  var tempo = Random.nextFloat() * 6f
  var ativo = true
  var hitFlash = 0f; var stunTimer = 0f
  var derrubado = false
  var ataqueCooldown = 0.5f + Random.nextFloat() * 0.8f
  var ataqueAnim = 0f
  var morteTimer = 0f
  var morto = false

  val nome: String; val hpMax: Int; var hp: Int
  val velocidade: Float; val dano: Int; val alcance: Float; val pontos: Int

  init {
    when (tipo) {
      "corredor" -> { nome = "Zumbi Corredor"; hpMax = 52; velocidade = 195f; dano = 11; alcance = 62f; pontos = 180 }
      "cuspidor" -> { nome = "Zumbi Toxico"; hpMax = 68; velocidade = 112f; dano = 13; alcance = 380f; pontos = 230 }
      else -> { nome = "Zumbi Andarilho"; hpMax = 74; velocidade = 108f; dano = 12; alcance = 64f; pontos = 140 }
    }
    hp = hpMax
  }

  fun levarDano(d: Int, empX: Float, empY: Float = 0f): Boolean {
    if (morto) return false
    hp -= d; hitFlash = 0.14f; stunTimer = 0.24f; vx = empX
    if (empY > 0f) { vy = empY; derrubado = true }
    if (hp <= 0) {
      hp = 0; morto = true; morteTimer = 0.55f; vy = max(vy, 230f)
      return true
    }
    return false
  }

  fun update(dt: Float, heroi: JogadorHeroi, projeteisInimigos: MutableList<Projetil>, camMinX: Float, camMaxX: Float): Pair<Int, Int>? {
    tempo += dt
    if (hitFlash > 0f) hitFlash = max(0f, hitFlash - dt)
    if (ataqueAnim > 0f) ataqueAnim = max(0f, ataqueAnim - dt)

    if (y > 0f || vy > 0f) {
      vy -= 950f * dt; y += vy * dt; x += vx * dt
      if (y <= 0f) {
        y = 0f; vy = 0f; vx *= 0.25f
        if (!morto) { derrubado = false; stunTimer = max(stunTimer, 0.22f) }
      }
    } else if (abs(vx) > 5f) {
      x += vx * dt; vx *= max(0f, 1f - dt * 8.5f)
    }

    if (morto) {
      morteTimer -= dt
      if (morteTimer <= 0f) ativo = false
      return null
    }
    if (stunTimer > 0f) { stunTimer = max(0f, stunTimer - dt); return null }

    val dx = heroi.x - x; val dz = heroi.z - z
    direcao = if (dx >= 0f) 1 else -1
    val distX = abs(dx); val distZ = abs(dz)
    ataqueCooldown = max(0f, ataqueCooldown - dt)

    if (tipo == "cuspidor") {
      if (distX > 330f) x += direcao * velocidade * dt
      else if (distX < 170f) x -= direcao * velocidade * 0.75f * dt
      if (distZ > 14f) z += sign(dz) * min(distZ, velocidade * 0.65f * dt)
      if (distX <= alcance && distZ <= 28f && ataqueCooldown <= 0f && heroi.vivo()) {
        ataqueCooldown = 2.0f + Random.nextFloat() * 0.9f; ataqueAnim = 0.30f
        projeteisInimigos.add(Projetil(x + direcao * 30f, z, 22f, direcao * 410f, 0f, dano, "inimigo", "acido"))
      }
    } else {
      if (distX > alcance - 8f) x += direcao * velocidade * dt
      if (distZ > 12f) z += sign(dz) * min(distZ, velocidade * 0.62f * dt)
      if (distX <= alcance && distZ <= 28f && ataqueCooldown <= 0f && heroi.vivo()) {
        ataqueCooldown = if (tipo == "corredor") 1.05f else 1.25f; ataqueAnim = 0.24f
        if (heroi.y < 36f) return dano to direcao
      }
    }
    z = z.coerceIn(Z_MIN + 8f, Z_MAX - 8f)
    x = x.coerceIn(camMinX - 240f, camMaxX + 360f)
    return null
  }
}

data class EventoBoss(val tipo: String, val x: Float, val z: Float, val valor: Int = 0, val texto: String = "")

class ChefaoVilao(var x: Float, var z: Float, val cfg: BossConfig) {
  val id = cfg.id; val nome = cfg.nome; val titulo = cfg.titulo; val cor = cfg.cor
  val hpMax = cfg.hp; var hp = cfg.hp; val velocidade = cfg.velocidade
  var y = 0f; var vx = 0f; var vy = 0f; var direcao = -1; var tempo = 0f
  var ativo = true; var morto = false; var morteTimer = 0f
  var hitFlash = 0f; var stunTimer = 0f
  var estado = "perseguir"; var estadoTimer = 0f
  var acaoCooldown = 2.0f; var meleeCooldown = 0.8f
  var invocouReforco = false; var furia = false

  fun levarDano(d: Int, empX: Float, empY: Float = 0f): Boolean {
    if (morto) return false
    hp -= d; hitFlash = 0.14f
    if (estado != "investida") {
      vx = empX * 0.45f
      if (empY > 180f) stunTimer = 0.12f
    }
    if (hp <= hpMax * 0.5f) furia = true
    if (hp <= 0) {
      hp = 0; morto = true; morteTimer = 1.65f; vy = 280f; vx = empX * 0.7f
      return true
    }
    return false
  }

  fun update(dt: Float, heroi: JogadorHeroi, projeteisInimigos: MutableList<Projetil>, arenaMinX: Float, arenaMaxX: Float): List<EventoBoss> {
    val eventos = ArrayList<EventoBoss>()
    tempo += dt
    if (hitFlash > 0f) hitFlash = max(0f, hitFlash - dt)

    if (y > 0f || vy > 0f) {
      vy -= 920f * dt; y += vy * dt; x += vx * dt
      if (y <= 0f) {
        y = 0f
        val caiuSalto = estado == "salto_choque"
        vy = 0f; vx = 0f
        if (caiuSalto && !morto) {
          estado = "perseguir"; acaoCooldown = if (furia) 1.6f else 2.3f
          eventos.add(EventoBoss("onda_choque", x, z, 22))
        }
      }
    } else if (abs(vx) > 5f && estado != "investida") {
      x += vx * dt; vx *= max(0f, 1f - dt * 8f)
    }

    if (morto) {
      morteTimer -= dt
      if (morteTimer <= 0f) ativo = false
      return eventos
    }
    if (stunTimer > 0f) { stunTimer = max(0f, stunTimer - dt); return eventos }
    if (furia && !invocouReforco) {
      invocouReforco = true
      eventos.add(EventoBoss("invocar_reforcos", x, z))
    }

    val dx = heroi.x - x; val dz = heroi.z - z
    if (estado == "perseguir") direcao = if (dx >= 0f) 1 else -1
    acaoCooldown = max(0f, acaoCooldown - dt); meleeCooldown = max(0f, meleeCooldown - dt)
    val vel = velocidade * if (furia) 1.22f else 1f

    when (estado) {
      "perseguir" -> {
        if (abs(dx) > 85f) x += direcao * vel * dt
        if (abs(dz) > 12f) z += sign(dz) * min(abs(dz), vel * 0.68f * dt)
        if (abs(dx) < 92f && abs(dz) < 34f && meleeCooldown <= 0f && heroi.vivo()) {
          meleeCooldown = if (furia) 1.05f else 1.35f
          if (heroi.y < 46f) eventos.add(EventoBoss("golpe_boss", x, z, 18))
        }
        if (acaoCooldown <= 0f && heroi.vivo()) {
          val escolha = Random.nextFloat()
          when (id) {
            "necro" -> if (escolha < 0.55f) { estado = "atirar"; estadoTimer = 0.45f } else { estado = "preparar_investida"; estadoTimer = 0.58f }
            "carniceiro" -> if (escolha < 0.52f) {
              estado = "salto_choque"; vy = 470f; vx = (dx * 0.85f).coerceIn(-280f, 280f)
              eventos.add(EventoBoss("aviso_boss", x, z, texto = "SALTO ESMAGADOR!"))
            } else { estado = "preparar_investida"; estadoTimer = 0.52f }
            else -> when {
              escolha < 0.48f -> { estado = "atirar"; estadoTimer = 0.42f }
              escolha < 0.78f -> { estado = "preparar_investida"; estadoTimer = 0.46f }
              else -> {
                estado = "salto_choque"; vy = 490f; vx = (dx * 0.9f).coerceIn(-310f, 310f)
                eventos.add(EventoBoss("aviso_boss", x, z, texto = "IMPACTO CIBORGUE!"))
              }
            }
          }
        }
      }
      "preparar_investida" -> {
        direcao = if (dx >= 0f) 1 else -1; estadoTimer -= dt
        if (estadoTimer <= 0f) {
          estado = "investida"; estadoTimer = 0.68f
          vx = direcao * if (furia) 560f else 470f
          eventos.add(EventoBoss("aviso_boss", x, z, texto = "INVESTIDA! DESVIE!"))
        }
      }
      "investida" -> {
        estadoTimer -= dt; x += vx * dt
        if (abs(heroi.x - x) < 76f && abs(heroi.z - z) < 34f && heroi.y < 52f) eventos.add(EventoBoss("golpe_boss", x, z, 22))
        if (estadoTimer <= 0f) { estado = "perseguir"; vx = 0f; acaoCooldown = if (furia) 1.5f else 2.2f }
      }
      "atirar" -> {
        direcao = if (dx >= 0f) 1 else -1; estadoTimer -= dt
        if (estadoTimer <= 0f) {
          if (id == "necro") {
            val qtd = if (furia) 3 else 2
            for (i in 0 until qtd) {
              val vz = (i - (qtd - 1) / 2f) * 58f
              projeteisInimigos.add(Projetil(x + direcao * 40f, z, 52f, direcao * (340f + i * 55f), vz, 16, "inimigo", "frasco"))
            }
            eventos.add(EventoBoss("aviso_boss", x, z, texto = "BOMBA TOXICA!"))
          } else {
            for (vz in floatArrayOf(-85f, 0f, 85f)) {
              projeteisInimigos.add(Projetil(x + direcao * 44f, z, 36f, direcao * 470f, vz, 18, "inimigo", "plasma"))
            }
            eventos.add(EventoBoss("aviso_boss", x, z, texto = "PLASMA NEGRO!"))
          }
          estado = "perseguir"; acaoCooldown = if (furia) 1.65f else 2.35f
        }
      }
    }
    z = z.coerceIn(Z_MIN + 14f, Z_MAX - 10f)
    x = x.coerceIn(arenaMinX + 48f, arenaMaxX - 48f)
    return eventos
  }
}

class JogadorHeroi(var cfg: HeroiConfig = HEROIS_CONFIG[0]) {
  var x = 180f; var z = 485f; var y = 0f; var vx = 0f; var vy = 0f; var vzEsquiva = 0f
  var direcao = 1
  var hpMax = cfg.hp; var hp = cfg.hp; var vidas = 3
  var energia = 100f; var cadillacCarga = 75f; var pontos = 0
  var comboCount = 0; var comboTimer = 0f; var passoCombo = 0
  var frame = 0; var timerFrame = 0f; var andando = false
  var acao: String? = null; var acaoTimer = 0f; var hitboxAtiva = false
  val atingidosNoGolpe = HashSet<Int>()
  var cdSoco = 0f; var cdVoadora = 0f; var cdPoder = 0f; var cdEsquiva = 0f; var invencivel = 0f
  val fantasmas = ArrayList<FantasmaRastro>()
  // Dirigindo o Cadillac (igual Cadillacs & Dinossauros!)
  var noCarro = false
  var carroTimer = 0f
  var carroDuracao = 9.0f
  var carroBoost = 0f
  val carroHitCd = HashMap<Int, Float>()

  fun definirHeroi(novaCfg: HeroiConfig) {
    cfg = novaCfg
    hpMax = cfg.hp
  }

  fun resetarFase(nx: Float, nz: Float, manterStatus: Boolean) {
    x = nx; z = nz; y = 0f; vx = 0f; vy = 0f; direcao = 1
    hpMax = cfg.hp
    if (!manterStatus) {
      hp = hpMax; vidas = 3; energia = 100f; cadillacCarga = 75f; pontos = 0
    } else {
      hp = min(hpMax, hp + (hpMax * 0.45f).toInt())
      energia = max(energia, 60f)
    }
    comboCount = 0; comboTimer = 0f; passoCombo = 0
    frame = 0; timerFrame = 0f; andando = false
    acao = null; acaoTimer = 0f; hitboxAtiva = false; atingidosNoGolpe.clear()
    cdSoco = 0f; cdVoadora = 0f; cdPoder = 0f; cdEsquiva = 0f; invencivel = 0f
    fantasmas.clear()
    noCarro = false; carroTimer = 0f; carroBoost = 0f; carroHitCd.clear()
  }

  fun entrarNoCarro(audio: ArcadeAudio, duracao: Float = 9.0f): Boolean {
    if (!vivo() || noCarro || cadillacCarga < 100f) return false
    cadillacCarga = 0f; noCarro = true; carroDuracao = duracao; carroTimer = duracao
    carroBoost = 0.28f; carroHitCd.clear()
    acao = null; acaoTimer = 0f; hitboxAtiva = false; y = 0f; vy = 0f
    audio.tocar("cadillac")
    return true
  }

  fun sairDoCarro(audio: ArcadeAudio? = null) {
    if (!noCarro) return
    noCarro = false; carroTimer = 0f; carroBoost = 0f
    y = 14f; vy = 320f; invencivel = max(invencivel, 1.5f)
    audio?.tocar("pulo")
  }

  fun acionarBoostCarro(audio: ArcadeAudio): Boolean {
    if (!noCarro || carroBoost > 0f) return false
    carroBoost = 0.34f; vx = direcao * 780f
    audio.tocar("cadillac")
    return true
  }

  fun vivo() = hp > 0

  fun registrarAcerto(pts: Int = 25) {
    comboCount++; comboTimer = 2.6f
    energia = min(100f, energia + if (cfg.id == "leo") 9.0f else 7.5f)
    cadillacCarga = min(100f, cadillacCarga + 6.5f)
    pontos += pts * min(5, 1 + comboCount / 4)
  }

  fun iniciarPulo(audio: ArcadeAudio): Boolean {
    if (noCarro) {
      if (y <= 1f) { y = 1f; vy = 460f; audio.tocar("pulo"); return true }
      return false
    }
    if (y <= 1f && acao != "esquiva" && acao != "dano") {
      y = 1f; vy = cfg.pulo; acao = null
      audio.tocar("pulo")
      return true
    }
    return false
  }

  fun iniciarEsquiva(dxIn: Float, dzIn: Float, audio: ArcadeAudio): Boolean {
    if (noCarro) { sairDoCarro(audio); return true }
    if (cdEsquiva > 0f || acao == "dano") return false
    acao = "esquiva"
    acaoTimer = if (cfg.id == "kira") 0.30f else 0.34f
    cdEsquiva = cfg.cdEsquiva
    invencivel = max(invencivel, if (cfg.id == "kira") 0.44f else 0.40f)
    val dirX = if (abs(dxIn) > 0.15f) sign(dxIn) else direcao.toFloat()
    vx = dirX * if (cfg.id == "kira") 540f else 470f
    vzEsquiva = dzIn * 255f
    audio.tocar("desvio")
    return true
  }

  fun iniciarVoadora(audio: ArcadeAudio): Boolean {
    if (noCarro) return acionarBoostCarro(audio)
    if (cdVoadora > 0f || acao == "esquiva" || acao == "dano") return false
    acao = "voadora"
    acaoTimer = if (cfg.id == "kira") 0.40f else 0.44f
    cdVoadora = cfg.cdVoadora
    hitboxAtiva = true; atingidosNoGolpe.clear()
    if (y <= 5f) { y = 6f; vy = if (cfg.id == "kira") 395f else 365f } else vy = max(vy, 180f)
    vx = direcao * cfg.voadoraVel
    audio.tocar("voadora")
    return true
  }

  fun iniciarSoco(audio: ArcadeAudio): Boolean {
    if (noCarro) return acionarBoostCarro(audio)
    if (y > 14f) return iniciarVoadora(audio)
    if (cdSoco > 0f || acao == "esquiva" || acao == "voadora" || acao == "dano") return false
    passoCombo = (passoCombo % 3) + 1
    acao = "soco"
    acaoTimer = if (cfg.id == "kira" && passoCombo < 3) 0.19f else if (passoCombo < 3) 0.22f else 0.30f
    cdSoco = if (passoCombo < 3) cfg.cdSoco else cfg.cdSoco + 0.12f
    hitboxAtiva = true; atingidosNoGolpe.clear()
    vx = direcao * if (passoCombo < 3) 115f else 220f
    audio.tocar(if (passoCombo < 3) "soco" else "voadora")
    return true
  }

  fun iniciarPoder(projeteisHeroi: MutableList<Projetil>, audio: ArcadeAudio): Boolean {
    if (noCarro) return acionarBoostCarro(audio)
    if (cdPoder > 0f || energia < cfg.poderCusto || acao == "esquiva" || acao == "dano") return false
    energia -= cfg.poderCusto
    acao = "poder"; acaoTimer = 0.32f
    cdPoder = if (cfg.id == "kira") 0.38f else 0.44f
    when (cfg.poderTipo) {
      "raio" -> {
        for (vz in floatArrayOf(-88f, 88f)) {
          projeteisHeroi.add(Projetil(x + direcao * 46f, z, y + 10f, direcao * 840f, vz, cfg.poderDano, "heroi", "raio", cfg.poderRaio))
        }
      }
      "fogo" -> {
        projeteisHeroi.add(Projetil(x + direcao * 52f, z, y + 8f, direcao * 620f, 0f, cfg.poderDano, "heroi", "fogo", cfg.poderRaio))
      }
      else -> {
        projeteisHeroi.add(Projetil(x + direcao * 46f, z, y + 8f, direcao * 720f, 0f, cfg.poderDano, "heroi", "poder", cfg.poderRaio))
      }
    }
    audio.tocar(cfg.poderSom)
    return true
  }

  fun levarDano(dano: Int, dirEmpurrao: Int, audio: ArcadeAudio): Boolean {
    if (noCarro) {
      carroTimer = max(0f, carroTimer - 0.9f)
      audio.tocar("soco")
      return false
    }
    if (invencivel > 0f || !vivo()) return false
    val danoReal = if (cfg.id == "brutus") max(4, (dano * 0.85f).toInt()) else dano
    hp = max(0, hp - danoReal)
    invencivel = 1.05f; acao = "dano"; acaoTimer = 0.28f; hitboxAtiva = false
    vx = dirEmpurrao * if (cfg.id == "brutus") 190f else 240f
    vy = 180f; comboCount = 0
    audio.tocar("dano")
    return true
  }

  fun update(dt: Float, dxInput: Float, dzInput: Float, minX: Float, maxX: Float): Boolean {
    cdSoco = max(0f, cdSoco - dt); cdVoadora = max(0f, cdVoadora - dt)
    cdPoder = max(0f, cdPoder - dt); cdEsquiva = max(0f, cdEsquiva - dt)
    invencivel = max(0f, invencivel - dt)
    energia = min(100f, energia + dt * if (cfg.id == "leo") 8.0f else 6.5f)
    if (comboTimer > 0f) { comboTimer -= dt; if (comboTimer <= 0f) comboCount = 0 }

    val it = fantasmas.iterator()
    while (it.hasNext()) { val f = it.next(); f.vida -= dt; if (f.vida <= 0f) it.remove() }

    if (noCarro) {
      carroTimer -= dt
      carroBoost = max(0f, carroBoost - dt)
      val itCd = carroHitCd.entries.iterator()
      while (itCd.hasNext()) {
        val e = itCd.next()
        e.setValue(e.value - dt)
        if (e.value <= 0f) itCd.remove()
      }
      if (abs(dxInput) > 0.08f) direcao = if (dxInput > 0f) 1 else -1
      x += if (carroBoost > 0f) direcao * 760f * dt else dxInput * 560f * dt
      z += dzInput * 290f * dt
      andando = true
      var pousou = false
      if (y > 0f || vy > 0f) {
        vy -= 1380f * dt; y += vy * dt
        if (y <= 0f) { y = 0f; vy = 0f; pousou = true }
      }
      z = z.coerceIn(Z_MIN + 14f, Z_MAX - 8f)
      x = x.coerceIn(minX + 40f, maxX - 40f)
      if (carroTimer <= 0f) sairDoCarro()
      return pousou
    }

    if (acaoTimer > 0f) {
      acaoTimer -= dt
      when (acao) {
        "esquiva" -> {
          x += vx * dt; z += vzEsquiva * dt
          if (((acaoTimer * 60f).toInt() % 2) == 0) fantasmas.add(FantasmaRastro(x, z, y, direcao, "abaixar"))
        }
        "voadora" -> {
          x += vx * dt; z += dzInput * 130f * dt
          if (((acaoTimer * 60f).toInt() % 2) == 0) fantasmas.add(FantasmaRastro(x, z, y, direcao, "chute"))
        }
        "soco" -> { x += vx * dt; vx *= max(0f, 1f - dt * 10f) }
        "dano" -> { x += vx * dt; vx *= max(0f, 1f - dt * 6f) }
      }
      if (acaoTimer <= 0f) { acao = null; hitboxAtiva = false }
    } else {
      if (abs(dxInput) > 0.08f) direcao = if (dxInput > 0f) 1 else -1
      x += dxInput * cfg.velX * dt
      z += dzInput * cfg.velZ * dt
      andando = abs(dxInput) > 0.08f || abs(dzInput) > 0.08f
    }

    var pousou = false
    if (y > 0f || vy > 0f) {
      val grav = if (acao == "voadora") 1120f else 1420f
      vy -= grav * dt; y += vy * dt
      if (y <= 0f) {
        y = 0f; vy = 0f; pousou = true
        if (acao == "voadora") { acao = null; hitboxAtiva = false }
      }
    }
    z = z.coerceIn(Z_MIN, Z_MAX); x = x.coerceIn(minX, maxX)

    if (andando && y <= 1f && acao == null) {
      timerFrame += dt
      if (timerFrame >= if (cfg.id == "kira") 0.075f else 0.095f) {
        frame = (frame + 1) % 3; timerFrame = 0f
      }
    } else if (y <= 1f && acao == null) {
      frame = 0; timerFrame = 0f
    }
    return pousou
  }

  fun getHitboxAtaque(): HitboxAtaque? {
    if (!hitboxAtiva) return null
    if (acao == "voadora") {
      val alc = if (cfg.id == "brutus") 114f else 104f
      return HitboxAtaque(
        xMin = x + if (direcao > 0) 10f else -alc,
        xMax = x + if (direcao > 0) alc else -10f,
        z = z, prof = if (cfg.id == "brutus") 46f else 42f,
        dano = cfg.voadoraDano,
        empurraoX = direcao * if (cfg.id == "brutus") 490f else 415f,
        empurraoY = if (cfg.id == "brutus") 310f else 270f,
        label = when (cfg.id) { "brutus" -> "ESMAGA!"; "kira" -> "RELAMPAGO!"; else -> "VOADORA!" },
        cor = if (cfg.id == "leo") Color.rgb(255, 215, 45) else cfg.cor
      )
    }
    if (acao == "soco") {
      val pesado = passoCombo == 3
      val alc = if (pesado) 98f else 80f
      return HitboxAtaque(
        xMin = x + if (direcao > 0) 8f else -alc,
        xMax = x + if (direcao > 0) alc else -8f,
        z = z, prof = 38f,
        dano = if (pesado) cfg.chuteDano else cfg.socoDano,
        empurraoX = direcao * if (pesado) 360f else 135f,
        empurraoY = if (pesado) 230f else 0f,
        label = if (pesado) "CHUTAO!" else "POW!",
        cor = if (pesado) Color.rgb(255, 128, 36) else Color.WHITE
      )
    }
    return null
  }
}
