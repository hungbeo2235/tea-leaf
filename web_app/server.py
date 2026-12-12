"""Local HTTP server cho ứng dụng chẩn đoán bệnh lá chè Swin-Tiny."""

from __future__ import annotations

import base64
import io
import json
import mimetypes
import os
import sys
import threading
import time
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import timm
import torch
import torch.nn.functional as F
import torchvision.transforms as transforms
from PIL import Image, ImageOps

from disease_info import get_disease_info

APP_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = APP_DIR.parent
STATIC_DIR = APP_DIR / "static"
MODEL_PATH = PROJECT_ROOT / "output" / "final" / "best_swin_tea_leaf.pth"
CLASS_MAP_PATH = PROJECT_ROOT / "output" / "final" / "class_indices.json"
DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 8765

IMAGENET_MEAN = [0.485, 0.456, 0.406]
IMAGENET_STD = [0.229, 0.224, 0.225]

FALLBACK_CLASSES = {
    0: "1. Tea algal leaf spot",
    1: "2. Brown Blight",
    2: "3. Gray Blight",
    3: "4. Helopeltis",
    4: "5. Red spider",
    5: "6. Green mirid bug",
    6: "7. Healthy leaf",
}


class TeaLeafPredictor:
    """Nạp mô hình Swin-Tiny và thực hiện suy luận thread-safe."""

    def __init__(self) -> None:
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.device_name = (
            torch.cuda.get_device_name(0) if torch.cuda.is_available() else "CPU"
        )
        self.lock = threading.Lock()

        if CLASS_MAP_PATH.exists():
            with CLASS_MAP_PATH.open("r", encoding="utf-8") as f:
                raw_map = json.load(f)
            self.idx_to_class = {int(k): v for k, v in raw_map.items()}
        else:
            self.idx_to_class = dict(FALLBACK_CLASSES)

        self.num_classes = len(self.idx_to_class)
        self.model = timm.create_model(
            "swin_tiny_patch4_window7_224",
            pretrained=False,
            num_classes=self.num_classes,
        )

        if not MODEL_PATH.exists():
            raise FileNotFoundError(f"Không tìm thấy tệp trọng số: {MODEL_PATH}")

        state_dict = torch.load(MODEL_PATH, map_location=self.device, weights_only=True)
        self.model.load_state_dict(state_dict)
        self.model.to(self.device)
        self.model.eval()

        self.transform = transforms.Compose(
            [
                transforms.Resize((224, 224)),
                transforms.ToTensor(),
                transforms.Normalize(mean=IMAGENET_MEAN, std=IMAGENET_STD),
            ]
        )

        # Warmup 1 lượt để ổn định thời gian suy luận GPU/CPU
        dummy = torch.zeros(1, 3, 224, 224, device=self.device)
        with torch.no_grad():
            _ = self.model(dummy)

    def predict_image_bytes(self, image_bytes: bytes) -> dict[str, Any]:
        """Dự đoán nhãn bệnh, xác suất 7 lớp và hồ sơ bệnh học từ bytes ảnh."""
        t0 = time.perf_counter()
        with Image.open(io.BytesIO(image_bytes)) as img:
            img = ImageOps.exif_transpose(img).convert("RGB")
            width, height = img.size
            tensor_img = self.transform(img).unsqueeze(0).to(self.device)

        with self.lock:
            with torch.no_grad():
                logits = self.model(tensor_img)
                probs = F.softmax(logits, dim=1)[0].detach().cpu()

        latency_ms = round((time.perf_counter() - t0) * 1000, 1)

        ranked = sorted(
            [
                {
                    "index": idx,
                    "raw_label": self.idx_to_class.get(idx, f"Class {idx}"),
                    "vi_name": get_disease_info(self.idx_to_class.get(idx, ""))["vi_name"],
                    "probability": round(float(probs[idx].item()) * 100, 2),
                }
                for idx in range(self.num_classes)
            ],
            key=lambda x: x["probability"],
            reverse=True,
        )

        top = ranked[0]
        raw_label = top["raw_label"]
        info = get_disease_info(raw_label)
        is_healthy = raw_label.strip().lower().endswith("healthy leaf")

        return {
            "raw_label": raw_label,
            "confidence": top["probability"],
            "is_healthy": is_healthy,
            "latency_ms": latency_ms,
            "image_size": {"width": width, "height": height},
            "device": self.device.type.upper(),
            "device_name": self.device_name,
            "probabilities": ranked,
            "disease_info": info,
        }


PREDICTOR: TeaLeafPredictor | None = None


class TeaLeafHTTPHandler(BaseHTTPRequestHandler):
    """HTTP handler phục vụ static files và API chẩn đoán cục bộ."""

    server_version = "TeaLeafDiagnosis/1.0"

    def log_message(self, format: str, *args: Any) -> None:
        # Giữ log console gọn khi chạy camera real-time
        if args and str(args[0]).startswith("POST /api/predict"):
            return
        super().log_message(format, *args)

    def _send_json(self, status: int, payload: dict[str, Any]) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _serve_static(self, rel_path: str) -> None:
        if rel_path in ("", "/"):
            rel_path = "index.html"
        else:
            rel_path = rel_path.lstrip("/")

        target = (STATIC_DIR / rel_path).resolve()
        if not str(target).startswith(str(STATIC_DIR.resolve())) or not target.is_file():
            self._send_json(HTTPStatus.NOT_FOUND, {"error": "Không tìm thấy tài nguyên."})
            return

        content_type, _ = mimetypes.guess_type(str(target))
        if content_type is None:
            content_type = "application/octet-stream"
        if content_type.startswith("text/") or content_type == "application/javascript":
            content_type = f"{content_type}; charset=utf-8"

        data = target.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/api/health":
            assert PREDICTOR is not None
            self._send_json(
                HTTPStatus.OK,
                {
                    "status": "ready",
                    "model": "swin_tiny_patch4_window7_224",
                    "num_classes": PREDICTOR.num_classes,
                    "device": PREDICTOR.device.type.upper(),
                    "device_name": PREDICTOR.device_name,
                },
            )
            return

        if parsed.path == "/api/classes":
            assert PREDICTOR is not None
            classes = [
                {
                    "index": idx,
                    "raw_label": name,
                    "disease_info": get_disease_info(name),
                }
                for idx, name in sorted(PREDICTOR.idx_to_class.items())
            ]
            self._send_json(HTTPStatus.OK, {"classes": classes})
            return

        self._serve_static(parsed.path)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path != "/api/predict":
            self._send_json(HTTPStatus.NOT_FOUND, {"error": "Endpoint không tồn tại."})
            return

        try:
            content_length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Content-Length không hợp lệ."})
            return

        if content_length <= 0 or content_length > 25 * 1024 * 1024:
            self._send_json(
                HTTPStatus.BAD_REQUEST,
                {"error": "Dung lượng ảnh phải lớn hơn 0 và nhỏ hơn 25 MB."},
            )
            return

        raw_body = self.rfile.read(content_length)
        content_type = (self.headers.get("Content-Type") or "").lower()

        try:
            if "application/json" in content_type:
                payload = json.loads(raw_body.decode("utf-8"))
                data_url = payload.get("image", "")
                if "," in data_url:
                    data_url = data_url.split(",", 1)[1]
                image_bytes = base64.b64decode(data_url)
            else:
                image_bytes = raw_body

            assert PREDICTOR is not None
            result = PREDICTOR.predict_image_bytes(image_bytes)
            self._send_json(HTTPStatus.OK, result)
        except Exception as exc:
            self._send_json(
                HTTPStatus.BAD_REQUEST,
                {"error": f"Không thể xử lý ảnh đầu vào: {exc}"},
            )


def main() -> None:
    global PREDICTOR
    host = os.environ.get("TEALEAF_HOST", DEFAULT_HOST)
    port = int(os.environ.get("TEALEAF_PORT", str(DEFAULT_PORT)))

    print("Đang nạp mô hình Swin-Tiny...")
    PREDICTOR = TeaLeafPredictor()
    print(f"Đã nạp mô hình thành công trên {PREDICTOR.device_name} ({PREDICTOR.device}).")

    server = ThreadingHTTPServer((host, port), TeaLeafHTTPHandler)
    url = f"http://{host}:{port}"
    print(f"Ứng dụng đang chạy cục bộ tại: {url}")
    print("Nhấn Ctrl+C để dừng máy chủ.")

    if os.environ.get("TEALEAF_NO_BROWSER") != "1":
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nĐã dừng máy chủ.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
