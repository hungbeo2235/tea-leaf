"""Thông tin bệnh học và khuyến nghị xử lý cho 7 phân lớp lá chè TeaLeafBD."""

DISEASE_INFO = {
    "1. Tea algal leaf spot": {
        "vi_name": "Bệnh đốm tảo (Đốm rêu)",
        "en_name": "Tea Algal Leaf Spot",
        "scientific_name": "Cephaleuros virescens (Tảo ký sinh)",
        "category": "Bệnh do tảo ký sinh",
        "severity": "medium",
        "severity_label": "Mức trung bình — Cần kiểm soát sớm",
        "summary": (
            "Bệnh do tảo ký sinh Cephaleuros virescens gây ra, thường xuất hiện trên lá bánh tẻ "
            "và lá già tại các vườn chè có tán rậm, ẩm độ cao và thoát nước kém."
        ),
        "symptoms": [
            "Xuất hiện các đốm tròn hoặc hơi bầu dục nổi gồ nhẹ trên bề mặt lá, đường kính 3–10 mm.",
            "Ban đầu đốm có màu xanh xám hoặc xám bạc, sau chuyển sang màu nâu cam, đỏ gỉ sắt hoặc phủ lớp nhung mịn.",
            "Đốm bệnh có thể liên kết thành mảng làm giảm diện tích quang hợp và khiến lá rụng sớm."
        ],
        "conditions": [
            "Phát triển mạnh vào mùa mưa, thời tiết nóng ẩm kéo dài, sương mù nhiều.",
            "Vườn chè trồng dày, thiếu tỉa cành tạo tán, thiếu ánh sáng hoặc đất bí thoát nước kém."
        ],
        "management": [
            "Tỉa cành thông thoáng, thu gom và tiêu hủy lá bị bệnh nặng để giảm nguồn bào tử.",
            "Cải thiện hệ thống thoát nước, bón phân cân đối N-P-K và bổ sung vi lượng giúp cây khỏe.",
            "Khi bệnh lan rộng trên diện tích lớn, có thể phun thuốc gốc đồng theo đúng khuyến cáo kỹ thuật bảo vệ thực vật và đảm bảo thời gian cách ly."
        ]
    },
    "2. Brown Blight": {
        "vi_name": "Bệnh cháy lá nâu",
        "en_name": "Brown Blight",
        "scientific_name": "Colletotrichum camelliae",
        "category": "Bệnh do nấm",
        "severity": "high",
        "severity_label": "Mức cao — Ảnh hưởng trực tiếp năng suất búp",
        "summary": (
            "Một trong những bệnh nấm phổ biến nhất trên cây chè, gây hoại tử mép và chóp lá, "
            "làm khô rụng lá và suy giảm mạnh chất lượng búp chè thương phẩm."
        ),
        "symptoms": [
            "Vết bệnh thường khởi phát từ chóp lá hoặc rìa mép lá, ban đầu là chấm nhỏ màu vàng lục hoặc nâu nhạt.",
            "Vết bệnh lan rộng thành mảng lớn màu nâu sẫm đến nâu đỏ, ranh giới rõ với phần mô lá xanh khỏe mạnh.",
            "Trên bề mặt mảng hoại tử già có thể xuất hiện các chấm đen nhỏ li ti (ổ bào tử nấm) xếp thành vòng đồng tâm."
        ],
        "conditions": [
            "Nhiệt độ 25–30°C, độ ẩm không khí cao trên 85% và mưa xen kẽ nắng gắt.",
            "Lá bị tổn thương cơ học do thu hái, mưa đá hoặc côn trùng chích hút tạo cửa ngõ cho nấm xâm nhập."
        ],
        "management": [
            "Hái sạch búp đúng lứa, loại bỏ lá bệnh rụng dưới gốc và vệ sinh vườn chè sau mỗi đợt thu hoạch.",
            "Tránh bón thừa đạm, tăng cường phân hữu cơ hoai mục và kali để tăng sức chống chịu của mô lá.",
            "Áp dụng thuốc trừ nấm đặc hiệu (theo danh mục được phép sử dụng trên chè) khi tỷ lệ bệnh vượt ngưỡng gây hại."
        ]
    },
    "3. Gray Blight": {
        "vi_name": "Bệnh cháy lá xám",
        "en_name": "Gray Blight",
        "scientific_name": "Pestalotiopsis theae",
        "category": "Bệnh do nấm",
        "severity": "high",
        "severity_label": "Mức cao — Dễ lây lan sau thu hái",
        "summary": (
            "Bệnh nấm Pestalotiopsis theae thường xâm nhập qua vết thương cơ học sau đốn tỉa "
            "hoặc hái chè, gây mảng khô bạc màu đặc trưng trên lá bánh tẻ và lá già."
        ),
        "symptoms": [
            "Vết bệnh bắt đầu ở mép hoặc giữa phiến lá với màu nâu nhạt, sau mở rộng bất định dọc theo gân lá.",
            "Trung tâm vết bệnh chuyển sang màu xám trắng hoặc xám tro, xung quanh vẫn có viền nâu đậm rõ rệt.",
            "Trên vùng mô xám xuất hiện các hạt đen nhỏ li ti phân bố rải rác hoặc đồng tâm; lá khô giòn và dễ gãy rụng."
        ],
        "conditions": [
            "Bùng phát mạnh sau các đợt hái chè bằng máy, đốn tạo hình hoặc khi cây chịu nắng nóng kết hợp mưa ẩm.",
            "Vườn chè suy yếu dinh dưỡng hoặc bị sâu chích hút trước đó."
        ],
        "management": [
            "Khử trùng dụng cụ cắt tỉa, tránh thu hái khi lá còn đọng nước mưa dày đặc.",
            "Thu gom lá bệnh, bón bổ sung phân lân và kali cân đối để phục hồi tán lá.",
            "Phun phòng trừ kịp thời bằng chế phẩm sinh học hoặc thuốc trừ nấm phù hợp theo hướng dẫn của cán bộ khuyến nông."
        ]
    },
    "4. Helopeltis": {
        "vi_name": "Bọ xít muỗi hại chè",
        "en_name": "Tea Mosquito Bug (Helopeltis)",
        "scientific_name": "Helopeltis theivora / Helopeltis spp.",
        "category": "Sâu hại chích hút",
        "severity": "high",
        "severity_label": "Mức cao — Gây hại nặng búp non",
        "summary": (
            "Đối tượng dịch hại nguy hiểm hàng đầu trên chè; cả trưởng thành và ấu trùng đều chích hút "
            "nhựa ở búp non và lá non, làm xoăn biến dạng và thui chột mầm chè."
        ),
        "symptoms": [
            "Trên lá non và búp xuất hiện nhiều vết châm nhỏ ban đầu sũng nước, trong mờ rồi nhanh chóng thâm đen.",
            "Các chấm hoại tử tập trung dày làm lá non bị quăn queo, biến dạng, rách thủng hoặc khô cháy toàn bộ búp.",
            "Mật độ cao khiến đồi chè chuyển màu nâu sạm xơ xác, ngừng bật búp mới."
        ],
        "conditions": [
            "Ưa bóng râm và ẩm độ cao; hoạt động mạnh vào sáng sớm, chiều mát hoặc những ngày trời râm âm u.",
            "Phát sinh rộ vào giai đoạn chè bật nhiều búp non sau mưa hoặc ở vườn chè rậm rạp nhiều cỏ dại."
        ],
        "management": [
            "Thường xuyên kiểm tra vườn chè vào sáng sớm/chiều mát; hái sạch búp kết hợp diệt trừ cỏ dại quanh gốc.",
            "Tạo độ thông thoáng vừa phải cho tán chè, điều chỉnh cây che bóng hợp lý.",
            "Sử dụng bẫy dính, thiên địch tự nhiên hoặc phun thuốc bảo vệ thực vật đúng thời điểm ấu trùng mới nở (tuân thủ nghiêm thời gian cách ly)."
        ]
    },
    "5. Red spider": {
        "vi_name": "Nhện đỏ hại chè",
        "en_name": "Red Spider Mite",
        "scientific_name": "Oligonychus coffeae",
        "category": "Nhện hại chích hút",
        "severity": "medium",
        "severity_label": "Mức trung bình — Bùng phát nhanh mùa khô",
        "summary": (
            "Nhện đỏ kích thước rất nhỏ cư trú và chích hút mặt trên lá bánh tẻ và lá già, "
            "làm bề mặt lá mất diệp lục, chuyển màu đồng thau đặc trưng."
        ),
        "symptoms": [
            "Mặt trên lá xuất hiện dày đặc các chấm trắng li ti dọc theo gân chính rồi lan ra toàn phiến lá.",
            "Lá nhiễm nặng chuyển từ xanh bóng sang màu nâu đồng, xỉn bạc, khô cứng và giảm mạnh khả năng quang hợp.",
            "Quan sát kỹ bằng kính lúp có thể thấy nhện đỏ nhỏ li ti, tơ mỏng và xác lột màu trắng trên mặt lá."
        ],
        "conditions": [
            "Phát triển bùng phát mạnh trong thời tiết khô nóng kéo dài, ít mưa, đặc biệt ở vùng đất dốc thiếu ẩm.",
            "Vườn chè ven đường bụi bặm hoặc phun thuốc trừ sâu phổ rộng quá mức làm mất thiên địch."
        ],
        "management": [
            "Tưới phun mưa giữ ẩm hợp lý vào mùa khô để rửa trôi bụi và hạn chế mật độ nhện.",
            "Bảo vệ thiên địch (bọ rùa, nhện bắt mồi) và không lạm dụng thuốc trừ sâu phổ rộng.",
            "Khi mật độ cao vượt ngưỡng kinh tế, sử dụng thuốc đặc trị nhện (acaricide) luân phiên hoạt chất để tránh kháng thuốc."
        ]
    },
    "6. Green mirid bug": {
        "vi_name": "Rầy xanh / Bọ xít muỗi xanh hại chè",
        "en_name": "Green Mirid Bug",
        "scientific_name": "Nhóm côn trùng chích hút xanh (Miridae / Empoasca)",
        "category": "Sâu hại chích hút",
        "severity": "medium",
        "severity_label": "Mức trung bình–cao — Gây xoăn mép lá non",
        "summary": (
            "Côn trùng chích hút màu xanh lục kích thước nhỏ, thường ẩn dưới mặt lá non và đọt chè "
            "để hút nhựa, gây vàng mép lá và làm chậm sinh trưởng búp."
        ),
        "symptoms": [
            "Lá non xuất hiện các đốm chấm chích hút nhỏ, mép lá cong cụp xuống dưới hoặc hơi xoăn lại.",
            "Phần rìa lá chuyển vàng nhạt rồi cháy nâu khô dần khi mật độ chích hút kéo dài.",
            "Búp chè phát triển còi cọc, lóng ngắn, giảm trọng lượng và chất lượng nguyên liệu chế biến."
        ],
        "conditions": [
            "Thích hợp trong điều kiện nắng ấm xen kẽ ẩm độ vừa phải, giai đoạn cây ra nhiều lộc non.",
            "Vườn chè bón dư đạm khiến mô lá non mềm dễ bị sâu chích hút tấn công."
        ],
        "management": [
            "Cân đối phân bón, tránh bón quá nhiều đạm đơn; thu hái búp đúng kỳ để cắt lứa trứng và ấu trùng.",
            "Dùng bẫy màu vàng thu hút giám sát mật độ ngoài vườn.",
            "Áp dụng biện pháp sinh học hoặc xử lý cục bộ bằng thuốc an toàn sinh học khi mật độ tăng cao."
        ]
    },
    "7. Healthy leaf": {
        "vi_name": "Lá chè khỏe mạnh",
        "en_name": "Healthy Leaf",
        "scientific_name": "Camellia sinensis (Trạng thái bình thường)",
        "category": "Đối chứng khỏe mạnh",
        "severity": "healthy",
        "severity_label": "An toàn — Không phát hiện dấu hiệu bệnh",
        "summary": (
            "Mẫu lá có bề mặt xanh đồng đều, cấu trúc gân và mép lá nguyên vẹn, chưa ghi nhận "
            "tổn thương hoại tử do nấm, tảo hay vết chích hút của sâu hại."
        ),
        "symptoms": [
            "Phiến lá xanh tươi, độ bóng tự nhiên, không có đốm nâu/xám, lớp phấn rêu hay vết chấm đen.",
            "Mép lá có răng cưa đều, không bị quăn xoăn hay khô cháy đầu lá.",
            "Hệ thống gân lá rõ nét, phân bố bình thường."
        ],
        "conditions": [
            "Cây sinh trưởng trong điều kiện dinh dưỡng cân đối, tán thông thoáng và được quản lý sâu bệnh tốt."
        ],
        "management": [
            "Duy trì chế độ chăm sóc, tưới ẩm và bón phân cân đối theo từng giai đoạn sinh trưởng.",
            "Tiếp tục kiểm tra định kỳ các tán lá non và mặt dưới lá vào sáng sớm để phát hiện sớm nguy cơ sâu bệnh.",
            "Không cần phun thuốc bảo vệ thực vật."
        ]
    }
}


def get_disease_info(raw_label: str) -> dict:
    """Trả về hồ sơ bệnh học chuẩn hóa cho nhãn dự đoán."""
    if raw_label in DISEASE_INFO:
        return DISEASE_INFO[raw_label]

    normalized = raw_label.strip().lower()
    for key, info in DISEASE_INFO.items():
        if key.lower() == normalized or key.split(".", 1)[-1].strip().lower() == normalized:
            return info

    return {
        "vi_name": raw_label,
        "en_name": raw_label,
        "scientific_name": "Chưa xác định",
        "category": "Phân loại hệ thống",
        "severity": "medium",
        "severity_label": "Cần kiểm tra bổ sung",
        "summary": "Chưa có mô tả chi tiết cho nhãn này trong cơ sở dữ liệu cục bộ.",
        "symptoms": ["Kiểm tra trực quan lại mẫu lá dưới ánh sáng tự nhiên."],
        "conditions": ["Chưa có dữ liệu điều kiện phát sinh."],
        "management": ["Tham khảo ý kiến cán bộ bảo vệ thực vật nếu có dấu hiệu bất thường."]
    }
