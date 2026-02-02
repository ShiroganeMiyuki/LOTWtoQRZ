@echo off
chcp 65001 >nul
echo QRZ/LOTW同步工具
echo.

if exist "qrz_config.json" (
    pythonw qrz_lotw_sync.pyw
) else (
    echo 首次运行，请先配置参数...
    python qrz_lotw_sync.pyw
)


exit