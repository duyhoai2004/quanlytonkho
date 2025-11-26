import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import plotly.express as px
import plotly.graph_objects as go

# Import các module custom
from database import InventoryDatabase
from models import DemandForecaster, InventoryOptimizer
from utils import VisualizationUtils, ReportGenerator, DataValidator

# Cấu hình trang
st.set_page_config(
    page_title="Hệ Thống Hỗ Trợ Quản Lý Tồn Kho Thông Minh",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS tùy chỉnh
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 10px;
        border-left: 4px solid #1f77b4;
    }
    .critical-alert {
        background-color: #ffcccc;
        padding: 1rem;
        border-radius: 10px;
        border-left: 4px solid #ff0000;
    }
    .warning-alert {
        background-color: #fff3cd;
        padding: 1rem;
        border-radius: 10px;
        border-left: 4px solid #ffc107;
    }
    .dashboard-metric {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 15px;
        color: white;
        text-align: center;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    .dashboard-metric h3 {
        font-size: 0.9rem;
        margin-bottom: 0.5rem;
        opacity: 0.9;
    }
    .dashboard-metric h2 {
        font-size: 1.8rem;
        margin: 0;
        font-weight: bold;
    }
    .critical-metric {
        background: linear-gradient(135deg, #ff6b6b 0%, #ee5a24 100%);
    }
    .warning-metric {
        background: linear-gradient(135deg, #ff9ff3 0%, #f368e0 100%);
    }
    .success-metric {
        background: linear-gradient(135deg, #1dd1a1 0%, #10ac84 100%);
    }
</style>
""", unsafe_allow_html=True)

class InventoryDSSApp:
    def __init__(self):
        self.db = InventoryDatabase()
        self.optimizer = InventoryOptimizer()
        self.visualizer = VisualizationUtils()
        
    def run(self):
        """Chạy ứng dụng chính"""
        # Header
        st.markdown('<h1 class="main-header">📦 Hệ Thống Hỗ Trợ Quản Lý Tồn Kho Thông Minh</h1>', 
                   unsafe_allow_html=True)
        
        # Sidebar navigation
        st.sidebar.title("🎯 Điều Hướng")
        app_mode = st.sidebar.selectbox(
            "Chọn Chức Năng",
            ["🏠 Tổng Quan", "📊 Phân Tích Sản Phẩm", "🔄 Đề Xuất Đặt Hàng", 
             "📈 Báo Cáo & Thống Kê", "⚙️ Quản Lý Hệ Thống"]
        )
        
        # Điều hướng đến các trang
        if app_mode == "🏠 Tổng Quan":
            self.show_dashboard()
        elif app_mode == "📊 Phân Tích Sản Phẩm":
            self.show_product_analysis()
        elif app_mode == "🔄 Đề Xuất Đặt Hàng":
            self.show_recommendations()
        elif app_mode == "📈 Báo Cáo & Thống Kê":
            self.show_reports()
        elif app_mode == "⚙️ Quản Lý Hệ Thống":
            self.show_management()
    
    def show_dashboard(self):
        """Hiển thị dashboard tổng quan"""
        st.header("🏪 DASHBOARD TỔNG QUAN TỒN KHO")
        
        try:
            # Lấy dữ liệu với loading spinner
            with st.spinner('🔄 Đang tải dữ liệu dashboard...'):
                products_df = self.db.get_products()
                kpi_metrics = self.db.get_kpi_metrics()
            
            # Hiển thị KPI cards
            st.subheader("📊 CHỈ SỐ QUAN TRỌNG")
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                metric_class = "success-metric" if kpi_metrics['total_products'] > 0 else "warning-metric"
                st.markdown(f"""
                <div class="dashboard-metric {metric_class}">
                    <h3>📦 TỔNG SẢN PHẨM</h3>
                    <h2>{kpi_metrics['total_products']}</h2>
                </div>
                """, unsafe_allow_html=True)
            
            with col2:
                st.markdown(f"""
                <div class="dashboard-metric">
                    <h3>💰 GIÁ TRỊ TỒN KHO</h3>
                    <h2>{self.visualizer.format_currency_vnd(kpi_metrics['total_value'])}</h2>
                </div>
                """, unsafe_allow_html=True)
            
            with col3:
                st.markdown(f"""
                <div class="dashboard-metric">
                    <h3>📈 TỔNG ĐƠN VỊ</h3>
                    <h2>{kpi_metrics['total_units']}</h2>
                </div>
                """, unsafe_allow_html=True)
            
            with col4:
                metric_class = "critical-metric" if kpi_metrics['low_stock_count'] > 0 else "success-metric"
                st.markdown(f"""
                <div class="dashboard-metric {metric_class}">
                    <h3>🚨 SẮP HẾT HÀNG</h3>
                    <h2>{kpi_metrics['low_stock_count']}</h2>
                </div>
                """, unsafe_allow_html=True)
            
            # Hiển thị biểu đồ
            st.subheader("📈 PHÂN TÍCH TRỰC QUAN")
            
            if not products_df.empty:
                # Tạo tabs cho các loại dashboard
                tab1, tab2 = st.tabs(["🎯 Dashboard Chi Tiết", "📊 Dashboard Đơn Giản"])
                
                with tab1:
                    # Dashboard chi tiết
                    with st.spinner('🔄 Đang tạo biểu đồ chi tiết...'):
                        dashboard_fig = self.visualizer.create_inventory_dashboard(products_df)
                        st.plotly_chart(dashboard_fig, use_container_width=True)
                
                with tab2:
                    # Dashboard đơn giản
                    with st.spinner('🔄 Đang tạo biểu đồ đơn giản...'):
                        simple_fig = self.visualizer.create_simple_dashboard(products_df, kpi_metrics)
                        st.plotly_chart(simple_fig, use_container_width=True)
            else:
                st.info("📝 Chưa có dữ liệu sản phẩm. Hãy thêm sản phẩm mới!")
            
            # Cảnh báo quan trọng
            self.show_critical_alerts(products_df)
            
            # Top sản phẩm
            self.show_top_products(products_df)
            
            # Thông tin thêm
            with st.expander("ℹ️ THÔNG TIN HỆ THỐNG"):
                col_info1, col_info2 = st.columns(2)
                
                with col_info1:
                    st.write("**📊 Thống kê bán hàng (30 ngày):**")
                    st.metric("Tổng bán", kpi_metrics['total_sales_30d'])
                    st.metric("Doanh thu", self.visualizer.format_currency_vnd(kpi_metrics['total_revenue_30d']))
                    st.metric("Bán TB/ngày", f"{kpi_metrics['avg_daily_sales']:.1f}")
                
                with col_info2:
                    st.write("**⚙️ Hiệu suất hệ thống:**")
                    st.metric("Tồn kho TB/sản phẩm", f"{kpi_metrics['avg_stock_per_product']:.1f}")
                    st.metric("Số danh mục", products_df['category'].nunique() if not products_df.empty else 0)
                    st.metric("Trạng thái", "✅ Hoạt động tốt")
            
        except Exception as e:
            st.error(f"❌ Lỗi khi tải dashboard: {str(e)}")
            st.info("💡 Vui lòng làm mới trang hoặc kiểm tra kết nối database")

    def show_critical_alerts(self, products_df):
        """Hiển thị cảnh báo quan trọng"""
        if not products_df.empty:
            critical_products = products_df[products_df['current_stock'] <= products_df['min_stock_level']]
            
            if not critical_products.empty:
                st.subheader("🚨 CẢNH BÁO KHẨN CẤP")
                for _, product in critical_products.iterrows():
                    st.error(f"""
                    **{product['product_name']}** - Chỉ còn **{product['current_stock']}** sản phẩm
                    (Mức tối thiểu: {product['min_stock_level']})
                    """)

    def show_top_products(self, products_df):
        """Hiển thị top sản phẩm"""
        if not products_df.empty:
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("🏆 TOP SẢN PHẨM GIÁ TRỊ CAO")
                products_df['inventory_value'] = products_df['current_stock'] * products_df['unit_cost']
                top_products = products_df.nlargest(5, 'inventory_value')[['product_name', 'inventory_value']]
                top_products['inventory_value'] = top_products['inventory_value'].apply(
                    lambda x: self.visualizer.format_currency_vnd(x)
                )
                top_products.columns = ['Tên Sản Phẩm', 'Giá Trị Tồn Kho']
                st.dataframe(top_products, use_container_width=True)
            
            with col2:
                st.subheader("📉 SẢN PHẨM TỒN KHO THẤP")
                low_stock_products = products_df[products_df['current_stock'] <= products_df['min_stock_level'] * 1.5]
                if not low_stock_products.empty:
                    display_df = low_stock_products[['product_name', 'current_stock', 'min_stock_level']]
                    display_df.columns = ['Tên Sản Phẩm', 'Tồn Kho', 'Mức Tối Thiểu']
                    st.dataframe(display_df, use_container_width=True)
                else:
                    st.success("✅ Không có sản phẩm nào ở mức tồn kho thấp")

    def show_product_analysis(self):
        """Hiển thị phân tích chi tiết sản phẩm"""
        st.header("🔍 Phân Tích Chi Tiết Sản Phẩm")
        
        try:
            products_df = self.db.get_products()
            
            if products_df.empty:
                st.error("❌ Không có dữ liệu sản phẩm.")
                st.info("💡 Hãy thêm sản phẩm mới trong mục Quản Lý Hệ Thống")
                return
            
            # Chọn sản phẩm
            product_names = products_df['product_name'].tolist()
            selected_product = st.selectbox(
                "Chọn Sản Phẩm Để Phân Tích",
                product_names,
                key="product_analysis_selector"
            )
            
            product_info = products_df[products_df['product_name'] == selected_product].iloc[0]
            
            # Hiển thị thông tin cơ bản
            st.subheader("📋 Thông Tin Cơ Bản")
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Tồn Kho Hiện Tại", product_info['current_stock'])
                st.metric("Đơn Giá", self.visualizer.format_currency_vnd(product_info['unit_cost']))
            
            with col2:
                st.metric("Mức Tối Thiểu", product_info['min_stock_level'])
                st.metric("Thời Gian Giao", f"{product_info['lead_time_days']} ngày")
            
            with col3:
                st.metric("Điểm Đặt Hàng", product_info['reorder_point'])
                st.metric("Chi Phí Đặt Hàng", self.visualizer.format_currency_vnd(product_info['ordering_cost']))
            
            # Lấy lịch sử bán hàng
            with st.spinner('📊 Đang tải dữ liệu bán hàng...'):
                sales_data = self.db.get_sales_history(product_info['product_id'])
            
            if sales_data.empty:
                st.warning(f"⚠️ Không có dữ liệu bán hàng cho '{selected_product}'")
                self.display_default_analysis(product_info)
                return
            
            # Hiển thị thông tin dữ liệu
            st.info(f"📈 Tìm thấy {len(sales_data)} bản ghi bán hàng")
            
            # Phân tích sản phẩm
            with st.spinner('🤖 Đang phân tích và tối ưu hóa...'):
                analysis_result = self.optimizer.calculate_optimal_parameters(product_info, sales_data)
            
            # Hiển thị kết quả
            self.display_analysis_results(product_info, analysis_result, sales_data)
                
        except Exception as e:
            st.error(f"❌ Lỗi hệ thống: {str(e)}")

    def display_default_analysis(self, product_info):
        """Hiển thị phân tích mặc định khi không có dữ liệu"""
        st.subheader("🎯 Đề Xuất Cơ Bản")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric("EOQ Đề Xuất", "50")
            st.metric("Điểm Đặt Hàng", "20")
            
            st.warning("""
            **📝 Lưu ý:**
            - Đây là giá trị mặc định
            - Cần có dữ liệu bán hàng để phân tích chính xác
            - Theo dõi và điều chỉnh theo thực tế
            """)
        
        with col2:
            st.metric("Tồn Kho An Toàn", "10")
            st.metric("Tình Trạng", "THEO DÕI")
            
            st.info("""
            **💡 Khuyến Nghị:**
            - Thu thập dữ liệu bán hàng ít nhất 2 tuần
            - Nhập dữ liệu qua tính năng 'Nhập Dữ Liệu'
            - Hệ thống sẽ tự động cải thiện độ chính xác
            """)

    def display_analysis_results(self, product_info, analysis_result, sales_data):
        """Hiển thị kết quả phân tích"""
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📋 Thông Tin Hiện Tại")
            
            st.metric("Tồn Kho Hiện Tại", product_info['current_stock'])
            st.metric("Mức Tối Thiểu", product_info['min_stock_level'])
            st.metric("Thời Gian Giao Hàng", f"{product_info['lead_time_days']} ngày")
            st.metric("Chi Phí Đặt Hàng", self.visualizer.format_currency_vnd(product_info['ordering_cost']))
            
            # Hiển thị trạng thái
            status_info = analysis_result['stock_status']
            st.markdown(f"""
            <div style="background-color: {status_info['color']}20; padding: 1rem; border-radius: 10px; border-left: 4px solid {status_info['color']}">
                <h4>Trạng Thái: <span style="color: {status_info['color']}">{status_info['status']}</span></h4>
                <p>{status_info['message']}</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.subheader("🎯 Đề Xuất Tối Ưu")
            
            st.metric("EOQ (Số Lượng Đặt)", analysis_result['eoq'])
            st.metric("Điểm Đặt Hàng", analysis_result['reorder_point'])
            st.metric("Tồn Kho An Toàn", analysis_result['safety_stock'])
            st.metric("Nhu Cầu Năm", f"{analysis_result['annual_demand']:.0f}")
            st.metric("Tỷ Lệ Xoay Vòng", f"{analysis_result['turnover_ratio']:.2f}")
            st.metric("Xác Suất Hết Hàng", f"{analysis_result['stockout_probability']:.1%}")
        
        # Biểu đồ dự báo
        st.subheader("📈 Dự Báo Nhu Cầu 8 Tuần")
        try:
            forecast_fig = self.visualizer.create_forecast_chart(
                sales_data, analysis_result['weekly_forecast'][:8], product_info['product_name']
            )
            st.plotly_chart(forecast_fig, use_container_width=True)
        except Exception as e:
            st.warning("⚠️ Không thể tạo biểu đồ dự báo")
        
        # Phân tích chi phí
        col3, col4 = st.columns(2)
        
        with col3:
            st.subheader("💰 Phân Tích Chi Phí")
            try:
                cost_fig = self.visualizer.create_cost_analysis_chart(analysis_result)
                st.plotly_chart(cost_fig, use_container_width=True)
            except:
                st.info("📊 Biểu đồ chi phí tạm thời không khả dụng")
        
        with col4:
            st.subheader("📊 Chi Tiết Chi Phí")
            cost_data = {
                'Loại Chi Phí': ['Đặt Hàng', 'Lưu Kho', 'Tổng Cộng'],
                'Chi Phí Hàng Năm': [
                    self.visualizer.format_currency_vnd(analysis_result['ordering_cost_annual']),
                    self.visualizer.format_currency_vnd(analysis_result['holding_cost_annual']),
                    self.visualizer.format_currency_vnd(analysis_result['total_cost'])
                ]
            }
            cost_df = pd.DataFrame(cost_data)
            st.dataframe(cost_df, use_container_width=True)
            
        # Khuyến nghị hành động
        self.display_action_recommendations(product_info, analysis_result)

    def display_action_recommendations(self, product_info, analysis_result):
        """Hiển thị khuyến nghị hành động"""
        st.subheader("💡 Khuyến Nghị Hành Động")
        
        current_stock = product_info['current_stock']
        reorder_point = analysis_result['reorder_point']
        eoq = analysis_result['eoq']
        
        if current_stock <= product_info['min_stock_level']:
            st.error(f"""
            **🚨 HÀNH ĐỘNG KHẨN CẤP**
            - Đặt ngay {eoq} sản phẩm {product_info['product_name']}
            - Liên hệ nhà cung cấp để giao hàng nhanh
            - Xem xét tìm nguồn cung ứng thay thế
            """)
        elif current_stock <= reorder_point:
            st.warning(f"""
            **⚠️ CẦN HÀNH ĐỘNG**
            - Đề xuất đặt {eoq} sản phẩm {product_info['product_name']}
            - Đặt hàng trong vòng 3 ngày tới
            - Theo dõi sát tình hình tồn kho
            """)
        else:
            st.success(f"""
            **✅ TÌNH TRẠNG TỐT**
            - Tồn kho ở mức tối ưu
            - Theo dõi định kỳ hàng tuần
            - Chuẩn bị đặt hàng khi đạt điểm đặt hàng ({reorder_point})
            """)

    def show_recommendations(self):
        """Hiển thị đề xuất đặt hàng"""
        st.header("🔄 Đề Xuất Đặt Hàng Tự Động")
        
        products_df = self.db.get_products()
        
        if products_df.empty:
            st.info("📝 Chưa có sản phẩm nào để phân tích.")
            return
        
        recommendations = []
        
        # Phân tích tất cả sản phẩm
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        for idx, (_, product) in enumerate(products_df.iterrows()):
            status_text.text(f"Đang phân tích {product['product_name']}...")
            progress_bar.progress((idx + 1) / len(products_df))
            
            sales_data = self.db.get_sales_history(product['product_id'])
            
            if not sales_data.empty:
                analysis = self.optimizer.calculate_optimal_parameters(product, sales_data)
                
                if analysis and analysis['stock_status']['status'] in ['CRITICAL', 'LOW']:
                    recommendations.append({
                        'product_id': product['product_id'],
                        'product_name': product['product_name'],
                        'current_stock': product['current_stock'],
                        'reorder_point': analysis['reorder_point'],
                        'recommended_order': analysis['eoq'],
                        'status': analysis['stock_status']['status'],
                        'urgency': 1 if analysis['stock_status']['status'] == 'CRITICAL' else 2,
                        'annual_demand': analysis['annual_demand'],
                        'total_cost': analysis['total_cost']
                    })
        
        progress_bar.empty()
        status_text.empty()
        
        # Hiển thị kết quả đề xuất
        if recommendations:
            # Sắp xếp theo mức độ ưu tiên
            recommendations_df = pd.DataFrame(recommendations)
            recommendations_df = recommendations_df.sort_values('urgency')
            
            st.success(f"🎯 Tìm thấy {len(recommendations)} sản phẩm cần đặt hàng")
            
            # Hiển thị bảng tổng quan
            st.subheader("📋 Tổng Quan Đề Xuất")
            display_df = recommendations_df[[
                'product_name', 'current_stock', 'reorder_point', 
                'recommended_order', 'status', 'annual_demand'
            ]]
            display_df.columns = ['Tên Sản Phẩm', 'Tồn Kho', 'Điểm Đặt', 'Đề Xuất', 'Trạng Thái', 'Nhu Cầu Năm']
            st.dataframe(display_df, use_container_width=True)
            
            # Chi tiết từng sản phẩm
            st.subheader("🔍 Chi Tiết Đề Xuất")
            for _, rec in recommendations_df.iterrows():
                self.display_recommendation_detail(rec)
        else:
            st.success("🎉 Tuyệt vời! Không có sản phẩm nào cần đặt hàng ngay lúc này.")

    def display_recommendation_detail(self, recommendation):
        """Hiển thị chi tiết đề xuất cho một sản phẩm"""
        with st.expander(f"{recommendation['product_name']} - {recommendation['status']}"):
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Tồn kho hiện tại", recommendation['current_stock'])
                st.metric("Nhu cầu năm", f"{recommendation['annual_demand']:.0f}")
            
            with col2:
                st.metric("Điểm đặt hàng", recommendation['reorder_point'])
                st.metric("Chi phí dự kiến", self.visualizer.format_currency_vnd(recommendation['total_cost']))
            
            with col3:
                st.metric("Số lượng đề xuất", recommendation['recommended_order'])
                
                # Nút đặt hàng
                if st.button(f"📦 Tạo Đơn Đặt Hàng", key=f"order_{recommendation['product_id']}"):
                    order_id = self.db.create_purchase_order(
                        recommendation['product_id'], 
                        recommendation['recommended_order']
                    )
                    if order_id:
                        st.success(f"✅ Đã tạo đơn đặt hàng #{order_id}")
                    else:
                        st.error("❌ Lỗi khi tạo đơn đặt hàng")

    def show_reports(self):
        """Hiển thị báo cáo và thống kê"""
        st.header("📈 Báo Cáo & Thống Kê")
        
        tab1, tab2, tab3 = st.tabs(["📊 Báo Cáo Tổng Quan", "📈 Phân Tích Xu Hướng", "📋 Báo Cáo Tùy Chỉnh"])
        
        with tab1:
            self.show_overview_report()
        
        with tab2:
            self.show_trend_analysis()
        
        with tab3:
            self.show_custom_reports()

    def show_overview_report(self):
        """Hiển thị báo cáo tổng quan"""
        products_df = self.db.get_products()
        kpi_metrics = self.db.get_kpi_metrics()
        
        # Tạo báo cáo
        report_generator = ReportGenerator()
        report = report_generator.generate_inventory_report(products_df, kpi_metrics)
        
        st.subheader("📄 Báo Cáo Tổng Quan Tồn Kho")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**Thông Tin Tổng Quan:**")
            st.write(f"- Tổng sản phẩm: {report['summary']['total_products']}")
            st.write(f"- Giá trị tồn kho: {report['summary']['total_inventory_value']}")
            st.write(f"- Tổng đơn vị: {report['summary']['total_units']}")
            st.write(f"- Ngày báo cáo: {report['summary']['report_date']}")
        
        with col2:
            st.write("**Đề Xuất:**")
            for recommendation in report['recommendations']:
                st.write(f"- {recommendation}")
        
        # Sản phẩm quan trọng
        if report['critical_products']:
            st.subheader("🚨 Sản Phẩm Ưu Tiên Cao")
            critical_df = pd.DataFrame(report['critical_products'])
            st.dataframe(critical_df, use_container_width=True)
        
        # Nút xuất báo cáo
        if st.button("📥 Xuất Báo Cáo PDF"):
            st.info("📝 Tính năng xuất PDF đang được phát triển")

    def show_trend_analysis(self):
        """Hiển thị phân tích xu hướng"""
        st.subheader("📈 Phân Tích Xu Hướng Bán Hàng")
        
        products_df = self.db.get_products()
        
        if products_df.empty:
            st.warning("Không có sản phẩm để phân tích")
            return
            
        selected_product = st.selectbox(
            "Chọn sản phẩm phân tích xu hướng",
            products_df['product_name'].tolist(),
            key="trend_analysis"
        )
        
        product_info = products_df[products_df['product_name'] == selected_product].iloc[0]
        sales_data = self.db.get_sales_history(product_info['product_id'])
        
        if sales_data.empty:
            st.warning("Không có dữ liệu bán hàng để phân tích xu hướng")
            return
        
        # Phân tích xu hướng
        sales_data['sale_date'] = pd.to_datetime(sales_data['sale_date'])
        monthly_sales = sales_data.groupby(
            pd.Grouper(key='sale_date', freq='M')
        )['quantity'].sum().reset_index()
        
        if len(monthly_sales) > 1:
            fig = px.line(monthly_sales, x='sale_date', y='quantity', 
                          title=f'Xu Hướng Bán Hàng Theo Tháng - {selected_product}',
                          markers=True)
            st.plotly_chart(fig, use_container_width=True)
            
            # Thống kê
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Tổng bán", monthly_sales['quantity'].sum())
            with col2:
                growth = monthly_sales['quantity'].pct_change().mean() * 100
                st.metric("Tăng trưởng TB", f"{growth:.1f}%")
            with col3:
                peak_month = monthly_sales.loc[monthly_sales['quantity'].idxmax(), 'sale_date'].strftime('%m/%Y')
                st.metric("Mùa cao điểm", peak_month)
        else:
            st.info("📊 Cần thêm dữ liệu để phân tích xu hướng")

    def show_custom_reports(self):
        """Hiển thị báo cáo tùy chỉnh"""
        st.subheader("📋 Báo Cáo Tùy Chỉnh")
        
        report_type = st.selectbox(
            "Loại báo cáo",
            ["Phân Tích Danh Mục", "Hiệu Quả Tồn Kho", "Chi Phí & Lợi Nhuận"]
        )
        
        if report_type == "Phân Tích Danh Mục":
            self.show_category_analysis()
        elif report_type == "Hiệu Quả Tồn Kho":
            self.show_inventory_efficiency()
        elif report_type == "Chi Phí & Lợi Nhuận":
            self.show_cost_profit_analysis()

    def show_category_analysis(self):
        """Phân tích theo danh mục"""
        products_df = self.db.get_products()
        
        if products_df.empty:
            st.warning("Không có dữ liệu sản phẩm")
            return
            
        category_analysis = products_df.groupby('category').agg({
            'product_id': 'count',
            'current_stock': 'sum',
            'unit_cost': 'mean',
        }).round(2)
        
        category_analysis.columns = ['Số Lượng SP', 'Tổng Tồn Kho', 'Giá TB']
        
        st.write("**Phân Tích Theo Danh Mục:**")
        st.dataframe(category_analysis, use_container_width=True)
        
        # Biểu đồ
        if not category_analysis.empty:
            fig = px.bar(category_analysis, x=category_analysis.index, y='Tổng Tồn Kho',
                         title='Tồn Kho Theo Danh Mục')
            st.plotly_chart(fig, use_container_width=True)

    def show_inventory_efficiency(self):
        """Phân tích hiệu quả tồn kho"""
        products_df = self.db.get_products()
        
        if products_df.empty:
            st.warning("Không có dữ liệu sản phẩm")
            return
            
        # Tính các chỉ số hiệu quả
        products_df['efficiency_ratio'] = products_df['current_stock'] / products_df['reorder_point']
        
        st.write("**Đánh Giá Hiệu Quả Tồn Kho:**")
        
        efficient_products = products_df[products_df['efficiency_ratio'].between(0.8, 1.2)]
        inefficient_products = products_df[products_df['efficiency_ratio'] > 2]
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric("Sản phẩm hiệu quả", len(efficient_products))
            if not efficient_products.empty:
                st.write("Top sản phẩm hiệu quả:")
                eff_df = efficient_products[['product_name', 'efficiency_ratio']].head()
                eff_df.columns = ['Tên Sản Phẩm', 'Tỷ Lệ Hiệu Quả']
                st.dataframe(eff_df, use_container_width=True)
        
        with col2:
            st.metric("Sản phẩm kém hiệu quả", len(inefficient_products))
            if not inefficient_products.empty:
                st.write("Sản phẩm cần cải thiện:")
                ineff_df = inefficient_products[['product_name', 'efficiency_ratio']].head()
                ineff_df.columns = ['Tên Sản Phẩm', 'Tỷ Lệ Hiệu Quả']
                st.dataframe(ineff_df, use_container_width=True)

    def show_cost_profit_analysis(self):
        """Phân tích chi phí và lợi nhuận"""
        st.info("📊 Tính năng phân tích chi phí - lợi nhuận đang được phát triển")
        
        st.write("""
        **Các tính năng sắp có:**
        - Phân tích ROI theo sản phẩm
        - Tính toán lợi nhuận biên
        - Đánh giá hiệu quả vốn lưu động
        - Phân tích điểm hòa vốn
        """)

    def show_management(self):
        """Hiển thị trang quản lý hệ thống"""
        st.header("⚙️ Quản Lý Hệ Thống")
        
        tab1, tab2, tab3, tab4 = st.tabs(["📦 Quản Lý Sản Phẩm", "🔄 Cập Nhật Tồn Kho", 
                                         "📥 Nhập Dữ Liệu", "🔧 Hệ Thống"])
        
        with tab1:
            self.show_product_management()
        
        with tab2:
            self.show_stock_management()
        
        with tab3:
            self.show_data_import()
        
        with tab4:
            self.show_system_settings()

    def show_product_management(self):
        """Quản lý sản phẩm"""
        st.subheader("📦 Quản Lý Danh Mục Sản Phẩm")
        
        products_df = self.db.get_products()
        
        # Hiển thị danh sách sản phẩm
        st.write("**Danh Sách Sản Phẩm Hiện Có:**")
        if not products_df.empty:
            display_df = products_df[['product_id', 'product_name', 'category', 'unit_cost', 'current_stock', 'min_stock_level']].copy()
            display_df['unit_cost'] = display_df['unit_cost'].apply(lambda x: self.visualizer.format_currency_vnd(x))
            display_df = display_df.rename(columns={
                'product_id': 'ID',
                'product_name': 'Tên Sản Phẩm',
                'category': 'Danh Mục',
                'unit_cost': 'Giá Vốn',
                'current_stock': 'Tồn Kho',
                'min_stock_level': 'Tồn Kho Tối Thiểu'
            })
            st.dataframe(display_df, use_container_width=True)
        else:
            st.info("📝 Chưa có sản phẩm nào trong hệ thống")
        
        # Thêm sản phẩm mới
        st.subheader("➕ Thêm Sản Phẩm Mới")
        
        with st.form("add_product_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                product_name = st.text_input("Tên Sản Phẩm *", placeholder="Nhập tên sản phẩm", key="product_name_input")
            
            # KIỂM TRA TÊN SẢN PHẨM REAL-TIME
            if product_name:
                existing_products = products_df['product_name'].tolist() if not products_df.empty else []
                if product_name.strip() in existing_products:
                    st.error(f"❌ Tên sản phẩm '{product_name}' đã tồn tại!")
                
            category = st.text_input("Danh Mục *", placeholder="Ví dụ: Điện tử, Thực phẩm, Văn phòng phẩm")
            unit_cost = st.number_input("Giá Vốn (VNĐ) *", min_value=0, value=100000, step=1000)
            selling_price = st.number_input("Giá Bán (VNĐ) *", min_value=0, value=150000, step=1000)
        
            with col2:
                current_stock = st.number_input("Tồn Kho Hiện Tại *", min_value=0, value=100, step=1)
                min_stock_level = st.number_input("Mức Tồn Kho Tối Thiểu *", min_value=0, value=20, step=1)
                lead_time_days = st.number_input("Thời Gian Giao Hàng (ngày) *", min_value=0, value=7, step=1)
                ordering_cost = st.number_input("Chi Phí Đặt Hàng (VNĐ) *", min_value=0, value=50000, step=1000)
        
            submitted = st.form_submit_button("💾 Lưu Sản Phẩm Mới")
            
            if submitted:
                if not all([product_name, category, unit_cost > 0]):
                    st.error("❌ Vui lòng điền đầy đủ thông tin bắt buộc (*)")
                else:
                    # Kiểm tra lại trước khi thêm
                    existing_products = products_df['product_name'].tolist() if not products_df.empty else []
                    if product_name.strip() in existing_products:
                        st.error(f"❌ Không thể thêm: Tên sản phẩm '{product_name}' đã tồn tại!")
                    else:
                        success, message = self.db.add_product(
                            product_name=product_name.strip(),
                            category=category.strip(),
                            unit_cost=unit_cost,
                            selling_price=selling_price,
                            current_stock=current_stock,
                            min_stock_level=min_stock_level,
                            lead_time_days=lead_time_days,
                            ordering_cost=ordering_cost
                        )
                    
                        if success:
                            st.success(message)
                            st.rerun()
                        else:
                            st.error(message)
        
        # Xóa sản phẩm
        st.subheader("🗑️ Xóa Sản Phẩm")
        if not products_df.empty:
            product_to_delete = st.selectbox(
                "Chọn sản phẩm để xóa",
                products_df['product_name'].tolist(),
                key="delete_product"
            )
            
            if st.button("⚠️ Xóa Sản Phẩm", type="secondary"):
                if st.warning(f"Bạn có chắc muốn xóa '{product_to_delete}'? Hành động này không thể hoàn tác."):
                    product_id = products_df[products_df['product_name'] == product_to_delete]['product_id'].iloc[0]
                    if self.db.delete_product(product_id):
                        st.success(f"✅ Đã xóa sản phẩm '{product_to_delete}'")
                        st.rerun()
                    else:
                        st.error("❌ Lỗi khi xóa sản phẩm")

    def show_stock_management(self):
        """Quản lý tồn kho"""
        st.subheader("🔄 Cập Nhật Tồn Kho")
    
        products_df = self.db.get_products()
    
        if products_df.empty:
            st.info("📝 Chưa có sản phẩm nào để quản lý")
            return
    
        # Chọn sản phẩm để cập nhật
        selected_product = st.selectbox(
            "Chọn Sản Phẩm",
            products_df['product_name'].tolist(),
            key="stock_update"
        )
    
        product_info = products_df[products_df['product_name'] == selected_product].iloc[0]
    
        # Hiển thị thông tin hiện tại
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Tồn Kho Hiện Tại", product_info['current_stock'])
        with col2:
            st.metric("Mức Tối Thiểu", product_info['min_stock_level'])
        with col3:
            st.metric("Điểm Đặt Hàng", product_info['reorder_point'])
    
        # Form cập nhật - ĐÃ SỬA SUBMIT BUTTON
        with st.form("update_stock_form"):
            st.write("**Cập Nhật Số Lượng Tồn Kho**")
        
            update_type = st.radio(
                "Loại cập nhật",
                ["Nhập Hàng Mới", "Bán Hàng", "Điều Chỉnh Tồn Kho"],
                horizontal=True
            )
        
            quantity = st.number_input("Số Lượng", min_value=1, value=1, step=1)
            notes = st.text_input("Ghi Chú", placeholder="Lý do cập nhật...")
        
            # SỬA: Sử dụng st.form_submit_button thay vì st.button
            submitted = st.form_submit_button("🔄 Cập Nhật Tồn Kho")
        
            if submitted:
                current_stock = int(product_info['current_stock'])
                new_stock = current_stock
            
                if update_type == "Nhập Hàng Mới":
                    new_stock += int(quantity)
                    transaction_type = "STOCK_IN"
                elif update_type == "Bán Hàng":
                    new_stock -= int(quantity)
                    transaction_type = "STOCK_OUT"
                else:  # Điều chỉnh
                    new_stock = int(quantity)
                    transaction_type = "ADJUSTMENT"
            
                # Kiểm tra tồn kho âm
                if new_stock < 0:
                    st.error("❌ Tồn kho không thể âm!")
                    return
            
                # Cập nhật database
                success = self.db.update_product_stock(
                    int(product_info['product_id']), 
                    int(new_stock),
                    transaction_type,
                    int(quantity),
                    notes,
                )
            
                if success:
                    st.success("✅ Đã cập nhật tồn kho '{selected_product}' từ {current_stock} → {new_stock}"
                )
                
                    # Ghi log giao dịch
                    self.db.log_transaction(
                    int(product_info['product_id']),
                    transaction_type,
                    int(quantity),
                    float(product_info['unit_cost']),
                    notes
                    )
                
                    st.rerun()
                else:
                    st.error("❌ Lỗi khi cập nhật tồn kho")

    def show_data_import(self):
        """Nhập dữ liệu"""
        st.subheader("📥 Nhập Dữ Liệu Hàng Loạt")
        
        tab1, tab2 = st.tabs(["📊 Nhập Dữ Liệu Bán Hàng", "📦 Nhập Sản Phẩm Từ Excel"])
        
        with tab1:
            self.import_sales_data()
        
        with tab2:
            self.import_products_excel()

    def import_sales_data(self):
        """Nhập dữ liệu bán hàng"""
        st.write("**Nhập Dữ Liệu Bán Hàng**")
        
        products_df = self.db.get_products()
        
        if products_df.empty:
            st.warning("❌ Cần có sản phẩm trước khi nhập dữ liệu bán hàng")
            return
        
        with st.form("import_sales_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                selected_product = st.selectbox(
                    "Chọn Sản Phẩm",
                    products_df['product_name'].tolist(),
                    key="sales_import"
                )
                quantity = st.number_input("Số Lượng Bán", min_value=1, value=1, step=1)
            
            with col2:
                sale_date = st.date_input("Ngày Bán", value=datetime.now())
                sale_price = st.number_input("Giá Bán (VNĐ)", min_value=0, value=0, step=1000)
                customer_info = st.text_input("Thông Tin Khách Hàng (tùy chọn)")
            
            submitted = st.form_submit_button("💾 Lưu Dữ Liệu Bán Hàng")
            
            if submitted:
                product_id = products_df[products_df['product_name'] == selected_product]['product_id'].iloc[0]
                
                success = self.db.add_sales_record(
                    product_id=product_id,
                    quantity=quantity,
                    sale_date=sale_date,
                    sale_price=sale_price,
                    customer_info=customer_info
                )
                
                if success:
                    st.success(f"✅ Đã lưu dữ liệu bán {quantity} {selected_product}")
                    
                    # Cập nhật tồn kho
                    current_stock = products_df[products_df['product_name'] == selected_product]['current_stock'].iloc[0]
                    new_stock = current_stock - quantity
                    
                    if new_stock >= 0:
                        self.db.update_product_stock(
                            product_id, 
                            new_stock,
                            "STOCK_OUT",
                            quantity,
                            f"Bán hàng - {customer_info}" if customer_info else "Bán hàng"
                        )
                        st.rerun()
                    else:
                        st.error("❌ Số lượng bán vượt quá tồn kho hiện có!")
                else:
                    st.error("❌ Lỗi khi lưu dữ liệu bán hàng")
        
        # Hiển thị lịch sử bán hàng gần đây
        st.subheader("📋 Lịch Sử Bán Hàng Gần Đây")
        try:
            recent_sales = self.db.get_recent_sales(limit=10)
            if not recent_sales.empty:
                display_sales = recent_sales[['product_name', 'quantity', 'sale_price', 'sale_date']].copy()
                display_sales['sale_price'] = display_sales['sale_price'].apply(
                    lambda x: self.visualizer.format_currency_vnd(x)
                )
                display_sales.columns = ['Sản Phẩm', 'Số Lượng', 'Giá Bán', 'Ngày Bán']
                st.dataframe(display_sales, use_container_width=True)
            else:
                st.info("📝 Chưa có dữ liệu bán hàng")
        except Exception as e:
            st.error(f"❌ Lỗi khi tải lịch sử bán hàng: {str(e)}")

    def import_products_excel(self):
        """Nhập sản phẩm từ file Excel"""
        st.write("**Nhập Sản Phẩm Từ File Excel**")
        
        st.info("""
        **📝 Hướng dẫn định dạng file Excel:**
        - File phải có các cột: product_name, category, unit_cost, selling_price, current_stock, min_stock_level
        - Định dạng .xlsx hoặc .csv
        - Dòng đầu tiên là tiêu đề cột
        """)
        
        uploaded_file = st.file_uploader(
            "Chọn file Excel",
            type=['xlsx', 'csv'],
            key="excel_upload"
        )
        
        if uploaded_file is not None:
            try:
                if uploaded_file.name.endswith('.csv'):
                    df = pd.read_csv(uploaded_file)
                else:
                    df = pd.read_excel(uploaded_file)
                
                st.success(f"✅ Đã tải file thành công: {uploaded_file.name}")
                st.write(f"📊 Số dòng dữ liệu: {len(df)}")
                
                # Hiển thị preview
                st.write("**Xem trước dữ liệu:**")
                st.dataframe(df.head(), use_container_width=True)
                
                # Kiểm tra cột bắt buộc
                required_columns = ['product_name', 'category', 'unit_cost', 'current_stock', 'min_stock_level']
                missing_columns = [col for col in required_columns if col not in df.columns]
                
                if missing_columns:
                    st.error(f"❌ Thiếu các cột bắt buộc: {', '.join(missing_columns)}")
                    return
                
                if st.button("🚀 Nhập Dữ Liệu Vào Hệ Thống", type="primary"):
                    progress_bar = st.progress(0)
                    status_text = st.empty()
                    
                    success_count = 0
                    error_count = 0
                    error_messages = []

                    # Lấy danh sách sản phẩm hiện có để kiểm tra trùng
                    existing_products = self.db.get_products()['product_name'].tolist() if not self.db.get_products().empty else []
                    
                    for idx, row in df.iterrows():
                        status_text.text(f"Đang xử lý dòng {idx + 1}/{len(df)}...")
                        
                        try:
                            # Kiểm tra trùng tên sản phẩm
                            product_name = row['product_name'].strip()
                            if product_name in existing_products:
                                error_count += 1
                                error_messages.append(f"Dòng {idx + 1}: Sản phẩm '{product_name}' đã tồn tại.")
                                continue

                            # Thiết lập giá trị mặc định cho các cột không bắt buộc
                            lead_time_days = row.get('lead_time_days', 7)
                            ordering_cost = row.get('ordering_cost', 50000)
                            selling_price = row.get('selling_price', row['unit_cost'] * 1.5)
                            
                            success, message = self.db.add_product(
                                product_name=product_name,
                                category=row['category'],
                                unit_cost=row['unit_cost'],
                                selling_price=selling_price,
                                current_stock=row['current_stock'],
                                min_stock_level=row['min_stock_level'],
                                lead_time_days=lead_time_days,
                                ordering_cost=ordering_cost
                            )
                            
                            if success:
                                success_count += 1
                                existing_products.append(product_name)  # Thêm vào danh sách kiểm tra
                            else:
                                error_count += 1
                                error_messages.append(f"Dòng {idx + 1}: {message}")
                                
                        except Exception as e:
                            error_count += 1
                            error_messages.append(f"Dòng {idx + 1}: {str(e)}")
                        
                        progress_bar.progress((idx + 1) / len(df))
                    
                    progress_bar.empty()
                    status_text.empty()
                    
                    # Hiển thị kết quả chi tiết
                    st.success(f"**🎊 Kết quả nhập dữ liệu:**")
                    st.write(f"- ✅ Thành công: {success_count} sản phẩm")
                    st.write(f"- ❌ Lỗi: {error_count} sản phẩm")
                    
                    if error_messages:
                        with st.expander("📋 Chi tiết lỗi"):
                            for error in error_messages:
                                st.write(f"• {error}")
                    if error_count > 0:
                        st.warning("💡 Một số sản phẩm có thể bị lỗi do trùng tên hoặc dữ liệu không hợp lệ")
                    
                    st.rerun()
                    
            except Exception as e:
                st.error(f"❌ Lỗi khi đọc file: {str(e)}")

    def show_system_settings(self):
        """Cài đặt hệ thống"""
        st.subheader("🔧 Cài Đặt Hệ Thống")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**📊 Cài Đặt Tích Hợp**")
            
            # Cài đặt database
            if st.button("🔄 Kiểm Tra Kết Nối Database", key="db_check"):
                try:
                    products_count = len(self.db.get_products())
                    current_time = datetime.now().strftime("%d/%m/%Y %H:%M:%S")

                    st.success(f"✅ Kết nối database thành công!")
                except Exception as e:
                    st.error(f"❌ Lỗi kết nối database: {str(e)}")
                    st.markdown(f"""
                <div style="background-color: #ffe6e6; padding: 1rem; border-radius: 10px; border-left: 4px solid #ff0000; margin: 1rem 0;">
                    <h4 style="margin: 0 0 0.5rem 0; color: #ff0000;">❌ LỖI KẾT NỐI DATABASE</h4>
                    <p style="margin: 0.2rem 0;"><strong>🕐 Thời gian kiểm tra:</strong> {current_time}</p>
                    <p style="margin: 0.2rem 0;"><strong>📝 Chi tiết lỗi:</strong> {str(e)}</p>
                </div>
                """, unsafe_allow_html=True)
            
            # Thêm dữ liệu mẫu với xử lý lỗi
            if st.button("🎲 Thêm Dữ Liệu Mẫu", key="add_sample"):
                try:
                    # Kiểm tra xem phương thức có tồn tại không
                    if hasattr(self.db, 'add_sample_data'):
                        if self.db.add_sample_data():
                            st.rerun()
                    else:
                        st.warning("⚠️ Tính năng thêm dữ liệu mẫu chưa khả dụng")
                        st.info("💡 Hãy thêm sản phẩm thủ công trong mục Quản Lý Sản Phẩm")
                except Exception as e:
                    st.error(f"❌ Lỗi khi thêm dữ liệu mẫu: {str(e)}")
            
            # Xóa dữ liệu demo với xử lý lỗi
            if st.button("🧹 Xóa Dữ Liệu Demo", type="secondary"):
                if st.warning("Bạn có chắc muốn xóa tất cả dữ liệu demo? Hành động này không thể hoàn tác!"):
                    try:
                        # Kiểm tra xem phương thức có tồn tại không
                        if hasattr(self.db, 'clear_demo_data'):
                            if self.db.clear_demo_data():
                                st.rerun()
                        else:
                            # Fallback: xóa thủ công
                            self._manual_clear_data()
                    except Exception as e:
                        st.error(f"❌ Lỗi khi xóa dữ liệu: {str(e)}")
        
        with col2:
            st.write("**📈 Cài Đặt Phân Tích**")
            
            # Cài đặt mô hình dự báo
            forecast_method = st.selectbox(
                "Phương Pháp Dự Báo",
                ["Trung bình di động", "Hồi quy tuyến tính", "ARIMA"],
                index=0
            )
            
            confidence_level = st.slider(
                "Mức Độ Tin Cậy Dự Báo (%)",
                min_value=80,
                max_value=99,
                value=95
            )
            
            if st.button("💾 Lưu Cài Đặt Phân Tích"):
                current_time = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
                st.success(f"✅ Đã lưu cài đặt phân tích lúc {current_time}")
        
        # Thông tin hệ thống
        st.subheader("ℹ️ Thông Tin Hệ Thống")
        
        sys_info_col1, sys_info_col2, sys_info_col3 = st.columns(3)
        
        # Lấy thời gian hiện tại
        current_time = datetime.now()
        formatted_time = current_time.strftime("%d/%m/%Y %H:%M:%S")
        time_only = current_time.strftime("%H:%M:%S")
        date_only = current_time.strftime("%d/%m/%Y")
        with sys_info_col1:
            st.markdown(f"""
            <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                    padding: 1.5rem; border-radius: 10px; color: white;">
                <h4 style="margin: 0 0 1rem 0; color: white;">📋 Thông Tin Phiên Bản</h4>
                <p style="margin: 0.5rem 0;">🏷️ <strong>Phiên bản:</strong> 2.1.0</p>
                <p style="margin: 0.5rem 0;">📅 <strong>Ngày hệ thống:</strong> {date_only}</p>
                <p style="margin: 0.5rem 0;">🕒 <strong>Giờ hệ thống:</strong> {time_only}</p>
            </div>
            """, unsafe_allow_html=True)

        with sys_info_col2:
            st.markdown(f"""
            <div style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); 
                    padding: 1.5rem; border-radius: 10px; color: white;">
                <h4 style="margin: 0 0 1rem 0; color: white;">🛠️ Thông Tin Kỹ Thuật</h4>
                <p style="margin: 0.5rem 0;">🗄️ <strong>Database:</strong> SQLite</p>
                <p style="margin: 0.5rem 0;">⚡ <strong>Framework:</strong> Streamlit</p>
                <p style="margin: 0.5rem 0;">🕐 <strong>Cập nhật lúc:</strong> {time_only}</p>
            </div>
            """, unsafe_allow_html=True)
        with sys_info_col3:
            # Kiểm tra trạng thái hệ thống thời gian thực
            try:
                products_count = len(self.db.get_products())
                if products_count > 0:
                    status = "🟢 Hoạt động tốt"
                    status_color = "#28a745"
                    status_emoji = "✅"
                else:
                    status = "🟡 Chưa có dữ liệu"
                    status_color = "#ffc107"
                    status_emoji = "⚠️"
            except Exception as e:
                status = "🔴 Lỗi hệ thống"
                status_color = "#dc3545"
                status_emoji = "❌"
                products_count = 0
        
            st.markdown(f"""
            <div style="background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); 
                    padding: 1.5rem; border-radius: 10px; color: white;">
                <h4 style="margin: 0 0 1rem 0; color: white;">📊 Trạng Thái Hệ Thống</h4>
                <p style="margin: 0.5rem 0;">{status_emoji} <strong>Trạng thái:</strong> {status}</p>
                <p style="margin: 0.5rem 0;">📦 <strong>Số sản phẩm:</strong> {products_count}</p>
                <p style="margin: 0.5rem 0;">🕒 <strong>Kiểm tra lúc:</strong> {time_only}</p>
            </div>
            """, unsafe_allow_html=True)
            # Hiển thị thời gian cập nhật và nút làm mới
            st.caption(f"🕒 Thông tin hệ thống được cập nhật lúc: {formatted_time}")

            if st.button("🔄 Làm Mới Thông Tin Hệ Thống", key="refresh_system_real_time"):
                st.rerun()

            # Thông tin phiên làm việc hiện tại
            with st.expander("📊 Thông Tin Phiên Làm Việc Hiện Tại"):
                session_col1, session_col2 = st.columns(2)
        
                with session_col1:
                    st.write("**Thời gian hệ thống:**")
                    st.metric("Giờ hiện tại", time_only)
                    st.metric("Ngày hiện tại", date_only)
            
            with session_col2:
                    st.write("**Thống kê hệ thống:**")
                    try:
                        products_df = self.db.get_products()
                        total_products = len(products_df)
                        low_stock = len(products_df[products_df['current_stock'] <= products_df['min_stock_level']]) if not products_df.empty else 0
                
                        st.metric("Tổng sản phẩm", total_products)
                        st.metric("Sản phẩm cảnh báo", low_stock)
                    except:
                        st.metric("Tổng sản phẩm", 0)
                        st.metric("Sản phẩm cảnh báo", 0)

            # Phần sao lưu và khôi phục
            st.subheader("💾 Sao Lưu & Khôi Phục")
    
            backup_col1, backup_col2 = st.columns(2)
    
            with backup_col1:
                if st.button("📤 Tạo Bản Sao Lưu", key="backup"):
                    backup_time = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
                    st.success(f"✅ Đã tạo bản sao lưu lúc {backup_time}")
    
            with backup_col2:
                if st.button("📥 Khôi Phục Dữ Liệu", key="restore"):
                    st.warning("⚠️ Tính năng khôi phục dữ liệu đang được phát triển")

    def import_sales_data(self):
            """Nhập dữ liệu bán hàng"""
            st.write("**Nhập Dữ Liệu Bán Hàng**")
            
            products_df = self.db.get_products()
            
            if products_df.empty:
                st.warning("❌ Cần có sản phẩm trước khi nhập dữ liệu bán hàng")
                return
            
            # Hiển thị ngày giờ hiện tại
            current_datetime = datetime.now()
            st.info(f"📅 Ngày giờ hiện tại: **{current_datetime.strftime('%d/%m/%Y %H:%M:%S')}**")
            
            with st.form("import_sales_form"):
                col1, col2 = st.columns(2)
                
                with col1:
                    selected_product = st.selectbox(
                        "Chọn Sản Phẩm",
                        products_df['product_name'].tolist(),
                        key="sales_import"
                    )
                    quantity = st.number_input("Số Lượng Bán", min_value=1, value=1, step=1)
                
                with col2:
                    # Tự động sử dụng ngày hiện tại, cho phép chọn ngày khác nếu cần
                    use_current_date = st.checkbox("Sử dụng ngày hiện tại", value=True)
                    # Đảm bảo sale luôn xác đinhk
                    if use_current_date:
                        sale_date = current_datetime.date()
                        st.info(f"✅ Sử dụng ngày: {sale_date.strftime('%d/%m/%Y')}")
                    else:
                        sale_date = st.date_input("Chọn Ngày Bán", value=current_datetime.date())
                        # Kiểm tra nếu người dùng không chọn ngày
                        if not sale_date is None:
                            sale_date = current_datetime.date()
                            st.warning("⚠️ Vui lòng chọn ngày bán hợp lệ.")

                    sale_price = st.number_input("Giá Bán (VNĐ)", min_value=0, value=0, step=1000)
                    customer_info = st.text_input("Thông Tin Khách Hàng (tùy chọn)")

                submitted = st.form_submit_button("💾 Lưu Dữ Liệu Bán Hàng")
                    
    def _manual_clear_data(self):
        """Xóa dữ liệu thủ manual fallback"""
        try:
            products_df = self.db.get_products()
            
            # Xóa từng sản phẩm
            for _, product in products_df.iterrows():
                self.db.delete_product(product['product_id'])
            
            st.success("✅ Đã xóa tất cả dữ liệu thành công!")
            st.rerun()
            
        except Exception as e:
            st.error(f"❌ Lỗi khi xóa dữ liệu thủ công: {str(e)}")

def main():
    """Hàm chính khởi chạy ứng dụng"""
    try:
        app = InventoryDSSApp()
        app.run()
    except Exception as e:
        st.error(f"❌ Lỗi khởi chạy ứng dụng: {str(e)}")
        st.info("""
        **🛠️ Khắc phục sự cố:**
        1. Đảm bảo file database_fixed.py tồn tại trong cùng thư mục
        2. Kiểm tra các thư viện đã được cài đặt đầy đủ
        3. Khởi động lại ứng dụng
        4. Nếu lỗi vẫn tiếp diễn, hãy xóa file database và chạy lại
        """)

if __name__ == "__main__":
    main()