@echo off
chcp 65001 >nul
echo ========================================
echo Git 拉取脚本
echo ========================================
echo.

REM 显示当前分支
echo 当前分支:
git branch --show-current
echo.

REM 检查是否有未提交的更改
git status --short
echo.

REM 询问是否继续
set /p continue="是否继续拉取代码？(Y/N): "
if /i not "%continue%"=="Y" (
    echo 操作已取消
    pause
    exit /b 0
)

echo.
echo [1/2] 获取远程更新...
git fetch origin
if errorlevel 1 (
    echo [错误] 获取远程更新失败
    pause
    exit /b 1
)

echo [2/2] 拉取并合并代码...
git pull origin main
if errorlevel 1 (
    echo [错误] 拉取代码失败，可能存在冲突
    echo 请手动解决冲突
    pause
    exit /b 1
)

echo.
echo ========================================
echo ✅ 代码拉取成功！
echo ========================================
echo.
pause
