# Thành phần hạt cấp phối đá dăm – TCVN 8859-2023

Ứng dụng Streamlit giúp kỹ sư phân tích và đánh giá thành phần hạt cấp phối đá dăm theo tiêu chuẩn **TCVN 8859-2023 – Cấp phối đá dăm cho mặt đường ô tô**. Ứng dụng cho phép:

- Nhập khối lượng mẫu khô ban đầu và khối lượng vật liệu còn lại trên từng sàng (theo AASHTO T27).
- Tự động tính toán tỷ lệ lọt sàng (% theo khối lượng) từ khối lượng thí nghiệm.
- So sánh kết quả với yêu cầu tiêu chuẩn TCVN 8859-2023 cho 3 loại CPĐD (37,5, 25, 19).
- Vẽ biểu đồ thành phần hạt với vùng chấp nhận và đường giới hạn tiêu chuẩn.
- Đánh giá tự động về:
  - Sự phù hợp với tiêu chuẩn (Phù hợp/Không phù hợp)
  - Tính liên tục của cấp phối (Liên tục/Thiếu hạt/Đồng nhất)
  - Độ mịn/thô (Quá thô/Quá mịn/Phù hợp)
- Hiển thị bảng tính toán chi tiết theo AASHTO T27.
- Tải biểu đồ thành phần hạt dưới dạng PNG.

## Tiêu chuẩn tham khảo

- **TCVN 8859-2023**: Cấp phối đá dăm cho mặt đường ô tô
- **AASHTO T27**: Standard Method of Test for Sieve Analysis of Fine and Coarse Aggregates

## Yêu cầu hệ thống

- Python 3.10+
- Các thư viện trong `requirements.txt`:
  - streamlit >= 1.31.0
  - pandas >= 2.1.0
  - matplotlib >= 3.7.0
  - numpy >= 1.24.0

## Cài đặt

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements.txt
```

## Chạy ứng dụng

### Ứng dụng phân tích thành phần hạt cấp phối đá dăm

```bash
streamlit run app_cpdd.py
```

### Ứng dụng tính hàm lượng nhựa tưới

```bash
streamlit run app.py
```

Ứng dụng sẽ mở trên trình duyệt tại địa chỉ `http://localhost:8501`.

## Các hàm tính toán chính (app_cpdd.py)

- `format_number()`: chuẩn hóa cách hiển thị số theo định dạng Việt Nam.
- `calculate_percent_passing()`: tính tỷ lệ lọt sàng từ khối lượng còn lại trên sàng theo AASHTO T27.
- `check_compliance()`: kiểm tra sự phù hợp của từng cỡ sàng với tiêu chuẩn TCVN 8859-2023.
- `evaluate_compliance()`: đánh giá tổng thể về sự phù hợp với tiêu chuẩn (Phù hợp/Không phù hợp).
- `evaluate_continuity()`: đánh giá tính liên tục của cấp phối (Liên tục/Thiếu hạt/Đồng nhất).
- `evaluate_fineness()`: đánh giá độ mịn/thô của cấp phối (Quá thô/Quá mịn/Phù hợp).
- `create_gradation_chart()`: vẽ biểu đồ thành phần hạt với vùng chấp nhận và đường giới hạn.

## Cách sử dụng ứng dụng phân tích thành phần hạt

1. **Chọn loại CPĐD**: Chọn một trong ba loại cấp phối đá dăm (CPĐD-37,5, CPĐD-25, hoặc CPĐD-19).

2. **Nhập khối lượng mẫu**: Nhập khối lượng mẫu khô ban đầu (đã sấy khô đến khối lượng không đổi) theo đơn vị gam (g).

3. **Nhập kết quả sàng**: Nhập khối lượng vật liệu còn lại trên từng sàng sau khi thí nghiệm sàng (theo AASHTO T27). Ứng dụng sẽ tự động:
   - Tính khối lượng tích lũy còn lại trên mỗi sàng
   - Tính tỷ lệ còn lại (%)
   - Tính tỷ lệ lọt sàng (%) = 100 - Tỷ lệ còn lại

4. **Xem kết quả**: 
   - **Bảng so sánh với tiêu chuẩn**: Hiển thị kết quả từng cỡ sàng và đánh giá đạt/không đạt
   - **Bảng tính toán chi tiết**: Xem chi tiết quá trình tính toán theo AASHTO T27
   - **Biểu đồ thành phần hạt**: Vẽ đường kết quả và vùng chấp nhận theo tiêu chuẩn
   - **Nhận xét đánh giá tự động**:
     - Sự phù hợp với tiêu chuẩn (Phù hợp/Không phù hợp)
     - Tính liên tục của cấp phối (Liên tục/Thiếu hạt/Đồng nhất)
     - Độ mịn/thô (Quá thô/Quá mịn/Phù hợp)

## Tùy biến

- Thay logo bằng cách cập nhật `logo.png` trong thư mục gốc.
- Điều chỉnh dữ liệu tiêu chuẩn trong `STANDARD_DATA` nếu có cập nhật từ TCVN 8859-2023.
- Điều chỉnh ngưỡng đánh giá trong các hàm `evaluate_*()` tùy theo yêu cầu dự án.

## Góp ý

Liên hệ: **MR Tuấn – 0946 135 156** (Công ty Tứ Hữu).

