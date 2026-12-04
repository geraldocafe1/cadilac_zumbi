package com.cadillaczumbi.arcade

import android.app.Activity
import android.os.Build
import android.os.Bundle
import android.view.View
import android.view.WindowInsets
import android.view.WindowInsetsController
import android.view.WindowManager

class MainActivity : Activity() {
  private lateinit var gameView: CadillacZumbiView

  override fun onCreate(savedInstanceState: Bundle?) {
    super.onCreate(savedInstanceState)
    window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
    gameView = CadillacZumbiView(this)
    setContentView(gameView)
    ativarModoImersivo()
  }

  override fun onWindowFocusChanged(hasFocus: Boolean) {
    super.onWindowFocusChanged(hasFocus)
    if (hasFocus) ativarModoImersivo()
  }

  override fun onResume() {
    super.onResume()
    ativarModoImersivo()
    gameView.retomarLoop()
  }

  override fun onPause() {
    gameView.pausarSeJogando()
    gameView.pausarLoop()
    super.onPause()
  }

  override fun onDestroy() {
    gameView.destruirRecursos()
    super.onDestroy()
  }

  @Suppress("DEPRECATION")
  override fun onBackPressed() {
    if (!gameView.tratarBotaoVoltar()) {
      super.onBackPressed()
    }
  }

  private fun ativarModoImersivo() {
    if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) {
      window.setDecorFitsSystemWindows(false)
      window.insetsController?.let { ctrl ->
        ctrl.hide(WindowInsets.Type.statusBars() or WindowInsets.Type.navigationBars())
        ctrl.systemBarsBehavior = WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE
      }
    } else {
      @Suppress("DEPRECATION")
      window.decorView.systemUiVisibility = (
        View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY
          or View.SYSTEM_UI_FLAG_FULLSCREEN
          or View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
          or View.SYSTEM_UI_FLAG_LAYOUT_STABLE
          or View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION
          or View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN
      )
    }
  }
}
