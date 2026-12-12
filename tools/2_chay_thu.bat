@echo off
cd /d "%~dp0"
echo ===== BUOC 2: CHAY THU - KHONG THAY DOI FILE NAO =====
py compress_all.py --dry-run
echo.
echo Xong. Xem file compress_log.txt va compress_report_dryrun.csv trong thu muc tools.
pause
