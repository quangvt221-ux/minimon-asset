@echo off
cd /d "%~dp0"
echo ===== KIEM TRA TOAN BO SPRITESHEET (khong thay doi file nao) =====
py audit_sheets.py
echo.
echo Xong. Mo file audit_report.csv bang Excel va xem thu muc audit_preview.
echo Khung do = frame bi cat/mang vun; khung vang = frame lech khoi duong chuyen dong cua hang.
pause
