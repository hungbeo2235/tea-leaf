"use strict";

const state = {
  mode: "image",
  stream: null,
  scanTimer: null,
  isPaused: false,
  isPredictingCamera: false,
  history: [],
  catalog: [],
  lastImageUrl: null,
};

const el = {
  systemPill: document.getElementById("system-status"),
  systemText: document.getElementById("system-status-text"),
  btnModeImage: document.getElementById("btn-mode-image"),
  btnModeCamera: document.getElementById("btn-mode-camera"),
  panelImage: document.getElementById("panel-image"),
  panelCamera: document.getElementById("panel-camera"),

  fileInput: document.getElementById("file-input"),
  btnPickFile: document.getElementById("btn-pick-file"),
  btnClearImage: document.getElementById("btn-clear-image"),
  dropzone: document.getElementById("dropzone"),
  emptyDropHint: document.getElementById("empty-drop-hint"),
  previewImage: document.getElementById("preview-image"),
  imageLoading: document.getElementById("image-loading"),
  imageMeta: document.getElementById("image-meta"),

  btnCameraToggle: document.getElementById("btn-camera-toggle"),
  btnCameraSnapshot: document.getElementById("btn-camera-snapshot"),
  btnCameraPause: document.getElementById("btn-camera-pause"),
  cameraVideo: document.getElementById("camera-video"),
  cameraCanvas: document.getElementById("camera-canvas"),
  cameraPlaceholder: document.getElementById("camera-placeholder"),
  cameraHud: document.getElementById("camera-hud"),
  hudLabel: document.getElementById("hud-label"),
  hudScore: document.getElementById("hud-score"),
  cameraSelect: document.getElementById("camera-select"),
  scanInterval: document.getElementById("scan-interval"),

  historyCount: document.getElementById("history-count"),
  historyStrip: document.getElementById("history-strip"),

  errorBanner: document.getElementById("error-banner"),
  resultEmpty: document.getElementById("result-empty"),
  resultContent: document.getElementById("result-content"),
  classCatalog: document.getElementById("class-catalog"),

  verdictCard: document.getElementById("verdict-card"),
  verdictBadge: document.getElementById("verdict-badge"),
  verdictLatency: document.getElementById("verdict-latency"),
  verdictViName: document.getElementById("verdict-vi-name"),
  verdictEnName: document.getElementById("verdict-en-name"),
  verdictSciName: document.getElementById("verdict-sci-name"),
  verdictConfidence: document.getElementById("verdict-confidence"),
  verdictBar: document.getElementById("verdict-bar"),
  ambiguityNote: document.getElementById("ambiguity-note"),
  verdictCategory: document.getElementById("verdict-category"),
  probList: document.getElementById("prob-list"),
  severityText: document.getElementById("severity-text"),
  diseaseSummary: document.getElementById("disease-summary"),
  diseaseSymptoms: document.getElementById("disease-symptoms"),
  diseaseConditions: document.getElementById("disease-conditions"),
  diseaseManagement: document.getElementById("disease-management"),
};

function showError(message) {
  if (!message) {
    el.errorBanner.textContent = "";
    el.errorBanner.classList.add("is-hidden");
    return;
  }
  el.errorBanner.textContent = message;
  el.errorBanner.classList.remove("is-hidden");
}

function renderList(listNode, items) {
  listNode.innerHTML = "";
  (items || []).forEach((text) => {
    const li = document.createElement("li");
    li.textContent = text;
    listNode.appendChild(li);
  });
}

function renderDiagnosisResult(data, isPreviewOnly = false) {
  showError("");
  const info = data.disease_info || {};
  const severity = info.severity || (data.is_healthy ? "healthy" : "high");

  el.resultEmpty.classList.add("is-hidden");
  el.resultContent.classList.remove("is-hidden");

  el.verdictCard.classList.remove("severity-healthy", "severity-medium", "severity-high");
  el.verdictCard.classList.add(`severity-${severity}`);

  el.verdictBadge.textContent = isPreviewOnly
    ? "Tra cứu danh mục"
    : data.is_healthy
    ? "Lá khỏe mạnh"
    : "Phát hiện dấu hiệu bệnh";

  el.verdictLatency.textContent = isPreviewOnly
    ? "Chưa chạy ảnh"
    : `${data.latency_ms} ms · ${data.device}`;

  el.verdictViName.textContent = info.vi_name || data.raw_label;
  el.verdictEnName.textContent = info.en_name || data.raw_label;
  el.verdictSciName.textContent = info.scientific_name || "";

  const conf = isPreviewOnly ? 0 : Number(data.confidence || 0);
  el.verdictConfidence.textContent = isPreviewOnly ? "--" : `${conf.toFixed(2)}%`;
  el.verdictBar.style.width = `${Math.max(0, Math.min(100, conf))}%`;

  const probs = data.probabilities || [];
  if (!isPreviewOnly && probs.length >= 2) {
    const gap = probs[0].probability - probs[1].probability;
    if (conf < 75 || gap < 15) {
      el.ambiguityNote.textContent =
        `Lưu ý phân biệt: Xác suất giữa "${probs[0].vi_name}" (${probs[0].probability.toFixed(1)}%) ` +
        `và "${probs[1].vi_name}" (${probs[1].probability.toFixed(1)}%) khá gần nhau. ` +
        `Hãy chụp cận cảnh vết bệnh rõ nét dưới ánh sáng tự nhiên để xác nhận lại.`;
      el.ambiguityNote.classList.remove("is-hidden");
    } else {
      el.ambiguityNote.classList.add("is-hidden");
    }
  } else {
    el.ambiguityNote.classList.add("is-hidden");
  }

  el.verdictCategory.textContent = info.category || "Phân loại";
  el.probList.innerHTML = "";
  probs.forEach((item, idx) => {
    const row = document.createElement("div");
    row.className = idx === 0 && !isPreviewOnly ? "prob-row is-top" : "prob-row";

    const label = document.createElement("span");
    label.className = "prob-label";
    label.textContent = `${item.vi_name} (${item.raw_label.replace(/^\d+\.\s*/, "")})`;

    const val = document.createElement("span");
    val.className = "prob-val tabular";
    val.textContent = isPreviewOnly ? "--" : `${item.probability.toFixed(2)}%`;

    const track = document.createElement("div");
    track.className = "prob-track";

    const fill = document.createElement("div");
    fill.className = "prob-fill";
    fill.style.width = isPreviewOnly ? "0%" : `${Math.max(0, Math.min(100, item.probability))}%`;

    track.appendChild(fill);
    row.appendChild(label);
    row.appendChild(val);
    row.appendChild(track);
    el.probList.appendChild(row);
  });

  el.severityText.textContent = info.severity_label || "";
  el.diseaseSummary.textContent = info.summary || "";
  renderList(el.diseaseSymptoms, info.symptoms);
  renderList(el.diseaseConditions, info.conditions);
  renderList(el.diseaseManagement, info.management);
}

function addToHistory(thumbUrl, fileName, data) {
  state.history.unshift({ thumbUrl, fileName, data });
  if (state.history.length > 6) {
    const removed = state.history.pop();
    if (removed && removed.thumbUrl && removed.thumbUrl.startsWith("blob:")) {
      URL.revokeObjectURL(removed.thumbUrl);
    }
  }
  renderHistory();
}

function renderHistory() {
  el.historyCount.textContent = `${state.history.length} mẫu`;
  el.historyStrip.innerHTML = "";

  if (state.history.length === 0) {
    const p = document.createElement("p");
    p.className = "history-empty";
    p.textContent =
      "Chưa có lượt chẩn đoán nào. Ảnh tải lên hoặc khung hình đã chụp sẽ lưu tạm tại đây.";
    el.historyStrip.appendChild(p);
    return;
  }

  state.history.forEach((entry) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "history-item";
    btn.addEventListener("click", () => {
      switchMode("image");
      showPreviewUrl(entry.thumbUrl, entry.fileName, entry.data.image_size);
      renderDiagnosisResult(entry.data);
    });

    const img = document.createElement("img");
    img.className = "history-thumb";
    img.src = entry.thumbUrl;
    img.alt = entry.fileName;

    const info = document.createElement("div");
    info.className = "history-info";

    const name = document.createElement("span");
    name.className = "history-name";
    name.textContent = entry.data.disease_info.vi_name;

    const conf = document.createElement("span");
    conf.className = "history-conf tabular";
    conf.textContent = `${entry.data.confidence.toFixed(1)}% · ${entry.data.latency_ms} ms`;

    info.appendChild(name);
    info.appendChild(conf);
    btn.appendChild(img);
    btn.appendChild(info);
    el.historyStrip.appendChild(btn);
  });
}

function showPreviewUrl(url, fileName, imageSize) {
  el.emptyDropHint.classList.add("is-hidden");
  el.previewImage.src = url;
  el.previewImage.classList.remove("is-hidden");
  el.dropzone.classList.add("has-image");
  el.btnClearImage.disabled = false;

  const dims = imageSize ? `${imageSize.width}×${imageSize.height} px` : "";
  el.imageMeta.innerHTML = `<span>Tệp: ${escapeHtml(fileName)}</span><span class="tabular">${dims}</span>`;
}

function escapeHtml(str) {
  return String(str)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

async function predictBlob(blob, sourceName, saveHistory = true) {
  const response = await fetch("/api/predict", {
    method: "POST",
    headers: { "Content-Type": blob.type || "application/octet-stream" },
    body: blob,
  });
  const data = await response.json();
  if (!response.ok) {
    throw new Error(data.error || "Không thể dự đoán ảnh.");
  }

  if (saveHistory) {
    const thumbUrl = URL.createObjectURL(blob);
    showPreviewUrl(thumbUrl, sourceName, data.image_size);
    addToHistory(thumbUrl, sourceName, data);
  }
  return data;
}

async function handleImageFile(file) {
  if (!file) return;
  showError("");
  const localUrl = URL.createObjectURL(file);
  showPreviewUrl(localUrl, file.name, null);
  el.imageLoading.classList.remove("is-hidden");

  try {
    const data = await predictBlob(file, file.name, true);
    URL.revokeObjectURL(localUrl);
    renderDiagnosisResult(data);
  } catch (err) {
    showError(err.message || "Lỗi khi đọc và phân tích ảnh.");
  } finally {
    el.imageLoading.classList.add("is-hidden");
  }
}

function clearCurrentImage() {
  el.previewImage.src = "";
  el.previewImage.classList.add("is-hidden");
  el.emptyDropHint.classList.remove("is-hidden");
  el.dropzone.classList.remove("has-image");
  el.btnClearImage.disabled = true;
  el.fileInput.value = "";
  el.imageMeta.innerHTML = "<span>Chưa chọn tệp ảnh</span>";
  el.resultContent.classList.add("is-hidden");
  el.resultEmpty.classList.remove("is-hidden");
  showError("");
}

/* Camera Mode */
async function populateCameras() {
  if (!navigator.mediaDevices || !navigator.mediaDevices.enumerateDevices) return;
  const devices = await navigator.mediaDevices.enumerateDevices();
  const videos = devices.filter((d) => d.kind === "videoinput");
  const currentVal = el.cameraSelect.value;
  el.cameraSelect.innerHTML = '<option value="">Mặc định của máy</option>';
  videos.forEach((cam, idx) => {
    const opt = document.createElement("option");
    opt.value = cam.deviceId;
    opt.textContent = cam.label || `Camera ${idx + 1}`;
    el.cameraSelect.appendChild(opt);
  });
  if (currentVal) el.cameraSelect.value = currentVal;
}

async function startCamera() {
  showError("");
  if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
    showError("Trình duyệt không hỗ trợ truy cập Camera. Hãy mở ứng dụng trên Chrome hoặc Edge tại http://127.0.0.1.");
    return;
  }

  stopCamera();

  const deviceId = el.cameraSelect.value;
  const constraints = {
    video: {
      width: { ideal: 1280 },
      height: { ideal: 720 },
      ...(deviceId ? { deviceId: { exact: deviceId } } : { facingMode: "environment" }),
    },
    audio: false,
  };

  try {
    state.stream = await navigator.mediaDevices.getUserMedia(constraints);
    el.cameraVideo.srcObject = state.stream;
    await el.cameraVideo.play();
    await populateCameras();

    el.cameraPlaceholder.classList.add("is-hidden");
    el.cameraVideo.classList.remove("is-hidden");
    el.cameraHud.classList.remove("is-hidden");
    el.btnCameraSnapshot.disabled = false;
    el.btnCameraPause.disabled = false;
    state.isPaused = false;
    el.btnCameraPause.textContent = "Tạm dừng quét";
    el.btnCameraToggle.innerHTML = `
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
        <rect x="6" y="6" width="12" height="12" rx="1" />
      </svg>
      <span>Tắt Camera</span>
    `;

    scheduleCameraScan();
  } catch (err) {
    showError(
      "Không thể mở Webcam (" +
        (err.message || "từ chối quyền hoặc chưa kết nối thiết bị") +
        "). Kiểm tra quyền camera của trình duyệt."
    );
  }
}

function stopCamera() {
  if (state.scanTimer) {
    clearTimeout(state.scanTimer);
    state.scanTimer = null;
  }
  if (state.stream) {
    state.stream.getTracks().forEach((t) => t.stop());
    state.stream = null;
  }
  el.cameraVideo.srcObject = null;
  el.cameraVideo.classList.add("is-hidden");
  el.cameraHud.classList.add("is-hidden");
  el.cameraPlaceholder.classList.remove("is-hidden");
  el.btnCameraSnapshot.disabled = true;
  el.btnCameraPause.disabled = true;
  el.btnCameraToggle.innerHTML = `
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
      <polygon points="6 3 20 12 6 21 6 3" />
    </svg>
    <span>Bật Camera HD</span>
  `;
}

function captureVideoBlob() {
  const video = el.cameraVideo;
  if (!video.videoWidth || !video.videoHeight) return Promise.resolve(null);
  el.cameraCanvas.width = video.videoWidth;
  el.cameraCanvas.height = video.videoHeight;
  const ctx = el.cameraCanvas.getContext("2d");
  ctx.drawImage(video, 0, 0, video.videoWidth, video.videoHeight);
  return new Promise((resolve) => el.cameraCanvas.toBlob(resolve, "image/jpeg", 0.9));
}

async function scanCameraOnce() {
  if (!state.stream || state.mode !== "camera" || state.isPaused || state.isPredictingCamera) {
    return;
  }
  state.isPredictingCamera = true;
  try {
    const blob = await captureVideoBlob();
    if (blob) {
      const data = await predictBlob(blob, "camera_frame.jpg", false);
      el.hudLabel.textContent = data.disease_info.vi_name;
      el.hudScore.textContent = `${data.confidence.toFixed(1)}% · ${data.latency_ms} ms`;
      el.cameraHud.classList.toggle("is-disease", !data.is_healthy);
      renderDiagnosisResult(data);
    }
  } catch (err) {
    el.hudLabel.textContent = "Lỗi phân tích khung hình";
  } finally {
    state.isPredictingCamera = false;
  }
}

function scheduleCameraScan() {
  if (state.scanTimer) clearTimeout(state.scanTimer);
  if (!state.stream || state.mode !== "camera") return;

  const intervalMs = Number(el.scanInterval.value || 650);
  state.scanTimer = setTimeout(async () => {
    await scanCameraOnce();
    scheduleCameraScan();
  }, intervalMs);
}

async function snapshotCameraFrame() {
  const blob = await captureVideoBlob();
  if (!blob) return;
  const ts = new Date().toLocaleTimeString("vi-VN", { hour12: false }).replaceAll(":", "-");
  const name = `camera_${ts}.jpg`;
  const data = await predictBlob(blob, name, true);
  stopCamera();
  switchMode("image");
  renderDiagnosisResult(data);
}

function switchMode(targetMode) {
  if (state.mode === targetMode) return;
  state.mode = targetMode;

  const isImg = targetMode === "image";
  el.btnModeImage.classList.toggle("is-active", isImg);
  el.btnModeCamera.classList.toggle("is-active", !isImg);
  el.btnModeImage.setAttribute("aria-pressed", String(isImg));
  el.btnModeCamera.setAttribute("aria-pressed", String(!isImg));

  el.panelImage.classList.toggle("is-hidden", !isImg);
  el.panelCamera.classList.toggle("is-hidden", isImg);

  if (isImg) {
    stopCamera();
  }
}

async function initApp() {
  try {
    const [healthRes, classesRes] = await Promise.all([
      fetch("/api/health"),
      fetch("/api/classes"),
    ]);

    if (!healthRes.ok) throw new Error("Không kết nối được backend.");
    const health = await healthRes.json();
    el.systemText.textContent = `Sẵn sàng · ${health.device} (${health.num_classes} lớp)`;

    if (classesRes.ok) {
      const clsData = await classesRes.json();
      state.catalog = clsData.classes || [];
      renderCatalog();
    }
  } catch (err) {
    el.systemPill.classList.add("is-error");
    el.systemText.textContent = "Mất kết nối máy chủ cục bộ";
    showError("Không thể kết nối tới máy chủ suy luận tại /api/health.");
  }
}

function renderCatalog() {
  el.classCatalog.innerHTML = "";
  state.catalog.forEach((item) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "catalog-item";

    const name = document.createElement("span");
    name.className = "catalog-item-name";
    name.textContent = item.disease_info.vi_name;

    const cat = document.createElement("span");
    cat.className = "catalog-item-cat";
    cat.textContent = item.disease_info.category;

    btn.appendChild(name);
    btn.appendChild(cat);

    btn.addEventListener("click", () => {
      const previewPayload = {
        raw_label: item.raw_label,
        confidence: 0,
        is_healthy: item.raw_label.toLowerCase().endsWith("healthy leaf"),
        latency_ms: 0,
        device: "-",
        probabilities: state.catalog.map((c) => ({
          raw_label: c.raw_label,
          vi_name: c.disease_info.vi_name,
          probability: 0,
        })),
        disease_info: item.disease_info,
      };
      renderDiagnosisResult(previewPayload, true);
    });

    el.classCatalog.appendChild(btn);
  });
}

/* Events */
el.btnModeImage.addEventListener("click", () => switchMode("image"));
el.btnModeCamera.addEventListener("click", () => switchMode("camera"));

el.btnPickFile.addEventListener("click", () => el.fileInput.click());
el.btnClearImage.addEventListener("click", clearCurrentImage);

el.fileInput.addEventListener("change", (e) => {
  const file = e.target.files && e.target.files[0];
  if (file) handleImageFile(file);
});

el.dropzone.addEventListener("click", (e) => {
  if (!el.dropzone.classList.contains("has-image") && e.target !== el.btnPickFile) {
    el.fileInput.click();
  }
});

el.dropzone.addEventListener("keydown", (e) => {
  if ((e.key === "Enter" || e.key === " ") && !el.dropzone.classList.contains("has-image")) {
    e.preventDefault();
    el.fileInput.click();
  }
});

el.dropzone.addEventListener("dragover", (e) => {
  e.preventDefault();
  el.dropzone.classList.add("is-dragover");
});

el.dropzone.addEventListener("dragleave", () => {
  el.dropzone.classList.remove("is-dragover");
});

el.dropzone.addEventListener("drop", (e) => {
  e.preventDefault();
  el.dropzone.classList.remove("is-dragover");
  const file = e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files[0];
  if (file) handleImageFile(file);
});

document.addEventListener("paste", (e) => {
  if (state.mode !== "image") return;
  const items = e.clipboardData && e.clipboardData.items;
  if (!items) return;
  for (const item of items) {
    if (item.type.startsWith("image/")) {
      const file = item.getAsFile();
      if (file) handleImageFile(file);
      break;
    }
  }
});

el.btnCameraToggle.addEventListener("click", () => {
  if (state.stream) {
    stopCamera();
  } else {
    startCamera();
  }
});

el.btnCameraPause.addEventListener("click", () => {
  state.isPaused = !state.isPaused;
  el.btnCameraPause.textContent = state.isPaused ? "Tiếp tục quét" : "Tạm dừng quét";
  if (!state.isPaused) {
    scanCameraOnce();
  }
});

el.btnCameraSnapshot.addEventListener("click", snapshotCameraFrame);
el.cameraSelect.addEventListener("change", () => {
  if (state.stream) startCamera();
});
el.scanInterval.addEventListener("change", () => {
  if (state.stream) scheduleCameraScan();
});

initApp();
