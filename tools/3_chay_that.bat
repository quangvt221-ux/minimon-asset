@echo off
cd /d "%~dp0"
echo ===== BUOC 3: CHAY THAT - SE NEN FILE TRONG THU MUC Minimon =====
echo Ban goc duoc sao luu vao thu muc canh repo: minimon-asset_backup_original
echo Nhan Ctrl+C de huy, hoac bam phim bat ky de tiep tuc.
pause
py compress_all.py
echo.
echo Xong. Xem file compress_log.txt va compress_report.csv trong thu muc tools.
pause
