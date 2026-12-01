@echo off
chcp 65001 > nul
title OptiRoute AI - Lojistik Rota Optimizasyonu Sunucusu
cls

:: Calisma dizinini bat dosyasinin bulundugu klasore sabitle
cd /d "%~dp0"

echo ======================================================================
echo   OptiRoute AI - OSTİM Teknik Lojistik & Harvard CS50 AI
echo ======================================================================
echo.
echo Proje Klasoru: %CD%
echo Sunucu Hazirlaniyor...
echo.

:: Python yorumlayicisini bul
set "PYTHON_EXE="

if exist "C:\Users\LENOVO\AppData\Local\Python\bin\python.exe" (
    set "PYTHON_EXE=C:\Users\LENOVO\AppData\Local\Python\bin\python.exe"
) else (
    where python >nul 2>nul
    if %errorlevel% equ 0 (
        set "PYTHON_EXE=python"
    ) else (
        where py >nul 2>nul
        if %errorlevel% equ 0 (
            set "PYTHON_EXE=py"
        )
    )
)

if "%PYTHON_EXE%"=="" (
    echo [HATA] Python bulunamadi! Lutfen Python'un yuklu oldugundan emin olun.
    echo.
    pause
    exit /b 1
)

echo Secilen Python: %PYTHON_EXE%
echo.
echo Tarayici 2 saniye icinde acilacak: http://127.0.0.1:5000
echo Sunucuyu durdurmak icin bu siyah pencereyi kapatabilirsiniz.
echo.

:: 2 saniye bekleyip tarayiciyi ac
start "" http://127.0.0.1:5000

:: Python sunucusunu calistir
"%PYTHON_EXE%" app.py

if %errorlevel% neq 0 (
    echo.
    echo [HATA] Sunucu bir hata ile kapandi! Kod: %errorlevel%
    echo.
    pause
)
