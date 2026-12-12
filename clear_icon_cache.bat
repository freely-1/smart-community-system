@echo off
chcp 65001 >nul
echo.
echo ========================================
echo    Windows图标缓存清理工具
echo ========================================
echo.
echo 正在清理图标缓存，请稍候...
echo.

REM 以管理员权限运行
NET SESSION >nul 2>&1
if %errorLevel% neq 0 (
    echo 请求管理员权限...
    echo Set UAC = CreateObject^("Shell.Application"^) > "%temp%\getadmin.vbs"
    echo UAC.ShellExecute "%~s0", "", "", "runas", 1 >> "%temp%\getadmin.vbs"
    "%temp%\getadmin.vbs"
    del "%temp%\getadmin.vbs"
    exit /B
)

echo [1/4] 停止 Explorer 进程...
taskkill /f /im explorer.exe >nul 2>&1
timeout /t 2 /nobreak >nul

echo [2/4] 删除图标缓存文件...
del /f /q "%localappdata%\IconCache.db" >nul 2>&1
del /f /q "%localappdata%\Microsoft\Windows\Explorer\iconcache*.db" >nul 2>&1
del /f /q "%localappdata%\Microsoft\Windows\Explorer\thumbcache*.db" >nul 2>&1

echo [3/4] 清理注册表图标缓存...
reg delete "HKCU\Software\Microsoft\Windows\CurrentVersion\Explorer\ShellIconOverlayIdentifiers" /f >nul 2>&1
reg delete "HKCU\Control Panel\Desktop\WindowMetrics" /v "Shell Icon BPP" /f >nul 2>&1
reg delete "HKCU\Control Panel\Desktop\WindowMetrics" /v "Shell Icon Size" /f >nul 2>&1

echo [4/4] 重启 Explorer...
start explorer.exe >nul 2>&1
timeout /t 3 /nobreak >nul

echo.
echo ✅ 图标缓存清理完成!
echo.
echo 请重新打开文件夹查看新图标效果。
echo.
echo 按任意键退出...
pause >nul
