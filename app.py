import math
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
import matplotlib
matplotlib.use('Agg')

# Cấu hình font để hiển thị tiếng Việt
plt.rcParams['font.sans-serif'] = ['Arial', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

st.set_page_config(
    page_title="Thành phần hạt cấp phối đá dăm - TCVN 8859-2023",
    page_icon="🪨",
    layout="wide",
)

# Dữ liệu tiêu chuẩn TCVN 8859-2023 - Bảng 1
STANDARD_DATA = {
    "CPĐD-37,5": {
        "sieve_sizes": [50, 37.5, 25, 19, 9.5, 4.75, 2.36, 0.425, 0.075],
        "min": [100, 95, None, 58, 39, 24, 15, 7, 2],
        "max": [100, 100, None, 78, 59, 39, 30, 19, 12],
    },
    "CPĐD-25": {
        "sieve_sizes": [50, 37.5, 25, 19, 9.5, 4.75, 2.36, 0.425, 0.075],
        "min": [None, 100, 79, 67, 49, 34, 25, 12, 2],
        "max": [None, 100, 90, 83, 64, 54, 40, 24, 12],
    },
    "CPĐD-19": {
        "sieve_sizes": [50, 37.5, 25, 19, 9.5, 4.75, 2.36, 0.425, 0.075],
        "min": [None, None, 100, 90, 58, 39, 30, 13, 2],
        "max": [None, None, 100, 100, 73, 59, 45, 27, 12],
    },
}


@st.cache_data
def format_number(value: float, digits: int = 2) -> str:
    """Format number using Vietnamese separators."""
    if math.isnan(value) or value is None:
        return "-"
    formatted = f"{value:,.{digits}f}"
    parts = formatted.split(".")
    if len(parts) == 2:
        integer_part = parts[0].replace(",", ".")
        decimal_part = parts[1]
        return f"{integer_part},{decimal_part}"
    return parts[0].replace(",", ".")


def create_gradation_chart(
    user_data: dict,
    standard_type: str,
    standard_data: dict,
) -> plt.Figure:
    """Tạo biểu đồ thành phần hạt với đường giới hạn tiêu chuẩn."""
    fig, ax = plt.subplots(figsize=(12, 8))
    
    # Lấy dữ liệu tiêu chuẩn
    sieve_sizes = standard_data["sieve_sizes"]
    min_values = standard_data["min"]
    max_values = standard_data["max"]
    
    # Vẽ vùng chấp nhận (giữa min và max)
    valid_pairs = []
    for i, size in enumerate(sieve_sizes):
        min_val = min_values[i]
        max_val = max_values[i]
        if min_val is not None and max_val is not None:
            valid_pairs.append((size, min_val, max_val))
        elif min_val is not None:
            valid_pairs.append((size, min_val, min_val))
        elif max_val is not None:
            valid_pairs.append((size, max_val, max_val))
    
    if valid_pairs:
        sizes_zone, mins_zone, maxs_zone = zip(*valid_pairs)
        # Vẽ vùng chấp nhận
        ax.fill_between(sizes_zone, mins_zone, maxs_zone, alpha=0.2, color="green", 
                       label="Vùng chấp nhận (TCVN)")
        # Vẽ đường giới hạn
        ax.plot(sizes_zone, mins_zone, "g--", linewidth=2, label="Giới hạn dưới (TCVN)", alpha=0.8)
        ax.plot(sizes_zone, maxs_zone, "g--", linewidth=2, label="Giới hạn trên (TCVN)", alpha=0.8)
    
    # Vẽ đường kết quả thí nghiệm của người dùng
    # Chỉ vẽ các sàng có yêu cầu tiêu chuẩn (bỏ qua sàng không có min/max)
    user_sizes = []
    user_values = []
    for i, size in enumerate(sieve_sizes):
        min_val = min_values[i]
        max_val = max_values[i]
        # Chỉ vẽ nếu sàng có yêu cầu tiêu chuẩn (ít nhất một trong min hoặc max không phải None)
        # và có dữ liệu từ người dùng
        if (min_val is not None or max_val is not None) and size in user_data and user_data[size] is not None:
            user_sizes.append(size)
            user_values.append(user_data[size])
    
    if user_sizes:
        ax.plot(user_sizes, user_values, "b-o", linewidth=2.5, markersize=8, 
                label="Kết quả thí nghiệm", markerfacecolor="lightblue", markeredgewidth=2)
    
    # Cấu hình biểu đồ
    ax.set_xscale("log")
    ax.set_xlabel("Kích cỡ mắt sàng vuông (mm)", fontsize=12, fontweight="bold")
    ax.set_ylabel("Tỷ lệ lọt sàng (% theo khối lượng)", fontsize=12, fontweight="bold")
    ax.set_title(f"Biểu đồ thành phần hạt - {standard_type}\nTCVN 8859-2023", 
                 fontsize=14, fontweight="bold", pad=20)
    ax.grid(True, alpha=0.3, linestyle="--")
    ax.legend(loc="best", fontsize=10)
    ax.set_xlim(0.05, 60)
    ax.set_ylim(0, 105)
    
    # Thêm các đường kẻ ngang tại các mức quan trọng
    ax.axhline(y=100, color="gray", linestyle=":", alpha=0.5, linewidth=1)
    ax.axhline(y=50, color="gray", linestyle=":", alpha=0.5, linewidth=1)
    
    plt.tight_layout()
    return fig


def calculate_percent_passing(
    weights_retained: dict,
    total_weight: float,
    sieve_sizes: list,
) -> dict:
    """
    Tính tỷ lệ lọt sàng theo AASHTO T27.
    
    Công thức:
    - Khối lượng tích lũy còn lại = tổng khối lượng còn lại trên các sàng lớn hơn hoặc bằng
    - Tỷ lệ còn lại (%) = (Khối lượng tích lũy / Khối lượng mẫu) × 100
    - Tỷ lệ lọt sàng (%) = 100 - Tỷ lệ còn lại
    """
    if total_weight <= 0:
        return {}
    
    # Sắp xếp sàng từ lớn đến nhỏ
    sorted_sieves = sorted(sieve_sizes, reverse=True)
    
    # Tính khối lượng tích lũy còn lại và tỷ lệ lọt sàng
    cumulative_retained = 0.0
    percent_passing = {}
    
    for size in sorted_sieves:
        if size in weights_retained and weights_retained[size] is not None:
            weight = weights_retained[size]
            cumulative_retained += weight
            percent_retained = (cumulative_retained / total_weight) * 100
            percent_passing[size] = 100 - percent_retained
        else:
            # Nếu không có dữ liệu, tính từ khối lượng tích lũy hiện tại
            if cumulative_retained > 0:
                percent_retained = (cumulative_retained / total_weight) * 100
                percent_passing[size] = 100 - percent_retained
    
    return percent_passing


def evaluate_compliance(user_data: dict, standard_data: dict) -> dict:
    """
    Đánh giá về sự phù hợp với tiêu chuẩn.
    Trả về: {"status": "Phù hợp" hoặc "Không phù hợp", "details": str}
    """
    sieve_sizes = standard_data["sieve_sizes"]
    min_values = standard_data["min"]
    max_values = standard_data["max"]
    
    all_within_limits = True
    violations = []
    
    for i, size in enumerate(sieve_sizes):
        if size in user_data and user_data[size] is not None:
            user_value = user_data[size]
            min_val = min_values[i]
            max_val = max_values[i]
            
            if min_val is not None and max_val is not None:
                if not (min_val <= user_value <= max_val):
                    all_within_limits = False
                    if user_value < min_val:
                        violations.append(f"Sàng {size} mm: {format_number(user_value, 2)}% < {min_val}% (giới hạn dưới)")
                    else:
                        violations.append(f"Sàng {size} mm: {format_number(user_value, 2)}% > {max_val}% (giới hạn trên)")
            elif min_val is not None:
                if user_value < min_val:
                    all_within_limits = False
                    violations.append(f"Sàng {size} mm: {format_number(user_value, 2)}% < {min_val}% (giới hạn dưới)")
            elif max_val is not None:
                if user_value > max_val:
                    all_within_limits = False
                    violations.append(f"Sàng {size} mm: {format_number(user_value, 2)}% > {max_val}% (giới hạn trên)")
    
    if all_within_limits:
        return {
            "status": "Phù hợp",
            "details": "Đường cong thành phần hạt nằm hoàn toàn trong giới hạn tiêu chuẩn. Vật liệu đáp ứng yêu cầu về thành phần hạt và phù hợp để sử dụng."
        }
    else:
        return {
            "status": "Không phù hợp",
            "details": f"Đường cong thành phần hạt vượt ra ngoài giới hạn tiêu chuẩn tại một số điểm:\n" + 
                      "\n".join(f"- {v}" for v in violations) +
                      "\n\nVật liệu không đáp ứng yêu cầu về thành phần hạt và cần được điều chỉnh hoặc loại bỏ."
        }


def evaluate_continuity(user_data: dict, standard_data: dict) -> dict:
    """
    Đánh giá về tính liên tục của cấp phối.
    Trả về: {"status": "Cấp phối liên tục" hoặc "Cấp phối thiếu hạt" hoặc "Cấp phối đồng nhất", "details": str}
    """
    sieve_sizes = standard_data["sieve_sizes"]
    min_values = standard_data["min"]
    max_values = standard_data["max"]
    
    # Lấy các điểm có dữ liệu và có yêu cầu tiêu chuẩn
    valid_points = []
    for i, size in enumerate(sieve_sizes):
        min_val = min_values[i]
        max_val = max_values[i]
        if (min_val is not None or max_val is not None) and size in user_data and user_data[size] is not None:
            valid_points.append((size, user_data[size]))
    
    if len(valid_points) < 3:
        return {
            "status": "Không đủ dữ liệu",
            "details": "Cần ít nhất 3 điểm dữ liệu để đánh giá tính liên tục."
        }
    
    # Sắp xếp theo kích thước sàng (từ lớn đến nhỏ)
    valid_points.sort(key=lambda x: x[0], reverse=True)
    
    # Tính độ dốc giữa các điểm liên tiếp
    slopes = []
    for i in range(len(valid_points) - 1):
        size1, value1 = valid_points[i]
        size2, value2 = valid_points[i + 1]
        if size1 > 0 and size2 > 0:
            # Độ dốc trên trục log: (value2 - value1) / log(size2/size1)
            if size1 != size2:
                slope = (value2 - value1) / (np.log10(size2) - np.log10(size1))
                slopes.append(slope)
    
    if not slopes:
        return {
            "status": "Không đủ dữ liệu",
            "details": "Không thể tính toán độ dốc từ dữ liệu hiện có."
        }
    
    # Phân tích độ dốc
    avg_slope = np.mean(slopes)
    min_slope = min(slopes)
    max_slope = max(slopes)
    slope_variance = np.var(slopes)
    
    # Kiểm tra gap (đoạn nằm ngang)
    has_gap = False
    for i in range(len(valid_points) - 1):
        size1, value1 = valid_points[i]
        size2, value2 = valid_points[i + 1]
        # Nếu chênh lệch tỷ lệ lọt sàng < 5% nhưng chênh lệch kích thước sàng lớn
        if abs(value2 - value1) < 5 and (size1 / size2) > 2:
            has_gap = True
            break
    
    # Kiểm tra độ đồng nhất (độ dốc quá dốc hoặc quá phẳng)
    is_very_steep = avg_slope < -50  # Đường cong rất dốc
    is_very_flat = abs(avg_slope) < 10  # Đường cong rất phẳng
    
    if has_gap:
        return {
            "status": "Cấp phối thiếu hạt",
            "details": "Đường cong thành phần hạt có đoạn nằm ngang hoặc gần nằm ngang, cho thấy thiếu hụt một số cỡ hạt trung gian quan trọng. Hỗn hợp này thường có độ rỗng cao hơn và kém ổn định hơn so với cấp phối liên tục."
        }
    elif is_very_steep or is_very_flat:
        return {
            "status": "Cấp phối đồng nhất",
            "details": "Đường cong thành phần hạt rất dốc hoặc rất phẳng, cho thấy các hạt vật liệu chủ yếu tập trung ở một hoặc hai cỡ hạt cụ thể. Hỗn hợp này có độ rỗng rất cao, dễ bị phân tầng, khó đầm chặt và do đó có cường độ thấp."
        }
    else:
        return {
            "status": "Cấp phối liên tục",
            "details": "Đường cong thành phần hạt mượt mà, có đầy đủ các cỡ hạt từ lớn đến nhỏ. Vật liệu này thường có độ rỗng thấp, tạo ra hỗn hợp đặc chắc, ổn định và có cường độ cao, lý tưởng cho lớp móng đường."
        }


def evaluate_fineness(user_data: dict, standard_data: dict) -> dict:
    """
    Đánh giá về độ mịn/thô.
    Trả về: {"status": "Quá thô" hoặc "Quá mịn" hoặc "Phù hợp", "details": str}
    """
    sieve_sizes = standard_data["sieve_sizes"]
    min_values = standard_data["min"]
    max_values = standard_data["max"]
    
    # Tính khoảng cách trung bình đến giới hạn
    distances_to_min = []
    distances_to_max = []
    
    for i, size in enumerate(sieve_sizes):
        min_val = min_values[i]
        max_val = max_values[i]
        if size in user_data and user_data[size] is not None:
            user_value = user_data[size]
            
            if min_val is not None and max_val is not None:
                range_size = max_val - min_val
                if range_size > 0:
                    # Khoảng cách đến giới hạn dưới (chuẩn hóa)
                    dist_to_min = (user_value - min_val) / range_size
                    # Khoảng cách đến giới hạn trên (chuẩn hóa)
                    dist_to_max = (max_val - user_value) / range_size
                    distances_to_min.append(dist_to_min)
                    distances_to_max.append(dist_to_max)
            elif min_val is not None:
                # Nếu chỉ có giới hạn dưới, tính khoảng cách tương đối
                if min_val > 0:
                    dist_to_min = (user_value - min_val) / min_val
                    distances_to_min.append(dist_to_min)
            elif max_val is not None:
                # Nếu chỉ có giới hạn trên, tính khoảng cách tương đối
                if max_val > 0:
                    dist_to_max = (max_val - user_value) / max_val
                    distances_to_max.append(dist_to_max)
    
    if not distances_to_min and not distances_to_max:
        return {
            "status": "Không đủ dữ liệu",
            "details": "Không thể đánh giá độ mịn/thô từ dữ liệu hiện có."
        }
    
    # Tính trung bình khoảng cách
    avg_dist_to_min = np.mean(distances_to_min) if distances_to_min else 1.0
    avg_dist_to_max = np.mean(distances_to_max) if distances_to_max else 1.0
    
    # Ngưỡng: < 0.15 là quá gần giới hạn
    if avg_dist_to_min < 0.15:
        return {
            "status": "Quá thô",
            "details": "Đường cong thành phần hạt nằm gần hoặc chạm giới hạn dưới của tiêu chuẩn, cho thấy dư thừa hạt lớn và thiếu hạt mịn. Điều này có thể gây khó khăn trong quá trình thi công và đầm chặt (lu lèn)."
        }
    elif avg_dist_to_max < 0.15:
        return {
            "status": "Quá mịn",
            "details": "Đường cong thành phần hạt nằm gần hoặc chạm giới hạn trên của tiêu chuẩn, cho thấy dư thừa hạt mịn (đặc biệt là hạt lọt sàng 75 µm). Lượng hạt mịn quá nhiều có thể làm giảm khả năng thoát nước và tăng độ nhạy cảm với nước của lớp móng."
        }
    else:
        return {
            "status": "Phù hợp",
            "details": "Đường cong thành phần hạt nằm ở vị trí hợp lý trong phạm vi tiêu chuẩn, không quá gần giới hạn trên hoặc dưới."
        }


def check_compliance(user_data: dict, standard_data: dict) -> dict:
    """Kiểm tra sự phù hợp với tiêu chuẩn."""
    results = {}
    sieve_sizes = standard_data["sieve_sizes"]
    min_values = standard_data["min"]
    max_values = standard_data["max"]
    
    for i, size in enumerate(sieve_sizes):
        if size in user_data and user_data[size] is not None:
            user_value = user_data[size]
            min_val = min_values[i]
            max_val = max_values[i]
            
            status = "N/A"
            if min_val is not None and max_val is not None:
                if min_val <= user_value <= max_val:
                    status = "✅ Đạt"
                elif user_value < min_val:
                    status = "❌ Dưới giới hạn"
                else:
                    status = "❌ Vượt giới hạn"
            elif min_val is not None:
                if user_value >= min_val:
                    status = "✅ Đạt"
                else:
                    status = "❌ Dưới giới hạn"
            elif max_val is not None:
                if user_value <= max_val:
                    status = "✅ Đạt"
                else:
                    status = "❌ Vượt giới hạn"
            
            results[size] = {
                "user_value": user_value,
                "min": min_val,
                "max": max_val,
                "status": status,
            }
    
    return results


def main() -> None:
    st.title("Thành phần hạt cấp phối đá dăm - TCVN 8859-2023")
    st.caption(
        "Phân tích và đánh giá thành phần hạt cấp phối đá dăm theo tiêu chuẩn "
        "TCVN 8859-2023 - Cấp phối đá dăm cho mặt đường ô tô."
    )

    with st.sidebar:
        try:
            st.image("logo.png", use_container_width=True)
        except FileNotFoundError:
            st.warning("Không tìm thấy file logo.png")

        st.markdown(
            "<div style='text-align: center; margin-top: 10px; margin-bottom: 10px;'>"
            "<h4>CÔNG TY TỨ HỮU</h4>"
            "<p style='font-size: 0.9em; color: #666;'>Tác giả: MR Tuấn - 0946135156</p>"
            "</div>",
            unsafe_allow_html=True,
        )
        st.divider()

        st.header("Hướng dẫn nhanh")
        st.markdown(
            "- Chọn loại cấp phối đá dăm cần kiểm tra (CPĐD-37,5, CPĐD-25, hoặc CPĐD-19).\n"
            "- Nhập khối lượng mẫu khô ban đầu (g).\n"
            "- Nhập khối lượng vật liệu còn lại trên từng sàng (g) theo AASHTO T27.\n"
            "- Ứng dụng sẽ tự động tính tỷ lệ lọt sàng và so sánh với tiêu chuẩn TCVN 8859-2023.\n"
            "- Biểu đồ sẽ hiển thị đường kết quả và vùng giới hạn cho phép."
        )

    # Chọn loại CPĐD
    st.subheader("1. Chọn loại cấp phối đá dăm")
    cpdd_type = st.selectbox(
        "Loại CPĐD",
        options=["CPĐD-37,5", "CPĐD-25", "CPĐD-19"],
        index=0,
    )
    
    standard_data = STANDARD_DATA[cpdd_type]
    sieve_sizes = standard_data["sieve_sizes"]
    
    # Hiển thị bảng tiêu chuẩn
    st.subheader("2. Yêu cầu tiêu chuẩn TCVN 8859-2023")
    standard_df = pd.DataFrame({
        "Kích cỡ mắt sàng (mm)": sieve_sizes,
        "Giới hạn dưới (%)": [format_number(v, 0) if v is not None else "-" 
                              for v in standard_data["min"]],
        "Giới hạn trên (%)": [format_number(v, 0) if v is not None else "-" 
                              for v in standard_data["max"]],
    })
    st.dataframe(standard_df, use_container_width=True, hide_index=True)
    
    # Nhập kết quả thí nghiệm
    st.subheader("3. Nhập kết quả thí nghiệm sàng (theo AASHTO T27)")
    
    # Khởi tạo biến
    user_data = {}
    weights_retained = {}
    total_weight = None
    
    # Nhập khối lượng mẫu ban đầu
    col_total1, col_total2 = st.columns([2, 1])
    with col_total1:
        total_weight = st.number_input(
            "Khối lượng mẫu khô ban đầu (g)",
            min_value=0.0,
            value=None,
            step=0.1,
            key="total_weight",
            help="Khối lượng mẫu đã sấy khô đến khối lượng không đổi trước khi sàng",
        )
    
    if total_weight and total_weight > 0:
        st.info(f"Khối lượng mẫu: **{format_number(total_weight, 2)}** g")
        
        st.markdown("**Nhập khối lượng vật liệu còn lại trên từng sàng (g):**")
        st.caption("Chỉ hiển thị các sàng có yêu cầu trong tiêu chuẩn TCVN 8859-2023 cho loại CPĐD đã chọn.")
        
        # Lọc các sàng có yêu cầu tiêu chuẩn (min hoặc max không phải None)
        valid_sieves = []
        for i, size in enumerate(sieve_sizes):
            min_val = standard_data["min"][i]
            max_val = standard_data["max"][i]
            if min_val is not None or max_val is not None:
                valid_sieves.append(size)
        
        # Sắp xếp sàng theo thứ tự từ lớn đến nhỏ để hiển thị
        sorted_sieves = sorted(valid_sieves, reverse=True)
        
        for size in sorted_sieves:
            weight = st.number_input(
                f"Khối lượng trên sàng {size} mm (g)",
                min_value=0.0,
                value=None,
                step=0.1,
                key=f"weight_{size}",
            )
            if weight is not None and weight >= 0:
                weights_retained[size] = weight
        
        # Tính tổng khối lượng còn lại
        total_retained = sum(v for v in weights_retained.values() if v is not None)
        
        if total_retained > 0:
            # Kiểm tra tổng khối lượng
            if total_retained > total_weight:
                st.error(
                    f"⚠️ Tổng khối lượng còn lại trên sàng ({format_number(total_retained, 2)} g) "
                    f"lớn hơn khối lượng mẫu ban đầu ({format_number(total_weight, 2)} g). "
                    f"Vui lòng kiểm tra lại số liệu!"
                )
            else:
                # Tính khối lượng lọt sàng nhỏ nhất (pan)
                weight_pan = total_weight - total_retained
                st.info(
                    f"Tổng khối lượng còn lại trên sàng: **{format_number(total_retained, 2)}** g | "
                    f"Khối lượng lọt sàng 0,075 mm (pan): **{format_number(weight_pan, 2)}** g"
                )
                
                # Tính tỷ lệ lọt sàng
                user_data = calculate_percent_passing(weights_retained, total_weight, sieve_sizes)
                
                # Hiển thị bảng tính toán chi tiết
                with st.expander("📊 Xem chi tiết tính toán (AASHTO T27)", expanded=False):
                    calc_rows = []
                    cumulative = 0.0
                    sorted_sieves = sorted(sieve_sizes, reverse=True)
                    
                    for size in sorted_sieves:
                        weight = weights_retained.get(size, 0) or 0
                        cumulative += weight
                        percent_retained = (cumulative / total_weight) * 100 if total_weight > 0 else 0
                        percent_passing = 100 - percent_retained
                        
                        calc_rows.append({
                            "Kích cỡ sàng (mm)": size,
                            "Khối lượng còn lại (g)": format_number(weight, 2) if weight > 0 else "-",
                            "Khối lượng tích lũy (g)": format_number(cumulative, 2),
                            "Tỷ lệ còn lại (%)": format_number(percent_retained, 2),
                            "Tỷ lệ lọt sàng (%)": format_number(percent_passing, 2),
                        })
                    
                    calc_df = pd.DataFrame(calc_rows)
                    st.dataframe(calc_df, use_container_width=True, hide_index=True)
    else:
        if total_weight is None or total_weight <= 0:
            st.warning("Vui lòng nhập khối lượng mẫu khô ban đầu để tiếp tục.")
    
    # Kiểm tra và hiển thị kết quả
    if user_data and total_weight and total_weight > 0:
        st.subheader("4. Kết quả đánh giá")
        
        compliance_results = check_compliance(user_data, standard_data)
        
        # Tạo bảng kết quả
        result_rows = []
        for size in sieve_sizes:
            if size in compliance_results:
                result = compliance_results[size]
                result_rows.append({
                    "Kích cỡ sàng (mm)": size,
                    "Kết quả (%)": format_number(result["user_value"], 2),
                    "Giới hạn dưới (%)": format_number(result["min"], 0) if result["min"] is not None else "-",
                    "Giới hạn trên (%)": format_number(result["max"], 0) if result["max"] is not None else "-",
                    "Đánh giá": result["status"],
                })
        
        if result_rows:
            result_df = pd.DataFrame(result_rows)
            st.dataframe(result_df, use_container_width=True, hide_index=True)
        
        # Vẽ biểu đồ
        st.subheader("5. Biểu đồ thành phần hạt")
        fig = create_gradation_chart(user_data, cpdd_type, standard_data)
        st.pyplot(fig)
        
        # Tải biểu đồ
        from io import BytesIO
        buf = BytesIO()
        fig.savefig(buf, format="png", dpi=150, bbox_inches="tight")
        buf.seek(0)
        st.download_button(
            label="📥 Tải biểu đồ (PNG)",
            data=buf,
            file_name=f"bieu_do_thanh_phan_hat_{cpdd_type.replace(',', '_')}.png",
            mime="image/png",
        )
        
        # Nhận xét đánh giá
        st.subheader("6. Nhận xét đánh giá")
        
        # 1. Đánh giá về sự phù hợp với tiêu chuẩn
        compliance_eval = evaluate_compliance(user_data, standard_data)
        with st.expander(f"📋 1. Đánh giá về sự Phù hợp với Tiêu chuẩn: **{compliance_eval['status']}**", expanded=True):
            st.markdown(compliance_eval['details'])
        
        # 2. Đánh giá về tính liên tục
        continuity_eval = evaluate_continuity(user_data, standard_data)
        with st.expander(f"📊 2. Đánh giá về Tính Liên tục của Cấp phối: **{continuity_eval['status']}**", expanded=True):
            st.markdown(continuity_eval['details'])
        
        # 3. Đánh giá về độ mịn/thô
        fineness_eval = evaluate_fineness(user_data, standard_data)
        with st.expander(f"⚖️ 3. Đánh giá về Độ Mịn/Thô: **{fineness_eval['status']}**", expanded=True):
            st.markdown(fineness_eval['details'])
    else:
        if not total_weight or total_weight <= 0:
            st.info("Vui lòng nhập khối lượng mẫu khô ban đầu và khối lượng còn lại trên sàng để xem đánh giá và biểu đồ.")
        else:
            st.info("Vui lòng nhập khối lượng còn lại trên ít nhất một sàng để tính toán.")
    
    st.caption(
        "**Ghi chú:**\n"
        "- Tính toán tỷ lệ lọt sàng theo tiêu chuẩn AASHTO T27.\n"
        "- Tiêu chuẩn TCVN 8859-2023 quy định thành phần hạt cấp phối đá dăm phải nằm trong dải giới hạn cho phép.\n"
        "- Khối lượng mẫu phải là khối lượng sau khi sấy khô đến khối lượng không đổi."
    )


if __name__ == "__main__":
    main()

