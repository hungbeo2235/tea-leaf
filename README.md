# Hệ Thống Chẩn Đoán Bệnh Lá Chè (TeaLeafBD — Swin-Tiny + Local Web App)

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![PyTorch](https://img.shields.io/badge/PyTorch-2.5.1-EE4C2C?logo=pytorch&logoColor=white)](https://pytorch.org/)
[![timm](https://img.shields.io/badge/timm-1.0.28-blue)](https://github.com/huggingface/pytorch-image-models)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

## 1. Giới thiệu dự án

Dự án nghiên cứu khoa học xây dựng hệ thống phân loại **07 trạng thái bệnh lý và sâu hại lá chè** trên bộ dữ liệu **TeaLeafBD**, sử dụng kiến trúc **Swin-Tiny (`swin_tiny_patch4_window7_224`)** từ thư viện `timm`.

Hệ thống đi kèm **ứng dụng Web cục bộ chạy ngoại tuyến** (`ThreadingHTTPServer` + HTML5/CSS3/Vanilla JS + WebRTC) cho phép chẩn đoán nhanh qua ảnh tĩnh hoặc camera real-time mà không cần kết nối internet hay gửi ảnh ra ngoài, cùng một ứng dụng Desktop (`Tkinter` + `OpenCV`) phục vụ trình diễn.

## 2. Tính năng chính của ứng dụng Web

- **Phân tích ảnh tĩnh**:
  - Hỗ trợ định dạng `JPG`, `PNG`, `BMP`, `WebP`.
  - Hỗ trợ chọn tệp, kéo thả trực tiếp và dán ảnh từ clipboard (`Ctrl + V`).
  - Hỗ trợ đường dẫn tiếng Việt có dấu và tự động xoay ảnh theo thông tin EXIF (`ImageOps.exif_transpose`).
- **Quét Camera Real-time HD (`1280×720`)**:
  - Kết nối webcam trực tiếp qua WebRTC trong trình duyệt.
  - Tùy chỉnh chu kỳ suy luận **350 / 650 / 1200 ms**.
  - Lớp phủ HUD hiển thị kết quả tức thời và nút **chụp & giữ khung** để kiểm tra kỹ.
- **Hiển thị trực quan & hỗ trợ ra quyết định**:
  - Biểu đồ phân phối xác suất cho cả **07 phân lớp**.
  - **Cảnh báo độ mơ hồ** khi `Top-1 < 75%` hoặc chênh lệch `Top-1 − Top-2 < 15%`.
  - **Lịch sử phiên** lưu gần nhất **6 mẫu** đã phân tích.
  - **Tra cứu hồ sơ bệnh học** đầy đủ cho 7 lớp (tên tiếng Việt/tiếng Anh/khoa học, mức độ nghiêm trọng, triệu chứng, điều kiện phát sinh và khuyến nghị xử lý).

## 3. Kết quả thực nghiệm

### Tập dữ liệu TeaLeafBD
Tổng cộng **7.842 ảnh**, chia phân tầng theo tỷ lệ 70% / 15% / 15% (`seed=42`):
- **Train**: 5.486 ảnh
- **Validation**: 1.173 ảnh
- **Test**: 1.183 ảnh

07 phân lớp:
1. `Tea algal leaf spot` (Bệnh đốm tảo / đốm rêu)
2. `Brown Blight` (Bệnh cháy lá nâu)
3. `Gray Blight` (Bệnh cháy lá xám)
4. `Helopeltis` (Bọ xít muỗi hại chè)
5. `Red spider` (Nhện đỏ hại chè)
6. `Green mirid bug` (Rầy xanh / bọ xít muỗi xanh)
7. `Healthy leaf` (Lá chè khỏe mạnh)

### Hiệu năng trên tập Test (1.183 ảnh)

- **Overall Accuracy**: **96.03%**
- **Macro F1-Score**: **95.88%**
- **Weighted F1-Score**: **96.01%**
- **ROC AUC (One-vs-Rest)**: **0.994 – 1.000**

Chi tiết từng lớp (từ `output/final/classification_report.txt`):

| Phân lớp | Precision | Recall | F1-score | Support |
| --- | :---: | :---: | :---: | :---: |
| 1. Tea algal leaf spot | 0.9474 | 0.9290 | 0.9381 | 155 |
| 2. Brown Blight | 0.9276 | 0.8924 | 0.9097 | 158 |
| 3. Gray Blight | 0.9299 | 0.9542 | 0.9419 | 153 |
| 4. Helopeltis | 0.9677 | 0.9836 | 0.9756 | 183 |
| 5. Red spider | 0.9722 | 1.0000 | 0.9859 | 175 |
| 6. Green mirid bug | 0.9735 | 0.9534 | 0.9634 | 193 |
| 7. Healthy leaf | 0.9940 | 1.0000 | 0.9970 | 166 |
| **Accuracy** | | | **0.9603** | **1183** |
| **Macro avg** | 0.9589 | 0.9590 | 0.9588 | 1183 |
| **Weighted avg** | 0.9601 | 0.9603 | 0.9601 | 1183 |

### Biểu đồ đánh giá

![Đường cong huấn luyện](assets/training_curves.png)

![Ma trận nhầm lẫn trên tập Test](assets/confusion_matrix.png)

![Đường cong ROC đa lớp](assets/roc_curve.png)

## 4. Cấu trúc thư mục

```text
tea-leaf/
├── web_app/
│   ├── server.py                  # HTTP server cục bộ (127.0.0.1:8765) & API suy luận
│   ├── disease_info.py            # Cơ sở dữ liệu bệnh học & khuyến nghị cho 7 phân lớp
│   ├── run_app.bat                # Khởi chạy nhanh trên Windows (dùng .venv)
│   └── static/
│       ├── index.html             # Giao diện ứng dụng Web
│       ├── app.js                 # Logic phân tích ảnh, WebRTC Camera HD, HUD, lịch sử
│       └── styles.css             # Giao diện responsive
├── assets/                        # Biểu đồ minh họa dùng trong README
│   ├── training_curves.png
│   ├── confusion_matrix.png
│   └── roc_curve.png
├── samples/                       # 7 ảnh mẫu nhỏ đại diện 7 lớp để test nhanh
├── output/final/
│   ├── class_indices.json         # Ánh xạ chỉ số lớp -> tên bệnh (được Git theo dõi)
│   ├── classification_report.txt  # Báo cáo chi tiết trên tập Test
│   └── README.md                  # Hướng dẫn tải & đặt best_swin_tea_leaf.pth
├── train_swin.py                  # Huấn luyện Swin-Tiny, xuất 
├── requirements.txt               # Danh sách thư viện (tách 2 nhóm Web & Train/Eval)
├── .gitignore                     # Bỏ qua dataset, .pth (>100MB), .venv, báo cáo cá nhân
├── LICENSE                        # Giấy phép MIT (2026, Nguyễn Bá Hưng)
└── README.md
```

## 5. Hướng dẫn cài đặt và chạy cục bộ

### Bước 1: Clone repository

```bash
git clone https://github.com/hungbeo2235/tea-leaf.git
cd tea-leaf
```

### Bước 2: Tạo môi trường ảo và cài đặt thư viện

```bash
python -m venv .venv
# Windows (PowerShell)
.venv\Scripts\Activate.ps1
# Linux / macOS
# source .venv/bin/activate
```

Cài đặt PyTorch trước (chọn bản phù hợp với máy):

```bash
# Nếu máy có GPU NVIDIA (CUDA 12.1)
pip install torch==2.5.1 torchvision==0.20.1 --index-url https://download.pytorch.org/whl/cu121

# Nếu máy chỉ dùng CPU
pip install torch==2.5.1 torchvision==0.20.1 --index-url https://download.pytorch.org/whl/cpu
```

Sau đó cài các thư viện còn lại:

```bash
pip install -r requirements.txt
```

### Bước 3: Tải trọng số mô hình đã huấn luyện

Tệp `best_swin_tea_leaf.pth` (~105 MB) vượt giới hạn 100 MB của GitHub nên được lưu ở mục **GitHub Releases**:

1. Tải `best_swin_tea_leaf.pth` tại: `<https://github.com/hungbeo2235/tea-leaf/releases/tag/v1.0.0>`(mô hình ở phần Releases của dự án tea-leaf)
2. Đặt tệp vào đúng vị trí: `output/final/best_swin_tea_leaf.pth`

### Bước 4: Khởi chạy ứng dụng Web cục bộ

```bash
python web_app/server.py
```

Hoặc trên Windows, chạy `web_app\run_app.bat`. Sau khi server sẵn sàng, mở trình duyệt tại:

```text
http://127.0.0.1:8765
```

Bạn có thể thử nghiệm ngay bằng 7 ảnh mẫu trong thư mục `samples/`.

> **Ghi chú tùy chọn:** `TEALEAF_HOST` (mặc định `127.0.0.1`), `TEALEAF_PORT` (mặc định `8765`), `TEALEAF_NO_BROWSER=1` (tắt tự động mở trình duyệt).

### Các lệnh huấn luyện / đánh giá (tùy chọn)

Tất cả các script đã dùng đường dẫn tương đối (`pathlib.Path`):

```bash
python chia_data.py        # Chia data_goc/ -> dataset/ (70/15/15)
python train_swin.py       # Huấn luyện Swin-Tiny
python plot_roc_curve.py   # Vẽ đường cong ROC & tính Macro AUC
python app_demo.py         # Chạy ứng dụng Desktop (Tkinter + OpenCV)
```

## 6. Trích dẫn & Bản quyền dữ liệu

- **Bộ dữ liệu TeaLeafBD**:
  Alam, M. et al. (2025). *Data in Brief*, 61, 111769.
  DOI: `10.1016/j.dib.2025.111769`
  Mendeley Data: <https://data.mendeley.com/datasets/744vznw5k2/4>
  Giấy phép dữ liệu: **CC BY-SA 4.0**.
- **Kiến trúc Swin Transformer**:
  Liu, Z. et al. (2021). *Swin Transformer: Hierarchical Vision Transformer using Shifted Windows*. `arXiv:2103.14030`.
- **Mã nguồn dự án**: Phát hành theo giấy phép **MIT** — xem chi tiết tại [LICENSE](LICENSE).
