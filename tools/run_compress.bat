@echo off
rem Chay thu truoc, hoi xac nhan roi moi chay that. Khong dung ky tu co dau de tranh loi cmd.
cd /d "%~dp0"

rem --- tim Python that (uu tien lenh "py", tranh loi tat Microsoft Store) ---
set PY=
py -3 --version >nul 2>nul && set PY=py -3
if not defined PY (
  python --version >nul 2>nul && set PY=python
)
if not defined PY (
  echo.
  echo ==============================================================
  echo  KHONG TIM THAY PYTHON TREN MAY NAY.
  echo  1. Vao https://www.python.org/downloads/ va tai Python 3.12
  echo  2. Khi cai, TICH vao o "Add python.exe to PATH" roi bam Install Now
  echo  3. Dong cua so nay, mo lai run_compress.bat
  echo  (Chi tiet xem HUONG_DAN_NEN_ANH.txt)
  echo ==============================================================
  echo.
  pause
  exit /b 1
)
echo Dang dung: %PY%
%PY% --version

%PY% -c "import PIL, numpy, scipy" 2>nul
if errorlevel 1 (
  echo Thieu thu vien, dang cai pillow numpy scipy ...
  %PY% -m pip install pillow numpy scipy
  %PY% -c "import PIL, numpy, scipy" 2>nul
  if errorlevel 1 (
    echo Cai thu vien that bai. Kiem tra ket noi mang roi chay lai.
    pause
    exit /b 1
  )
)
echo.
echo ===== BUOC 1: CHAY THU (khong thay doi file nao) =====
%PY% compress_all.py --dry-run
echo.
echo Ket qua chay thu cung nam trong file compress_report_dryrun.csv (mo bang Excel).
echo Ban goc se duoc sao luu vao thu muc canh repo: minimon-asset_backup_original
echo.
set /p OK=Go Y roi nhan Enter de CHAY THAT (nhan Enter trong de thoat): 
if /i "%OK%"=="Y" (
  echo.
  echo ===== BUOC 2: CHAY THAT =====
  %PY% compress_all.py
)
echo.
pause
