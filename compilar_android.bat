@echo off
cd /d "%~dp0android_app"
set "ANDROID_HOME=%LOCALAPPDATA%\Android\Sdk"
if not defined JAVA_HOME (
    for /d %%D in ("C:\Program Files\Eclipse Adoptium\jdk-17*") do set "JAVA_HOME=%%D"
)
call gradlew.bat assembleDebug
if %errorlevel% equ 0 (
    echo.
    echo ============================================
    echo APK GERADO COM SUCESSO!
    echo Arquivo: android_app\app\build\outputs\apk\debug\app-debug.apk
    echo ============================================
)
pause

