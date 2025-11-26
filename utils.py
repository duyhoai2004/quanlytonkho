import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import streamlit as st

class VisualizationUtils:
    def __init__(self):
        pass
    
    def format_currency_vnd(self, amount):
        """Định dạng tiền VND"""
        if pd.isna(amount) or amount == 0:
            return "0 ₫"
        return f"{amount:,.0f} ₫".replace(",", ".")
    
    def create_inventory_dashboard(self, products_df):
        """Tạo dashboard tồn kho chi tiết"""
        try:
            if products_df.empty:
                return self._create_empty_dashboard()
            
            # Tạo subplots
            from plotly.subplots import make_subplots
            fig = make_subplots(
                rows=2, cols=2,
                subplot_titles=('📊 Phân Bố Tồn Kho Theo Danh Mục', 
                              '🚨 Tình Trạng Tồn Kho',
                              '💰 Top Sản Phẩm Giá Trị Cao',
                              '📈 Phân Tích ABC'),
                specs=[[{"type": "pie"}, {"type": "bar"}],
                       [{"type": "bar"}, {"type": "scatter"}]]
            )
            
            # 1. Biểu đồ tròn phân bố danh mục
            category_stock = products_df.groupby('category')['current_stock'].sum()
            if not category_stock.empty:
                fig.add_trace(
                    go.Pie(labels=category_stock.index, values=category_stock.values,
                          name="Phân bố danh mục", hole=0.4),
                    row=1, col=1
                )
            
            # 2. Biểu đồ trạng thái tồn kho
            status_counts = self._calculate_stock_status(products_df)
            if status_counts:
                fig.add_trace(
                    go.Bar(x=list(status_counts.keys()), y=list(status_counts.values()),
                          marker_color=['#ff6b6b', '#ffd93d', '#1dd1a1']),
                    row=1, col=2
                )
            
            # 3. Top sản phẩm giá trị cao
            products_df['inventory_value'] = products_df['current_stock'] * products_df['unit_cost']
            top_products = products_df.nlargest(5, 'inventory_value')
            if not top_products.empty:
                fig.add_trace(
                    go.Bar(x=top_products['product_name'], 
                          y=top_products['inventory_value'],
                          marker_color='#667eea'),
                    row=2, col=1
                )
            
            # 4. Phân tích ABC (giả lập)
            try:
                abc_data = self._create_abc_analysis(products_df)
                if abc_data is not None:
                    fig.add_trace(
                        go.Scatter(x=abc_data['cumulative_percent'], 
                                  y=abc_data['value_percent'],
                                  mode='lines+markers',
                                  name='Phân tích ABC',
                                  line=dict(color='#764ba2')),
                        row=2, col=2
                    )
            except:
                pass
            
            fig.update_layout(height=600, showlegend=False, 
                            title_text="📦 Dashboard Phân Tích Tồn Kho Chi Tiết")
            return fig
            
        except Exception as e:
            return self._create_error_visualization(str(e))
    
    def create_simple_dashboard(self, products_df, kpi_metrics):
        """Tạo dashboard đơn giản - ĐÃ ĐƯỢC THÊM VÀO"""
        try:
            if products_df.empty:
                return self._create_empty_dashboard("Chưa có dữ liệu sản phẩm")
            
            # Tạo figure với 2 subplot đơn giản
            fig = go.Figure()
            
            # 1. Biểu đồ thanh hiển thị top 10 sản phẩm theo tồn kho
            top_products = products_df.nlargest(10, 'current_stock')
            
            fig.add_trace(go.Bar(
                x=top_products['product_name'],
                y=top_products['current_stock'],
                name='Tồn kho hiện tại',
                marker_color='#3498db'
            ))
            
            # Thêm đường reorder point
            fig.add_trace(go.Scatter(
                x=top_products['product_name'],
                y=top_products['reorder_point'],
                mode='markers+lines',
                name='Điểm đặt hàng',
                line=dict(color='#e74c3c', dash='dash'),
                marker=dict(size=8, symbol='diamond')
            ))
            
            fig.update_layout(
                title='📊 Top 10 Sản Phẩm Tồn Kho Cao Nhất',
                xaxis_title='Sản phẩm',
                yaxis_title='Số lượng',
                height=400,
                showlegend=True
            )
            
            return fig
            
        except Exception as e:
            return self._create_error_visualization(f"Lỗi tạo dashboard đơn giản: {str(e)}")
    
    def create_forecast_chart(self, sales_data, weekly_forecast, product_name):
        """Tạo biểu đồ dự báo"""
        try:
            if sales_data.empty or not weekly_forecast:
                return self._create_empty_dashboard("Không đủ dữ liệu dự báo")
            
            fig = go.Figure()
            
            # Dữ liệu lịch sử
            if 'sale_date' in sales_data.columns and 'quantity' in sales_data.columns:
                sales_data = sales_data.sort_values('sale_date')
                fig.add_trace(go.Scatter(
                    x=sales_data['sale_date'],
                    y=sales_data['quantity'],
                    mode='lines+markers',
                    name='Lịch sử bán hàng',
                    line=dict(color='#3498db')
                ))
            
            # Dữ liệu dự báo
            weeks = list(range(1, len(weekly_forecast) + 1))
            fig.add_trace(go.Scatter(
                x=weeks,
                y=weekly_forecast,
                mode='lines+markers',
                name='Dự báo',
                line=dict(color='#e74c3c', dash='dot')
            ))
            
            fig.update_layout(
                title=f'📈 Dự Báo Nhu Cầu - {product_name}',
                xaxis_title='Tuần',
                yaxis_title='Số lượng dự báo',
                height=400
            )
            
            return fig
            
        except Exception as e:
            return self._create_error_visualization(f"Lỗi tạo biểu đồ dự báo: {str(e)}")
    
    def create_cost_analysis_chart(self, analysis_result):
        """Tạo biểu đồ phân tích chi phí"""
        try:
            if not analysis_result:
                return self._create_empty_dashboard("Không có dữ liệu phân tích chi phí")
            
            cost_types = ['Chi phí đặt hàng', 'Chi phí lưu kho', 'Tổng chi phí']
            cost_values = [
                analysis_result.get('ordering_cost_annual', 0),
                analysis_result.get('holding_cost_annual', 0),
                analysis_result.get('total_cost', 0)
            ]
            
            fig = go.Figure(data=[go.Pie(
                labels=cost_types,
                values=cost_values,
                hole=0.4,
                marker_colors=['#ff6b6b', '#ffd93d', '#1dd1a1']
            )])
            
            fig.update_layout(
                title='💰 Phân Bố Chi Phí Tồn Kho',
                height=400
            )
            
            return fig
            
        except Exception as e:
            return self._create_error_visualization(f"Lỗi tạo biểu đồ chi phí: {str(e)}")
    
    def _calculate_stock_status(self, products_df):
        """Tính toán trạng thái tồn kho"""
        try:
            critical = len(products_df[products_df['current_stock'] <= products_df['min_stock_level']])
            low = len(products_df[
                (products_df['current_stock'] > products_df['min_stock_level']) & 
                (products_df['current_stock'] <= products_df['reorder_point'])
            ])
            good = len(products_df[products_df['current_stock'] > products_df['reorder_point']])
            
            return {'🚨 Nguy cấp': critical, '⚠️ Thấp': low, '✅ Tốt': good}
        except:
            return {'🚨 Nguy cấp': 0, '⚠️ Thấp': 0, '✅ Tốt': 0}
    
    def _create_abc_analysis(self, products_df):
        """Tạo dữ liệu phân tích ABC (giả lập)"""
        try:
            if products_df.empty:
                return None
            
            products_df = products_df.copy()
            products_df['value'] = products_df['current_stock'] * products_df['unit_cost']
            products_df = products_df.sort_values('value', ascending=False)
            
            products_df['cumulative_value'] = products_df['value'].cumsum()
            total_value = products_df['value'].sum()
            
            products_df['value_percent'] = (products_df['value'] / total_value) * 100
            products_df['cumulative_percent'] = (products_df['cumulative_value'] / total_value) * 100
            
            return products_df
        except:
            return None
    
    def _create_empty_dashboard(self, message="Không có dữ liệu để hiển thị"):
        """Tạo dashboard trống với thông báo"""
        fig = go.Figure()
        fig.add_annotation(
            text=message,
            xref="paper", yref="paper",
            x=0.5, y=0.5,
            showarrow=False,
            font=dict(size=16, color="gray")
        )
        fig.update_layout(
            height=400,
            xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            yaxis=dict(showgrid=False, zeroline=False, showticklabels=False)
        )
        return fig
    
    def _create_error_visualization(self, error_message):
        """Tạo visualization lỗi"""
        fig = go.Figure()
        fig.add_annotation(
            text=f"❌ Lỗi: {error_message}",
            xref="paper", yref="paper",
            x=0.5, y=0.5,
            showarrow=False,
            font=dict(size=14, color="red")
        )
        fig.update_layout(
            height=400,
            xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            yaxis=dict(showgrid=False, zeroline=False, showticklabels=False)
        )
        return fig

class ReportGenerator:
    def __init__(self):
        pass
    
    def generate_inventory_report(self, products_df, kpi_metrics):
        """Tạo báo cáo tồn kho"""
        report = {
            'summary': {
                'total_products': len(products_df),
                'total_inventory_value': self._format_currency(kpi_metrics.get('total_value', 0)),
                'total_units': kpi_metrics.get('total_units', 0),
                'report_date': datetime.now().strftime('%d/%m/%Y %H:%M')
            },
            'critical_products': [],
            'recommendations': []
        }
        
        # Sản phẩm quan trọng
        if not products_df.empty:
            critical_products = products_df[
                products_df['current_stock'] <= products_df['min_stock_level']
            ]
            for _, product in critical_products.iterrows():
                report['critical_products'].append({
                    'Tên sản phẩm': product['product_name'],
                    'Tồn kho': product['current_stock'],
                    'Mức tối thiểu': product['min_stock_level']
                })
        
        # Đề xuất
        if len(products_df) > 0:
            low_stock_count = len(products_df[
                products_df['current_stock'] <= products_df['min_stock_level']
            ])
            if low_stock_count > 0:
                report['recommendations'].append(
                    f"Cần đặt hàng khẩn cấp cho {low_stock_count} sản phẩm"
                )
            
            total_value = kpi_metrics.get('total_value', 0)
            if total_value > 100000000:  # 100 triệu
                report['recommendations'].append(
                    "Xem xét giảm mức tồn kho để tối ưu vốn lưu động"
                )
        
        return report
    
    def _format_currency(self, amount):
        """Định dạng tiền tệ"""
        return f"{amount:,.0f} ₫".replace(",", ".")

class DataValidator:
    def __init__(self):
        pass
    
    def validate_product_data(self, product_data):
        """Validate dữ liệu sản phẩm"""
        errors = []
        
        if not product_data.get('product_name') or len(product_data['product_name'].strip()) == 0:
            errors.append("Tên sản phẩm không được để trống")
        
        if not product_data.get('category') or len(product_data['category'].strip()) == 0:
            errors.append("Danh mục không được để trống")
        
        if product_data.get('unit_cost', 0) <= 0:
            errors.append("Giá vốn phải lớn hơn 0")
        
        if product_data.get('current_stock', 0) < 0:
            errors.append("Tồn kho không được âm")
        
        if product_data.get('min_stock_level', 0) < 0:
            errors.append("Mức tồn kho tối thiểu không được âm")
        
        return errors
    
    def validate_sales_data(self, sales_data):
        """Validate dữ liệu bán hàng"""
        errors = []
        
        if sales_data.get('quantity', 0) <= 0:
            errors.append("Số lượng bán phải lớn hơn 0")
        
        if sales_data.get('sale_price', 0) < 0:
            errors.append("Giá bán không được âm")
        
        return errors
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
                st.success(f"✅ Kết nối database thành công! Có {products_count} sản phẩm")
            except Exception as e:
                st.error(f"❌ Lỗi kết nối database: {str(e)}")
        
        # Thêm dữ liệu mẫu
        if st.button("🎲 Thêm Dữ Liệu Mẫu", key="add_sample"):
            if self.db.add_sample_data():
                st.rerun()
        
        # Xóa dữ liệu demo
        if st.button("🧹 Xóa Dữ Liệu Demo", type="secondary"):
            if st.warning("Bạn có chắc muốn xóa tất cả dữ liệu demo? Hành động này không thể hoàn tác!"):
                if self.db.clear_demo_data():
                    st.rerun()
    