package com.cadillaczumbi.arcade

import android.content.res.AssetManager
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Matrix
import android.graphics.Paint
import android.graphics.PorterDuff
import android.graphics.PorterDuffColorFilter

data class HeroiSprites(
  val runDir: List<Bitmap>,
  val runEsq: List<Bitmap>,
  val posesDir: Map<String, Bitmap>,
  val posesEsq: Map<String, Bitmap>,
  val retrato: Bitmap
)

/** Carrega, redimensiona, espelha e prepara hit-flash para todos os 3 herois, zumbis, bosses e fundos. */
class SpriteBank(assets: AssetManager) {
  val herois = HashMap<String, HeroiSprites>()

  val zumbisDir = HashMap<String, Bitmap>()
  val zumbisEsq = HashMap<String, Bitmap>()
  val zumbisFlashDir = HashMap<String, Bitmap>()
  val zumbisFlashEsq = HashMap<String, Bitmap>()

  val bossesDir = HashMap<String, Bitmap>()
  val bossesEsq = HashMap<String, Bitmap>()
  val bossesFlashDir = HashMap<String, Bitmap>()
  val bossesFlashEsq = HashMap<String, Bitmap>()

  val fundos = HashMap<Int, Bitmap>()
  val fundosFlip = HashMap<Int, Bitmap>()
  val cadillac: Bitmap
  val cadillacEsq: Bitmap
  val motoqueiroDir: Bitmap
  val motoqueiroEsq: Bitmap
  val motoqueiroFlashDir: Bitmap
  val motoqueiroFlashEsq: Bitmap

  init {
    carregarLeo(assets)
    carregarHeroiNovo(assets, "kira", "kira", 108)
    carregarHeroiNovo(assets, "brutus", "brutus", 124)

    val zSpecs = listOf(
      Triple("andarilho", "sprites/zumbi_andarilho.png", 106),
      Triple("corredor", "sprites/zumbi_corredor.png", 102),
      Triple("cuspidor", "sprites/zumbi_cuspidor.png", 108)
    )
    for ((tipo, path, alt) in zSpecs) {
      val d = loadScaled(assets, path, alt)
      val e = flipH(d)
      zumbisDir[tipo] = d; zumbisEsq[tipo] = e
      zumbisFlashDir[tipo] = whiteFlash(d); zumbisFlashEsq[tipo] = whiteFlash(e)
    }

    for (cfg in FASES_CONFIG) {
      val b = cfg.boss
      val d = loadScaled(assets, b.spriteAsset, b.altura)
      val e = flipH(d)
      bossesDir[b.id] = d; bossesEsq[b.id] = e
      bossesFlashDir[b.id] = whiteFlash(d); bossesFlashEsq[b.id] = whiteFlash(e)

      val bg = loadExact(assets, cfg.fundoAsset, VIRTUAL_W, VIRTUAL_H)
      fundos[cfg.numero] = bg
      fundosFlip[cfg.numero] = flipH(bg)
    }

    cadillac = loadScaled(assets, "sprites/cadillac_turbo.png", 124)
    cadillacEsq = flipH(cadillac)

    motoqueiroDir = loadScaled(assets, "sprites/motoqueiro_vilao.png", 120)
    motoqueiroEsq = flipH(motoqueiroDir)
    motoqueiroFlashDir = whiteFlash(motoqueiroDir)
    motoqueiroFlashEsq = whiteFlash(motoqueiroEsq)
  }

  private fun extrairRetrato(bmp: Bitmap): Bitmap {
    val rx = (bmp.width * 0.24f).toInt().coerceIn(0, bmp.width - 1)
    val rw = (bmp.width - rx).coerceAtLeast(1)
    val rh = (bmp.height * 0.54f).toInt().coerceIn(1, bmp.height)
    return Bitmap.createScaledBitmap(Bitmap.createBitmap(bmp, rx, 0, rw, rh), 52, 52, true)
  }

  private fun carregarLeo(assets: AssetManager) {
    val runDir = ArrayList<Bitmap>()
    val runEsq = ArrayList<Bitmap>()
    for (i in 0..2) {
      val bmp = loadScaled(assets, "sprites/heroi_run_$i.png", 112)
      runDir.add(bmp); runEsq.add(flipH(bmp))
    }
    val posesDir = HashMap<String, Bitmap>()
    val posesEsq = HashMap<String, Bitmap>()
    for ((nome, path, alt) in listOf(
      Triple("abaixar", "sprites/heroi_abaixar.png", 88),
      Triple("chute", "sprites/heroi_chute.png", 116),
      Triple("poder", "sprites/heroi_poder.png", 112)
    )) {
      val bmp = loadScaled(assets, path, alt)
      posesDir[nome] = bmp; posesEsq[nome] = flipH(bmp)
    }
    herois["leo"] = HeroiSprites(runDir, runEsq, posesDir, posesEsq, extrairRetrato(runDir[0]))
  }

  private fun carregarHeroiNovo(assets: AssetManager, id: String, prefixo: String, altBase: Int) {
    val run = loadScaled(assets, "sprites/${prefixo}_run.png", altBase)
    val chute = loadScaled(assets, "sprites/${prefixo}_chute.png", (altBase * 1.04f).toInt())
    val poder = loadScaled(assets, "sprites/${prefixo}_poder.png", (altBase * 1.02f).toInt())
    val abaixar = Bitmap.createScaledBitmap(run, (run.width * 1.06f).toInt().coerceAtLeast(1), (run.height * 0.78f).toInt().coerceAtLeast(1), true)
    val run1 = rotateBmp(run, -4f)
    val run2 = rotateBmp(run, 4f)

    val runDir = listOf(run, run1, run2)
    val runEsq = runDir.map { flipH(it) }
    val posesDir = mapOf("abaixar" to abaixar, "chute" to chute, "poder" to poder)
    val posesEsq = posesDir.mapValues { flipH(it.value) }
    herois[id] = HeroiSprites(runDir, runEsq, posesDir, posesEsq, extrairRetrato(run))
  }

  private fun loadScaled(assets: AssetManager, path: String, altAlvo: Int): Bitmap {
    return try {
      assets.open(path).use { stream ->
        val raw = BitmapFactory.decodeStream(stream)
        val w = ((raw.width.toFloat() * altAlvo) / raw.height).toInt().coerceAtLeast(1)
        val out = Bitmap.createScaledBitmap(raw, w, altAlvo, true)
        if (out != raw) raw.recycle()
        out
      }
    } catch (_: Exception) {
      Bitmap.createBitmap(altAlvo / 2, altAlvo, Bitmap.Config.ARGB_8888).apply { eraseColor(Color.MAGENTA) }
    }
  }

  private fun loadExact(assets: AssetManager, path: String, w: Int, h: Int): Bitmap {
    return try {
      assets.open(path).use { stream ->
        val raw = BitmapFactory.decodeStream(stream)
        val out = Bitmap.createScaledBitmap(raw, w, h, true)
        if (out != raw) raw.recycle()
        out
      }
    } catch (_: Exception) {
      Bitmap.createBitmap(w, h, Bitmap.Config.ARGB_8888).apply { eraseColor(Color.DKGRAY) }
    }
  }

  private fun flipH(src: Bitmap): Bitmap {
    val m = Matrix().apply { preScale(-1f, 1f) }
    return Bitmap.createBitmap(src, 0, 0, src.width, src.height, m, true)
  }

  private fun rotateBmp(src: Bitmap, deg: Float): Bitmap {
    val m = Matrix().apply { postRotate(deg) }
    return Bitmap.createBitmap(src, 0, 0, src.width, src.height, m, true)
  }

  private fun whiteFlash(src: Bitmap): Bitmap {
    val out = Bitmap.createBitmap(src.width, src.height, Bitmap.Config.ARGB_8888)
    val c = Canvas(out)
    val p = Paint(Paint.ANTI_ALIAS_FLAG)
    p.colorFilter = PorterDuffColorFilter(Color.WHITE, PorterDuff.Mode.SRC_ATOP)
    c.drawBitmap(src, 0f, 0f, p)
    return out
  }
}
