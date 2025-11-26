import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.model_selection import train_test_split
import warnings
warnings.filterwarnings('ignore')

class DemandForecaster:
    def __init__(self):
        self.model = RandomForestRegressor(n_estimators=100, random_state=42, max_depth=10)
        self.is_trained = False
    
    def prepare_features(self, df):
        """Chuẩn bị features cho mô hình dự báo - PHIÊN BẢN SỬA LỖI"""
        if df.empty or len(df) < 5:
            return pd.DataFrame()
            
        try:
            df = df.copy()
            df['sale_date'] = pd.to_datetime(df['sale_date'])
            df = df.set_index('sale_date')
            
            # Resample theo tuần
            weekly_sales = df['quantity'].resample('W').sum().reset_index()
            
            if len(weekly_sales) < 4:
                return pd.DataFrame()
            
            # Tạo features cơ bản - ĐƠN GIẢN HÓA
            weekly_sales['month'] = weekly_sales['sale_date'].dt.month
            weekly_sales['week_of_year'] = weekly_sales['sale_date'].dt.isocalendar().week
            
            # Chỉ tạo 2 lag features thay vì 4
            weekly_sales['lag_1'] = weekly_sales['quantity'].shift(1)
            weekly_sales['lag_2'] = weekly_sales['quantity'].shift(2)
            
            # Rolling statistics đơn giản
            weekly_sales['rolling_mean_4'] = weekly_sales['quantity'].rolling(4, min_periods=1).mean()
            
            # Mùa vụ đơn giản
            weekly_sales['is_holiday_season'] = weekly_sales['month'].isin([11, 12]).astype(int)
            
            return weekly_sales.dropna()
            
        except Exception as e:
            print(f"Lỗi khi chuẩn bị features: {e}")
            return pd.DataFrame()
    
    def train(self, sales_data):
        """Huấn luyện mô hình dự báo - PHIÊN BẢN AN TOÀN"""
        if len(sales_data) < 8:  # Giảm ngưỡng từ 20 xuống 8
            self.is_trained = False
            return {"error": "Không đủ dữ liệu để huấn luyện", "data_points": len(sales_data)}
        
        prepared_data = self.prepare_features(sales_data)
        
        if len(prepared_data) < 4:  # Giảm ngưỡng từ 8 xuống 4
            self.is_trained = False
            return {"error": "Không đủ dữ liệu sau khi xử lý", "prepared_points": len(prepared_data)}
        
        try:
            # Features đơn giản hóa
            features = ['month', 'week_of_year', 'lag_1', 'lag_2', 'rolling_mean_4', 'is_holiday_season']
            
            # Chỉ sử dụng features có sẵn
            available_features = [f for f in features if f in prepared_data.columns]
            
            if len(available_features) < 2:
                return {"error": "Không đủ features để huấn luyện"}
            
            X = prepared_data[available_features]
            y = prepared_data['quantity']
            
            # Huấn luyện mô hình
            self.model.fit(X, y)
            self.is_trained = True
            
            return {
                'status': 'success',
                'training_samples': len(X),
                'features_used': available_features
            }
            
        except Exception as e:
            return {"error": f"Lỗi khi huấn luyện: {str(e)}"}
    
    def forecast(self, sales_data, periods=8):  # Giảm periods từ 12 xuống 8
        """Dự báo nhu cầu - PHIÊN BẢN DỰ PHÒNG"""
        try:
            # Thử dùng mô hình ML
            if not self.is_trained:
                training_result = self.train(sales_data)
                if "error" in training_result:
                    return self.simple_forecast(sales_data, periods)
            
            prepared_data = self.prepare_features(sales_data)
            if len(prepared_data) < 2:  # Giảm ngưỡng
                return self.simple_forecast(sales_data, periods)
            
            features = ['month', 'week_of_year', 'lag_1', 'lag_2', 'rolling_mean_4', 'is_holiday_season']
            available_features = [f for f in features if f in prepared_data.columns]
            
            if len(available_features) == 0:
                return self.simple_forecast(sales_data, periods)
            
            # Lấy dữ liệu gần nhất
            last_data = prepared_data.iloc[-1:].copy()
            forecasts = []
            
            for i in range(periods):
                try:
                    next_pred = self.model.predict(last_data[available_features])[0]
                    forecasts.append(max(1, int(next_pred)))
                    
                    # Cập nhật features đơn giản
                    if 'lag_1' in available_features:
                        last_data['lag_1'] = next_pred
                    if 'lag_2' in available_features and 'lag_1' in last_data.columns:
                        last_data['lag_2'] = last_data['lag_1'].values[0]
                        
                except Exception as e:
                    # Fallback nếu có lỗi prediction
                    avg_demand = prepared_data['quantity'].mean() if not prepared_data.empty else 10
                    forecasts.append(max(1, int(avg_demand)))
            
            return forecasts
            
        except Exception as e:
            print(f"Lỗi trong forecast: {e}")
            return self.simple_forecast(sales_data, periods)
    
    def simple_forecast(self, sales_data, periods=8):
        """Phương pháp dự báo đơn giản - LUÔN HOẠT ĐỘNG"""
        try:
            if sales_data.empty:
                return [10] * periods  # Giá trị mặc định an toàn
            
            # Đảm bảo có dữ liệu
            df = sales_data.copy()
            if 'sale_date' not in df.columns or 'quantity' not in df.columns:
                return [10] * periods
                
            df['sale_date'] = pd.to_datetime(df['sale_date'], errors='coerce')
            df = df.dropna(subset=['sale_date'])
            
            if df.empty:
                return [10] * periods
                
            df = df.set_index('sale_date')
            
            # Sử dụng trung bình đơn giản
            weekly_sales = df['quantity'].resample('W').sum()
            
            if len(weekly_sales) == 0:
                avg_sales = df['quantity'].mean() if not df.empty else 10
                return [max(1, int(avg_sales))] * periods
            
            # Trung bình 4 tuần gần nhất
            recent_avg = weekly_sales.tail(4).mean() if len(weekly_sales) >= 4 else weekly_sales.mean()
            
            return [max(1, int(recent_avg))] * periods
            
        except Exception as e:
            print(f"Lỗi trong simple_forecast: {e}")
            return [10] * periods  # Luôn trả về giá trị mặc định

class InventoryOptimizer:
    def __init__(self):
        pass
    
    def calculate_eoq(self, annual_demand, ordering_cost, holding_cost_per_unit):
        """Tính EOQ an toàn"""
        try:
            if holding_cost_per_unit <= 0 or annual_demand <= 0 or ordering_cost <= 0:
                return 10  # Giá trị mặc định an toàn
            return max(10, int(np.sqrt((2 * annual_demand * ordering_cost) / holding_cost_per_unit)))
        except:
            return 10
    
    def calculate_reorder_point(self, daily_demand, lead_time_days, service_level=0.95):
        """Tính ROP an toàn"""
        try:
            if daily_demand <= 0 or lead_time_days <= 0:
                return 5  # Giá trị mặc định
                
            # Z-score đơn giản
            z_score = 1.645  # 95% service level
            
            # Safety stock đơn giản
            safety_stock = z_score * daily_demand * 0.3 * np.sqrt(lead_time_days)
            reorder_point = (daily_demand * lead_time_days) + safety_stock
            
            return max(1, int(reorder_point))
        except:
            return 5
    
    def calculate_optimal_parameters(self, product_info, sales_data, service_level=0.95):
        """Tính toán tham số tối ưu - PHIÊN BẢN BẮT LỖI HOÀN TOÀN"""
        try:
            # Kiểm tra dữ liệu đầu vào
            if sales_data.empty or len(sales_data) < 5:
                return self.get_default_parameters(product_info)
            
            # Dự báo nhu cầu với exception handling
            forecaster = DemandForecaster()
            weekly_forecast = forecaster.forecast(sales_data, 52)
            
            # Đảm bảo forecast không rỗng
            if not weekly_forecast or len(weekly_forecast) == 0:
                return self.get_default_parameters(product_info)
                
            annual_demand = sum(weekly_forecast)
            weekly_demand = np.mean(weekly_forecast)
            daily_demand = annual_demand / 365
            
            # Đảm bảo có giá trị hợp lệ
            if annual_demand <= 0:
                return self.get_default_parameters(product_info)
            
            # Thông tin sản phẩm với giá trị mặc định
            unit_cost = product_info.get('unit_cost', 100)
            holding_cost_rate = product_info.get('holding_cost_rate', 0.2)
            ordering_cost = product_info.get('ordering_cost', 50)
            lead_time_days = product_info.get('lead_time_days', 7)
            current_stock = product_info.get('current_stock', 0)
            min_stock_level = product_info.get('min_stock_level', 10)
            
            holding_cost_per_unit = unit_cost * holding_cost_rate
            
            # Tính các chỉ số với exception handling
            eoq = self.calculate_eoq(annual_demand, ordering_cost, holding_cost_per_unit)
            reorder_point = self.calculate_reorder_point(daily_demand, lead_time_days, service_level)
            
            # Tính chi phí an toàn
            try:
                ordering_cost_annual = (annual_demand / max(eoq, 1)) * ordering_cost
                holding_cost_annual = (eoq / 2) * holding_cost_per_unit
                total_cost = ordering_cost_annual + holding_cost_annual
            except:
                ordering_cost_annual = 0
                holding_cost_annual = 0
                total_cost = 0
            
            # Đánh giá tình trạng
            stock_status = self.assess_stock_status(current_stock, reorder_point, min_stock_level)
            
            # Tính KPI an toàn
            try:
                stockout_probability = self.calculate_stockout_probability(current_stock, daily_demand, lead_time_days)
                turnover_ratio = annual_demand / max(current_stock, 1)
            except:
                stockout_probability = 0.1
                turnover_ratio = 1.0
            
            return {
                'annual_demand': annual_demand,
                'weekly_demand': weekly_demand,
                'daily_demand': daily_demand,
                'eoq': eoq,
                'reorder_point': reorder_point,
                'safety_stock': max(0, int(reorder_point - (daily_demand * lead_time_days))),
                'total_cost': total_cost,
                'ordering_cost_annual': ordering_cost_annual,
                'holding_cost_annual': holding_cost_annual,
                'stock_status': stock_status,
                'stockout_probability': stockout_probability,
                'turnover_ratio': turnover_ratio,
                'weekly_forecast': weekly_forecast,
                'service_level': service_level,
                'status': 'success'
            }
            
        except Exception as e:
            print(f"Lỗi trong calculate_optimal_parameters: {e}")
            return self.get_default_parameters(product_info)
    
    def get_default_parameters(self, product_info):
        """Trả về tham số mặc định khi có lỗi"""
        return {
            'annual_demand': 1000,
            'weekly_demand': 19.2,
            'daily_demand': 2.74,
            'eoq': 50,
            'reorder_point': 20,
            'safety_stock': 10,
            'total_cost': 500,
            'ordering_cost_annual': 250,
            'holding_cost_annual': 250,
            'stock_status': {'status': 'UNKNOWN', 'color': 'gray', 'message': 'Chưa thể phân tích'},
            'stockout_probability': 0.1,
            'turnover_ratio': 1.0,
            'weekly_forecast': [20] * 12,
            'service_level': 0.95,
            'status': 'default'
        }
    
    def assess_stock_status(self, current_stock, reorder_point, min_stock_level):
        """Đánh giá tình trạng tồn kho an toàn"""
        try:
            if current_stock <= min_stock_level:
                return {'status': 'CRITICAL', 'color': 'red', 'message': 'Cần đặt hàng ngay lập tức'}
            elif current_stock <= reorder_point:
                return {'status': 'LOW', 'color': 'orange', 'message': 'Nên đặt hàng sớm'}
            elif current_stock <= reorder_point * 1.5:
                return {'status': 'OPTIMAL', 'color': 'green', 'message': 'Mức tồn kho tối ưu'}
            else:
                return {'status': 'HIGH', 'color': 'blue', 'message': 'Tồn kho quá mức'}
        except:
            return {'status': 'UNKNOWN', 'color': 'gray', 'message': 'Không thể đánh giá'}
    
    def calculate_stockout_probability(self, current_stock, daily_demand, lead_time_days):
        """Tính xác suất hết hàng an toàn"""
        try:
            demand_during_lead_time = daily_demand * lead_time_days
            if current_stock >= demand_during_lead_time * 1.5:
                return 0.01
            elif current_stock >= demand_during_lead_time:
                return 0.05
            elif current_stock >= demand_during_lead_time * 0.5:
                return 0.15
            else:
                return 0.30
        except:
            return 0.10