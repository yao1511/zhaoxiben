# Windows 安装 pgvector 脚本
# 以管理员身份运行 PowerShell 执行此脚本

param(
    [string]$PostgresVersion = "16",
    [string]$PostgresPath = "C:\Program Files\PostgreSQL\$PostgresVersion"
)

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "  pgvector 安装脚本 for Windows" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

# 检查是否以管理员身份运行
if (-NOT ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole] "Administrator")) {
    Write-Host "❌ 请以管理员身份运行 PowerShell！" -ForegroundColor Red
    Write-Host "   右键点击 PowerShell -> 以管理员身份运行" -ForegroundColor Yellow
    exit 1
}

# 检查 PostgreSQL 路径
if (-Not (Test-Path $PostgresPath)) {
    Write-Host "❌ 未找到 PostgreSQL 路径: $PostgresVersion" -ForegroundColor Red
    Write-Host "可用的 PostgreSQL 版本:" -ForegroundColor Yellow
    
    for ($v = 13; $v -le 16; $v++) {
        $path = "C:\Program Files\PostgreSQL\$v"
        if (Test-Path $path) {
            Write-Host "   - 版本 $v : $path" -ForegroundColor Green
        }
    }
    
    $version = Read-Host "请输入 PostgreSQL 版本号 (例如: 16)"
    $PostgresPath = "C:\Program Files\PostgreSQL\$version"
    
    if (-Not (Test-Path $PostgresPath)) {
        Write-Host "❌ 路径不存在: $PostgresPath" -ForegroundColor Red
        exit 1
    }
}

Write-Host "✅ 找到 PostgreSQL: $PostgresPath" -ForegroundColor Green
Write-Host ""

# 下载 pgvector
$pgvectorUrl = "https://github.com/pgvector/pgvector/archive/refs/tags/v0.5.1.zip"
$downloadPath = "$env:TEMP\pgvector-0.5.1.zip"
$extractPath = "$env:TEMP\pgvector-0.5.1"

Write-Host "📥 下载 pgvector..." -ForegroundColor Cyan
Write-Host "   URL: $pgvectorUrl" -ForegroundColor Gray

try {
    Invoke-WebRequest -Uri $pgvectorUrl -OutFile $downloadPath -UseBasicParsing
    Write-Host "✅ 下载完成" -ForegroundColor Green
} catch {
    Write-Host "❌ 下载失败: $_" -ForegroundColor Red
    Write-Host "请手动下载: https://github.com/pgvector/pgvector/releases" -ForegroundColor Yellow
    exit 1
}

# 解压
Write-Host ""
Write-Host "📦 解压 pgvector..." -ForegroundColor Cyan

if (Test-Path $extractPath) {
    Remove-Item -Path $extractPath -Recurse -Force
}

Expand-Archive -Path $downloadPath -DestinationPath $env:TEMP -Force
Write-Host "✅ 解压完成" -ForegroundColor Green

# 编译和安装
$pgvectorSource = "$extractPath\pgvector-0.5.1"
$pgConfig = "$PostgresPath\bin\pg_config.exe"

Write-Host ""
Write-Host "🔨 编译 pgvector..." -ForegroundColor Cyan
Write-Host "   这可能需要几分钟..." -ForegroundColor Gray

Set-Location $pgvectorSource

# 使用 nmake 编译
$nmakePath = ""
$vsPaths = @(
    "C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat",
    "C:\Program Files\Microsoft Visual Studio\2022\Professional\VC\Auxiliary\Build\vcvars64.bat",
    "C:\Program Files\Microsoft Visual Studio\2022\Enterprise\VC\Auxiliary\Build\vcvars64.bat",
    "C:\Program Files (x86)\Microsoft Visual Studio\2019\Community\VC\Auxiliary\Build\vcvars64.bat"
)

$vsFound = $false
foreach ($vsPath in $vsPaths) {
    if (Test-Path $vsPath) {
        Write-Host "✅ 找到 Visual Studio: $vsPath" -ForegroundColor Green
        & cmd /c "`"$vsPath`" && nmake /F Makefile.win PG_CONFIG=`"$pgConfig`""
        $vsFound = $true
        break
    }
}

if (-not $vsFound) {
    Write-Host "⚠️  未找到 Visual Studio，尝试使用 mingw..." -ForegroundColor Yellow
    # 尝试使用 mingw
    & make PG_CONFIG="$pgConfig"
}

if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ 编译失败" -ForegroundColor Red
    Write-Host "尝试使用预编译版本..." -ForegroundColor Yellow
    
    # 使用预编译版本
    $prebuiltUrl = "https://github.com/pgvector/pgvector/releases/download/v0.5.1/pgvector-0.5.1.zip"
    $prebuiltPath = "$env:TEMP\pgvector-prebuilt.zip"
    
    Invoke-WebRequest -Uri $prebuiltUrl -OutFile $prebuiltPath -UseBasicParsing
    Expand-Archive -Path $prebuiltPath -DestinationPath "$env:TEMP\pgvector-prebuilt" -Force
    
    # 复制文件
    Copy-Item -Path "$env:TEMP\pgvector-prebuilt\pgvector-0.5.1\*" -Destination $PostgresPath -Recurse -Force
} else {
    Write-Host "✅ 编译成功" -ForegroundColor Green
    
    # 安装
    Write-Host ""
    Write-Host "📥 安装 pgvector..." -ForegroundColor Cyan
    & nmake /F Makefile.win install PG_CONFIG="$pgConfig"
    
    if ($LASTEXITCODE -ne 0) {
        Write-Host "❌ 安装失败" -ForegroundColor Red
        exit 1
    }
}

Write-Host "✅ pgvector 安装完成！" -ForegroundColor Green
Write-Host ""

# 重启 PostgreSQL 服务
Write-Host "🔄 重启 PostgreSQL 服务..." -ForegroundColor Cyan
Restart-Service -Name "postgresql-x64-$PostgresVersion" -ErrorAction SilentlyContinue

if ($LASTEXITCODE -ne 0) {
    Write-Host "⚠️  请手动重启 PostgreSQL 服务" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "✅ pgvector 安装完成！" -ForegroundColor Green
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "请在数据库中执行:" -ForegroundColor Yellow
Write-Host "   CREATE EXTENSION IF NOT EXISTS vector;" -ForegroundColor White
Write-Host ""
Write-Host "按任意键退出..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
