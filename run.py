#!/usr/bin/env python3
"""
HỆ THỐNG HỖ TRỢ QUẢN LÝ TỒN KHO THÔNG MINH
Đồ án môn học: Các hệ hỗ trợ ra quyết định
"""

import subprocess
import sys
import os
import signal
import time

def signal_handler(sig, frame):
    """Xử lý tín hiệu Ctrl+C"""
    print("\n\n✅ Ứng dụng đã được dừng an toàn")
    print("Cảm ơn bạn đã sử dụng hệ thống!")
    sys.exit(0)

def install_requirements():
    """Cài đặt các thư viện cần thiết"""
    print("📦 Đang cài đặt các thư viện cần thiết...")
    
    requirements = [
        "streamlit>=1.28.0",
        "pandas>=2.0.3", 
        "numpy>=1.24.3",
        "scikit-learn>=1.3.0",
        "plotly>=5.15.0",
        "openpyxl>=3.1.2"
    ]
    
    for package in requirements:
        try:
            # Kiểm tra xem package đã cài đặt chưa
            __import__(package.split('>=')[0].split('==')[0])
            print(f"✅ Đã cài đặt: {package}")
        except ImportError:
            print(f"📥 Đang cài đặt: {package}")
            try:
                subprocess.check_call([sys.executable, "-m", "pip", "install", package])
                print(f"✅ Cài đặt thành công: {package}")
            except subprocess.CalledProcessError:
                print(f"❌ Lỗi khi cài đặt: {package}")

def check_imports():
    """Kiểm tra import các thư viện"""
    libraries = [
        ('streamlit', 'streamlit'),
        ('pandas', 'pandas'),
        ('numpy', 'numpy'), 
        ('sklearn', 'scikit-learn'),
        ('plotly', 'plotly'),
        ('openpyxl', 'openpyxl')
    ]
    
    missing_libs = []
    for import_name, package_name in libraries:
        try:
            __import__(import_name)
            print(f"✅ {package_name}: OK")
        except ImportError:
            print(f"❌ {package_name}: MISSING")
            missing_libs.append(package_name)
    
    return missing_libs

def main():
    """Hàm chính để chạy ứng dụng"""
    # Đăng ký xử lý tín hiệu Ctrl+C
    signal.signal(signal.SIGINT, signal_handler)
    
    print("🚀 KHỞI CHẠY HỆ THỐNG QUẢN LÝ TỒN KHO THÔNG MINH")
    print("=" * 60)
    
    # Kiểm tra thư viện
    print("🔍 Kiểm tra thư viện...")
    missing_libs = check_imports()
    
    if missing_libs:
        print(f"\n📥 Cần cài đặt {len(missing_libs)} thư viện...")
        install_requirements()
    else:
        print("✅ Tất cả thư viện đã sẵn sàng!")
    
    # Kiểm tra file main.py
    if not os.path.exists("main.py"):
        print("❌ LỖI: Không tìm thấy file main.py")
        print("Vui lòng đảm bảo file main.py tồn tại trong thư mục hiện tại")
        return
    
    # Chạy ứng dụng Streamlit
    print("\n🌐 Đang khởi chạy ứng dụng...")
    print("📱 Truy cập: http://localhost:8501")
    print("⏹️  Nhấn Ctrl+C để dừng ứng dụng")
    print("=" * 60)
    
    try:
        # Sử dụng subprocess để chạy streamlit
        process = subprocess.Popen([sys.executable, "-m", "streamlit", "run", "main.py"])
        process.wait()
    except KeyboardInterrupt:
        print("\n🛑 Đang dừng ứng dụng...")
        if process:
            process.terminate()
        print("✅ Ứng dụng đã dừng")

if __name__ == "__main__":
    main()