@echo off
cd /d "%~dp0"
echo ===== XOA SUONG NEN - THU TREN 3 FILE: Solvi, Fatronu, Eacheft =====
echo Chi xoa lop suong mo nam XA nhan vat. Ban goc duoc sao luu truoc.
echo Bam phim bat ky de tiep tuc, hoac Ctrl+C de huy.
pause
py compress_all.py --dehaze --only Solvi,Fatronu,Eacheft
echo.
echo Xong. Mo 3 file trong thu muc Minimon de xem co dep hon khong.
echo Neu muon quay lai: chep file cung ten tu thu muc minimon-asset_backup_original.
pause
