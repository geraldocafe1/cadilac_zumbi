<div align="center">

<img src="android_app/app/src/main/res/mipmap-xxxhdpi/ic_launcher_round.png" width="110" alt="Ícone Cadillac Zumbi" />

# 🚗🧟 CADILLAC ZUMBI — Arcade Apocalipse

**Beat 'em up 2.5D estilo *Cadillacs & Dinossauros* com 3 Heróis, Cadillac Dirigível, Vilões Motoqueiros, 3 Chefões, Trilha Arcade CPS-1, Modo 2P Co-op no PC e App Android Nativo!**

[![Python](https://img.shields.io/badge/PC-Python%203.11%2B%20%7C%20Pygame--CE-3776AB?style=for-the-badge&logo=python&logoColor=white)](#como-jogar-no-pc)
[![Android](https://img.shields.io/badge/Android-Kotlin%20%7C%2060%20FPS%20Nativo-3DDC84?style=for-the-badge&logo=android&logoColor=black)](#download-do-apk-android)
[![Co-op](https://img.shields.io/badge/Modo-1P%20%26%202P%20Co--op%20Local-FF8C24?style=for-the-badge)](#-controles)
[![APK](https://img.shields.io/badge/Baixar-CadillacZumbi.apk%20(15.8%20MB)-E53935?style=for-the-badge&logo=android&logoColor=white)](https://github.com/geraldocafe1/cadilac_zumbi/raw/main/CadillacZumbi.apk)

<br/>

<img src="docs/screenshots/01_menu.png" alt="Tela Inicial Cadillac Zumbi" width="100%" />

</div>

---

## 📱 Download do APK Android

Quer jogar direto no seu celular Android em **tela cheia (paisagem) com controles multi-touch** e trilha sonora completa?

<div align="center">

### 👉 [**BAIXAR CADILLACZUMBI.APK (Android 7.0+)**](https://github.com/geraldocafe1/cadilac_zumbi/raw/main/CadillacZumbi.apk)

*(Ou abra o arquivo [`CadillacZumbi.apk`](./CadillacZumbi.apk) direto na raiz do repositório)*

</div>

> **Como instalar no celular:**
> 1. Baixe o arquivo `CadillacZumbi.apk` no seu Android e toque para instalar (permitindo *Fontes desconhecidas*).
> 2. Caso apareça o aviso do Google Play Protect (*"O Play Protect nunca viu um app desse desenvolvedor"*), toque em **Mais detalhes ⌄** → **Instalar assim mesmo**.
> 3. Também é possível instalar via cabo USB com ADB:
>    ```powershell
>    adb install -r CadillacZumbi.apk
>    ```

---

## 🎮 Galeria de Gameplay

<table>
  <tr>
    <td width="50%" align="center">
      <img src="docs/screenshots/03_cadillac_motoqueiro.png" alt="Cadillac Dirigível e Motoqueiro Bomba" />
      <br/><sub><b>🚗 Cadillac Dirigível & Motoqueiro Zumbi</b> — Entre no conversível e atropele a horda!</sub>
    </td>
    <td width="50%" align="center">
      <img src="docs/screenshots/02_selecao_herois.png" alt="Seleção de Heróis 2P Co-op" />
      <br/><sub><b>🥊 Seleção de 3 Heróis (1P e 2P Co-op)</b> — Atributos e poderes exclusivos</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="docs/screenshots/04_coop_2p_poderes.png" alt="Modo 2 Jogadores Co-op com Poderes" />
      <br/><sub><b>⚡🔥 2 Jogadores Co-op no PC</b> — Kira (Raio Duplo) + Brutus (Meteoro de Fogo)</sub>
    </td>
    <td width="50%" align="center">
      <img src="docs/screenshots/05_fase2_chefao.png" alt="Fase 2 Rodovia Tóxica contra Carniceiro Blindado" />
      <br/><sub><b>☢️ Fase 2 — Rodovia Tóxica</b> — Voadora contra o Carniceiro Blindado</sub>
    </td>
  </tr>
  <tr>
    <td colspan="2" align="center">
      <img src="docs/screenshots/06_fase3_boss_final.png" alt="Fase 3 Fortaleza do Apocalipse contra Lorde Zumbi Ciborgue" width="85%" />
      <br/><sub><b>🔥 Fase 3 — Fortaleza do Apocalipse</b> — Confronto final contra o Lorde Zumbi Ciborgue</sub>
    </td>
  </tr>
</table>

---

## 🦸 Escolha Seu Herói (3 Personagens com Habilidades Únicas)

| Visual | Herói | Estilo | HP | Poder Especial | Destaque |
| :---: | :--- | :--- | :---: | :--- | :--- |
| <img src="imagens/corredor_acoes.png" width="125" alt="Leo" /> | **LEO** | *O Equilibrado* | `100` | **Onda Azul** | Equilíbrio perfeito, recarga rápida de energia e explosão energética |
| <img src="imagens/kira_poder.png" width="88" alt="Kira" /> | **KIRA** | *A Relâmpago* | `85` | **Raio Duplo** | Altíssima velocidade, pulo acrobático, esquiva veloz e **2 lâminas elétricas em leque** |
| <img src="imagens/brutus_poder.png" width="105" alt="Brutus" /> | **BRUTUS** | *O Tanque* | `145` | **Meteoro de Fogo** | -15% de dano recebido, golpes esmagadores e **bola de fogo gigante** de alto impacto |

---

## 🔥 Destaques & Mecânicas Arcade

- **🛣️ Combate 2.5D estilo Fliperama**: corra pela rua e suba/desça faixas para **desviar** de obstáculos, poças ácidas, tiros e investidas, com ordenação de profundidade real.
- **🚗 Cadillac Dirigível**: ao encher a barra **CADILLAC**, seu personagem **entra no banco do motorista** e você dirige o conversível pela rua atropelando zumbis, barris e batendo nos motoqueiros e chefões (com salto de rampa e *Boost Nitro*!).
- **🏍️ Vilões Motoqueiros com Bombas**: motoqueiros punk zumbis cruzam a avenida jogando bombas acesas com alerta no chão — conforme você bate na moto, a **barra de sangue** desce até o veículo soltar fumaça e explodir!
- **⏱️ Correndo Contra o Tempo**: cronômetro arcade regressivo com alerta nos segundos finais, zonas de emboscada com seta **`GO! >>>`** e barris quebráveis que derrubam **Frango (+HP)**, **Relógio (+15s)**, **Célula (+Poder)** e **Turbo (+Cadillac)**.
- **👥 Modo 2 Jogadores Co-op Local (PC)**: jogue em dupla no mesmo teclado com HUD independente para **P1** e **P2**, tags sobre a cabeça e chefões mais resistentes!

---

## 🗺️ Fases & Vilões Chefões

<table>
  <tr>
    <th width="33%">Fase 1 — Avenida em Ruínas</th>
    <th width="33%">Fase 2 — Rodovia Tóxica</th>
    <th width="33%">Fase 3 — Fortaleza do Apocalipse</th>
  </tr>
  <tr>
    <td align="center">
      <img src="imagens/boss_necro.png" height="145" alt="Dr. Necro-Tóxico" /><br/>
      <b>Dr. Necro-Tóxico</b><br/>
      <sub>Lança frascos ácidos, faz investida mutante e chama reforços</sub>
    </td>
    <td align="center">
      <img src="imagens/boss_carniceiro.png" height="145" alt="Carniceiro Blindado" /><br/>
      <b>Carniceiro Blindado</b><br/>
      <sub>Salto esmagador com onda de choque (pule!) e carga furiosa</sub>
    </td>
    <td align="center">
      <img src="imagens/boss_ciborgue.png" height="145" alt="Lorde Zumbi Ciborgue" /><br/>
      <b>Lorde Zumbi Ciborgue</b><br/>
      <sub>Rajada tripla de plasma negro, salto ciborgue e investida relâmpago</sub>
    </td>
  </tr>
</table>

---

## 🎵 Trilha Sonora Arcade (Estilo Capcom CPS-1)

O jogo conta com **3 faixas musicais completas em MP3** integradas no PC e no Android + efeitos sonoros sintetizados de golpes, voadora, motor V8, bombas e morte dramática de zumbis e chefões:

| Cena | Faixa | Clima |
| :--- | :--- | :--- |
| **Menu & Seleção de Heróis** | `Select Your Weapon.mp3` | Groove arcade anos 90 com slap bass (115 BPM) |
| **Fases 1, 2 e 3 (Ruas)** | `Nightmare on Main St.mp3` | Rock/Funk Metal CPS-1 acelerado (135 BPM) |
| **Luta contra Chefões** | `Mutant Zombie Boss.mp3` | Thrash Metal + órgão de terror em alta adrenalina (155 BPM) |

---

## 🕹️ Controles

### 💻 PC — Modo 1 Jogador (Solo)
| Ação | Tecla |
| :--- | :--- |
| Mover / Mudar de faixa (Desviar) | `W A S D` ou `Setas ↑ ↓ ← →` |
| Pular (ou salto de rampa no Cadillac) | `Espaço` ou `K` |
| Esquiva Rápida (ou sair do Cadillac) | `Shift` ou `L` |
| Soco / Combo 3 golpes / Quebrar barris | `Z` ou `J` |
| **Avuadora / Voadora** | `C` *(ou `Z` no ar)* |
| **Soltar Poder Especial** | `X` ou `U` |
| **Entrar no Cadillac Turbo / Boost** | `F` ou `V` |
| Pausa / Mudo / Tela Cheia | `P` ou `ESC` / `M` / `F11` |

### 👥 PC — Modo 2 Jogadores Co-op Local
| Ação | Jogador 1 (P1 — Amarelo) | Jogador 2 (P2 — Ciano) |
| :--- | :--- | :--- |
| Mover & Desviar | `W A S D` | `Setas ↑ ↓ ← →` |
| Pular | `Espaço` | `Enter` ou `Num 0` |
| Esquiva / Sair do carro | `Shift Esq.` | `Shift Dir.` ou `Num .` |
| Soco / Combo | `F` | `J` ou `Num 1` |
| **Avuadora / Voadora** | `G` | `K` ou `Num 2` |
| **Poder do Herói** | `H` | `L` ou `Num 3` |
| **Cadillac Turbo** | `R` | `U` ou `Num 5` |

### 📱 Android — Controles Multi-Touch
- **Lado esquerdo**: Joystick analógico virtual 360° para correr, mudar de faixa e dirigir o Cadillac.
- **Lado direito**: Botões dedicados **`VOADORA`**, **`SOCO`**, **`PULAR`**, **`PODER`**, **`DESVIO`** e **`TURBO`**.
- **Topo direito**: Botões rápidos de **Pausa (`||`)** e **Som (`SOM` / `OFF`)**.

---

## 🚀 Como Jogar no PC

### Opção 1 — Atalho rápido (Windows)
Dê um duplo clique em [`iniciar_jogo.bat`](./iniciar_jogo.bat).

### Opção 2 — Terminal
```powershell
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt
.\.venv\Scripts\python main.py
```

### Recompilar o APK Android (Opcional)
Requer JDK 17 e Android SDK instalados:
```powershell
.\compilar_android.bat
```

---

## 📁 Estrutura do Projeto

```text
cadilac_zumbi/
├── main.py                  # Loop principal PC, menus, seleção de heróis, 1P/2P Co-op e HUD
├── jogo.py                  # Motor 2.5D, 3 heróis, Cadillac dirigível, motoqueiros, bombas e chefões
├── sons_arcade.py           # Trilha sonora MP3 + efeitos sonoros arcade sintetizados
├── iniciar_jogo.bat         # Atalho rápido para iniciar no Windows
├── compilar_android.bat     # Script para recompilar o APK Android
├── CadillacZumbi.apk        # APK Android pronto para instalar (com músicas e sprites)
├── imagens/                 # Sprites HD e cenários das 3 fases
├── sons/                    # Trilhas MP3 e efeitos WAV
├── fontes/                  # Fonte do HUD
├── docs/screenshots/        # Capturas de tela do README
└── android_app/             # Projeto Android completo em Kotlin (Gradle + SurfaceView 60 FPS)
```

---

<div align="center">
  Feito com paixão pelos clássicos de fliperama dos anos 90 🕹️🔥
</div>
