@echo off
title Scan Makanan Kalori - Backend Python
cd /d %~dp0
echo ==========================================
echo  Scan Makanan Kalori - Backend Python
echo ==========================================
echo.
where py >nul 2>nul
if %errorlevel%==0 (set PY=py) else (set PY=python)
%PY% --version >nul 2>nul
if not %errorlevel%==0 (
  echo Python belum terpasang atau belum masuk PATH.
  echo Pasang Python dari python.org, centang Add python.exe to PATH, lalu klik file ini lagi.
  pause
  exit /b 1
)
%PY% -c "import flask" >nul 2>nul
if not %errorlevel%==0 (
  echo Flask belum terpasang, memasang dari requirements.txt...
  echo Langkah ini butuh internet, hanya sekali saja.
  %PY% -m pip install -r requirements.txt
  if not %errorlevel%==0 (
    echo Pemasangan Flask gagal. Periksa internet, lalu klik file ini lagi.
    pause
    exit /b 1
  )
)
echo Backend berjalan. Browser akan terbuka otomatis.
echo Jendela ini jangan ditutup selama demo. Tekan Ctrl+C untuk berhenti.
echo.
start "" /min cmd /c "timeout /t 3 >nul & start http://127.0.0.1:5000"
%PY% app.py
pause
