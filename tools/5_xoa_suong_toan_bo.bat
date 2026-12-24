@echo off
cd /d "%~dp0"
echo ===== XOA SUONG NEN CHO TOAN BO THU MUC Minimon =====
echo Chi lam sau khi da xem ket qua cua 4_xoa_suong_thu_3_file.bat va thay on.
echo Xu ly TAT CA cac file (khong chi file tren 3 MB). Mat khoang 10-20 phut.
echo Bam phim bat ky de tiep tuc, hoac Ctrl+C de huy.
pause
py compress_all.py --dehaze
echo.
echo Xong. Xem compress_log.txt va compress_report.csv.
pause
