package com.cadillaczumbi.arcade

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertTrue
import org.junit.Test

class GameLogicTest {
  @Test
  fun configuracaoCincoFasesQuatroDificuldadesETresFinais() {
    assertEquals(5, FASES_CONFIG.size)
    assertEquals(4, DIFICULDADES_CONFIG.size)
    assertEquals(3, HEROIS_CONFIG.size)
    assertEquals(3, FINAIS_HEROIS.size)
    assertEquals("capitao", FASES_CONFIG[2].boss.id)
    assertEquals("imperador", FASES_CONFIG[4].boss.id)
    assertTrue("Cada fase deve ter boss mais resistente", FASES_CONFIG[4].boss.hp > FASES_CONFIG[0].boss.hp)
    assertTrue("Pesadelo deve dar mais HP ao boss", ChefaoVilao(0f, 480f, FASES_CONFIG[0].boss, DIFICULDADES_CONFIG[3]).hpMax > ChefaoVilao(0f, 480f, FASES_CONFIG[0].boss, DIFICULDADES_CONFIG[0]).hpMax)
  }

  @Test
  fun habilidadesDiferentesPorHeroi() {
    val audio = ArcadeAudio().apply { mutado = true }

    // Kira dispara 2 raios simultaneos!
    val kira = JogadorHeroi(HEROIS_CONFIG[1])
    val projKira = ArrayList<Projetil>()
    assertTrue(kira.iniciarPoder(projKira, audio))
    assertEquals(2, projKira.size)
    assertEquals("raio", projKira[0].tipo)

    // Brutus dispara 1 meteoro de fogo de dano alto e tem mais HP!
    val brutus = JogadorHeroi(HEROIS_CONFIG[2])
    assertTrue(brutus.hpMax > kira.hpMax)
    val projBrutus = ArrayList<Projetil>()
    assertTrue(brutus.iniciarPoder(projBrutus, audio))
    assertEquals(1, projBrutus.size)
    assertEquals("fogo", projBrutus[0].tipo)
    assertTrue(projBrutus[0].dano > projKira[0].dano)

    // Leo pula, da voadora e esquiva
    val leo = JogadorHeroi(HEROIS_CONFIG[0])
    assertTrue(leo.iniciarPulo(audio))
    leo.update(0.05f, 1f, 0f, 0f, 3000f)
    assertTrue(leo.y > 0f)
    assertTrue(leo.iniciarVoadora(audio))
    assertNotNull(leo.getHitboxAtaque())
  }

  @Test
  fun zumbiEChefaoLevamDanoEMorrem() {
    val zumbi = Zumbi(400f, 480f, "corredor")
    assertTrue(zumbi.levarDano(999, 300f, 250f))
    assertTrue(zumbi.morto)

    val boss = ChefaoVilao(900f, 480f, FASES_CONFIG[0].boss)
    boss.levarDano(boss.hpMax / 2 + 10, 200f, 0f)
    assertTrue(boss.furia)
    assertTrue(boss.levarDano(boss.hpMax, 200f, 0f))
    assertTrue(boss.morto)
  }

  @Test
  fun heroiEntraNoCadillacEMotoqueiroPerdeSangueESoltaBomba() {
    val audio = ArcadeAudio().apply { mutado = true }
    val heroi = JogadorHeroi(HEROIS_CONFIG[0])
    heroi.cadillacCarga = 100f
    assertTrue(heroi.entrarNoCarro(audio, 9f))
    assertTrue(heroi.noCarro)
    assertTrue(heroi.carroTimer > 0f)

    val moto = MotoqueiroVilao(500f, 480f, -1, 1)
    val hpIni = moto.hp
    val bombas = ArrayList<BombaMotoqueiro>()
    moto.bombaCooldown = 0.01f
    val ev = moto.update(0.05f, heroi, bombas, 0f, 1200f)
    assertEquals("soltou_bomba", ev)
    assertEquals(1, bombas.size)

    moto.levarDano(45, 250f, 0f)
    assertTrue("Sangue do motoqueiro deveria diminuir", moto.hp < hpIni)
    assertTrue(moto.levarDano(999, 300f, 200f))
    assertTrue(moto.morto)
  }
}
