@echo off
chcp 65001 >nul
echo ========================================
echo Git 提交脚本
echo ========================================
echo.

REM 检查是否有未提交的更改
git status --short
if errorlevel 1 (
    echo [错误] Git 状态检查失败
    pause
    exit /b 1
)

echo.
echo 当前分支:
git branch --show-current
echo.

REM 提示输入提交信息
set /p commit_msg="请输入提交信息 (直接回车使用默认信息): "
if "%commit_msg%"=="" set commit_msg=Update: 代码更新

echo.
echo [1/4] 添加所有更改到暂存区...
git add .
if errorlevel 1 (
    echo [错误] 添加文件失败
    pause
    exit /b 1
)

echo [2/4] 提交更改...
git commit -m "%commit_msg%"
if errorlevel 1 (
    echo [警告] 可能没有需要提交的更改
)

echo [3/4] 拉取远程更新...
git pull origin main --rebase
if errorlevel 1 (
    echo [错误] 拉取远程更新失败，可能存在冲突
    echo 请手动解决冲突后再次运行此脚本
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
echo ✅ 代码提交成功！
echo ========================================
echo.
pause
