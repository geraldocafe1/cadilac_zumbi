package com.cadillaczumbi.arcade

import android.content.Context
import android.graphics.Bitmap
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Paint
import android.graphics.Path
import android.graphics.RectF
import android.graphics.Typeface
import android.view.KeyEvent
import android.view.MotionEvent
import android.view.SurfaceHolder
import android.view.SurfaceView
import kotlin.math.PI
import kotlin.math.abs
import kotlin.math.ceil
import kotlin.math.cos
import kotlin.math.hypot
import kotlin.math.max
import kotlin.math.min
import kotlin.math.sin
import kotlin.random.Random

/** SurfaceView 60 FPS com 3 herois unicos, trilha dinamica, som de morte de viloes e multi-touch. */
class CadillacZumbiView(context: Context) : SurfaceView(context), SurfaceHolder.Callback, Runnable {

  private val prefs = context.getSharedPreferences("cadillac_zumbi_prefs", Context.MODE_PRIVATE)
  private val sprites = SpriteBank(context.assets)
  private val audio = ArcadeAudio(context.assets)

  @Volatile private var rodando = false
  private var gameThread: Thread? = null

  // Estado de telas
  private var tela = "menu" // menu, selecao, historia, controles, jogando, pausado, fase_concluida, gameover, vitoria
  private var faseSelecionada = 0
  private var difIdx = 1 // 0: Facil, 1: Normal, 2: Dificil, 3: Pesadelo
  private var heroiSelecionadoIdx = 0
  private var historiaManterStatus = false
  private var menuScroll = 0f
  private var tempoGlobal = 0f
  private var recorde = prefs.getInt("recorde", 0)
  private val difCfg get() = DIFICULDADES_CONFIG[difIdx]

  // Estado da partida
  private val heroi = JogadorHeroi(HEROIS_CONFIG[0])
  private var faseIdx = 0
  private var faseCfg = FASES_CONFIG[0]
  private var camX = 0f
  private var arenaTravada = false
  private var arenaMinX = 0f
  private var arenaMaxX = 0f

  private var tempoRestante = 95f
  private var timerAlertaSom = 0f
  private var bannerTexto = ""
  private var bannerSub = ""
  private var bannerCor = Color.rgb(255, 215, 45)
  private var bannerTimer = 0f
  private var goTimer = 0f

  private var hitstop = 0f
  private var shakeTimer = 0f
  private var shakeForca = 0f
  private var hpVisual = 100f
  private var ultimoInimigo: Zumbi? = null
  private var ultimoInimigoTimer = 0f

  private val obstaculos = ArrayList<ObstaculoRua>()
  private val zumbis = ArrayList<Zumbi>()
  private val motoqueiros = ArrayList<MotoqueiroVilao>()
  private val bombas = ArrayList<BombaMotoqueiro>()
  private var boss: ChefaoVilao? = null
  private var bossSpawnado = false
  private val projeteisHeroi = ArrayList<Projetil>()
  private val projeteisInimigos = ArrayList<Projetil>()
  private val itens = ArrayList<ItemColetavel>()
  private val particulas = ArrayList<Particula>()
  private val textos = ArrayList<TextoFlutuante>()
  private val ondas = ArrayList<OndaChoque>()
  private var cadillac: CadillacEspecial? = null
  private val emboscadas = ArrayList<EmboscadaConfig>()
  private var proxSpawnZumbiX = 450f
  private var proxSpawnMotoX = 620f

  private var statBonusTempo = 0
  private var statBonusVida = 0
  private var statTempoRestante = 0

  // Controles Multi-Touch
  private var joyPointerId = -1
  private val joyBaseX = 148f
  private val joyBaseY = 472f
  private val joyRaio = 88f
  private var joyDx = 0f
  private var joyDz = 0f

  private data class BotaoTouch(
    val id: String, val label: String, val cx: Float, val cy: Float,
    val raio: Float, val cor: Int, var pointerId: Int = -1
  )

  private val botoesJogo = listOf(
    BotaoTouch("voadora", "VOADORA", 1072f, 488f, 52f, Color.rgb(255, 200, 35)),
    BotaoTouch("soco", "SOCO", 954f, 514f, 44f, Color.rgb(245, 110, 42)),
    BotaoTouch("pular", "PULAR", 1118f, 368f, 44f, Color.rgb(55, 210, 90)),
    BotaoTouch("poder", "PODER", 988f, 396f, 42f, Color.rgb(45, 165, 255)),
    BotaoTouch("esquiva", "DESVIO", 856f, 518f, 40f, Color.rgb(50, 225, 225)),
    BotaoTouch("cadillac", "TURBO", 886f, 408f, 40f, Color.rgb(180, 90, 255))
  )

  private val btnPausaRect = RectF(1134f, 102f, 1188f, 146f)
  private val btnSomRect = RectF(1070f, 102f, 1124f, 146f)

  // Botoes Menu & Selecao
  private val menuBtnJogar = RectF(355f, 178f, 845f, 228f)
  private val menuBtnDifEsq = RectF(355f, 238f, 425f, 286f)
  private val menuBtnDifCentro = RectF(430f, 238f, 770f, 286f)
  private val menuBtnDifDir = RectF(775f, 238f, 845f, 286f)
  private val menuBtnFaseEsq = RectF(355f, 296f, 425f, 344f)
  private val menuBtnFaseCentro = RectF(430f, 296f, 770f, 344f)
  private val menuBtnFaseDir = RectF(775f, 296f, 845f, 344f)
  private val menuBtnControles = RectF(355f, 354f, 845f, 400f)
  private val menuBtnSom = RectF(355f, 410f, 845f, 456f)

  private val selCards = listOf(
    RectF(60f, 88f, 400f, 492f),
    RectF(430f, 88f, 770f, 492f),
    RectF(800f, 88f, 1140f, 492f)
  )
  private val selBtnIniciar = RectF(410f, 514f, 790f, 574f)
  private val selBtnVoltar = RectF(60f, 518f, 230f, 570f)

  private val overlayBtnA = RectF(360f, 405f, 585f, 468f)
  private val overlayBtnB = RectF(615f, 405f, 840f, 468f)

  private val teclasPressionadas = HashSet<Int>()

  private val paintFill = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.FILL }
  private val paintStroke = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.STROKE }
  private val paintBmp = Paint(Paint.ANTI_ALIAS_FLAG or Paint.FILTER_BITMAP_FLAG)
  private val paintTxt = Paint(Paint.ANTI_ALIAS_FLAG).apply { typeface = Typeface.create(Typeface.SANS_SERIF, Typeface.BOLD) }
  private val paintTxtBorda = Paint(Paint.ANTI_ALIAS_FLAG).apply {
    typeface = Typeface.create(Typeface.SANS_SERIF, Typeface.BOLD)
    style = Paint.Style.STROKE
    strokeJoin = Paint.Join.ROUND
  }

  private val lock = Any()

  init {
    holder.addCallback(this)
    isFocusable = true
    isFocusableInTouchMode = true
    audio.tocarMusica("menu")
  }

  override fun surfaceCreated(holder: SurfaceHolder) {
    retomarLoop()
  }

  override fun surfaceChanged(holder: SurfaceHolder, format: Int, width: Int, height: Int) {}

  override fun surfaceDestroyed(holder: SurfaceHolder) {
    pausarLoop()
  }

  fun retomarLoop() {
    if (!rodando) {
      rodando = true
      gameThread = Thread(this, "CadillacZumbiLoop").also { it.start() }
    }
    audio.retomarMusica()
  }

  fun pausarLoop() {
    rodando = false
    audio.pararMusica()
    try { gameThread?.join(500) } catch (_: InterruptedException) {}
    gameThread = null
  }

  fun pausarSeJogando() {
    synchronized(lock) { if (tela == "jogando") tela = "pausado" }
  }

  fun tratarBotaoVoltar(): Boolean {
    synchronized(lock) {
      return when (tela) {
        "jogando" -> { tela = "pausado"; true }
        "pausado" -> { tela = "jogando"; true }
        "selecao", "controles" -> { tela = "menu"; audio.tocarMusica("menu"); true }
        "gameover", "vitoria", "fase_concluida" -> { tela = "menu"; audio.tocarMusica("menu"); true }
        else -> false
      }
    }
  }

  fun destruirRecursos() {
    pausarLoop()
    audio.liberar()
  }

  override fun run() {
    var ultimoNs = System.nanoTime()
    while (rodando) {
      val agora = System.nanoTime()
      val dt = ((agora - ultimoNs) / 1_000_000_000.0).toFloat().coerceIn(0.001f, 0.05f)
      ultimoNs = agora

      synchronized(lock) { atualizar(dt) }

      val canvas = try { holder.lockCanvas() } catch (_: Exception) { null }
      if (canvas != null) {
        try {
          synchronized(lock) { desenharTelaCompleta(canvas) }
        } finally {
          try { holder.unlockCanvasAndPost(canvas) } catch (_: Exception) {}
        }
      }

      val espera = 16L - (System.nanoTime() - agora) / 1_000_000L
      if (espera > 0L) {
        try { Thread.sleep(espera) } catch (_: InterruptedException) {}
      }
    }
  }

  private fun salvarRecorde(pts: Int) {
    if (pts > recorde) {
      recorde = pts
      prefs.edit().putInt("recorde", recorde).apply()
    }
  }

  private fun iniciarCampanha(faseInicial: Int) {
    heroi.definirHeroi(HEROIS_CONFIG[heroiSelecionadoIdx])
    heroi.resetarFase(180f, 485f, manterStatus = false)
    faseIdx = faseInicial.coerceIn(0, FASES_CONFIG.lastIndex)
    faseCfg = FASES_CONFIG[faseIdx]
    historiaManterStatus = false
    tela = "historia"
    audio.tocarMusica("menu")
  }

  private fun carregarFase(idx: Int, manterStatus: Boolean) {
    faseIdx = idx.coerceIn(0, FASES_CONFIG.lastIndex)
    faseCfg = FASES_CONFIG[faseIdx]
    val dif = difCfg
    heroi.resetarFase(180f, 485f, manterStatus = manterStatus)
    if (!manterStatus) heroi.vidas = dif.vidas
    hpVisual = heroi.hp.toFloat()

    camX = 0f; arenaTravada = false; arenaMinX = 0f
    arenaMaxX = faseCfg.comprimento + VIRTUAL_W * 0.55f
    tempoRestante = max(55f, faseCfg.tempoLimite + dif.tempoBonus); timerAlertaSom = 0f; goTimer = 1.8f
    hitstop = 0f; shakeTimer = 0f

    obstaculos.clear(); zumbis.clear(); motoqueiros.clear(); bombas.clear(); boss = null; bossSpawnado = false
    projeteisHeroi.clear(); projeteisInimigos.clear(); itens.clear()
    particulas.clear(); textos.clear(); ondas.clear(); cadillac = null
    ultimoInimigo = null; ultimoInimigoTimer = 0f; proxSpawnZumbiX = 420f; proxSpawnMotoX = 620f

    emboscadas.clear()
    for ((ex, onda) in faseCfg.emboscadas) emboscadas.add(EmboscadaConfig(ex, onda, false))

    popularObstaculos()
    for (i in 0 until 3) {
      zumbis.add(Zumbi(680f + i * 165f, randRange(Z_MIN + 20f, Z_MAX - 20f), faseCfg.tiposZumbi.random(), dif))
    }
    motoqueiros.add(MotoqueiroVilao(1060f, 495f, -1, faseCfg.numero, dif))
    audio.tocarMusica("fase")
    mostrarBanner("FASE ${faseCfg.numero}/${FASES_CONFIG.size}: ${faseCfg.nome}", faseCfg.subtitulo, faseCfg.corTema, 2.5f)
  }

  private fun popularObstaculos() {
    val rng = Random(101 + faseIdx * 37)
    var x = 520f
    val limite = faseCfg.comprimento - 220f
    while (x < limite) {
      val tipo = faseCfg.tiposObstaculo[rng.nextInt(faseCfg.tiposObstaculo.size)]
      val z = Z_MIN + 24f + rng.nextFloat() * (Z_MAX - Z_MIN - 44f)
      obstaculos.add(ObstaculoRua(x, z, tipo, rng))
      if (tipo != "barril" && rng.nextFloat() < 0.42f) {
        val z2 = if (z > (Z_MIN + Z_MAX) * 0.5f) Z_MIN + 32f else Z_MAX - 26f
        obstaculos.add(ObstaculoRua(x + 55f + rng.nextFloat() * 75f, z2, "barril", rng))
      }
      x += 260f + rng.nextFloat() * 130f
    }
    val barrilBoss = ObstaculoRua(faseCfg.comprimento - 95f, 455f, "barril", rng)
    barrilBoss.explosivo = false
    obstaculos.add(barrilBoss)
  }

  private fun mostrarBanner(t: String, sub: String, cor: Int, dur: Float) {
    bannerTexto = t; bannerSub = sub; bannerCor = cor; bannerTimer = dur
  }

  private fun adicionarShake(forca: Float, dur: Float) {
    shakeForca = max(shakeForca, forca); shakeTimer = max(shakeTimer, dur)
  }

  private fun gerarParticulas(x: Float, y: Float, cor: Int, qtd: Int = 10, vel: Float = 240f, raio: Float = 5f) {
    for (i in 0 until qtd) {
      val ang = Random.nextFloat() * (2f * PI.toFloat())
      val spd = vel * (0.35f + Random.nextFloat() * 0.65f)
      val vida = 0.24f + Random.nextFloat() * 0.28f
      particulas.add(Particula(x, y, cos(ang) * spd, sin(ang) * spd - 90f, cor, max(2f, raio - 2f + Random.nextFloat() * 4f), vida, vida))
    }
  }

  private fun droparItem(x: Float, z: Float, garantido: Boolean = false) {
    if (!garantido && Random.nextFloat() > 0.34f) return
    val pool = ArrayList<String>()
    if (heroi.hp < heroi.hpMax * 0.65f) { pool.add("vida"); pool.add("vida"); pool.add("vida") } else pool.add("vida")
    if (tempoRestante < 45f) { pool.add("tempo"); pool.add("tempo"); pool.add("tempo") } else { pool.add("tempo"); pool.add("tempo") }
    pool.add("energia"); pool.add("energia"); pool.add("cadillac")
    itens.add(ItemColetavel(x, z, pool.random()))
  }

  private fun explodirBarril(obs: ObstaculoRua) {
    audio.tocar("explosao")
    adicionarShake(14f, 0.35f)
    gerarParticulas(obs.x, obs.z - 28f, Color.rgb(255, 128, 36), 20, 340f, 8f)
    gerarParticulas(obs.x, obs.z - 28f, Color.rgb(255, 215, 45), 14, 260f, 6f)
    textos.add(TextoFlutuante(obs.x, obs.z - 70f, "BOOM!", Color.rgb(255, 128, 36), 34f))

    for (z in zumbis) {
      if (!z.morto && abs(z.x - obs.x) < 165f && abs(z.z - obs.z) < 75f) {
        val dirX = if (z.x >= obs.x) 1f else -1f
        val morreu = z.levarDano(75, dirX * 420f, 290f)
        gerarParticulas(z.x, z.z - 45f, Color.rgb(130, 255, 55), 8)
        if (morreu) {
          audio.tocar("zumbi_morte")
          heroi.registrarAcerto(z.pontos)
          droparItem(z.x, z.z)
        }
      }
    }
    for (m in motoqueiros) {
      if (!m.morto && abs(m.x - obs.x) < 175f && abs(m.z - obs.z) < 80f) {
        val dirX = if (m.x >= obs.x) 1f else -1f
        val morreu = m.levarDano(70, dirX * 380f, 220f)
        gerarParticulas(m.x, m.z - 45f, Color.rgb(130, 255, 55), 10)
        textos.add(TextoFlutuante(m.x, m.z - 108f, "-70", Color.rgb(255, 215, 45), 28f))
        if (morreu) explodirMorteMotoqueiro(m)
      }
    }
    boss?.let { b ->
      if (!b.morto && abs(b.x - obs.x) < 180f && abs(b.z - obs.z) < 85f) {
        val dirX = if (b.x >= obs.x) 1f else -1f
        val morreu = b.levarDano(65, dirX * 260f, 200f)
        textos.add(TextoFlutuante(b.x, b.z - 120f, "-65", Color.rgb(255, 215, 45), 30f))
        if (morreu) explodirMorteBoss()
      }
    }
  }

  private fun explodirMorteMotoqueiro(m: MotoqueiroVilao) {
    audio.tocar("explosao")
    audio.tocar("zumbi_morte")
    adicionarShake(13f, 0.35f)
    gerarParticulas(m.x, m.z - 42f, Color.rgb(255, 128, 36), 22, 340f, 8f)
    gerarParticulas(m.x, m.z - 42f, Color.rgb(130, 255, 55), 12, 260f, 5f)
    textos.add(TextoFlutuante(m.x, m.z - 118f, "MOTO DESTRUIDA! +${m.pontos}", Color.rgb(255, 215, 45), 30f))
    heroi.registrarAcerto(m.pontos)
    droparItem(m.x, m.z, garantido = true)
  }

  private fun chamarCadillac() {
    if (heroi.noCarro) {
      heroi.acionarBoostCarro(audio)
      adicionarShake(7f, 0.2f)
      return
    }
    if (!heroi.entrarNoCarro(audio, 9.0f)) return
    adicionarShake(11f, 0.38f)
    gerarParticulas(heroi.x, heroi.z - 25f, Color.rgb(64, 240, 255), 16, 280f, 6f)
    mostrarBanner("${heroi.cfg.nome} NO CADILLAC!", "DIRIJA E ATROPELE OS VILOES!", Color.rgb(64, 240, 255), 1.8f)
  }

  private fun explodirMorteBoss() {
    val b = boss ?: return
    audio.tocar("boss_morte")
    adicionarShake(18f, 0.65f)
    for (i in 0 until 4) {
      val ox = randRange(-60f, 60f); val oy = randRange(-125f, -20f)
      gerarParticulas(b.x + ox, b.z + oy, Color.rgb(255, 128, 36), 16, 360f, 8f)
      gerarParticulas(b.x + ox, b.z + oy, Color.rgb(255, 215, 45), 10, 280f, 6f)
    }
    mostrarBanner("${b.nome} DERROTADO!", "VILAO ELIMINADO! FASE CONCLUIDA!", Color.rgb(62, 224, 96), 2.3f)
    for (z in zumbis) if (!z.morto) z.levarDano(999, 280f, 260f)
    for (m in motoqueiros) if (!m.morto) m.levarDano(999, 280f, 260f)
    bombas.clear()
  }

  private fun tratarMorteOuTempo(motivoTempo: Boolean) {
    heroi.vidas--
    audio.tocar("morte")
    adicionarShake(14f, 0.4f)
    if (heroi.vidas <= 0) {
      salvarRecorde(heroi.pontos)
      audio.pararMusica()
      audio.tocar("gameover")
      tela = "gameover"
      return
    }
    heroi.hp = heroi.hpMax; hpVisual = heroi.hp.toFloat()
    heroi.invencivel = 2.4f; heroi.energia = max(heroi.energia, 60f)
    if (motivoTempo) {
      tempoRestante = 45f
      mostrarBanner("TEMPO ESGOTADO! -1 VIDA", "CORRA! +45 SEGUNDOS EXTRA!", Color.rgb(235, 52, 52), 2.2f)
    } else {
      mostrarBanner("RESPAWN! VIDAS: ${heroi.vidas}", "NAO DESISTA!", Color.rgb(255, 215, 45), 1.8f)
    }
    for (z in zumbis) {
      if (!z.morto && abs(z.x - heroi.x) < 220f) {
        val dirX = if (z.x >= heroi.x) 1f else -1f
        if (z.levarDano(25, dirX * 380f, 240f)) audio.tocar("zumbi_morte")
      }
    }
  }

  private fun concluirFase() {
    val mult = difCfg.pontosMult
    statTempoRestante = tempoRestante.toInt()
    statBonusTempo = (statTempoRestante * 25 * mult).toInt()
    statBonusVida = (heroi.hp * 10 * mult).toInt()
    heroi.pontos += statBonusTempo + statBonusVida
    salvarRecorde(heroi.pontos)
    audio.pararMusica()
    audio.tocar("vitoria")
    tela = if (faseIdx + 1 >= FASES_CONFIG.size) "vitoria" else "fase_concluida"
  }

  private fun atualizar(dt: Float) {
    tempoGlobal += dt
    if (tela == "menu" || tela == "selecao" || tela == "historia" || tela == "controles") {
      menuScroll += dt * 75f
      return
    }
    if (tela != "jogando") return

    if (hitstop > 0f) { hitstop = max(0f, hitstop - dt); return }
    if (shakeTimer > 0f) { shakeTimer = max(0f, shakeTimer - dt); if (shakeTimer <= 0f) shakeForca = 0f }
    if (bannerTimer > 0f) bannerTimer = max(0f, bannerTimer - dt)
    if (goTimer > 0f) goTimer = max(0f, goTimer - dt)
    if (ultimoInimigoTimer > 0f) { ultimoInimigoTimer = max(0f, ultimoInimigoTimer - dt); if (ultimoInimigoTimer <= 0f) ultimoInimigo = null }

    tempoRestante = max(0f, tempoRestante - dt)
    if (tempoRestante in 0.01f..18f) {
      timerAlertaSom -= dt
      if (timerAlertaSom <= 0f) {
        audio.tocar("tempo_alerta")
        timerAlertaSom = if (tempoRestante > 8f) 1.6f else 0.85f
      }
    }
    if (tempoRestante <= 0f) { tratarMorteOuTempo(true); return }

    var dx = joyDx; var dz = joyDz
    if (teclasPressionadas.contains(KeyEvent.KEYCODE_D) || teclasPressionadas.contains(KeyEvent.KEYCODE_DPAD_RIGHT)) dx = 1f
    if (teclasPressionadas.contains(KeyEvent.KEYCODE_A) || teclasPressionadas.contains(KeyEvent.KEYCODE_DPAD_LEFT)) dx = -1f
    if (teclasPressionadas.contains(KeyEvent.KEYCODE_S) || teclasPressionadas.contains(KeyEvent.KEYCODE_DPAD_DOWN)) dz = 1f
    if (teclasPressionadas.contains(KeyEvent.KEYCODE_W) || teclasPressionadas.contains(KeyEvent.KEYCODE_DPAD_UP)) dz = -1f

    val minX = if (arenaTravada) arenaMinX + 42f else camX + 42f
    val maxX = if (arenaTravada) arenaMaxX - 42f else faseCfg.comprimento + VIRTUAL_W - 90f

    val pousou = heroi.update(dt, dx, dz, minX, maxX)
    if (pousou) gerarParticulas(heroi.x, heroi.z, Color.rgb(190, 185, 175), 6, 110f, 4f)
    hpVisual += (heroi.hp - hpVisual) * min(1f, dt * 8f)

    if (!arenaTravada) {
      val alvoCam = max(camX, heroi.x - VIRTUAL_W * 0.34f).coerceAtMost(faseCfg.comprimento)
      camX += (alvoCam - camX) * min(1f, dt * 9f)
    }

    // Spawns, emboscadas e Boss
    if (!arenaTravada && !bossSpawnado) {
      val dif = difCfg
      if (heroi.x > proxSpawnZumbiX && heroi.x < faseCfg.comprimento - 250f) {
        proxSpawnZumbiX += randRange(340f, 480f)
        if (zumbis.count { !it.morto } < 6) {
          val qtd = if (Random.nextBoolean()) 2 else 1
          for (i in 0 until qtd) {
            zumbis.add(Zumbi(camX + VIRTUAL_W + randRange(40f, 180f), randRange(Z_MIN + 20f, Z_MAX - 18f), faseCfg.tiposZumbi.random(), dif))
          }
        }
      }
      if (heroi.x > proxSpawnMotoX && heroi.x < faseCfg.comprimento - 180f) {
        proxSpawnMotoX += randRange(760f, 1080f)
        if (motoqueiros.count { !it.morto } < 2) {
          motoqueiros.add(MotoqueiroVilao(camX + VIRTUAL_W + 85f, randRange(Z_MIN + 24f, Z_MAX - 18f), -1, faseCfg.numero, dif))
          mostrarBanner("PERIGO! MOTOQUEIRO ZUMBI!", "DESVIE DAS BOMBAS E DESTRUA A MOTO!", Color.rgb(255, 128, 36), 1.6f)
        }
      }
      for (emb in emboscadas) {
        if (!emb.ativada && heroi.x >= emb.x) {
          emb.ativada = true; arenaTravada = true; arenaMinX = camX; arenaMaxX = camX + VIRTUAL_W
          mostrarBanner("EMBOSCADA ZUMBI!", "DERROTE A HORDA E MOTOQUEIROS!", Color.rgb(255, 128, 36), 1.8f)
          emb.onda.forEachIndexed { i, tipo ->
            val sx = if (i % 3 != 0) arenaMaxX + 55f + i * 55f else arenaMinX - 55f - i * 45f
            zumbis.add(Zumbi(sx, randRange(Z_MIN + 20f, Z_MAX - 16f), tipo, dif))
          }
          motoqueiros.add(MotoqueiroVilao(arenaMaxX + 110f, randRange(Z_MIN + 25f, Z_MAX - 20f), -1, faseCfg.numero, dif))
          break
        }
      }
      if (heroi.x >= faseCfg.comprimento - 80f) {
        bossSpawnado = true; arenaTravada = true
        camX = faseCfg.comprimento - VIRTUAL_W * 0.25f
        arenaMinX = camX; arenaMaxX = camX + VIRTUAL_W
        boss = ChefaoVilao(arenaMaxX - 140f, 485f, faseCfg.boss, dif)
        audio.tocar("boss_alerta")
        audio.tocarMusica("boss")
        adicionarShake(10f, 0.4f)
        mostrarBanner("VILAO: ${faseCfg.boss.nome}!", faseCfg.boss.titulo, Color.rgb(235, 52, 52), 2.6f)
      }
    }

    if (arenaTravada && !bossSpawnado && zumbis.none { !it.morto } && motoqueiros.none { !it.morto }) {
      arenaTravada = false; goTimer = 2.8f; audio.tocar("ponto")
    }

    // ATROPELAMENTO COM O CADILLAC DIRIGIVEL (personagem dentro do carro!)
    if (heroi.noCarro) {
      val danoBoost = if (heroi.carroBoost > 0f) 14 else 0
      for (z in zumbis) {
        if (!z.morto && abs(z.x - heroi.x) < 120f && abs(z.z - heroi.z) < 58f) {
          val morreu = z.levarDano(999, heroi.direcao * 620f, 420f)
          heroi.registrarAcerto(z.pontos)
          ultimoInimigo = z; ultimoInimigoTimer = 3f
          audio.tocar("zumbi_morte"); adicionarShake(6f, 0.14f)
          gerarParticulas(z.x, z.z - 45f, Color.rgb(130, 255, 55), 14)
          textos.add(TextoFlutuante(z.x, z.z - 95f, "ATROPELADO!", Color.rgb(64, 240, 255), 28f))
          if (morreu) droparItem(z.x, z.z)
        }
      }
      for (m in motoqueiros) {
        val mid = System.identityHashCode(m)
        if (!m.morto && !heroi.carroHitCd.containsKey(mid) && abs(m.x - heroi.x) < 130f && abs(m.z - heroi.z) < 56f) {
          heroi.carroHitCd[mid] = 0.36f
          val danoBatida = 44 + danoBoost
          val morreu = m.levarDano(danoBatida, heroi.direcao * 420f, 175f)
          audio.tocar(if (morreu) "explosao" else "zumbi_hit")
          adicionarShake(9.5f, 0.20f)
          gerarParticulas(m.x, m.z - 45f, Color.rgb(255, 215, 45), 12, 280f)
          gerarParticulas(m.x, m.z - 45f, Color.rgb(235, 52, 52), 10, 240f)
          textos.add(TextoFlutuante(m.x, m.z - 108f, "BATIDA! -$danoBatida", Color.rgb(64, 240, 255), 30f))
          if (morreu) explodirMorteMotoqueiro(m) else heroi.registrarAcerto(45)
        }
      }
      boss?.let { b ->
        val bid = System.identityHashCode(b)
        if (!b.morto && !heroi.carroHitCd.containsKey(bid) && abs(b.x - heroi.x) < 138f && abs(b.z - heroi.z) < 64f) {
          heroi.carroHitCd[bid] = 0.55f
          val danoBoss = 40 + danoBoost
          val morreu = b.levarDano(danoBoss, heroi.direcao * 360f, 220f)
          heroi.registrarAcerto(if (morreu) 1200 else 60)
          audio.tocar("explosao"); adicionarShake(12f, 0.28f)
          gerarParticulas(b.x, b.z - 65f, Color.rgb(255, 215, 45), 16, 300f)
          textos.add(TextoFlutuante(b.x, b.z - 140f, "CADILLAC -$danoBoss!", Color.rgb(64, 240, 255), 32f))
          if (morreu) explodirMorteBoss()
        }
      }
      for (obs in obstaculos) {
        if (obs.ativo && obs.destrutivel && abs(obs.x - heroi.x) < 115f && abs(obs.z - heroi.z) < 55f) {
          obs.ativo = false
          if (obs.explosivo) explodirBarril(obs)
          else {
            audio.tocar("soco"); gerarParticulas(obs.x, obs.z - 32f, Color.rgb(255, 128, 36), 10)
            if (obs.tipo == "barril") droparItem(obs.x, obs.z, garantido = true)
          }
        }
      }
    }

    // Hitbox corpo-a-corpo e Voadora
    heroi.getHitboxAtaque()?.let { hb ->
      for (z in zumbis) {
        val zid = System.identityHashCode(z)
        if (z.morto || heroi.atingidosNoGolpe.contains(zid)) continue
        if (z.x in hb.xMin..hb.xMax && abs(z.z - hb.z) <= hb.prof) {
          heroi.atingidosNoGolpe.add(zid)
          val morreu = z.levarDano(hb.dano, hb.empurraoX, hb.empurraoY)
          heroi.registrarAcerto(if (morreu) z.pontos else 25)
          ultimoInimigo = z; ultimoInimigoTimer = 3f
          audio.tocar(if (morreu) "zumbi_morte" else "zumbi_hit")
          gerarParticulas(z.x, z.z - 52f, Color.rgb(130, 255, 55), 10)
          gerarParticulas(z.x, z.z - 52f, Color.rgb(255, 215, 45), 5, 190f, 4f)
          textos.add(TextoFlutuante(z.x, z.z - 98f, hb.label, hb.cor, 28f))
          if (heroi.acao == "voadora") { hitstop = 0.038f; adicionarShake(7.5f, 0.16f) }
          if (morreu) {
            textos.add(TextoFlutuante(z.x, z.z - 125f, "+${z.pontos}", Color.rgb(62, 224, 96), 22f))
            droparItem(z.x, z.z)
          }
        }
      }
      for (m in motoqueiros) {
        val mid = System.identityHashCode(m)
        if (m.morto || heroi.atingidosNoGolpe.contains(mid)) continue
        if (m.x in (hb.xMin - 36f)..(hb.xMax + 36f) && abs(m.z - hb.z) <= hb.prof + 12f) {
          heroi.atingidosNoGolpe.add(mid)
          val morreu = m.levarDano(hb.dano, hb.empurraoX, hb.empurraoY)
          gerarParticulas(m.x, m.z - 50f, Color.rgb(235, 52, 52), 10, 240f)
          gerarParticulas(m.x, m.z - 50f, Color.rgb(255, 215, 45), 8, 220f, 4f)
          textos.add(TextoFlutuante(m.x, m.z - 108f, "${hb.label} -${hb.dano}", hb.cor, 28f))
          if (heroi.acao == "voadora") { hitstop = 0.040f; adicionarShake(8.5f, 0.18f) }
          if (morreu) explodirMorteMotoqueiro(m) else { audio.tocar("zumbi_hit"); heroi.registrarAcerto(35) }
        }
      }
      boss?.let { b ->
        val bid = System.identityHashCode(b)
        if (!b.morto && !heroi.atingidosNoGolpe.contains(bid) && b.x in (hb.xMin - 35f)..(hb.xMax + 35f) && abs(b.z - hb.z) <= hb.prof + 12f) {
          heroi.atingidosNoGolpe.add(bid)
          val morreu = b.levarDano(hb.dano, hb.empurraoX, hb.empurraoY)
          heroi.registrarAcerto(if (morreu) 1200 else 45)
          audio.tocar("zumbi_hit")
          gerarParticulas(b.x, b.z - 75f, b.cor, 12)
          textos.add(TextoFlutuante(b.x, b.z - 130f, "${hb.label} -${hb.dano}", hb.cor, 30f))
          hitstop = if (heroi.acao == "voadora") 0.044f else 0.022f
          adicionarShake(if (heroi.acao == "voadora") 9f else 4.5f, 0.18f)
          if (morreu) explodirMorteBoss()
        }
      }
      for (obs in obstaculos) {
        val oid = System.identityHashCode(obs)
        if (!obs.ativo || !obs.destrutivel || heroi.atingidosNoGolpe.contains(oid)) continue
        if (obs.x in (hb.xMin - obs.larg * 0.4f)..(hb.xMax + obs.larg * 0.4f) && abs(obs.z - hb.z) <= obs.prof + 14f) {
          heroi.atingidosNoGolpe.add(oid); obs.hp -= hb.dano; obs.flashTimer = 0.12f
          audio.tocar("soco"); gerarParticulas(obs.x, obs.z - 32f, Color.rgb(255, 128, 36), 8)
          if (obs.hp <= 0) {
            obs.ativo = false; heroi.pontos += 100
            if (obs.explosivo) explodirBarril(obs)
            else {
              textos.add(TextoFlutuante(obs.x, obs.z - 55f, "QUEBROU!", Color.rgb(255, 215, 45), 24f))
              if (obs.tipo == "barril") droparItem(obs.x, obs.z, garantido = true)
            }
          }
        }
      }
    }

    // Projeteis do Heroi (Onda Azul / Raio Duplo / Meteoro Fogo)
    for (p in projeteisHeroi) {
      p.update(dt)
      if (p.x < camX - 100f || p.x > camX + VIRTUAL_W + 120f) { p.ativo = false; continue }
      for (pi in projeteisInimigos) {
        if (pi.ativo && abs(pi.x - p.x) < 36f && abs(pi.z - p.z) < 34f) {
          pi.ativo = false; gerarParticulas(pi.x, pi.z - 42f, Color.rgb(64, 240, 255), 8)
        }
      }
      var acertou = zumbis.any { !it.morto && abs(it.x - p.x) < 48f && abs(it.z - p.z) < 40f }
      if (!acertou) acertou = motoqueiros.any { !it.morto && abs(it.x - p.x) < 68f && abs(it.z - p.z) < 46f }
      if (!acertou) boss?.let { b -> if (!b.morto && abs(b.x - p.x) < 64f && abs(b.z - p.z) < 48f) acertou = true }
      if (!acertou) {
        for (obs in obstaculos) {
          if (obs.ativo && obs.destrutivel && abs(obs.x - p.x) < obs.larg * 0.55f && abs(obs.z - p.z) < obs.prof + 10f) {
            obs.hp = 0; obs.ativo = false
            if (obs.explosivo) explodirBarril(obs) else if (obs.tipo == "barril") droparItem(obs.x, obs.z, garantido = true)
            acertou = true; break
          }
        }
      }
      if (acertou) {
        p.ativo = false
        val corFx = when (p.tipo) { "fogo" -> Color.rgb(255, 128, 36); "raio" -> Color.rgb(255, 215, 45); else -> Color.rgb(64, 240, 255) }
        val txtFx = when (p.tipo) { "fogo" -> "METEORO!"; "raio" -> "RAIO!"; else -> "PODER!" }
        audio.tocar("explosao")
        adicionarShake(if (p.tipo == "fogo") 12f else 8f, 0.24f)
        gerarParticulas(p.x, p.z - 44f, corFx, if (p.tipo == "fogo") 22 else 16, 320f, if (p.tipo == "fogo") 8f else 6f)
        textos.add(TextoFlutuante(p.x, p.z - 88f, txtFx, corFx, 30f))
        val dirX = if (p.vx >= 0f) 1f else -1f
        val rExp = p.raioExplosao; val rZ = rExp * 0.58f
        for (z in zumbis) {
          if (!z.morto && abs(z.x - p.x) < rExp && abs(z.z - p.z) < rZ) {
            val morreu = z.levarDano(p.dano, dirX * 400f, 250f)
            heroi.registrarAcerto(if (morreu) z.pontos else 35)
            ultimoInimigo = z; ultimoInimigoTimer = 3f
            if (morreu) { audio.tocar("zumbi_morte"); droparItem(z.x, z.z) }
          }
        }
        for (m in motoqueiros) {
          if (!m.morto && abs(m.x - p.x) < rExp + 20f && abs(m.z - p.z) < rZ + 15f) {
            val morreu = m.levarDano(p.dano, dirX * 360f, 210f)
            gerarParticulas(m.x, m.z - 48f, Color.rgb(235, 52, 52), 10)
            textos.add(TextoFlutuante(m.x, m.z - 110f, "-${p.dano}", corFx, 28f))
            if (morreu) explodirMorteMotoqueiro(m) else heroi.registrarAcerto(45)
          }
        }
        boss?.let { b ->
          if (!b.morto && abs(b.x - p.x) < rExp + 15f && abs(b.z - p.z) < rZ + 15f) {
            val morreu = b.levarDano(p.dano, dirX * 260f, 190f)
            heroi.registrarAcerto(if (morreu) 1200 else 55)
            textos.add(TextoFlutuante(b.x, b.z - 135f, "-${p.dano}", corFx, 30f))
            if (morreu) explodirMorteBoss()
          }
        }
      }
    }
    projeteisHeroi.removeAll { !it.ativo }

    // Cadillac Turbo
    cadillac?.let { cad ->
      cad.update(dt, camX)
      for (z in zumbis) {
        val zid = System.identityHashCode(z)
        if (!z.morto && !cad.atingidos.contains(zid) && abs(z.x - cad.x) < 115f && abs(z.z - cad.z) < 95f) {
          cad.atingidos.add(zid)
          val morreu = z.levarDano(999, 580f, 420f)
          heroi.registrarAcerto(z.pontos)
          gerarParticulas(z.x, z.z - 45f, Color.rgb(130, 255, 55), 12)
          textos.add(TextoFlutuante(z.x, z.z - 95f, "ATROPELADO!", Color.rgb(64, 240, 255), 28f))
          if (morreu) { audio.tocar("zumbi_morte"); droparItem(z.x, z.z) }
        }
      }
      boss?.let { b ->
        val bid = System.identityHashCode(b)
        if (!b.morto && !cad.atingidos.contains(bid) && abs(b.x - cad.x) < 130f && abs(b.z - cad.z) < 105f) {
          cad.atingidos.add(bid)
          val morreu = b.levarDano(95, 420f, 290f)
          adicionarShake(14f, 0.35f); audio.tocar("explosao")
          textos.add(TextoFlutuante(b.x, b.z - 140f, "CADILLAC -95!", Color.rgb(64, 240, 255), 34f))
          if (morreu) explodirMorteBoss()
        }
      }
      for (obs in obstaculos) {
        if (obs.ativo && obs.destrutivel && abs(obs.x - cad.x) < 110f && abs(obs.z - cad.z) < 85f) {
          obs.ativo = false; explodirBarril(obs)
        }
      }
      if (!cad.ativo) cadillac = null
    }

    // Obstaculos
    for (obs in obstaculos) {
      if (!obs.ativo) continue
      obs.tempo += dt
      if (obs.flashTimer > 0f) obs.flashTimer = max(0f, obs.flashTimer - dt)
      if (obs.danoContato > 0 && abs(heroi.x - obs.x) < obs.larg * 0.45f + 16f && abs(heroi.z - obs.z) < obs.prof) {
        if (heroi.y < obs.alt - 8f && heroi.acao != "esquiva") {
          val dirEmp = if (heroi.x < obs.x) -1 else 1
          if (heroi.levarDano(obs.danoContato, dirEmp, audio)) {
            adicionarShake(7f, 0.18f)
            textos.add(TextoFlutuante(heroi.x, heroi.z - 95f, "-${obs.danoContato} PULE!", Color.rgb(235, 52, 52), 24f))
            if (!heroi.vivo()) { tratarMorteOuTempo(false); return }
          }
        }
      }
    }
    obstaculos.removeAll { !it.ativo || it.x < camX - 320f }

    // Zumbis
    for (z in zumbis) {
      val hit = z.update(dt, heroi, projeteisInimigos, camX, camX + VIRTUAL_W)
      if (hit != null && heroi.levarDano(hit.first, hit.second, audio)) {
        adicionarShake(6.5f, 0.18f)
        gerarParticulas(heroi.x, heroi.z - 55f, Color.rgb(235, 52, 52), 8)
        textos.add(TextoFlutuante(heroi.x, heroi.z - 95f, "-${hit.first}", Color.rgb(235, 52, 52), 24f))
        if (!heroi.vivo()) { tratarMorteOuTempo(false); return }
      }
    }
    zumbis.removeAll { !it.ativo || it.x < camX - 420f }

    // Viloes Motoqueiros + Bombas
    for (m in motoqueiros) {
      val ev = m.update(dt, heroi, bombas, camX, camX + VIRTUAL_W)
      if (ev == "soltou_bomba") {
        audio.tocar("pulo")
        textos.add(TextoFlutuante(m.x, m.z - 115f, "BOMBA!", Color.rgb(255, 128, 36), 24f))
      } else if (ev == "atropelou") {
        if (heroi.levarDano(m.danoMoto, m.direcao, audio)) {
          adicionarShake(8.5f, 0.22f)
          gerarParticulas(heroi.x, heroi.z - 50f, Color.rgb(235, 52, 52), 10)
          textos.add(TextoFlutuante(heroi.x, heroi.z - 98f, "-${m.danoMoto} MOTO!", Color.rgb(235, 52, 52), 25f))
          if (!heroi.vivo()) { tratarMorteOuTempo(false); return }
        }
      }
    }
    motoqueiros.removeAll { !it.ativo || it.x < camX - 480f }

    for (b in bombas) {
      val res = b.update(dt)
      if (res == "explodir") {
        audio.tocar("explosao"); adicionarShake(12f, 0.30f)
        gerarParticulas(b.x, b.z - 20f, Color.rgb(255, 128, 36), 20, 340f, 8f)
        gerarParticulas(b.x, b.z - 20f, Color.rgb(255, 215, 45), 14, 260f, 6f)
        textos.add(TextoFlutuante(b.x, b.z - 68f, "BOOM!", Color.rgb(255, 128, 36), 32f))
        if (abs(heroi.x - b.x) < b.raioExplosao && abs(heroi.z - b.z) < b.raioExplosao * 0.55f && heroi.y < 48f) {
          val dirX = if (heroi.x >= b.x) 1 else -1
          if (heroi.noCarro) {
            heroi.carroTimer = max(0f, heroi.carroTimer - 1.3f)
            textos.add(TextoFlutuante(heroi.x, heroi.z - 108f, "BLINDADO!", Color.rgb(64, 240, 255), 24f))
          } else if (heroi.levarDano(b.dano, dirX, audio)) {
            textos.add(TextoFlutuante(heroi.x, heroi.z - 98f, "-${b.dano} BOMBA!", Color.rgb(235, 52, 52), 26f))
            if (!heroi.vivo()) { tratarMorteOuTempo(false); return }
          }
        }
        for (z in zumbis) {
          if (!z.morto && abs(z.x - b.x) < 75f && abs(z.z - b.z) < 42f) {
            if (z.levarDano(40, 250f, 200f)) audio.tocar("zumbi_morte")
          }
        }
      }
    }
    bombas.removeAll { !it.ativo }

    // Boss
    boss?.let { b ->
      val eventos = b.update(dt, heroi, projeteisInimigos, arenaMinX, arenaMaxX)
      for (ev in eventos) {
        when (ev.tipo) {
          "golpe_boss" -> {
            val dirX = if (heroi.x >= b.x) 1 else -1
            if (heroi.levarDano(ev.valor, dirX, audio)) {
              adicionarShake(11f, 0.25f)
              textos.add(TextoFlutuante(heroi.x, heroi.z - 100f, "-${ev.valor}!", Color.rgb(235, 52, 52), 28f))
              if (!heroi.vivo()) { tratarMorteOuTempo(false); return }
            }
          }
          "onda_choque" -> {
            ondas.add(OndaChoque(ev.x, ev.z, ev.valor, b.cor))
            audio.tocar("explosao"); adicionarShake(12f, 0.30f)
            textos.add(TextoFlutuante(ev.x, ev.z - 110f, "PULE A ONDA!", Color.rgb(255, 215, 45), 28f))
          }
          "invocar_reforcos" -> {
            mostrarBanner("${b.nome} EM FURIA!", "REFORCOS ZUMBIS!", Color.rgb(182, 72, 255), 1.8f)
            audio.tocar("boss_alerta")
            for (lado in intArrayOf(-1, 1)) {
              val sx = if (lado < 0) arenaMinX - 40f else arenaMaxX + 40f
              zumbis.add(Zumbi(sx, randRange(Z_MIN + 25f, Z_MAX - 25f), faseCfg.tiposZumbi.random(), difCfg))
            }
            if (b.id == "imperador") {
              motoqueiros.add(MotoqueiroVilao(arenaMaxX + 60f, 485f, -1, 5, difCfg))
            }
          }
          "aviso_boss" -> textos.add(TextoFlutuante(ev.x, ev.z - 135f, ev.texto, b.cor, 24f))
        }
      }
      if (b.morto && !b.ativo) { concluirFase(); return }
    }

    // Ondas de choque
    for (o in ondas) {
      o.update(dt)
      if (!o.acertouHeroi) {
        val dist = hypot(heroi.x - o.x, (heroi.z - o.z) * 2.4f)
        if (abs(dist - o.raio) < 24f && heroi.y < 32f) {
          o.acertouHeroi = true
          val dirX = if (heroi.x >= o.x) 1 else -1
          if (heroi.levarDano(o.dano, dirX, audio)) {
            adicionarShake(9f, 0.22f)
            textos.add(TextoFlutuante(heroi.x, heroi.z - 95f, "-${o.dano} PULE!", Color.rgb(235, 52, 52), 26f))
            if (!heroi.vivo()) { tratarMorteOuTempo(false); return }
          }
        }
      }
    }
    ondas.removeAll { !it.ativo }

    // Projeteis inimigos
    for (pi in projeteisInimigos) {
      val res = pi.update(dt)
      if (res == "explodir_acido") {
        gerarParticulas(pi.x, pi.z - 15f, Color.rgb(130, 255, 55), 12, 220f)
        audio.tocar("explosao")
        if (obstaculos.size < 28) obstaculos.add(ObstaculoRua(pi.x, pi.z, "poca_acida"))
      }
      if (pi.ativo && abs(pi.x - heroi.x) < 34f && abs(pi.z - heroi.z) < 30f && heroi.y < 52f) {
        pi.ativo = false
        val dirX = if (pi.vx >= 0f) 1 else -1
        if (heroi.levarDano(pi.dano, dirX, audio)) {
          gerarParticulas(heroi.x, heroi.z - 50f, Color.rgb(130, 255, 55), 8)
          textos.add(TextoFlutuante(heroi.x, heroi.z - 95f, "-${pi.dano} DESVIE!", Color.rgb(235, 52, 52), 24f))
          if (!heroi.vivo()) { tratarMorteOuTempo(false); return }
        }
      }
    }
    projeteisInimigos.removeAll { !it.ativo }

    // Itens coletaveis
    val itItens = itens.iterator()
    while (itItens.hasNext()) {
      val item = itItens.next()
      if (!item.update(dt)) { itItens.remove(); continue }
      if (abs(item.x - heroi.x) < 42f && abs(item.z - heroi.z) < 36f && heroi.y < 42f) {
        audio.tocar("item")
        when (item.tipo) {
          "vida" -> { heroi.hp = min(heroi.hpMax, heroi.hp + 38); textos.add(TextoFlutuante(item.x, item.z - 60f, "+38 VIDA!", Color.rgb(62, 224, 96), 26f)) }
          "energia" -> { heroi.energia = min(100f, heroi.energia + 45f); textos.add(TextoFlutuante(item.x, item.z - 60f, "+PODER!", Color.rgb(64, 240, 255), 26f)) }
          "tempo" -> { tempoRestante += 15f; textos.add(TextoFlutuante(item.x, item.z - 60f, "+15 SEGUNDOS!", Color.rgb(255, 215, 45), 28f)) }
          "cadillac" -> { heroi.cadillacCarga = min(100f, heroi.cadillacCarga + 38f); textos.add(TextoFlutuante(item.x, item.z - 60f, "+CADILLAC!", Color.rgb(64, 240, 255), 26f)) }
        }
        heroi.pontos += 150
        gerarParticulas(item.x, item.z - 25f, Color.rgb(255, 215, 45), 8, 160f, 4f)
        itItens.remove()
      }
    }

    val itPart = particulas.iterator()
    while (itPart.hasNext()) {
      val p = itPart.next()
      p.vida -= dt; p.vy += p.gravidade * dt; p.x += p.vx * dt; p.y += p.vy * dt
      if (p.vida <= 0f) itPart.remove()
    }
    val itTxt = textos.iterator()
    while (itTxt.hasNext()) {
      val t = itTxt.next(); t.vida -= dt; t.y -= 58f * dt
      if (t.vida <= 0f) itTxt.remove()
    }
  }

  // ==================== DESENHO ====================

  private fun desenharTelaCompleta(canvas: Canvas) {
    val sw = width.toFloat().coerceAtLeast(1f)
    val sh = height.toFloat().coerceAtLeast(1f)
    canvas.save()
    canvas.scale(sw / VIRTUAL_W, sh / VIRTUAL_H)

    when (tela) {
      "menu" -> desenharMenu(canvas)
      "selecao" -> desenharSelecao(canvas)
      "historia" -> desenharHistoria(canvas)
      "controles" -> desenharControles(canvas)
      "jogando" -> { desenharMundo(canvas); desenharControlesTouch(canvas) }
      else -> { desenharMundo(canvas); desenharOverlayEstado(canvas) }
    }
    canvas.restore()
  }

  private fun desenharFundo(canvas: Canvas, scrollX: Float, faseNum: Int) {
    val bg = sprites.fundos[faseNum] ?: return
    val bgFlip = sprites.fundosFlip[faseNum] ?: bg
    val ciclo = VIRTUAL_W * 2
    val offset = ((scrollX.toInt() % ciclo) + ciclo) % ciclo
    for (bloco in 0..2) {
      val xDraw = bloco * VIRTUAL_W - offset
      if (xDraw > VIRTUAL_W || xDraw + VIRTUAL_W < 0) continue
      canvas.drawBitmap(if (bloco % 2 == 0) bg else bgFlip, xDraw.toFloat(), 0f, null)
    }
    paintFill.color = FASES_CONFIG[faseNum - 1].neblinaCor
    canvas.drawRect(0f, 0f, VIRTUAL_W.toFloat(), VIRTUAL_H.toFloat(), paintFill)
  }

  private fun desenharSombra(canvas: Canvas, cx: Float, z: Float, raioX: Float, yAlt: Float = 0f) {
    val fator = max(0.45f, 1f - yAlt / 260f)
    val rx = max(12f, raioX * fator); val ry = max(5f, rx * 0.28f)
    paintFill.color = Color.argb((115 * fator).toInt(), 0, 0, 0)
    canvas.drawOval(cx - rx, z - ry, cx + rx, z + ry, paintFill)
  }

  private fun desenharMundo(canvas: Canvas) {
    val ox = if (shakeTimer > 0f) randRange(-shakeForca, shakeForca) else 0f
    val oy = if (shakeTimer > 0f) randRange(-shakeForca, shakeForca) else 0f
    val cam = camX - ox

    canvas.save()
    canvas.translate(0f, oy)
    desenharFundo(canvas, cam, faseCfg.numero)

    for (o in ondas) {
      val sx = o.x - cam; val rx = o.raio; val ry = max(8f, o.raio * 0.28f)
      val alpha = (230f * (1f - o.raio / o.raioMax)).toInt().coerceIn(0, 255)
      paintStroke.color = Color.argb(alpha, Color.red(o.cor), Color.green(o.cor), Color.blue(o.cor))
      paintStroke.strokeWidth = 6f
      canvas.drawOval(sx - rx, o.z - ry, sx + rx, o.z + ry, paintStroke)
    }

    val fila = ArrayList<Pair<Float, () -> Unit>>(48)
    for (obs in obstaculos) fila.add(obs.z to { desenharObstaculo(canvas, obs, cam) })
    for (it in itens) fila.add(it.z to { desenharItem(canvas, it, cam) })
    for (z in zumbis) fila.add(z.z to { desenharZumbi(canvas, z, cam) })
    for (m in motoqueiros) fila.add(m.z to { desenharMotoqueiro(canvas, m, cam) })
    for (b in bombas) fila.add((b.z + 1f) to { desenharBomba(canvas, b, cam) })
    boss?.let { b -> if (b.ativo) fila.add(b.z to { desenharBoss(canvas, b, cam) }) }
    fila.add(heroi.z to { desenharHeroi(canvas, cam) })
    cadillac?.let { c -> fila.add((c.z + 2f) to { desenharCadillac(canvas, c, cam) }) }
    for (p in projeteisHeroi) fila.add((p.z + 1f) to { desenharProjetil(canvas, p, cam) })
    for (p in projeteisInimigos) fila.add((p.z + 1f) to { desenharProjetil(canvas, p, cam) })

    fila.sortBy { it.first }
    for (entry in fila) entry.second.invoke()

    for (p in particulas) {
      val sx = p.x - cam
      if (sx < -30f || sx > VIRTUAL_W + 30f) continue
      val alpha = (255f * (p.vida / p.vidaMax)).toInt().coerceIn(0, 255)
      val r = max(1f, p.raio * (0.4f + 0.6f * p.vida / p.vidaMax))
      paintFill.color = Color.argb(alpha, Color.red(p.cor), Color.green(p.cor), Color.blue(p.cor))
      canvas.drawCircle(sx, p.y, r, paintFill)
    }
    for (t in textos) {
      val alpha = (255f * min(1f, t.vida / (t.vidaMax * 0.45f))).toInt().coerceIn(0, 255)
      desenharTexto(canvas, t.texto, t.x - cam, t.y, t.tamanho, t.cor, center = true, alpha = alpha)
    }

    canvas.restore()
    desenharHud(canvas)
  }

  private fun spriteHeroi(poseOverride: String? = null, dirOverride: Int? = null): Bitmap {
    val pack = sprites.herois[heroi.cfg.id] ?: sprites.herois["leo"]!!
    val dir = dirOverride ?: heroi.direcao
    val poses = if (dir > 0) pack.posesDir else pack.posesEsq
    val run = if (dir > 0) pack.runDir else pack.runEsq
    val pose = poseOverride ?: when {
      heroi.acao == "esquiva" -> "abaixar"
      heroi.acao == "voadora" || (heroi.acao == "soco" && heroi.passoCombo == 3) -> "chute"
      heroi.acao == "poder" -> "poder"
      else -> null
    }
    if (pose != null && poses.containsKey(pose)) return poses[pose]!!
    if (heroi.y > 10f) return run[1]
    if (heroi.acao == "soco") return run[2]
    return run[heroi.frame % run.size]
  }

  private fun desenharHeroi(canvas: Canvas, cam: Float) {
    val sx = heroi.x - cam
    if (heroi.noCarro) {
      val cad = if (heroi.direcao > 0) sprites.cadillac else sprites.cadillacEsq
      val bob = sin(tempoGlobal * 32f) * 2.5f
      desenharSombra(canvas, sx, heroi.z, cad.width * 0.44f, heroi.y)

      val qtdChama = if (heroi.carroBoost > 0f) 5 else 3
      for (i in 1..qtdChama) {
        val r = (if (heroi.carroBoost > 0f) 28f else 19f) - i * 3f
        val tx = sx - heroi.direcao * (cad.width / 2f + i * 20f)
        val ty = heroi.z - heroi.y - 32f + bob
        val corC = if (heroi.carroBoost > 0f && i <= 2) Color.rgb(255, 195, 45) else Color.rgb(45, 220, 255)
        paintFill.color = Color.argb(max(35, 195 - i * 32), Color.red(corC), Color.green(corC), Color.blue(corC))
        canvas.drawCircle(tx, ty, max(2f, r), paintFill)
      }

      val cadTop = heroi.z - heroi.y - cad.height + 10f + bob
      canvas.drawBitmap(cad, sx - cad.width / 2f, cadTop, paintBmp)

      // Heroi claramente sentado DENTRO do cockpit do conversivel (acima da porta!)
      val pack = sprites.herois[heroi.cfg.id] ?: sprites.herois["leo"]!!
      val piloto = pack.retrato
      val px = sx + if (heroi.direcao > 0) 6f else -52f
      val py = cadTop + 8f
      canvas.save()
      canvas.clipRect(px - 2f, py, px + 48f, py + 38f)
      if (heroi.direcao < 0) {
        canvas.translate(px + piloto.width / 2f, py + piloto.height / 2f)
        canvas.scale(-1f, 1f)
        canvas.drawBitmap(piloto, -piloto.width / 2f, -piloto.height / 2f, paintBmp)
      } else {
        canvas.drawBitmap(piloto, px, py, paintBmp)
      }
      canvas.restore()

      val bw = 110f; val bx = sx - bw / 2f; val by = heroi.z - heroi.y - cad.height - 12f
      paintFill.color = Color.BLACK; canvas.drawRoundRect(bx - 2f, by - 2f, bx + bw + 2f, by + 11f, 4f, 4f, paintFill)
      val ratio = (heroi.carroTimer / max(0.1f, heroi.carroDuracao)).coerceIn(0f, 1f)
      paintFill.color = if (ratio > 0.3f) Color.rgb(255, 215, 45) else Color.rgb(255, 128, 36)
      canvas.drawRoundRect(bx, by, bx + bw * ratio, by + 9f, 3f, 3f, paintFill)
      paintStroke.color = Color.WHITE; paintStroke.strokeWidth = 1.5f
      canvas.drawRoundRect(bx, by, bx + bw, by + 9f, 3f, 3f, paintStroke)
      return
    }

    for (f in heroi.fantasmas) {
      val bmp = spriteHeroi(f.pose, f.direcao)
      paintBmp.alpha = (135f * (f.vida / 0.16f)).toInt().coerceIn(0, 255)
      canvas.drawBitmap(bmp, f.x - cam - bmp.width / 2f, f.z - f.y - bmp.height + 4f, paintBmp)
    }
    paintBmp.alpha = 255

    desenharSombra(canvas, sx, heroi.z, if (heroi.cfg.id == "brutus") 34f else 30f, heroi.y)
    if (heroi.invencivel > 0f && heroi.acao != "esquiva" && ((heroi.invencivel * 18f).toInt() % 2) == 0) return

    val bmp = spriteHeroi()
    val rot = when (heroi.acao) { "dano" -> 16f * heroi.direcao; "voadora" -> 6f * heroi.direcao; else -> 0f }
    canvas.save()
    canvas.translate(sx, heroi.z - heroi.y + 4f)
    if (rot != 0f) canvas.rotate(rot)
    canvas.drawBitmap(bmp, -bmp.width / 2f, -bmp.height.toFloat(), paintBmp)
    canvas.restore()

    if (heroi.acao == "voadora") {
      val px = sx + heroi.direcao * 48f; val py = heroi.z - heroi.y - 48f
      paintStroke.color = if (heroi.cfg.id == "leo") Color.rgb(255, 215, 45) else heroi.cfg.cor
      paintStroke.strokeWidth = 3f
      for (off in floatArrayOf(-10f, 0f, 10f)) {
        canvas.drawLine(px - heroi.direcao * 32f, py + off, px + heroi.direcao * 10f, py + off, paintStroke)
      }
    } else if (heroi.acao == "esquiva") {
      paintStroke.color = Color.rgb(64, 240, 255); paintStroke.strokeWidth = 2.5f
      canvas.drawOval(sx - 26f, heroi.z - 12f, sx + 26f, heroi.z + 2f, paintStroke)
    }
  }

  private fun desenharZumbi(canvas: Canvas, z: Zumbi, cam: Float) {
    val sx = z.x - cam
    if (sx < -140f || sx > VIRTUAL_W + 140f) return
    if (z.morto && ((z.morteTimer * 20f).toInt() % 2) == 0) return

    val bmp =
      if (z.hitFlash > 0f) (if (z.direcao > 0) sprites.zumbisFlashDir[z.tipo] else sprites.zumbisFlashEsq[z.tipo])
      else (if (z.direcao > 0) sprites.zumbisDir[z.tipo] else sprites.zumbisEsq[z.tipo])
    if (bmp == null) return

    val freq = if (z.tipo == "corredor") 12f else 7.5f
    val bob = abs(sin(z.tempo * freq)) * if (z.tipo == "corredor") 7f else 4.5f
    var ang = sin(z.tempo * freq) * if (z.tipo == "corredor") 5.5f else 3.5f
    if (z.ataqueAnim > 0f) ang = 12f * z.direcao
    if (z.derrubado || z.morto) ang = -58f * z.direcao

    desenharSombra(canvas, sx, z.z, 28f, z.y)
    canvas.save(); canvas.translate(sx, z.z - z.y - bob + 4f); canvas.rotate(ang)
    canvas.drawBitmap(bmp, -bmp.width / 2f, -bmp.height.toFloat(), paintBmp); canvas.restore()

    if (!z.morto && z.hp < z.hpMax) {
      val bw = 54f; val bx = sx - bw / 2f; val by = z.z - z.y - bmp.height - 14f
      paintFill.color = Color.BLACK; canvas.drawRoundRect(bx - 1f, by - 1f, bx + bw + 1f, by + 8f, 3f, 3f, paintFill)
      val ratio = (z.hp.toFloat() / z.hpMax).coerceIn(0f, 1f)
      paintFill.color = if (ratio > 0.5f) Color.rgb(62, 224, 96) else if (ratio > 0.25f) Color.rgb(255, 215, 45) else Color.rgb(235, 52, 52)
      canvas.drawRoundRect(bx, by, bx + bw * ratio, by + 7f, 2f, 2f, paintFill)
    }
  }

  private fun desenharBoss(canvas: Canvas, b: ChefaoVilao, cam: Float) {
    val sx = b.x - cam
    if (b.morto && ((b.morteTimer * 18f).toInt() % 2) == 0) return
    val bmp =
      if (b.hitFlash > 0f) (if (b.direcao > 0) sprites.bossesFlashDir[b.id] else sprites.bossesFlashEsq[b.id])
      else (if (b.direcao > 0) sprites.bossesDir[b.id] else sprites.bossesEsq[b.id])
    if (bmp == null) return

    if (b.estado == "preparar_investida" || b.estado == "atirar") {
      val pulso = 48f + abs(sin(b.tempo * 26f)) * 22f
      paintFill.color = Color.argb(95, Color.red(b.cor), Color.green(b.cor), Color.blue(b.cor))
      canvas.drawCircle(sx, b.z - b.y - 75f, pulso, paintFill)
    }
    val bob = abs(sin(b.tempo * 8.5f)) * 5f
    var ang = sin(b.tempo * 8.5f) * 3f
    if (b.estado == "investida") ang = 14f * b.direcao else if (b.morto) ang = -65f * b.direcao

    desenharSombra(canvas, sx, b.z, 46f, b.y)
    canvas.save(); canvas.translate(sx, b.z - b.y - bob + 6f); canvas.rotate(ang)
    canvas.drawBitmap(bmp, -bmp.width / 2f, -bmp.height.toFloat(), paintBmp); canvas.restore()
  }

  private fun desenharMotoqueiro(canvas: Canvas, m: MotoqueiroVilao, cam: Float) {
    val sx = m.x - cam
    if (sx < -200f || sx > VIRTUAL_W + 200f) return
    if (m.morto && ((m.morteTimer * 18f).toInt() % 2) == 0) return

    val bmp =
      if (m.hitFlash > 0f) (if (m.direcao > 0) sprites.motoqueiroFlashDir else sprites.motoqueiroFlashEsq)
      else (if (m.direcao > 0) sprites.motoqueiroDir else sprites.motoqueiroEsq)

    val bob = sin(m.tempo * 28f) * 2.5f
    val ang = if (!m.morto) (4f * m.direcao) else (-55f * m.direcao)
    desenharSombra(canvas, sx, m.z, 62f, m.y)

    canvas.save(); canvas.translate(sx, m.z - m.y + 6f + bob); canvas.rotate(ang)
    canvas.drawBitmap(bmp, -bmp.width / 2f, -bmp.height.toFloat(), paintBmp); canvas.restore()

    val escX = sx - m.direcao * 56f; val escY = m.z - m.y - 22f
    paintFill.color = Color.rgb(95, 95, 105); canvas.drawCircle(escX, escY, 6f, paintFill)
    if (!m.morto && m.hp < m.hpMax * 0.5f) {
      paintFill.color = if (((m.tempo * 16f).toInt() % 2) == 0) Color.rgb(255, 128, 36) else Color.rgb(255, 215, 45)
      canvas.drawCircle(sx + m.direcao * 22f, escY - 16f, 7f, paintFill)
    }

    if (!m.morto) {
      val bw = 86f; val bh = 10f
      val bx = sx - bw / 2f; val by = m.z - m.y - bmp.height - 14f
      paintFill.color = Color.BLACK; canvas.drawRoundRect(bx - 2f, by - 2f, bx + bw + 2f, by + bh + 2f, 4f, 4f, paintFill)
      paintFill.color = Color.rgb(55, 14, 18); canvas.drawRoundRect(bx, by, bx + bw, by + bh, 3f, 3f, paintFill)
      val ratio = (m.hp.toFloat() / m.hpMax).coerceIn(0f, 1f)
      paintFill.color = if (ratio > 0.35f) Color.rgb(235, 38, 45) else Color.rgb(255, 120, 30)
      canvas.drawRoundRect(bx, by, bx + bw * ratio, by + bh, 3f, 3f, paintFill)
      paintStroke.color = Color.WHITE; paintStroke.strokeWidth = 1.5f; canvas.drawRoundRect(bx, by, bx + bw, by + bh, 3f, 3f, paintStroke)
    }
  }

  private fun desenharBomba(canvas: Canvas, b: BombaMotoqueiro, cam: Float) {
    val sx = b.x - cam
    if (sx < -80f || sx > VIRTUAL_W + 80f) return
    val sy = b.z - b.y - 16f
    desenharSombra(canvas, sx, b.z, 16f, b.y)

    val urgente = b.pavio < 0.55f
    if (urgente || ((b.tempo * 8f).toInt() % 2) == 0) {
      val rx = b.raioExplosao * 0.72f; val ry = max(8f, rx * 0.28f)
      paintStroke.color = Color.argb(if (urgente) 185 else 95, 255, 45, 45); paintStroke.strokeWidth = 3f
      canvas.drawOval(sx - rx, b.z - ry, sx + rx, b.z + ry, paintStroke)
    }
    paintFill.color = if (urgente && ((b.tempo * 20f).toInt() % 2) == 0) Color.rgb(255, 65, 50) else Color.rgb(32, 34, 42)
    canvas.drawCircle(sx, sy, 14f, paintFill)
    paintFill.color = Color.rgb(95, 100, 118); canvas.drawCircle(sx - 4f, sy - 5f, 4f, paintFill)
    paintStroke.color = Color.rgb(15, 15, 20); paintStroke.strokeWidth = 2f; canvas.drawCircle(sx, sy, 14f, paintStroke)
    paintStroke.color = Color.rgb(185, 155, 105); paintStroke.strokeWidth = 3f; canvas.drawLine(sx + 4f, sy - 12f, sx + 11f, sy - 22f, paintStroke)
    paintFill.color = if (((b.tempo * 24f).toInt() % 2) == 0) Color.rgb(255, 215, 45) else Color.rgb(255, 128, 36)
    canvas.drawCircle(sx + 12f, sy - 23f, 5f, paintFill)
  }

  private fun desenharCadillac(canvas: Canvas, c: CadillacEspecial, cam: Float) {
    val sx = c.x - cam; val bmp = sprites.cadillac; val bob = sin(c.tempo * 36f) * 2.5f
    desenharSombra(canvas, sx, c.z, bmp.width * 0.44f)
    for (i in 1..4) {
      paintFill.color = Color.argb(max(35, 180 - i * 38), 45, 220, 255)
      canvas.drawCircle(sx - bmp.width / 2f - i * 24f, c.z - 34f + bob, 26f - i * 4f, paintFill)
    }
    canvas.drawBitmap(bmp, sx - bmp.width / 2f, c.z - bmp.height + 10f + bob, paintBmp)
  }

  private fun desenharObstaculo(canvas: Canvas, obs: ObstaculoRua, cam: Float) {
    val sx = obs.x - cam
    if (sx < -180f || sx > VIRTUAL_W + 180f) return
    val z = obs.z; val flashing = obs.flashTimer > 0f
    paintStroke.color = Color.rgb(15, 15, 20); paintStroke.strokeWidth = 3f

    when (obs.tipo) {
      "barril" -> {
        desenharSombra(canvas, sx, z, 26f)
        paintFill.color = if (flashing) Color.WHITE else if (obs.explosivo) Color.rgb(215, 55, 42) else Color.rgb(215, 145, 38)
        canvas.drawRoundRect(sx - 21f, z - 56f, sx + 21f, z - 2f, 8f, 8f, paintFill)
        paintFill.color = if (obs.explosivo) Color.rgb(255, 225, 65) else Color.rgb(80, 90, 105)
        canvas.drawRect(sx - 21f, z - 38f, sx + 21f, z - 24f, paintFill)
        canvas.drawRoundRect(sx - 21f, z - 56f, sx + 21f, z - 2f, 8f, 8f, paintStroke)
        paintFill.color = Color.rgb(90, 95, 105)
        canvas.drawOval(sx - 20f, z - 60f, sx + 20f, z - 50f, paintFill)
        canvas.drawOval(sx - 20f, z - 60f, sx + 20f, z - 50f, paintStroke)
      }
      "barricada" -> {
        desenharSombra(canvas, sx, z, 40f)
        paintStroke.color = Color.rgb(70, 74, 82); paintStroke.strokeWidth = 6f
        canvas.drawLine(sx - 30f, z, sx - 24f, z - 44f, paintStroke)
        canvas.drawLine(sx + 30f, z, sx + 24f, z - 44f, paintStroke)
        paintFill.color = if (flashing) Color.WHITE else Color.rgb(240, 140, 28)
        canvas.drawRoundRect(sx - 38f, z - 42f, sx + 38f, z - 18f, 4f, 4f, paintFill)
        paintFill.color = Color.rgb(25, 25, 30)
        for (ox in floatArrayOf(-24f, 0f, 24f)) {
          val path = Path().apply { moveTo(sx + ox - 8f, z - 18f); lineTo(sx + ox, z - 42f); lineTo(sx + ox + 10f, z - 42f); lineTo(sx + ox + 2f, z - 18f); close() }
          canvas.drawPath(path, paintFill)
        }
        paintStroke.color = Color.rgb(15, 15, 20); paintStroke.strokeWidth = 3f
        canvas.drawRoundRect(sx - 38f, z - 42f, sx + 38f, z - 18f, 4f, 4f, paintStroke)
        paintFill.color = if (((obs.tempo * 5f).toInt() % 2) == 0) Color.rgb(255, 65, 50) else Color.rgb(120, 35, 30)
        canvas.drawCircle(sx, z - 47f, 6f, paintFill); canvas.drawCircle(sx, z - 47f, 6f, paintStroke)
      }
      "carro" -> {
        desenharSombra(canvas, sx, z, 74f)
        paintFill.color = Color.rgb(112, 54, 48); canvas.drawRoundRect(sx - 72f, z - 44f, sx + 72f, z - 10f, 10f, 10f, paintFill)
        paintFill.color = Color.rgb(148, 74, 58); canvas.drawRoundRect(sx - 68f, z - 41f, sx + 68f, z - 29f, 6f, 6f, paintFill)
        paintFill.color = Color.rgb(132, 66, 54); canvas.drawRoundRect(sx - 44f, z - 66f, sx + 40f, z - 38f, 9f, 9f, paintFill)
        paintFill.color = Color.rgb(68, 96, 112)
        canvas.drawRoundRect(sx - 36f, z - 60f, sx - 6f, z - 43f, 4f, 4f, paintFill)
        canvas.drawRoundRect(sx + 2f, z - 60f, sx + 32f, z - 43f, 4f, 4f, paintFill)
        canvas.drawRoundRect(sx - 72f, z - 44f, sx + 72f, z - 10f, 10f, 10f, paintStroke)
        canvas.drawRoundRect(sx - 44f, z - 66f, sx + 40f, z - 38f, 9f, 9f, paintStroke)
        for (wx in floatArrayOf(sx - 44f, sx + 44f)) {
          paintFill.color = Color.rgb(25, 27, 32); canvas.drawCircle(wx, z - 8f, 14f, paintFill)
          paintFill.color = Color.rgb(150, 155, 165); canvas.drawCircle(wx, z - 8f, 6f, paintFill)
          canvas.drawCircle(wx, z - 8f, 14f, paintStroke)
        }
        val chama = 8f + abs(sin(obs.tempo * 12f)) * 8f
        paintFill.color = Color.rgb(255, 128, 36)
        val pFogo = Path().apply { moveTo(sx - 56f, z - 44f); lineTo(sx - 48f, z - 52f - chama); lineTo(sx - 40f, z - 44f); close() }
        canvas.drawPath(pFogo, paintFill)
      }
      "poca_acida" -> {
        paintFill.color = Color.argb(210, 40, 155, 30); canvas.drawOval(sx - 52f, z - 10f, sx + 52f, z + 14f, paintFill)
        paintFill.color = Color.argb(225, 135, 255, 65); canvas.drawOval(sx - 42f, z - 6f, sx + 42f, z + 10f, paintFill)
        for (b in 0..2) {
          val fase = (obs.tempo * 2.2f + b * 0.37f) % 1f
          paintFill.color = Color.rgb(130, 255, 55)
          canvas.drawCircle(sx - 28f + b * 28f, z - 4f - fase * 18f, max(2f, 5f * (1f - fase)), paintFill)
        }
      }
      else -> {
        desenharSombra(canvas, sx, z, 36f)
        paintFill.color = Color.rgb(55, 58, 66); canvas.drawRoundRect(sx - 36f, z - 8f, sx + 36f, z + 2f, 3f, 3f, paintFill)
        for (ox in floatArrayOf(-28f, -14f, 0f, 14f, 28f)) {
          val sp = Path().apply { moveTo(sx + ox - 7f, z - 6f); lineTo(sx + ox, z - 28f); lineTo(sx + ox + 7f, z - 6f); close() }
          paintFill.color = Color.rgb(195, 202, 215); canvas.drawPath(sp, paintFill); canvas.drawPath(sp, paintStroke)
        }
      }
    }
  }

  private fun desenharItem(canvas: Canvas, item: ItemColetavel, cam: Float) {
    if (item.vidaRestante < 3f && ((item.tempo * 12f).toInt() % 2) == 0) return
    val sx = item.x - cam
    if (sx < -60f || sx > VIRTUAL_W + 60f) return
    val flutua = if (item.y <= 1f) sin(item.tempo * 6.5f) * 4f else 0f
    val sy = item.z - item.y - 18f + flutua
    desenharSombra(canvas, sx, item.z, 18f, item.y)
    val cor = when (item.tipo) { "vida" -> Color.rgb(255, 160, 65); "energia" -> Color.rgb(55, 195, 255); "tempo" -> Color.rgb(255, 235, 70); else -> Color.rgb(60, 245, 225) }
    paintFill.color = Color.argb(65, Color.red(cor), Color.green(cor), Color.blue(cor)); canvas.drawCircle(sx, sy, 22f, paintFill)
    paintStroke.color = Color.rgb(15, 15, 20); paintStroke.strokeWidth = 2f
    when (item.tipo) {
      "vida" -> {
        paintFill.color = Color.rgb(215, 118, 42); canvas.drawOval(sx - 15f, sy - 11f, sx + 9f, sy + 7f, paintFill); canvas.drawOval(sx - 15f, sy - 11f, sx + 9f, sy + 7f, paintStroke)
        paintFill.color = Color.rgb(245, 240, 225); canvas.drawRect(sx + 6f, sy - 4f, sx + 17f, sy + 2f, paintFill)
        canvas.drawCircle(sx + 16f, sy - 4f, 4f, paintFill); canvas.drawCircle(sx + 16f, sy + 2f, 4f, paintFill)
      }
      "energia" -> {
        paintFill.color = Color.rgb(30, 120, 230); canvas.drawRoundRect(sx - 11f, sy - 14f, sx + 11f, sy + 12f, 5f, 5f, paintFill)
        paintFill.color = Color.rgb(64, 240, 255); canvas.drawRoundRect(sx - 7f, sy - 9f, sx + 7f, sy + 7f, 3f, 3f, paintFill)
        canvas.drawRoundRect(sx - 11f, sy - 14f, sx + 11f, sy + 12f, 5f, 5f, paintStroke)
      }
      "tempo" -> {
        paintFill.color = Color.rgb(255, 215, 45); canvas.drawCircle(sx, sy, 14f, paintFill)
        paintFill.color = Color.WHITE; canvas.drawCircle(sx, sy, 10f, paintFill); canvas.drawCircle(sx, sy, 14f, paintStroke)
        canvas.drawLine(sx, sy, sx, sy - 7f, paintStroke); paintStroke.color = Color.RED; canvas.drawLine(sx, sy, sx + 6f, sy + 2f, paintStroke)
      }
      else -> {
        val diam = Path().apply { moveTo(sx, sy - 16f); lineTo(sx + 14f, sy); lineTo(sx, sy + 16f); lineTo(sx - 14f, sy); close() }
        paintFill.color = Color.rgb(55, 235, 220); canvas.drawPath(diam, paintFill); canvas.drawPath(diam, paintStroke)
        paintFill.color = Color.rgb(255, 215, 45); canvas.drawCircle(sx, sy, 5f, paintFill)
      }
    }
  }

  private fun desenharProjetil(canvas: Canvas, p: Projetil, cam: Float) {
    val sx = p.x - cam
    if (sx < -80f || sx > VIRTUAL_W + 80f) return
    val sy = p.z - p.y - 46f
    val dir = if (p.vx >= 0f) 1 else -1
    desenharSombra(canvas, sx, p.z, p.raio * 0.85f, p.y + 30f)
    paintStroke.color = Color.rgb(15, 15, 20); paintStroke.strokeWidth = 2f

    when (p.tipo) {
      "poder" -> {
        val pulso = abs(sin(p.tempo * 24f)) * 6f
        for (i in 1..4) {
          paintFill.color = Color.argb(max(30, 170 - i * 35), 45, 195, 255)
          canvas.drawCircle(sx - dir * i * 14f, sy, max(4f, 18f - i * 3f), paintFill)
        }
        paintFill.color = Color.rgb(35, 160, 255); canvas.drawCircle(sx, sy, 21f + pulso, paintFill)
        paintFill.color = Color.rgb(64, 240, 255); canvas.drawCircle(sx, sy, 14f + pulso * 0.5f, paintFill)
        paintFill.color = Color.WHITE; canvas.drawCircle(sx, sy, 8f, paintFill)
        canvas.drawCircle(sx, sy, 21f + pulso, paintStroke)
      }
      "raio" -> {
        val bolt = Path().apply {
          moveTo(sx + dir * 26f, sy); lineTo(sx + dir * 4f, sy - 11f); lineTo(sx - dir * 24f, sy - 5f)
          lineTo(sx - dir * 12f, sy); lineTo(sx - dir * 24f, sy + 5f); lineTo(sx + dir * 4f, sy + 11f); close()
        }
        paintFill.color = Color.rgb(255, 215, 45); canvas.drawPath(bolt, paintFill)
        paintStroke.color = Color.rgb(64, 240, 255); paintStroke.strokeWidth = 3f; canvas.drawPath(bolt, paintStroke)
        paintFill.color = Color.WHITE; canvas.drawCircle(sx + dir * 8f, sy, 5.5f, paintFill)
      }
      "fogo" -> {
        val pulso = abs(sin(p.tempo * 22f)) * 7f
        for (i in 1..4) {
          paintFill.color = Color.argb(max(40, 185 - i * 35), 255, 95, 25)
          canvas.drawCircle(sx - dir * i * 16f, sy, max(6f, 24f - i * 4f), paintFill)
        }
        paintFill.color = Color.rgb(235, 58, 22); canvas.drawCircle(sx, sy, 27f + pulso, paintFill)
        paintFill.color = Color.rgb(255, 128, 36); canvas.drawCircle(sx, sy, 19f + pulso * 0.5f, paintFill)
        paintFill.color = Color.rgb(255, 215, 45); canvas.drawCircle(sx, sy, 11f, paintFill)
        canvas.drawCircle(sx, sy, 27f + pulso, paintStroke)
      }
      "acido", "frasco" -> {
        val r = if (p.tipo == "frasco") 14f else 11f
        paintFill.color = Color.rgb(55, 195, 45); canvas.drawCircle(sx, sy, r + 3f, paintFill)
        paintFill.color = Color.rgb(130, 255, 55); canvas.drawCircle(sx, sy, r, paintFill)
        canvas.drawCircle(sx, sy, r + 3f, paintStroke)
      }
      else -> {
        val pulso = abs(sin(p.tempo * 26f)) * 5f
        paintFill.color = Color.rgb(145, 40, 245); canvas.drawCircle(sx, sy, 16f + pulso, paintFill)
        paintFill.color = Color.rgb(255, 120, 255); canvas.drawCircle(sx, sy, 9f, paintFill)
        paintFill.color = Color.WHITE; canvas.drawCircle(sx, sy, 4f, paintFill)
        canvas.drawCircle(sx, sy, 16f + pulso, paintStroke)
      }
    }
  }

  private fun desenharHud(canvas: Canvas) {
    paintFill.color = Color.argb(205, 10, 12, 20)
    canvas.drawRect(0f, 0f, VIRTUAL_W.toFloat(), 96f, paintFill)
    paintFill.color = faseCfg.corTema
    canvas.drawRect(0f, 93f, VIRTUAL_W.toFloat(), 96f, paintFill)

    val pack = sprites.herois[heroi.cfg.id] ?: sprites.herois["leo"]!!
    paintFill.color = Color.rgb(30, 35, 52)
    canvas.drawRoundRect(14f, 10f, 76f, 72f, 8f, 8f, paintFill)
    canvas.drawBitmap(pack.retrato, 19f, 15f, paintBmp)
    paintStroke.color = heroi.cfg.cor; paintStroke.strokeWidth = 3f
    canvas.drawRoundRect(14f, 10f, 76f, 72f, 8f, 8f, paintStroke)

    desenharTexto(canvas, "${heroi.cfg.nome}   VIDAS: x${heroi.vidas}", 86f, 24f, 16f, Color.rgb(255, 215, 45))

    val bx = 86f; val by = 30f; val bw = 256f; val bh = 20f
    paintFill.color = Color.rgb(35, 18, 22); canvas.drawRoundRect(bx, by, bx + bw, by + bh, 5f, 5f, paintFill)
    paintFill.color = Color.rgb(255, 240, 200); canvas.drawRoundRect(bx, by, bx + bw * (hpVisual / heroi.hpMax).coerceIn(0f, 1f), by + bh, 5f, 5f, paintFill)
    val rHp = (heroi.hp.toFloat() / heroi.hpMax).coerceIn(0f, 1f)
    paintFill.color = if (rHp > 0.5f) Color.rgb(62, 224, 96) else if (rHp > 0.25f) Color.rgb(255, 215, 45) else Color.rgb(235, 52, 52)
    canvas.drawRoundRect(bx, by, bx + bw * rHp, by + bh, 5f, 5f, paintFill)
    paintStroke.color = Color.WHITE; paintStroke.strokeWidth = 2f; canvas.drawRoundRect(bx, by, bx + bw, by + bh, 5f, 5f, paintStroke)
    desenharTexto(canvas, "HP ${heroi.hp}/${heroi.hpMax}", bx + 8f, by + 15f, 14f, Color.WHITE)

    val by2 = 56f
    paintFill.color = Color.rgb(18, 28, 48); canvas.drawRoundRect(bx, by2, bx + 146f, by2 + 18f, 5f, 5f, paintFill)
    paintFill.color = heroi.cfg.cor; canvas.drawRoundRect(bx, by2, bx + 146f * (heroi.energia / 100f), by2 + 18f, 5f, 5f, paintFill)
    paintStroke.color = Color.rgb(64, 240, 255); paintStroke.strokeWidth = 2f; canvas.drawRoundRect(bx, by2, bx + 146f, by2 + 18f, 5f, 5f, paintStroke)
    desenharTexto(canvas, heroi.cfg.poderNome.take(11), bx + 8f, by2 + 14f, 13f, Color.WHITE)

    val cx = bx + 154f; val pronto = heroi.cadillacCarga >= 100f
    paintFill.color = Color.rgb(22, 34, 38); canvas.drawRoundRect(cx, by2, cx + 102f, by2 + 18f, 5f, 5f, paintFill)
    val corCad = if (pronto && ((tempoGlobal * 8f).toInt() % 2) == 0) Color.rgb(255, 215, 45) else Color.rgb(64, 240, 255)
    paintFill.color = corCad; canvas.drawRoundRect(cx, by2, cx + 102f * (heroi.cadillacCarga / 100f), by2 + 18f, 5f, 5f, paintFill)
    paintStroke.color = if (pronto) Color.rgb(255, 215, 45) else Color.WHITE; canvas.drawRoundRect(cx, by2, cx + 102f, by2 + 18f, 5f, 5f, paintStroke)
    desenharTexto(canvas, if (pronto) "TURBO!" else "CADILLAC", cx + 8f, by2 + 14f, 13f, Color.WHITE)

    desenharTexto(canvas, "FASE ${faseCfg.numero}/${FASES_CONFIG.size} - ${faseCfg.nome} [${difCfg.nome}]", VIRTUAL_W / 2f, 20f, 15f, faseCfg.corTema, center = true)
    val tempoInt = ceil(tempoRestante.toDouble()).toInt()
    val critico = tempoRestante <= 18f
    val corTempo = if (critico && ((tempoGlobal * 7f).toInt() % 2) == 0) Color.rgb(235, 52, 52) else if (critico) Color.rgb(255, 128, 36) else Color.rgb(255, 215, 45)
    paintFill.color = Color.rgb(22, 18, 30); canvas.drawRoundRect(VIRTUAL_W / 2f - 58f, 27f, VIRTUAL_W / 2f + 58f, 71f, 8f, 8f, paintFill)
    paintStroke.color = corTempo; paintStroke.strokeWidth = 3f; canvas.drawRoundRect(VIRTUAL_W / 2f - 58f, 27f, VIRTUAL_W / 2f + 58f, 71f, 8f, 8f, paintStroke)
    desenharTexto(canvas, "%02d".format(tempoInt), VIRTUAL_W / 2f, 62f, 38f, corTempo, center = true)

    val px = VIRTUAL_W / 2f - 125f; val py = 78f; val pw = 250f
    val prog = (heroi.x / faseCfg.comprimento).coerceIn(0f, 1f)
    paintFill.color = Color.rgb(38, 42, 56); canvas.drawRoundRect(px, py, px + pw, py + 9f, 4f, 4f, paintFill)
    paintFill.color = faseCfg.corTema; canvas.drawRoundRect(px, py, px + pw * prog, py + 9f, 4f, 4f, paintFill)
    paintFill.color = Color.rgb(255, 215, 45); canvas.drawCircle(px + pw * prog, py + 4.5f, 5f, paintFill)
    paintFill.color = Color.rgb(235, 52, 52); canvas.drawCircle(px + pw, py + 4.5f, 6f, paintFill)

    desenharTexto(canvas, "PONTOS: %06d".format(heroi.pontos), VIRTUAL_W - 280f, 26f, 22f, Color.WHITE)
    desenharTexto(canvas, "RECORDE: %06d".format(max(recorde, heroi.pontos)), VIRTUAL_W - 280f, 48f, 15f, Color.rgb(175, 182, 196))
    if (heroi.comboCount >= 2) {
      desenharTexto(canvas, "COMBO x${heroi.comboCount}!", VIRTUAL_W - 275f, 82f, 32f, if (heroi.comboCount >= 6) Color.rgb(64, 240, 255) else Color.rgb(255, 215, 45))
    } else if (!bossSpawnado && ultimoInimigo != null) {
      val z = ultimoInimigo!!
      desenharTexto(canvas, z.nome, VIRTUAL_W - 280f, 68f, 14f, Color.rgb(130, 255, 55))
      paintFill.color = Color.rgb(35, 20, 25); canvas.drawRoundRect(VIRTUAL_W - 280f, 74f, VIRTUAL_W - 40f, 85f, 4f, 4f, paintFill)
      paintFill.color = Color.rgb(235, 52, 52); canvas.drawRoundRect(VIRTUAL_W - 280f, 74f, VIRTUAL_W - 280f + 240f * (z.hp.toFloat() / z.hpMax).coerceIn(0f, 1f), 85f, 4f, 4f, paintFill)
    }

    boss?.let { b ->
      if (b.ativo) {
        val bwb = 560f; val bxb = VIRTUAL_W / 2f - bwb / 2f; val byb = 104f
        paintFill.color = Color.argb(215, 18, 12, 24); canvas.drawRoundRect(bxb - 6f, byb - 4f, bxb + bwb + 6f, byb + 38f, 10f, 10f, paintFill)
        paintStroke.color = b.cor; paintStroke.strokeWidth = 2f; canvas.drawRoundRect(bxb - 6f, byb - 4f, bxb + bwb + 6f, byb + 38f, 10f, 10f, paintStroke)
        desenharTexto(canvas, "VILAO: ${b.nome} (${b.hp}/${b.hpMax})", VIRTUAL_W / 2f, byb + 13f, 15f, b.cor, center = true)
        paintFill.color = Color.rgb(48, 16, 22); canvas.drawRoundRect(bxb, byb + 20f, bxb + bwb, byb + 32f, 5f, 5f, paintFill)
        paintFill.color = if (b.furia) Color.rgb(182, 72, 255) else Color.rgb(235, 52, 52)
        canvas.drawRoundRect(bxb, byb + 20f, bxb + bwb * (b.hp.toFloat() / b.hpMax).coerceIn(0f, 1f), byb + 32f, 5f, 5f, paintFill)
      }
    }

    if (goTimer > 0f && !arenaTravada && ((tempoGlobal * 6f).toInt() % 2) == 0) {
      val gx = VIRTUAL_W - 150f; val gy = 195f
      val arrow = Path().apply {
        moveTo(gx, gy - 22f); lineTo(gx + 64f, gy - 22f); lineTo(gx + 64f, gy - 38f); lineTo(gx + 108f, gy)
        lineTo(gx + 64f, gy + 38f); lineTo(gx + 64f, gy + 22f); lineTo(gx, gy + 22f); close()
      }
      paintFill.color = Color.rgb(255, 215, 45); canvas.drawPath(arrow, paintFill)
      paintStroke.color = Color.BLACK; paintStroke.strokeWidth = 3f; canvas.drawPath(arrow, paintStroke)
      desenharTexto(canvas, "GO!", gx + 36f, gy + 11f, 30f, Color.rgb(235, 52, 52), center = true)
    }

    if (critico && ((tempoGlobal * 5f).toInt() % 2) == 0) {
      desenharTexto(canvas, "TEMPO ACABANDO! CORRA!", VIRTUAL_W / 2f, if (boss != null) 168f else 124f, 22f, Color.rgb(235, 52, 52), center = true)
    }

    if (bannerTimer > 0f) {
      paintFill.color = Color.argb(165, 0, 0, 0); canvas.drawRect(0f, 204f, VIRTUAL_W.toFloat(), 296f, paintFill)
      paintFill.color = bannerCor; canvas.drawRect(0f, 204f, VIRTUAL_W.toFloat(), 207f, paintFill); canvas.drawRect(0f, 293f, VIRTUAL_W.toFloat(), 296f, paintFill)
      desenharTexto(canvas, bannerTexto, VIRTUAL_W / 2f, 245f, 36f, bannerCor, center = true)
      if (bannerSub.isNotEmpty()) desenharTexto(canvas, bannerSub, VIRTUAL_W / 2f, 280f, 21f, Color.WHITE, center = true)
    }

    desenharBotaoPequeno(canvas, btnPausaRect, "||", Color.rgb(255, 215, 45))
    desenharBotaoPequeno(canvas, btnSomRect, if (audio.mutado) "OFF" else "SOM", if (audio.mutado) Color.rgb(235, 80, 80) else Color.rgb(64, 240, 255))
  }

  private fun desenharBotaoPequeno(canvas: Canvas, rect: RectF, label: String, cor: Int) {
    paintFill.color = Color.argb(150, 15, 20, 32); canvas.drawRoundRect(rect, 10f, 10f, paintFill)
    paintStroke.color = cor; paintStroke.strokeWidth = 2.5f; canvas.drawRoundRect(rect, 10f, 10f, paintStroke)
    desenharTexto(canvas, label, rect.centerX(), rect.centerY() + 6f, 16f, cor, center = true)
  }

  private fun desenharControlesTouch(canvas: Canvas) {
    paintFill.color = Color.argb(72, 20, 28, 44); canvas.drawCircle(joyBaseX, joyBaseY, joyRaio, paintFill)
    paintStroke.color = Color.argb(145, 255, 255, 255); paintStroke.strokeWidth = 3f; canvas.drawCircle(joyBaseX, joyBaseY, joyRaio, paintStroke)
    paintStroke.color = Color.argb(70, 255, 255, 255); paintStroke.strokeWidth = 2f
    canvas.drawLine(joyBaseX - 36f, joyBaseY, joyBaseX + 36f, joyBaseY, paintStroke)
    canvas.drawLine(joyBaseX, joyBaseY - 36f, joyBaseX, joyBaseY + 36f, paintStroke)

    val knobX = joyBaseX + joyDx * (joyRaio * 0.56f); val knobY = joyBaseY + joyDz * (joyRaio * 0.56f)
    paintFill.color = Color.argb(175, 255, 215, 45); canvas.drawCircle(knobX, knobY, 34f, paintFill)
    paintStroke.color = Color.WHITE; paintStroke.strokeWidth = 3f; canvas.drawCircle(knobX, knobY, 34f, paintStroke)

    for (b in botoesJogo) {
      val pressionado = b.pointerId != -1
      val prontoCad = b.id != "cadillac" || heroi.cadillacCarga >= 100f
      val prontoPoder = b.id != "poder" || heroi.energia >= heroi.cfg.poderCusto
      val ativoVisual = prontoCad && prontoPoder
      val alphaBg = if (pressionado) 210 else if (ativoVisual) 128 else 55
      val cor = if (b.id == "cadillac" && prontoCad && ((tempoGlobal * 8f).toInt() % 2) == 0) Color.rgb(255, 215, 45) else b.cor
      paintFill.color = Color.argb(alphaBg, Color.red(cor), Color.green(cor), Color.blue(cor))
      canvas.drawCircle(b.cx, b.cy, b.raio, paintFill)
      paintStroke.color = Color.argb(if (ativoVisual) 235 else 95, 255, 255, 255)
      paintStroke.strokeWidth = if (pressionado) 4.5f else 3f
      canvas.drawCircle(b.cx, b.cy, b.raio, paintStroke)
      desenharTexto(canvas, b.label, b.cx, b.cy + 6f, if (b.label.length > 6) 15f else 17f, if (ativoVisual) Color.WHITE else Color.rgb(160, 165, 175), center = true)
    }
  }

  private fun desenharMenu(canvas: Canvas) {
    desenharFundo(canvas, menuScroll, faseSelecionada + 1)
    paintFill.color = Color.argb(155, 8, 10, 18); canvas.drawRect(0f, 0f, VIRTUAL_W.toFloat(), VIRTUAL_H.toFloat(), paintFill)

    val bob = sin(tempoGlobal * 4f) * 6f
    canvas.drawBitmap(sprites.cadillac, 40f, 434f + bob * 0.5f, paintBmp)
    sprites.herois["leo"]?.posesDir?.get("chute")?.let { h -> canvas.drawBitmap(h, 155f, 300f - bob, paintBmp) }
    sprites.herois["kira"]?.posesDir?.get("chute")?.let { h -> canvas.drawBitmap(h, 36f, 235f + bob * 0.5f, paintBmp) }
    sprites.herois["brutus"]?.posesEsq?.get("poder")?.let { h -> canvas.drawBitmap(h, VIRTUAL_W - h.width - 55f, 372f - bob * 0.5f, paintBmp) }

    desenharTexto(canvas, "CADILLAC ZUMBI", VIRTUAL_W / 2f, 82f, 60f, Color.rgb(255, 215, 45), center = true)
    desenharTexto(canvas, "5 FASES COM HISTORIA  •  3 HEROIS & FINAIS UNICOS  •  4 DIFICULDADES", VIRTUAL_W / 2f, 122f, 19f, Color.rgb(64, 240, 255), center = true)

    paintFill.color = Color.argb(232, 16, 20, 34); canvas.drawRoundRect(330f, 158f, 870f, 496f, 16f, 16f, paintFill)
    paintStroke.color = Color.rgb(255, 215, 45); paintStroke.strokeWidth = 3.5f; canvas.drawRoundRect(330f, 158f, 870f, 496f, 16f, 16f, paintStroke)

    desenharBotaoMenu(canvas, menuBtnJogar, "►  ESCOLHER HEROI E JOGAR", Color.rgb(255, 215, 45), Color.rgb(48, 62, 102))
    desenharBotaoMenu(canvas, menuBtnDifEsq, "<", difCfg.cor, Color.rgb(30, 38, 62))
    desenharBotaoMenu(canvas, menuBtnDifCentro, "DIFICULDADE: ${difCfg.nome}", difCfg.cor, Color.rgb(34, 42, 68), 18f)
    desenharBotaoMenu(canvas, menuBtnDifDir, ">", difCfg.cor, Color.rgb(30, 38, 62))
    desenharBotaoMenu(canvas, menuBtnFaseEsq, "<", Color.rgb(64, 240, 255), Color.rgb(30, 38, 62))
    desenharBotaoMenu(canvas, menuBtnFaseCentro, "FASE ${faseSelecionada + 1}/5: ${FASES_CONFIG[faseSelecionada].nome}", Color.WHITE, Color.rgb(34, 42, 68), 16f)
    desenharBotaoMenu(canvas, menuBtnFaseDir, ">", Color.rgb(64, 240, 255), Color.rgb(30, 38, 62))
    desenharBotaoMenu(canvas, menuBtnControles, "CONTROLES E GOLPES", Color.WHITE, Color.rgb(30, 38, 62), 19f)
    desenharBotaoMenu(
      canvas, menuBtnSom,
      if (audio.mutado) "TRILHA & SOM: DESLIGADO" else "TRILHA & SOM: LIGADO",
      if (audio.mutado) Color.rgb(235, 95, 95) else Color.rgb(62, 224, 96), Color.rgb(26, 32, 52), 17f
    )
    desenharTexto(canvas, difCfg.desc, VIRTUAL_W / 2f, 480f, 14f, difCfg.cor, center = true)
    desenharTexto(canvas, "RECORDE ARCADE: %06d   |   TOQUE PARA JOGAR!".format(recorde), VIRTUAL_W / 2f, VIRTUAL_H - 26f, 17f, Color.rgb(225, 232, 245), center = true)
  }

  private fun desenharHistoria(canvas: Canvas) {
    val cfg = faseCfg
    desenharFundo(canvas, menuScroll * 0.4f, cfg.numero)
    paintFill.color = Color.argb(205, 6, 8, 16); canvas.drawRect(0f, 0f, VIRTUAL_W.toFloat(), VIRTUAL_H.toFloat(), paintFill)

    paintFill.color = Color.rgb(16, 20, 34); canvas.drawRoundRect(84f, 48f, VIRTUAL_W - 84f, VIRTUAL_H - 48f, 16f, 16f, paintFill)
    paintStroke.color = cfg.corTema; paintStroke.strokeWidth = 3f; canvas.drawRoundRect(84f, 48f, VIRTUAL_W - 84f, VIRTUAL_H - 48f, 16f, 16f, paintStroke)

    desenharTexto(canvas, "FASE ${cfg.numero} DE ${FASES_CONFIG.size}   •   DIFICULDADE: ${difCfg.nome}", VIRTUAL_W / 2f, 88f, 16f, difCfg.cor, center = true)
    desenharTexto(canvas, cfg.capitulo, VIRTUAL_W / 2f, 130f, 32f, cfg.corTema, center = true)
    desenharTexto(canvas, cfg.nome, VIRTUAL_W / 2f, 164f, 22f, Color.rgb(255, 215, 45), center = true)

    sprites.herois[heroi.cfg.id]?.posesDir?.get("poder")?.let { spH ->
      val esc = 128f / spH.height
      canvas.save(); canvas.translate(175f, 344f); canvas.scale(esc, esc)
      canvas.drawBitmap(spH, -spH.width / 2f, -spH.height.toFloat(), paintBmp); canvas.restore()
    }
    sprites.bossesEsq[cfg.boss.id]?.let { spB ->
      val esc = 148f / spB.height
      canvas.save(); canvas.translate(VIRTUAL_W - 175f, 352f); canvas.scale(esc, esc)
      canvas.drawBitmap(spB, -spB.width / 2f, -spB.height.toFloat(), paintBmp); canvas.restore()
    }

    paintFill.color = Color.rgb(22, 28, 48); canvas.drawRoundRect(272f, 206f, VIRTUAL_W - 272f, 340f, 12f, 12f, paintFill)
    paintStroke.color = Color.rgb(75, 92, 130); paintStroke.strokeWidth = 2f; canvas.drawRoundRect(272f, 206f, VIRTUAL_W - 272f, 340f, 12f, 12f, paintStroke)
    var yt = 258f
    for (linha in cfg.historia) {
      desenharTexto(canvas, linha, VIRTUAL_W / 2f, yt, 16f, Color.WHITE, center = true)
      yt += 34f
    }

    paintFill.color = Color.rgb(32, 14, 24); canvas.drawRoundRect(130f, 378f, VIRTUAL_W - 130f, 446f, 10f, 10f, paintFill)
    paintStroke.color = cfg.boss.cor; paintStroke.strokeWidth = 2f; canvas.drawRoundRect(130f, 378f, VIRTUAL_W - 130f, 446f, 10f, 10f, paintStroke)
    desenharTexto(canvas, cfg.falaBoss, VIRTUAL_W / 2f, 419f, 16f, cfg.boss.cor, center = true)

    val corGo = if (((tempoGlobal * 4f).toInt() % 2) == 0) Color.rgb(255, 215, 45) else Color.rgb(64, 240, 255)
    desenharTexto(canvas, "►  TOQUE NA TELA PARA COMECAR A FASE!", VIRTUAL_W / 2f, 504f, 23f, corGo, center = true)
  }

  private fun desenharSelecao(canvas: Canvas) {
    desenharFundo(canvas, menuScroll, faseSelecionada + 1)
    paintFill.color = Color.argb(198, 10, 12, 22); canvas.drawRect(0f, 0f, VIRTUAL_W.toFloat(), VIRTUAL_H.toFloat(), paintFill)
    desenharTexto(canvas, "ESCOLHA SEU HEROI!", VIRTUAL_W / 2f, 54f, 40f, Color.rgb(255, 215, 45), center = true)

    for (idx in HEROIS_CONFIG.indices) {
      val h = HEROIS_CONFIG[idx]
      val card = selCards[idx]
      val sel = idx == heroiSelecionadoIdx
      paintFill.color = if (sel) Color.rgb(28, 36, 62) else Color.rgb(18, 22, 36)
      canvas.drawRoundRect(card, 14f, 14f, paintFill)
      paintStroke.color = if (sel) Color.rgb(255, 215, 45) else Color.rgb(75, 85, 110)
      paintStroke.strokeWidth = if (sel) 4.5f else 2f
      canvas.drawRoundRect(card, 14f, 14f, paintStroke)

      val pack = sprites.herois[h.id]!!
      val sp = if (sel) (pack.posesDir["poder"] ?: pack.runDir[0]) else pack.runDir[0]
      val bob = if (sel) sin(tempoGlobal * 6f) * 5f else 0f
      val escala = 140f / sp.height.toFloat()
      canvas.save()
      canvas.translate(card.centerX(), card.top + 168f + bob)
      canvas.scale(escala, escala)
      canvas.drawBitmap(sp, -sp.width / 2f, -sp.height.toFloat(), paintBmp)
      canvas.restore()

      desenharTexto(canvas, h.nome, card.centerX(), card.top + 202f, 32f, h.cor, center = true)
      desenharTexto(canvas, h.titulo, card.centerX(), card.top + 226f, 16f, Color.WHITE, center = true)

      // Barras de atributos
      val barras = listOf(
        Triple("VIDA", h.barVida, Color.rgb(62, 224, 96)),
        Triple("VELOC.", h.barVel, Color.rgb(64, 240, 255)),
        Triple("FORCA", h.barForca, Color.rgb(255, 128, 36)),
        Triple("PODER", h.barPoder, Color.rgb(182, 72, 255))
      )
      var yb = card.top + 246f
      for ((lbl, valor, corB) in barras) {
        desenharTexto(canvas, lbl, card.left + 16f, yb + 11f, 13f, Color.WHITE)
        paintFill.color = Color.rgb(36, 42, 60); canvas.drawRoundRect(card.left + 84f, yb, card.right - 18f, yb + 12f, 4f, 4f, paintFill)
        paintFill.color = corB; canvas.drawRoundRect(card.left + 84f, yb, card.left + 84f + (card.width() - 102f) * (valor / 100f), yb + 12f, 4f, 4f, paintFill)
        yb += 20f
      }

      paintFill.color = Color.rgb(14, 18, 30)
      canvas.drawRoundRect(card.left + 14f, card.bottom - 70f, card.right - 14f, card.bottom - 12f, 8f, 8f, paintFill)
      desenharTexto(canvas, "PODER: ${h.poderNome}", card.centerX(), card.bottom - 45f, 16f, Color.rgb(255, 215, 45), center = true)
      desenharTexto(canvas, h.poderDesc, card.centerX(), card.bottom - 22f, 13f, Color.rgb(215, 224, 240), center = true)
    }

    desenharBotaoMenu(canvas, selBtnVoltar, "◄ VOLTAR", Color.WHITE, Color.rgb(44, 52, 76), 19f)
    desenharBotaoMenu(canvas, selBtnIniciar, "INICIAR FASE ${faseSelecionada + 1} ►", Color.rgb(255, 215, 45), Color.rgb(40, 135, 72), 24f)
  }

  private fun desenharBotaoMenu(canvas: Canvas, rect: RectF, texto: String, corTxt: Int, corBg: Int, tam: Float = 22f) {
    paintFill.color = corBg; canvas.drawRoundRect(rect, 10f, 10f, paintFill)
    paintStroke.color = Color.rgb(64, 240, 255); paintStroke.strokeWidth = 2f; canvas.drawRoundRect(rect, 10f, 10f, paintStroke)
    desenharTexto(canvas, texto, rect.centerX(), rect.centerY() + tam * 0.34f, tam, corTxt, center = true)
  }

  private fun desenharControles(canvas: Canvas) {
    desenharFundo(canvas, menuScroll, 1)
    paintFill.color = Color.argb(215, 10, 12, 22); canvas.drawRect(0f, 0f, VIRTUAL_W.toFloat(), VIRTUAL_H.toFloat(), paintFill)
    paintFill.color = Color.rgb(18, 22, 36); canvas.drawRoundRect(120f, 44f, VIRTUAL_W - 120f, VIRTUAL_H - 44f, 16f, 16f, paintFill)
    paintStroke.color = Color.rgb(64, 240, 255); paintStroke.strokeWidth = 3f; canvas.drawRoundRect(120f, 44f, VIRTUAL_W - 120f, VIRTUAL_H - 44f, 16f, 16f, paintStroke)
    desenharTexto(canvas, "MANUAL DE COMBATE ANDROID", VIRTUAL_W / 2f, 96f, 34f, Color.rgb(255, 215, 45), center = true)

    val linhas = listOf(
      "JOYSTICK ESQUERDO" to "Corra pela rua e suba/desca faixas 2.5D para DESVIAR",
      "BOTAO PULAR (Verde)" to "Pula carros, barricadas, acido, espinhos e ondas de choque",
      "BOTAO DESVIO (Ciano)" to "Esquiva rapida abaixado com invencibilidade curta",
      "BOTAO VOADORA (Amarelo)" to "AVUADORA! Chute voador que derruba varios zumbis",
      "BOTAO SOCO (Laranja)" to "Combo de 3 golpes (quebra barris para pegar itens!)",
      "BOTAO PODER (Azul)" to "Onda Azul (Leo), Raio Duplo (Kira) ou Meteoro Fogo (Brutus)",
      "BOTAO TURBO (Roxo)" to "Quando a barra encher, chama o CADILLAC TURBO!",
      "ITENS DE BARRIL" to "Frango (+38 HP), Relogio (+15s), Celula (+Poder), Turbo"
    )
    var y = 152f
    for ((k, v) in linhas) {
      desenharTexto(canvas, k, 158f, y, 17f, Color.rgb(255, 215, 45))
      desenharTexto(canvas, v, 425f, y, 17f, Color.WHITE)
      y += 42f
    }
    desenharTexto(canvas, "TOQUE EM QUALQUER LUGAR PARA VOLTAR", VIRTUAL_W / 2f, VIRTUAL_H - 72f, 22f, Color.rgb(64, 240, 255), center = true)
  }

  private fun desenharOverlayEstado(canvas: Canvas) {
    paintFill.color = Color.argb(185, 8, 10, 18); canvas.drawRect(0f, 0f, VIRTUAL_W.toFloat(), VIRTUAL_H.toFloat(), paintFill)
    when (tela) {
      "pausado" -> {
        desenharTexto(canvas, "JOGO PAUSADO", VIRTUAL_W / 2f, 220f, 58f, Color.rgb(255, 215, 45), center = true)
        desenharBotaoMenu(canvas, overlayBtnA, "CONTINUAR", Color.WHITE, Color.rgb(42, 135, 68))
        desenharBotaoMenu(canvas, overlayBtnB, "MENU PRINCIPAL", Color.WHITE, Color.rgb(145, 45, 52))
      }
      "fase_concluida" -> {
        paintFill.color = Color.rgb(18, 24, 38); canvas.drawRoundRect(280f, 96f, 920f, 496f, 16f, 16f, paintFill)
        paintStroke.color = Color.rgb(62, 224, 96); paintStroke.strokeWidth = 3f; canvas.drawRoundRect(280f, 96f, 920f, 496f, 16f, 16f, paintStroke)
        desenharTexto(canvas, "FASE ${faseCfg.numero} CONCLUIDA!", VIRTUAL_W / 2f, 152f, 38f, Color.rgb(62, 224, 96), center = true)
        desenharTexto(canvas, "Vilao derrotado: ${faseCfg.boss.nome}", VIRTUAL_W / 2f, 200f, 22f, Color.rgb(255, 215, 45), center = true)
        desenharTexto(canvas, "Tempo restante (${statTempoRestante}s): +$statBonusTempo pts", VIRTUAL_W / 2f, 255f, 22f, Color.WHITE, center = true)
        desenharTexto(canvas, "Bonus de vida: +$statBonusVida pts", VIRTUAL_W / 2f, 294f, 22f, Color.WHITE, center = true)
        desenharTexto(canvas, "TOTAL: %06d".format(heroi.pontos), VIRTUAL_W / 2f, 354f, 34f, Color.rgb(64, 240, 255), center = true)
        desenharBotaoMenu(canvas, overlayBtnA, "PROXIMA FASE ►", Color.rgb(255, 215, 45), Color.rgb(40, 128, 72))
        desenharBotaoMenu(canvas, overlayBtnB, "MENU", Color.WHITE, Color.rgb(44, 52, 76))
      }
      "gameover" -> {
        desenharTexto(canvas, "FIM DE JOGO", VIRTUAL_W / 2f, 210f, 60f, Color.rgb(235, 52, 52), center = true)
        desenharTexto(canvas, "Pontos: %06d   |   Recorde: %06d".format(heroi.pontos, recorde), VIRTUAL_W / 2f, 285f, 25f, Color.rgb(255, 215, 45), center = true)
        desenharBotaoMenu(canvas, overlayBtnA, "TENTAR NOVAMENTE", Color.WHITE, Color.rgb(42, 135, 68), 20f)
        desenharBotaoMenu(canvas, overlayBtnB, "MENU PRINCIPAL", Color.WHITE, Color.rgb(145, 45, 52), 20f)
      }
      "vitoria" -> {
        val fin = FINAIS_HEROIS[heroi.cfg.id] ?: FINAIS_HEROIS["leo"]!!
        val rank = if (heroi.pontos >= 28000) "S" else if (heroi.pontos >= 18000) "A" else if (heroi.pontos >= 10000) "B" else "C"
        paintFill.color = Color.rgb(14, 18, 34); canvas.drawRoundRect(75f, 34f, VIRTUAL_W - 75f, VIRTUAL_H - 34f, 18f, 18f, paintFill)
        paintStroke.color = fin.cor; paintStroke.strokeWidth = 4f; canvas.drawRoundRect(75f, 34f, VIRTUAL_W - 75f, VIRTUAL_H - 34f, 18f, 18f, paintStroke)
        desenharTexto(canvas, fin.titulo, VIRTUAL_W / 2f, 80f, 32f, fin.cor, center = true)
        desenharTexto(canvas, fin.subtitulo, VIRTUAL_W / 2f, 114f, 20f, Color.rgb(255, 215, 45), center = true)

        // Heroi + Cadillac vitoriosos na esquerda
        val cad = sprites.cadillac
        val escC = 230f / cad.width
        canvas.save(); canvas.translate(105f, 330f); canvas.scale(escC, escC)
        canvas.drawBitmap(cad, 0f, 0f, paintBmp); canvas.restore()
        sprites.herois[heroi.cfg.id]?.posesDir?.get("poder")?.let { sp ->
          val escH = 145f / sp.height
          canvas.save(); canvas.translate(215f, 325f); canvas.scale(escH, escH)
          canvas.drawBitmap(sp, -sp.width / 2f, -sp.height.toFloat(), paintBmp); canvas.restore()
        }

        var yep = 164f
        for (l in fin.linhas) {
          if (l.isNotEmpty()) desenharTexto(canvas, l, 375f, yep, 16f, Color.WHITE)
          yep += 25f
        }

        paintFill.color = Color.rgb(24, 30, 52); canvas.drawRoundRect(375f, 376f, VIRTUAL_W - 105f, 456f, 12f, 12f, paintFill)
        paintStroke.color = Color.rgb(255, 215, 45); paintStroke.strokeWidth = 2f; canvas.drawRoundRect(375f, 376f, VIRTUAL_W - 105f, 456f, 12f, 12f, paintStroke)
        paintStroke.color = Color.rgb(75, 90, 125); paintStroke.strokeWidth = 2f; canvas.drawLine(878f, 388f, 878f, 444f, paintStroke)
        desenharTexto(canvas, "PONTOS: %06d  |  RECORDE: %06d".format(heroi.pontos, recorde), 395f, 408f, 16f, Color.rgb(64, 240, 255))
        desenharTexto(canvas, "DIFICULDADE: ${difCfg.nome}  |  5/5 FASES!", 395f, 438f, 15f, difCfg.cor)
        desenharTexto(canvas, "RANK $rank", 986f, 428f, 34f, Color.rgb(255, 215, 45), center = true)

        val btnV1 = RectF(375f, 474f, 650f, 534f)
        val btnV2 = RectF(675f, 474f, 950f, 534f)
        desenharBotaoMenu(canvas, btnV1, "JOGAR NOVAMENTE", Color.rgb(255, 215, 45), Color.rgb(40, 128, 72), 19f)
        desenharBotaoMenu(canvas, btnV2, "OUTRO HEROI (MENU)", Color.WHITE, Color.rgb(44, 52, 76), 19f)
      }
    }
  }

  private fun desenharTexto(canvas: Canvas, texto: String, x: Float, y: Float, tam: Float, cor: Int, center: Boolean = false, alpha: Int = 255) {
    paintTxt.textSize = tam; paintTxt.textAlign = if (center) Paint.Align.CENTER else Paint.Align.LEFT
    paintTxt.color = Color.argb(alpha, Color.red(cor), Color.green(cor), Color.blue(cor))
    paintTxtBorda.textSize = tam; paintTxtBorda.textAlign = paintTxt.textAlign
    paintTxtBorda.strokeWidth = max(2.5f, tam * 0.12f)
    paintTxtBorda.color = Color.argb(alpha, 12, 12, 18)
    canvas.drawText(texto, x, y, paintTxtBorda); canvas.drawText(texto, x, y, paintTxt)
  }

  private fun paraVirtual(rawX: Float, rawY: Float): Pair<Float, Float> {
    return (rawX * VIRTUAL_W / width.toFloat().coerceAtLeast(1f)) to (rawY * VIRTUAL_H / height.toFloat().coerceAtLeast(1f))
  }

  override fun onTouchEvent(event: MotionEvent): Boolean {
    synchronized(lock) {
      val action = event.actionMasked
      val idx = event.actionIndex
      val pid = event.getPointerId(idx)
      val (vx, vy) = paraVirtual(event.getX(idx), event.getY(idx))

      if (tela != "jogando") {
        if (action == MotionEvent.ACTION_DOWN) tratarToqueMenu(vx, vy)
        return true
      }

      when (action) {
        MotionEvent.ACTION_DOWN, MotionEvent.ACTION_POINTER_DOWN -> {
          if (btnPausaRect.contains(vx, vy)) { tela = "pausado"; limparControlesTouch(); return true }
          if (btnSomRect.contains(vx, vy)) { audio.alternarMudo(); return true }
          var acertouBotao = false
          for (b in botoesJogo) {
            if (hypot(vx - b.cx, vy - b.cy) <= b.raio + 16f) {
              b.pointerId = pid; dispararAcaoBotao(b.id); acertouBotao = true; break
            }
          }
          if (!acertouBotao && vx < 460f && vy > 120f && joyPointerId == -1) {
            joyPointerId = pid; atualizarJoystick(vx, vy)
          }
        }
        MotionEvent.ACTION_MOVE -> {
          if (joyPointerId != -1) {
            val jIdx = event.findPointerIndex(joyPointerId)
            if (jIdx >= 0) {
              val (jx, jy) = paraVirtual(event.getX(jIdx), event.getY(jIdx))
              atualizarJoystick(jx, jy)
            }
          }
        }
        MotionEvent.ACTION_UP, MotionEvent.ACTION_POINTER_UP, MotionEvent.ACTION_CANCEL -> {
          if (pid == joyPointerId || action == MotionEvent.ACTION_CANCEL) { joyPointerId = -1; joyDx = 0f; joyDz = 0f }
          for (b in botoesJogo) if (b.pointerId == pid || action == MotionEvent.ACTION_CANCEL) b.pointerId = -1
        }
      }
    }
    return true
  }

  private fun atualizarJoystick(vx: Float, vy: Float) {
    val dx = vx - joyBaseX; val dy = vy - joyBaseY; val dist = hypot(dx, dy)
    if (dist < 10f) { joyDx = 0f; joyDz = 0f } else {
      val clamped = min(dist, joyRaio)
      joyDx = (dx / dist) * (clamped / joyRaio)
      joyDz = (dy / dist) * (clamped / joyRaio)
    }
  }

  private fun limparControlesTouch() {
    joyPointerId = -1; joyDx = 0f; joyDz = 0f
    for (b in botoesJogo) b.pointerId = -1
  }

  private fun dispararAcaoBotao(id: String) {
    when (id) {
      "pular" -> heroi.iniciarPulo(audio)
      "esquiva" -> heroi.iniciarEsquiva(joyDx, joyDz, audio)
      "voadora" -> heroi.iniciarVoadora(audio)
      "soco" -> heroi.iniciarSoco(audio)
      "poder" -> heroi.iniciarPoder(projeteisHeroi, audio)
      "cadillac" -> chamarCadillac()
    }
  }

  private fun tratarToqueMenu(vx: Float, vy: Float) {
    when (tela) {
      "menu" -> when {
        menuBtnJogar.contains(vx, vy) || menuBtnFaseCentro.contains(vx, vy) -> {
          tela = "selecao"; audio.tocar("selecionar")
        }
        menuBtnDifEsq.contains(vx, vy) -> {
          difIdx = (difIdx - 1 + DIFICULDADES_CONFIG.size) % DIFICULDADES_CONFIG.size; audio.tocar("selecionar")
        }
        menuBtnDifDir.contains(vx, vy) || menuBtnDifCentro.contains(vx, vy) -> {
          difIdx = (difIdx + 1) % DIFICULDADES_CONFIG.size; audio.tocar("selecionar")
        }
        menuBtnFaseEsq.contains(vx, vy) -> {
          faseSelecionada = (faseSelecionada - 1 + FASES_CONFIG.size) % FASES_CONFIG.size; audio.tocar("pulo")
        }
        menuBtnFaseDir.contains(vx, vy) -> {
          faseSelecionada = (faseSelecionada + 1) % FASES_CONFIG.size; audio.tocar("pulo")
        }
        menuBtnControles.contains(vx, vy) -> { tela = "controles"; audio.tocar("soco") }
        menuBtnSom.contains(vx, vy) -> audio.alternarMudo()
      }
      "historia" -> {
        carregarFase(faseIdx, manterStatus = historiaManterStatus)
        tela = "jogando"
      }
      "selecao" -> {
        if (selBtnVoltar.contains(vx, vy)) { tela = "menu"; audio.tocar("soco"); return }
        if (selBtnIniciar.contains(vx, vy)) { audio.tocar("item"); iniciarCampanha(faseSelecionada); return }
        for (i in selCards.indices) {
          if (selCards[i].contains(vx, vy)) {
            if (heroiSelecionadoIdx == i) { audio.tocar("item"); iniciarCampanha(faseSelecionada) }
            else { heroiSelecionadoIdx = i; audio.tocar("selecionar") }
            return
          }
        }
      }
      "controles" -> tela = "menu"
      "pausado" -> {
        if (overlayBtnA.contains(vx, vy)) tela = "jogando"
        else if (overlayBtnB.contains(vx, vy)) { tela = "menu"; audio.tocarMusica("menu") }
      }
      "fase_concluida" -> {
        if (overlayBtnA.contains(vx, vy)) {
          faseIdx += 1; faseCfg = FASES_CONFIG[faseIdx]
          historiaManterStatus = true; tela = "historia"; audio.tocarMusica("menu")
        } else if (overlayBtnB.contains(vx, vy)) { tela = "menu"; audio.tocarMusica("menu") }
      }
      "gameover" -> {
        if (overlayBtnA.contains(vx, vy)) iniciarCampanha(faseIdx)
        else if (overlayBtnB.contains(vx, vy)) { tela = "menu"; audio.tocarMusica("menu") }
      }
      "vitoria" -> {
        if (vx in 375f..650f && vy in 474f..534f) iniciarCampanha(0)
        else if (vx in 675f..950f && vy in 474f..534f) { tela = "menu"; audio.tocarMusica("menu") }
      }
    }
  }

  override fun onKeyDown(keyCode: Int, event: KeyEvent): Boolean {
    synchronized(lock) {
      teclasPressionadas.add(keyCode)
      if (tela == "menu" && (keyCode == KeyEvent.KEYCODE_ENTER || keyCode == KeyEvent.KEYCODE_SPACE)) {
        tela = "selecao"; return true
      }
      if (tela == "selecao" && (keyCode == KeyEvent.KEYCODE_ENTER || keyCode == KeyEvent.KEYCODE_SPACE)) {
        iniciarCampanha(faseSelecionada); return true
      }
      if (tela == "historia" && (keyCode == KeyEvent.KEYCODE_ENTER || keyCode == KeyEvent.KEYCODE_SPACE)) {
        carregarFase(faseIdx, manterStatus = historiaManterStatus)
        tela = "jogando"
        return true
      }
      if (tela == "jogando") {
        when (keyCode) {
          KeyEvent.KEYCODE_SPACE, KeyEvent.KEYCODE_K -> { heroi.iniciarPulo(audio); return true }
          KeyEvent.KEYCODE_SHIFT_LEFT, KeyEvent.KEYCODE_SHIFT_RIGHT, KeyEvent.KEYCODE_L -> { heroi.iniciarEsquiva(joyDx, joyDz, audio); return true }
          KeyEvent.KEYCODE_C -> { heroi.iniciarVoadora(audio); return true }
          KeyEvent.KEYCODE_Z, KeyEvent.KEYCODE_J -> { heroi.iniciarSoco(audio); return true }
          KeyEvent.KEYCODE_X, KeyEvent.KEYCODE_U -> { heroi.iniciarPoder(projeteisHeroi, audio); return true }
          KeyEvent.KEYCODE_F, KeyEvent.KEYCODE_V -> { chamarCadillac(); return true }
          KeyEvent.KEYCODE_P, KeyEvent.KEYCODE_ESCAPE -> { tela = "pausado"; return true }
          KeyEvent.KEYCODE_M -> { audio.alternarMudo(); return true }
        }
      }
    }
    return super.onKeyDown(keyCode, event)
  }

  override fun onKeyUp(keyCode: Int, event: KeyEvent): Boolean {
    synchronized(lock) { teclasPressionadas.remove(keyCode) }
    return super.onKeyUp(keyCode, event)
  }

  private fun randRange(a: Float, b: Float) = a + Random.nextFloat() * (b - a)
}
