"""
Cấu hình hệ thống - Phiên bản tiếng Việt
"""

# Tỷ giá chuyển đổi (nếu cần)
EXCHANGE_RATE = 23000  # USD to VND

# Danh mục sản phẩm tiếng Việt
PRODUCT_CATEGORIES = [
    "Điện tử - Điện gia dụng",
    "Nội thất - Văn phòng",
    "Văn phòng phẩm", 
    "Đồ dùng học tập",
    "Thiết bị văn phòng",
    "Thời trang",
    "Thực phẩm",
    "Sách vở",
    "Đồ chơi",
    "Thể thao",
    "Khác"
]

# Màu sắc cho các trạng thái tồn kho
STOCK_STATUS_COLORS = {
    'NGUY CẤP': '#ff4444',
    'THẤP': '#ffaa00', 
    'TỐI ƯU': '#00c851',
    'CAO': '#33b5e5',
    'KHÔNG XÁC ĐỊNH': '#9e9e9e'
}

# Thông báo hệ thống
MESSAGES = {
    'welcome': 'Chào mừng đến với Hệ Thống Quản Lý Tồn Kho Thông Minh',
    'no_data': 'Không có dữ liệu để hiển thị',
    'loading': 'Đang tải dữ liệu...',
    'error': 'Đã xảy ra lỗi. Vui lòng thử lại.'
}

def format_currency_vnd(amount):
    """Định dạng số tiền sang VND"""
    if amount is None or amount == 0:
        return "0 ₫"
    return f"{amount:,.0f} ₫".replace(",", ".")