@echo off
chcp 65001 >nul
echo ========================================
echo 快速提交脚本
echo ========================================
echo.

echo 选择提交类型:
echo [1] feat: 新功能
echo [2] fix: Bug修复
echo [3] docs: 文档更新
echo [4] style: 代码格式
echo [5] refactor: 代码重构
echo [6] test: 测试相关
echo [7] chore: 构建/工具
echo [8] 自定义
echo.

set /p choice="请选择 (1-8): "

if "%choice%"=="1" set prefix=feat
if "%choice%"=="2" set prefix=fix
if "%choice%"=="3" set prefix=docs
if "%choice%"=="4" set prefix=style
if "%choice%"=="5" set prefix=refactor
if "%choice%"=="6" set prefix=test
if "%choice%"=="7" set prefix=chore
if "%choice%"=="8" set prefix=

if "%prefix%"=="" if not "%choice%"=="8" (
    echo [错误] 无效的选择
    pause
    exit /b 1
)

echo.
set /p description="请输入描述: "
if "%description%"=="" (
    echo [错误] 描述不能为空
    pause
    exit /b 1
)

if "%prefix%"=="" (
    set commit_msg=%description%
) else (
    set commit_msg=%prefix%: %description%
)

echo.
echo 提交信息: %commit_msg%
echo.
set /p confirm="确认提交？(Y/N): "
if /i not "%confirm%"=="Y" (
    echo 操作已取消
    pause
    exit /b 0
)

echo.
echo [1/4] 添加所有更改...
git add .

echo [2/4] 提交更改...
git commit -m "%commit_msg%"

echo [3/4] 拉取远程更新...
git pull origin main --rebase
if errorlevel 1 (
    echo [错误] 拉取失败，可能存在冲突
    pause
    exit /b 1
)

echo [4/4] 推送到远程仓库...
git push origin main
if errorlevel 1 (
    echo [错误] 推送失败
    pause
    exit /b 1
)

echo.
echo ========================================
echo ✅ 提交成功！
echo ========================================
echo.
pause
