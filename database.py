import sqlite3
import pandas as pd
from datetime import datetime, timedelta
import streamlit as st

class InventoryDatabase:
    def __init__(self, db_path="inventory_systeam.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Khởi tạo database và các bảng"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Bảng sản phẩm
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS products (
                    product_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    product_name TEXT UNIQUE NOT NULL,
                    category TEXT NOT NULL,
                    unit_cost REAL NOT NULL,
                    selling_price REAL NOT NULL,
                    current_stock INTEGER NOT NULL,
                    min_stock_level INTEGER NOT NULL,
                    reorder_point INTEGER NOT NULL,
                    lead_time_days INTEGER NOT NULL,
                    ordering_cost REAL NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Bảng lịch sử bán hàng
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS sales_history (
                    sale_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    product_id INTEGER NOT NULL,
                    quantity INTEGER NOT NULL,
                    sale_date DATE NOT NULL,
                    sale_price REAL NOT NULL,
                    customer_info TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (product_id) REFERENCES products (product_id)
                )
            ''')
            
            # Bảng giao dịch tồn kho
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS inventory_transactions (
                    transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    product_id INTEGER NOT NULL,
                    transaction_type TEXT NOT NULL,
                    quantity INTEGER NOT NULL,
                    unit_cost REAL NOT NULL,
                    notes TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (product_id) REFERENCES products (product_id)
                )
            ''')
            
            # Bảng đơn đặt hàng
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS purchase_orders (
                    order_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    product_id INTEGER NOT NULL,
                    quantity INTEGER NOT NULL,
                    order_date DATE NOT NULL,
                    status TEXT DEFAULT 'PENDING',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (product_id) REFERENCES products (product_id)
                )
            ''')
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            st.error(f"Lỗi khởi tạo database: {str(e)}")
    
    def get_products(self):
        """Lấy danh sách tất cả sản phẩm"""
        try:
            conn = sqlite3.connect(self.db_path)
            query = "SELECT * FROM products"
            df = pd.read_sql_query(query, conn)
            conn.close()
            return df
        except Exception as e:
            st.error(f"Lỗi khi lấy danh sách sản phẩm: {str(e)}")
            return pd.DataFrame()
    
    def add_product(self, product_name, category, unit_cost, selling_price, 
                   current_stock, min_stock_level, lead_time_days=7, ordering_cost=50000):
        """Thêm sản phẩm mới"""
        try:
            # Tính toán điểm đặt hàng tự động
            reorder_point = max(min_stock_level * 2, min_stock_level + 10)
            
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO products 
                (product_name, category, unit_cost, selling_price, current_stock, 
                 min_stock_level, reorder_point, lead_time_days, ordering_cost)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (product_name, category, unit_cost, selling_price, current_stock,
                  min_stock_level, reorder_point, lead_time_days, ordering_cost))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            st.error(f"Lỗi khi thêm sản phẩm: {str(e)}")
            return False
    
    def delete_product(self, product_id):
        """Xóa sản phẩm"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Xóa các bản ghi liên quan trước
            cursor.execute("DELETE FROM sales_history WHERE product_id = ?", (product_id,))
            cursor.execute("DELETE FROM inventory_transactions WHERE product_id = ?", (product_id,))
            cursor.execute("DELETE FROM purchase_orders WHERE product_id = ?", (product_id,))
            
            # Xóa sản phẩm
            cursor.execute("DELETE FROM products WHERE product_id = ?", (product_id,))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            st.error(f"Lỗi khi xóa sản phẩm: {str(e)}")
            return False
    
    def update_product_stock(self, product_id, new_stock, transaction_type, quantity, notes=""):
        """Cập nhật tồn kho sản phẩm"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Cập nhật tồn kho
            cursor.execute('''
                UPDATE products 
                SET current_stock = ?, updated_at = CURRENT_TIMESTAMP
                WHERE product_id = ?
            ''', (new_stock, product_id))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            st.error(f"Lỗi khi cập nhật tồn kho: {str(e)}")
            return False
    
    def get_sales_history(self, product_id=None, limit=100):
        """Lấy lịch sử bán hàng"""
        try:
            conn = sqlite3.connect(self.db_path)
            
            if product_id:
                query = """
                    SELECT sh.*, p.product_name 
                    FROM sales_history sh
                    JOIN products p ON sh.product_id = p.product_id
                    WHERE sh.product_id = ?
                    ORDER BY sh.sale_date DESC
                    LIMIT ?
                """
                df = pd.read_sql_query(query, conn, params=(product_id, limit))
            else:
                query = """
                    SELECT sh.*, p.product_name 
                    FROM sales_history sh
                    JOIN products p ON sh.product_id = p.product_id
                    ORDER BY sh.sale_date DESC
                    LIMIT ?
                """
                df = pd.read_sql_query(query, conn, params=(limit,))
            
            conn.close()
            return df
        except Exception as e:
            st.error(f"Lỗi khi lấy lịch sử bán hàng: {str(e)}")
            return pd.DataFrame()
    
    def add_sales_record(self, product_id, quantity, sale_date, sale_price=0, customer_info=""):
        """Thêm bản ghi bán hàng"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO sales_history 
                (product_id, quantity, sale_date, sale_price, customer_info)
                VALUES (?, ?, ?, ?, ?)
            ''', (product_id, quantity, sale_date, sale_price, customer_info))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            st.error(f"Lỗi khi thêm bản ghi bán hàng: {str(e)}")
            return False
    
    def log_transaction(self, product_id, transaction_type, quantity, unit_cost, notes=""):
        """Ghi log giao dịch tồn kho"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO inventory_transactions 
                (product_id, transaction_type, quantity, unit_cost, notes)
                VALUES (?, ?, ?, ?, ?)
            ''', (product_id, transaction_type, quantity, unit_cost, notes))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            st.error(f"Lỗi khi ghi log giao dịch: {str(e)}")
            return False
    
    def create_purchase_order(self, product_id, quantity):
        """Tạo đơn đặt hàng"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO purchase_orders 
                (product_id, quantity, order_date)
                VALUES (?, ?, DATE('now'))
            ''', (product_id, quantity))
            
            order_id = cursor.lastrowid
            conn.commit()
            conn.close()
            return order_id
        except Exception as e:
            st.error(f"Lỗi khi tạo đơn đặt hàng: {str(e)}")
            return None
    
    def get_kpi_metrics(self):
        """Lấy các chỉ số KPI"""
        try:
            conn = sqlite3.connect(self.db_path)
            
            # Tổng số sản phẩm
            total_products = pd.read_sql_query("SELECT COUNT(*) as count FROM products", conn).iloc[0]['count']
            
            # Tổng giá trị tồn kho
            inventory_value = pd.read_sql_query('''
                SELECT SUM(current_stock * unit_cost) as total_value 
                FROM products
            ''', conn).iloc[0]['total_value'] or 0
            
            # Tổng số đơn vị tồn kho
            total_units = pd.read_sql_query("SELECT SUM(current_stock) as total FROM products", conn).iloc[0]['total'] or 0
            
            # Số sản phẩm sắp hết hàng
            low_stock_count = pd.read_sql_query('''
                SELECT COUNT(*) as count FROM products 
                WHERE current_stock <= min_stock_level
            ''', conn).iloc[0]['count']
            
            # Thống kê bán hàng 30 ngày
            sales_30d = pd.read_sql_query('''
                SELECT 
                    SUM(quantity) as total_sales,
                    SUM(quantity * sale_price) as total_revenue
                FROM sales_history 
                WHERE sale_date >= DATE('now', '-30 days')
            ''', conn)
            
            total_sales_30d = sales_30d.iloc[0]['total_sales'] or 0
            total_revenue_30d = sales_30d.iloc[0]['total_revenue'] or 0
            
            # Trung bình tồn kho mỗi sản phẩm
            avg_stock_per_product = total_units / total_products if total_products > 0 else 0
            
            # Trung bình bán hàng mỗi ngày
            avg_daily_sales = total_sales_30d / 30 if total_sales_30d > 0 else 0
            
            conn.close()
            
            return {
                'total_products': total_products,
                'total_value': inventory_value,
                'total_units': total_units,
                'low_stock_count': low_stock_count,
                'total_sales_30d': total_sales_30d,
                'total_revenue_30d': total_revenue_30d,
                'avg_stock_per_product': avg_stock_per_product,
                'avg_daily_sales': avg_daily_sales
            }
            
        except Exception as e:
            st.error(f"Lỗi khi lấy KPI metrics: {str(e)}")
            return {
                'total_products': 0,
                'total_value': 0,
                'total_units': 0,
                'low_stock_count': 0,
                'total_sales_30d': 0,
                'total_revenue_30d': 0,
                'avg_stock_per_product': 0,
                'avg_daily_sales': 0
            }
    
    def get_recent_sales(self, limit=10):
        """Lấy lịch sử bán hàng gần đây"""
        try:
            conn = sqlite3.connect(self.db_path)
            query = """
                SELECT sh.*, p.product_name 
                FROM sales_history sh
                JOIN products p ON sh.product_id = p.product_id
                ORDER BY sh.sale_date DESC, sh.created_at DESC
                LIMIT ?
            """
            df = pd.read_sql_query(query, conn, params=(limit,))
            conn.close()
            return df
        except Exception as e:
            st.error(f"Lỗi khi lấy lịch sử bán hàng gần đây: {str(e)}")
            return pd.DataFrame()

    def clear_demo_data(self):
        """Xóa tất cả dữ liệu demo - PHƯƠNG THỨC MỚI ĐÃ ĐƯỢC THÊM"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Xóa dữ liệu theo thứ tự để tránh lỗi khóa ngoại
            cursor.execute("DELETE FROM sales_history")
            cursor.execute("DELETE FROM inventory_transactions")
            cursor.execute("DELETE FROM purchase_orders")
            cursor.execute("DELETE FROM products")
            
            # Reset auto-increment counters
            cursor.execute("DELETE FROM sqlite_sequence WHERE name IN ('products', 'sales_history', 'inventory_transactions', 'purchase_orders')")
            
            conn.commit()
            conn.close()
            
            st.success("✅ Đã xóa tất cả dữ liệu demo thành công!")
            return True
            
        except Exception as e:
            st.error(f"❌ Lỗi khi xóa dữ liệu demo: {str(e)}")
            return False

    def add_sample_data(self):
        """Thêm dữ liệu mẫu để demo - PHƯƠNG THỨC BỔ SUNG"""
        try:
            sample_products = [
                ('iPhone 14 Pro', 'Điện tử', 22000000, 28000000, 15, 5, 7, 50000),
                ('Samsung Galaxy S23', 'Điện tử', 18000000, 23000000, 25, 8, 7, 50000),
                ('MacBook Air M2', 'Điện tử', 32000000, 38000000, 8, 3, 14, 100000),
                ('Tai nghe Sony WH-1000XM4', 'Phụ kiện', 4500000, 6200000, 30, 10, 5, 30000),
                ('Laptop Dell XPS 13', 'Điện tử', 25000000, 31000000, 12, 4, 10, 80000),
                ('Chuột Logitech MX Master 3', 'Phụ kiện', 1200000, 1800000, 45, 15, 3, 20000),
                ('Màn hình LG 27inch', 'Điện tử', 5500000, 7200000, 18, 6, 7, 40000),
                ('Bàn phím cơ Keychron K8', 'Phụ kiện', 1800000, 2500000, 22, 8, 5, 25000),
                ('iPad Air 5', 'Điện tử', 15000000, 19000000, 10, 4, 7, 50000),
                ('Apple Watch Series 8', 'Điện tử', 8000000, 11000000, 20, 7, 7, 30000)
            ]
            
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            for product in sample_products:
                product_name, category, unit_cost, selling_price, current_stock, min_stock_level, lead_time_days, ordering_cost = product
                reorder_point = min_stock_level * 2
                
                cursor.execute('''
                    INSERT OR IGNORE INTO products 
                    (product_name, category, unit_cost, selling_price, current_stock, 
                     min_stock_level, reorder_point, lead_time_days, ordering_cost)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (product_name, category, unit_cost, selling_price, current_stock,
                      min_stock_level, reorder_point, lead_time_days, ordering_cost))
            
            conn.commit()
            conn.close()
            
            st.success("✅ Đã thêm dữ liệu mẫu thành công!")
            return True
            
        except Exception as e:
            st.error(f"❌ Lỗi khi thêm dữ liệu mẫu: {str(e)}")
            return False

# Hàm kiểm tra database
def test_database():
    """Test database hoạt động"""
    print("🧪 Kiểm tra database...")
    try:
        db = InventoryDatabase()
        
        # Test các phương thức cơ bản
        products = db.get_products()
        print(f"✅ Sản phẩm: {len(products)}")
        
        kpi = db.get_kpi_metrics()
        print(f"✅ KPI: {kpi['total_products']} sản phẩm, {kpi['total_value']:,.0f} ₫")
        
        print("🎉 Database hoạt động tốt!")
        return True
        
    except Exception as e:
        print(f"❌ Lỗi database: {e}")
        return False

if __name__ == "__main__":
    test_database()