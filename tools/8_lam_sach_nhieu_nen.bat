@echo off
cd /d "%~dp0"
echo ===== LAM SACH NHIEU NEN CHO CAC SHEET BI DANH DAU =====
echo Ban goc duoc sao luu truoc vao thu muc canh repo: minimon-asset_backup_original
echo Nen thu truoc: py haze_tool.py --clean --dry-run --only Solvi,Eacheft
echo Bam phim bat ky de tiep tuc, hoac Ctrl+C de huy.
pause
py haze_tool.py --clean
echo.
echo Xong. Xem anh truoc/sau trong thu muc haze_preview.
pause
