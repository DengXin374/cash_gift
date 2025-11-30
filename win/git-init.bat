@echo off
chcp 65001 >nul
echo ========================================
echo Git 初始化脚本
echo ========================================
echo.

REM 检查是否已经是Git仓库
if exist .git (
    echo [提示] 当前目录已经是Git仓库
    echo.
    git remote -v
    echo.
    set /p reinit="是否重新配置远程仓库？(Y/N): "
    if /i not "%reinit%"=="Y" (
        echo 操作已取消
        pause
        exit /b 0
    )
    git remote remove origin
)

echo [1/5] 初始化Git仓库...
if not exist .git (
    git init
    if errorlevel 1 (
        echo [错误] Git初始化失败
        pause
        exit /b 1
    )
)

echo [2/5] 添加远程仓库...
git remote add origin https://github.com/DengXin374/cash_gift.git
if errorlevel 1 (
    echo [错误] 添加远程仓库失败
    pause
    exit /b 1
)

echo [3/5] 设置默认分支为main...
git branch -M main
if errorlevel 1 (
    echo [警告] 设置分支失败，可能已经是main分支
)

echo [4/5] 获取远程仓库信息...
git fetch origin
if errorlevel 1 (
    echo [错误] 获取远程仓库失败
    pause
    exit /b 1
)

echo [5/5] 设置上游分支...
git branch --set-upstream-to=origin/main main
if errorlevel 1 (
    echo [警告] 设置上游分支失败
)

echo.
echo ========================================
echo ✅ Git仓库初始化成功！
echo ========================================
echo.
echo 远程仓库: https://github.com/DengXin374/cash_gift.git
echo 当前分支: main
echo.
echo 下一步:
echo   - 运行 git-pull.bat 拉取远程代码
echo   - 或运行 git-push.bat 提交本地代码
echo.
pause
