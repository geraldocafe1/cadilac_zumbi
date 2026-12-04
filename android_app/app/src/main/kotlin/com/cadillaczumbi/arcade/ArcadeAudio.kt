package com.cadillaczumbi.arcade

import android.content.res.AssetManager
import android.media.AudioAttributes
import android.media.AudioFormat
import android.media.AudioTrack
import android.media.MediaPlayer
import java.util.concurrent.Executors
import kotlin.math.PI
import kotlin.math.exp
import kotlin.math.max
import kotlin.math.min
import kotlin.math.sign
import kotlin.math.sin
import kotlin.math.tanh
import kotlin.random.Random

/** Gerenciador de trilhas sonoras MP3 (MediaPlayer em loop) + efeitos arcade sintetizados (AudioTrack). */
class ArcadeAudio(private val assets: AssetManager? = null) {
  private val sampleRate = 22050
  private val executor = Executors.newFixedThreadPool(4)
  private val sons = HashMap<String, ShortArray>()
  private val trilhas = HashMap<String, ShortArray>()
  private val mp3PorTema = mapOf(
    "menu" to "music/menu.mp3",
    "fase" to "music/fase.mp3",
    "boss" to "music/boss.mp3"
  )

  @Volatile var mutado: Boolean = false
  @Volatile private var musicaAtiva = false
  @Volatile private var temaAtual: String? = null
  private var musicaTrack: AudioTrack? = null
  private var mediaPlayer: MediaPlayer? = null
  private val musicaLock = Any()

  init {
    try {
      sons["pulo"] = sweep(0.14, 220.0, 560.0, "square", 0.0, 4.5, 0.34)
      sons["soco"] = sweep(0.09, 260.0, 75.0, "square", 0.35, 7.0, 0.38)
      sons["zumbi_hit"] = sweep(0.12, 180.0, 55.0, "saw", 0.42, 6.5, 0.36)
      sons["zumbi_morte"] = zumbiMorte(0.50)
      sons["boss_morte"] = bossMorte(0.58)
      sons["voadora"] = sweep(0.24, 520.0, 110.0, "saw", 0.28, 3.8, 0.44)
      sons["poder"] = sweep(0.28, 760.0, 190.0, "saw", 0.14, 3.2, 0.42)
      sons["poder_raio"] = sweep(0.24, 1180.0, 320.0, "square", 0.22, 3.8, 0.40)
      sons["poder_fogo"] = sweep(0.36, 360.0, 75.0, "saw", 0.38, 2.8, 0.46)
      sons["explosao"] = explosao(0.38, 0.48, 99)
      sons["desvio"] = sweep(0.13, 420.0, 160.0, "sine", 0.42, 5.0, 0.30)
      sons["dano"] = sweep(0.22, 190.0, 55.0, "saw", 0.25, 4.0, 0.45)
      sons["morte"] = arpejo(doubleArrayOf(320.0, 240.0, 170.0, 110.0), 0.09, "saw", 0.42)
      sons["ponto"] = arpejo(doubleArrayOf(587.33, 880.0), 0.07, "square", 0.34)
      sons["selecionar"] = arpejo(doubleArrayOf(440.0, 659.25), 0.045, "square", 0.34)
      sons["item"] = arpejo(doubleArrayOf(523.25, 659.25, 783.99, 1046.5), 0.055, "square", 0.36)
      sons["tempo_alerta"] = arpejo(doubleArrayOf(880.0, 660.0), 0.06, "square", 0.34)
      sons["boss_alerta"] = arpejo(doubleArrayOf(220.0, 277.18, 220.0, 277.18, 196.0), 0.10, "saw", 0.42)
      sons["cadillac"] = cadillac(0.46)
      sons["vitoria"] = arpejo(doubleArrayOf(523.25, 659.25, 783.99, 1046.5, 1318.5), 0.09, "square", 0.40)
      sons["gameover"] = arpejo(doubleArrayOf(392.0, 349.23, 329.63, 261.63, 196.0), 0.12, "saw", 0.42)

      // Fallback sintetizado caso algum MP3 nao esteja empacotado
      if (assets == null) {
        executor.execute {
          try {
            trilhas["menu"] = gerarTrilhaMenu()
            trilhas["fase"] = gerarTrilhaFase()
            trilhas["boss"] = gerarTrilhaBoss()
          } catch (_: Exception) {
          }
        }
      }
    } catch (_: Exception) {
    }
  }

  fun tocar(nome: String) {
    if (mutado) return
    val pcm = sons[nome] ?: return
    executor.execute {
      try {
        val bytes = pcm.size * 2
        val track =
          AudioTrack.Builder()
            .setAudioAttributes(
              AudioAttributes.Builder()
                .setUsage(AudioAttributes.USAGE_GAME)
                .setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION)
                .build()
            )
            .setAudioFormat(
              AudioFormat.Builder()
                .setEncoding(AudioFormat.ENCODING_PCM_16BIT)
                .setSampleRate(sampleRate)
                .setChannelMask(AudioFormat.CHANNEL_OUT_MONO)
                .build()
            )
            .setBufferSizeInBytes(bytes)
            .setTransferMode(AudioTrack.MODE_STATIC)
            .build()
        track.write(pcm, 0, pcm.size)
        track.play()
        val durMs = (pcm.size * 1000L / sampleRate) + 40L
        Thread.sleep(durMs)
        track.stop()
        track.release()
      } catch (_: Exception) {
      }
    }
  }

  fun tocarMusica(tema: String) {
    if (temaAtual == tema && musicaAtiva && !mutado) return
    temaAtual = tema
    if (mutado) return
    tocarMusicaInterna(tema)
  }

  private fun tocarMusicaInterna(tema: String) {
    synchronized(musicaLock) {
      pararMusicaInterna()
      // 1. Tenta tocar o MP3 real em assets/music/
      val assetPath = mp3PorTema[tema]
      if (assets != null && assetPath != null) {
        try {
          val afd = assets.openFd(assetPath)
          val mp = MediaPlayer()
          mp.setAudioAttributes(
            AudioAttributes.Builder()
              .setUsage(AudioAttributes.USAGE_GAME)
              .setContentType(AudioAttributes.CONTENT_TYPE_MUSIC)
              .build()
          )
          mp.setDataSource(afd.fileDescriptor, afd.startOffset, afd.length)
          afd.close()
          mp.isLooping = true
          val vol = if (tema == "boss") 0.52f else 0.44f
          mp.setVolume(vol, vol)
          mp.prepare()
          mp.start()
          mediaPlayer = mp
          musicaAtiva = true
          return
        } catch (_: Exception) {
          pararMusicaInterna()
        }
      }
      // 2. Fallback para AudioTrack sintetizado
      val pcm = trilhas[tema] ?: return
      try {
        val track =
          AudioTrack.Builder()
            .setAudioAttributes(
              AudioAttributes.Builder()
                .setUsage(AudioAttributes.USAGE_GAME)
                .setContentType(AudioAttributes.CONTENT_TYPE_MUSIC)
                .build()
            )
            .setAudioFormat(
              AudioFormat.Builder()
                .setEncoding(AudioFormat.ENCODING_PCM_16BIT)
                .setSampleRate(sampleRate)
                .setChannelMask(AudioFormat.CHANNEL_OUT_MONO)
                .build()
            )
            .setBufferSizeInBytes(pcm.size * 2)
            .setTransferMode(AudioTrack.MODE_STATIC)
            .build()
        track.write(pcm, 0, pcm.size)
        track.setLoopPoints(0, pcm.size, -1)
        track.play()
        musicaTrack = track
        musicaAtiva = true
      } catch (_: Exception) {
        musicaAtiva = false
      }
    }
  }

  fun pararMusica() {
    synchronized(musicaLock) {
      pararMusicaInterna()
    }
  }

  private fun pararMusicaInterna() {
    musicaAtiva = false
    try {
      mediaPlayer?.stop()
      mediaPlayer?.release()
    } catch (_: Exception) {
    }
    mediaPlayer = null
    try {
      musicaTrack?.stop()
      musicaTrack?.release()
    } catch (_: Exception) {
    }
    musicaTrack = null
  }

  fun retomarMusica() {
    if (!mutado) {
      val t = temaAtual ?: "menu"
      tocarMusicaInterna(t)
    }
  }

  fun alternarMudo(): Boolean {
    mutado = !mutado
    if (mutado) pararMusica()
    else retomarMusica()
    return mutado
  }

  fun liberar() {
    pararMusica()
    try {
      executor.shutdownNow()
    } catch (_: Exception) {
    }
  }

  private fun sweep(
    duracao: Double,
    fIni: Double,
    fFim: Double,
    tipo: String,
    ruido: Double,
    decay: Double,
    volume: Double
  ): ShortArray {
    val n = max(1, (duracao * sampleRate).toInt())
    val out = ShortArray(n)
    val rng = Random(42)
    var fase = 0.0
    val fade = min(100, n / 5)
    for (i in 0 until n) {
      val frac = i.toDouble() / n
      val freq = fIni + (fFim - fIni) * frac
      fase += 2.0 * PI * freq / sampleRate
      var s =
        when (tipo) {
          "sine" -> sin(fase)
          "saw" -> 2.0 * ((fase / (2.0 * PI)) % 1.0) - 1.0
          else -> sign(sin(fase))
        }
      if (ruido > 0.0) {
        s = s * (1.0 - ruido) + (rng.nextDouble() * 2.0 - 1.0) * ruido
      }
      var env = exp(-decay * frac)
      if (fade > 1 && i < fade) env *= i.toDouble() / fade
      if (fade > 1 && i >= n - fade) env *= (n - 1 - i).toDouble() / fade
      val v = (s * env * volume).coerceIn(-1.0, 1.0)
      out[i] = (v * 32767.0).toInt().toShort()
    }
    return out
  }

  private fun arpejo(notas: DoubleArray, durNota: Double, tipo: String, volume: Double): ShortArray {
    val partes = notas.map { f -> sweep(durNota, f, f * 1.01, tipo, 0.0, 3.2, volume) }
    val total = partes.sumOf { it.size }
    val out = ShortArray(total)
    var pos = 0
    for (p in partes) {
      System.arraycopy(p, 0, out, pos, p.size)
      pos += p.size
    }
    return out
  }

  private fun explosao(duracao: Double, volume: Double, seed: Int): ShortArray {
    val n = max(1, (duracao * sampleRate).toInt())
    val out = ShortArray(n)
    val rng = Random(seed)
    var fase = 0.0
    var filtrado = 0.0
    for (i in 0 until n) {
      val frac = i.toDouble() / n
      val r = rng.nextDouble() * 2.0 - 1.0
      filtrado = filtrado * 0.86 + r * 0.14
      val freq = 115.0 - 88.0 * frac
      fase += 2.0 * PI * freq / sampleRate
      val sub = sin(fase)
      val env = exp(-5.0 * frac)
      val v = ((filtrado * 0.85 + sub * 0.65) * env * volume).coerceIn(-1.0, 1.0)
      out[i] = (v * 32767.0).toInt().toShort()
    }
    return out
  }

  private fun zumbiMorte(volume: Double): ShortArray {
    val dur = 0.44
    val n = (dur * sampleRate).toInt()
    val out = ShortArray(n)
    val rng = Random(13)
    var fase = 0.0
    for (i in 0 until n) {
      val t = i.toDouble() / sampleRate
      val frac = i.toDouble() / n
      val freq = max(22.0, 185.0 - 137.0 * frac + 14.0 * sin(2.0 * PI * 22.0 * t))
      fase += 2.0 * PI * freq / sampleRate
      val saw = 2.0 * ((fase / (2.0 * PI)) % 1.0) - 1.0
      val grunhido = 0.65 * saw + 0.35 * sin(fase * 0.5)
      val crunch = (rng.nextDouble() * 2.0 - 1.0) * exp(-16.0 * frac)
      val env = min(1.0, t / 0.025) * exp(-3.4 * frac)
      val v = ((grunhido * 0.72 + crunch * 0.42) * env * volume).coerceIn(-1.0, 1.0)
      out[i] = (v * 32767.0).toInt().toShort()
    }
    return out
  }

  private fun bossMorte(volume: Double): ShortArray {
    val dur = 1.40
    val n = (dur * sampleRate).toInt()
    val mix = DoubleArray(n)
    var fase = 0.0
    for (i in 0 until n) {
      val t = i.toDouble() / sampleRate
      val frac = i.toDouble() / n
      val freq = max(20.0, 240.0 - 205.0 * frac + 18.0 * sin(2.0 * PI * 16.0 * t))
      fase += 2.0 * PI * freq / sampleRate
      val saw = 2.0 * ((fase / (2.0 * PI)) % 1.0) - 1.0
      mix[i] += 0.55 * tanh(2.4 * saw) * exp(-2.1 * frac)
    }
    val inicios = doubleArrayOf(0.05, 0.42, 0.80)
    for (k in inicios.indices) {
      val expPcm = explosao(if (k < 2) 0.45 else 0.58, 1.0, 200 + k)
      val i0 = (inicios[k] * sampleRate).toInt()
      for (j in expPcm.indices) {
        val pos = i0 + j
        if (pos < n) mix[pos] += 0.65 * (expPcm[j] / 32767.0)
      }
    }
    val out = ShortArray(n)
    for (i in 0 until n) {
      out[i] = ((mix[i] * volume).coerceIn(-1.0, 1.0) * 32767.0).toInt().toShort()
    }
    return out
  }

  private fun cadillac(volume: Double): ShortArray {
    val dur = 0.65
    val n = (dur * sampleRate).toInt()
    val out = ShortArray(n)
    var fase = 0.0
    for (i in 0 until n) {
      val t = i.toDouble() / sampleRate
      val frac = i.toDouble() / n
      val fMotor = 54.0 + 82.0 * frac
      fase += 2.0 * PI * fMotor / sampleRate
      val saw = 2.0 * ((fase / (2.0 * PI)) % 1.0) - 1.0
      val motor = 0.55 * saw + 0.35 * sin(fase * 2.0)
      var buzina = 0.0
      if ((t in 0.10..0.22) || (t in 0.28..0.44)) {
        buzina = 0.45 * (sin(2.0 * PI * 440.0 * t) + sin(2.0 * PI * 554.0 * t))
      }
      val env = min(1.0, t / 0.05) * min(1.0, (dur - t) / 0.10)
      val v = ((motor * 0.6 + buzina * 0.5) * env * volume).coerceIn(-1.0, 1.0)
      out[i] = (v * 32767.0).toInt().toShort()
    }
    return out
  }

  private fun sintetizarTrilha(
    bpm: Double,
    baixo: DoubleArray,
    lead: DoubleArray,
    bateriaIntensa: Boolean,
    volume: Double
  ): ShortArray {
    val step = 60.0 / bpm / 2.0
    val nStep = (step * sampleRate).toInt()
    val total = nStep * baixo.size
    val out = ShortArray(total)
    val rng = Random(bpm.toInt())

    for (s in baixo.indices) {
      val fb = baixo[s]
      val fl = lead[s]
      val baseIdx = s * nStep
      var faseKick = 0.0
      for (i in 0 until nStep) {
        val t = i.toDouble() / sampleRate
        val frac = i.toDouble() / nStep
        var sample = 0.0
        if (fb > 0.0) {
          val saw = 2.0 * ((fb * t) % 1.0) - 1.0
          val sub = sin(2.0 * PI * fb * 0.5 * t)
          sample += (0.34 * saw + 0.15 * sub) * exp(-5.0 * frac)
        }
        if (fl > 0.0) {
          val sq = sign(sin(2.0 * PI * fl * t))
          val harm = 0.22 * sin(2.0 * PI * fl * 2.0 * t)
          sample += 0.18 * (sq + harm) * exp(-3.8 * frac)
        }
        when (s % 4) {
          0 -> {
            val fk = 130.0 - 94.0 * frac
            faseKick += 2.0 * PI * fk / sampleRate
            sample += (if (bateriaIntensa) 0.42 else 0.28) * sin(faseKick) * exp(-14.0 * frac)
          }
          2 -> {
            sample += (if (bateriaIntensa) 0.22 else 0.13) * (rng.nextDouble() * 2.0 - 1.0) * exp(-13.0 * frac)
          }
          else -> {
            sample += (if (bateriaIntensa) 0.08 else 0.04) * (rng.nextDouble() * 2.0 - 1.0) * exp(-25.0 * frac)
          }
        }
        out[baseIdx + i] = ((sample * volume).coerceIn(-1.0, 1.0) * 32767.0).toInt().toShort()
      }
    }
    return out
  }

  private fun gerarTrilhaMenu(): ShortArray {
    val baixo = doubleArrayOf(
      73.42, 0.0, 73.42, 87.31, 98.0, 0.0, 110.0, 98.0,
      65.41, 0.0, 65.41, 73.42, 82.41, 0.0, 98.0, 82.41
    )
    val lead = doubleArrayOf(
      293.66, 0.0, 349.23, 440.0, 392.0, 0.0, 349.23, 329.63,
      261.63, 0.0, 329.63, 392.0, 440.0, 0.0, 392.0, 0.0
    )
    return sintetizarTrilha(116.0, baixo, lead, bateriaIntensa = false, volume = 0.20)
  }

  private fun gerarTrilhaFase(): ShortArray {
    val baixo = doubleArrayOf(
      82.41, 82.41, 98.0, 82.41, 110.0, 82.41, 123.47, 110.0,
      82.41, 82.41, 98.0, 82.41, 130.81, 123.47, 110.0, 98.0,
      65.41, 65.41, 82.41, 65.41, 98.0, 82.41, 73.42, 65.41,
      73.42, 73.42, 82.41, 98.0, 110.0, 98.0, 82.41, 73.42
    )
    val lead = doubleArrayOf(
      329.63, 0.0, 392.0, 329.63, 440.0, 0.0, 493.88, 440.0,
      392.0, 0.0, 329.63, 293.66, 329.63, 392.0, 440.0, 0.0,
      261.63, 0.0, 329.63, 392.0, 440.0, 0.0, 392.0, 329.63,
      293.66, 329.63, 392.0, 440.0, 493.88, 440.0, 392.0, 0.0
    )
    return sintetizarTrilha(136.0, baixo, lead, bateriaIntensa = true, volume = 0.22)
  }

  private fun gerarTrilhaBoss(): ShortArray {
    val baixo = doubleArrayOf(
      73.42, 73.42, 77.78, 73.42, 87.31, 73.42, 98.0, 87.31,
      73.42, 73.42, 110.0, 103.83, 98.0, 87.31, 77.78, 73.42,
      65.41, 65.41, 73.42, 65.41, 87.31, 82.41, 77.78, 73.42,
      73.42, 87.31, 98.0, 110.0, 116.54, 110.0, 98.0, 87.31
    )
    val lead = doubleArrayOf(
      293.66, 311.13, 293.66, 0.0, 349.23, 0.0, 440.0, 415.30,
      392.0, 0.0, 349.23, 311.13, 293.66, 0.0, 261.63, 293.66,
      349.23, 392.0, 440.0, 0.0, 466.16, 440.0, 392.0, 349.23,
      440.0, 0.0, 466.16, 523.25, 587.33, 0.0, 440.0, 0.0
    )
    return sintetizarTrilha(154.0, baixo, lead, bateriaIntensa = true, volume = 0.24)
  }
}
