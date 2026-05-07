#!/usr/bin/env python3
"""
安装依赖脚本
"""

import subprocess
import sys

def install_packages():
    """安装爬虫依赖"""
    packages = ["beautifulsoup4", "lxml", "requests"]
    
    print("正在安装依赖包...")
    print(f"Python 路径: {sys.executable}")
    print(f"pip 路径: {sys.executable.replace('python.exe', 'pip.exe')}")
    print()
    
    for package in packages:
        print(f"安装 {package}...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])
            print(f"✅ {package} 安装成功")
        except Exception as e:
            print(f"❌ {package} 安装失败: {e}")
        print()
    
    print("安装完成！")

if __name__ == "__main__":
    install_packages()
