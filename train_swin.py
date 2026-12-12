import os
import json
import time
from pathlib import Path
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader
from torchvision import transforms, datasets
import timm
from tqdm import tqdm
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import classification_report, confusion_matrix

def main():
    # ==============================================================================
    # 1. CẤU HÌNH ĐƯỜNG DẪN ĐẦU VÀO, ĐẦU RA & SIÊU THAM SỐ
    # ==============================================================================
    PROJECT_ROOT = Path(__file__).resolve().parent
    DATA_DIR   = str(PROJECT_ROOT / "dataset")         # Thư mục đầu vào (chứa train, val, test)
    OUTPUT_DIR = str(PROJECT_ROOT / "output" / "final") # Thư mục đầu ra

    BATCH_SIZE    = 32     # Giảm xuống 16 nếu GPU bị quá tải VRAM
    EPOCHS        = 15     # Số kỷ nguyên
    LEARNING_RATE = 1e-4   
    NUM_CLASSES   = 7      
    NUM_WORKERS   = 0      # Đặt = 0 để an toàn tuyệt đối trên Windows

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # Kích hoạt GPU (nếu có)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"🚀 Thiết bị chạy: {device}")
    if torch.cuda.is_available():
        print(f"🎮 Card đồ họa GPU: {torch.cuda.get_device_name(0)}")
    else:
        print("⚠️ Đang chạy bằng CPU. (Nếu máy có card GPU NVIDIA, hãy kiểm tra lại cài đặt PyTorch CUDA)")

    # ==============================================================================
    # 2. ĐỊNH NGHĨA TIỀN XỬ LÝ & TẢI DỮ LIỆU
    # ==============================================================================
    IMAGENET_MEAN = [0.485, 0.456, 0.406]
    IMAGENET_STD  = [0.229, 0.224, 0.225]

    train_transforms = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.RandomHorizontalFlip(p=0.5),
        transforms.RandomVerticalFlip(p=0.3),
        transforms.RandomRotation(degrees=15),
        transforms.ColorJitter(brightness=0.2, contrast=0.2),
        transforms.ToTensor(),
        transforms.Normalize(mean=IMAGENET_MEAN, std=IMAGENET_STD)
    ])

    val_test_transforms = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(mean=IMAGENET_MEAN, std=IMAGENET_STD)
    ])

    train_dataset = datasets.ImageFolder(os.path.join(DATA_DIR, "train"), transform=train_transforms)
    val_dataset   = datasets.ImageFolder(os.path.join(DATA_DIR, "val"), transform=val_test_transforms)
    test_dataset  = datasets.ImageFolder(os.path.join(DATA_DIR, "test"), transform=val_test_transforms)

    class_to_idx = train_dataset.class_to_idx
    idx_to_class = {v: k for k, v in class_to_idx.items()}
    with open(os.path.join(OUTPUT_DIR, "class_indices.json"), "w", encoding="utf-8") as f:
        json.dump(idx_to_class, f, ensure_ascii=False, indent=4)

    print(f"\n📊 Thống kê tập dữ liệu:")
    print(f" - Train: {len(train_dataset)} | Val: {len(val_dataset)} | Test: {len(test_dataset)}")

    # Bật pin_memory chỉ khi có CUDA GPU
    is_cuda = torch.cuda.is_available()
    train_loader = DataLoader(train_dataset, batch_size=BATCH_SIZE, shuffle=True, num_workers=NUM_WORKERS, pin_memory=is_cuda)
    val_loader   = DataLoader(val_dataset, batch_size=BATCH_SIZE, shuffle=False, num_workers=NUM_WORKERS, pin_memory=is_cuda)
    test_loader  = DataLoader(test_dataset, batch_size=BATCH_SIZE, shuffle=False, num_workers=NUM_WORKERS, pin_memory=is_cuda)

    # ==============================================================================
    # 3. KHỞI TẠO MÔ HÌNH SWIN TRANSFORMER
    # ==============================================================================
    print("\n🔄 Đang nạp mô hình Swin-Tiny Pre-trained từ ImageNet...")
    model = timm.create_model('swin_tiny_patch4_window7_224', pretrained=True, num_classes=NUM_CLASSES)
    model = model.to(device)

    criterion = nn.CrossEntropyLoss()
    optimizer = optim.AdamW(model.parameters(), lr=LEARNING_RATE, weight_decay=0.05)
    scheduler = optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=EPOCHS)

    # ==============================================================================
    # 4. VÒNG LẶP HUẤN LUYỆN
    # ==============================================================================
    best_val_acc = 0.0
    best_model_path = os.path.join(OUTPUT_DIR, "best_swin_tea_leaf.pth")
    history = {'train_loss': [], 'train_acc': [], 'val_loss': [], 'val_acc': []}

    print("🚀 BẮT ĐẦU QUÁ TRÌNH HUẤN LUYỆN...")
    start_time = time.time()

    for epoch in range(EPOCHS):
        print(f"\n📌 Epoch [{epoch+1}/{EPOCHS}] - LR: {optimizer.param_groups[0]['lr']:.6f}")
        
        # --- TRAIN ---
        model.train()
        train_loss, train_correct, total_train = 0.0, 0, 0
        for images, labels in tqdm(train_loader, desc="Training"):
            images, labels = images.to(device), labels.to(device)
            optimizer.zero_grad()
            outputs = model(images)
            loss = criterion(outputs, labels)
            loss.backward()
            optimizer.step()
            
            train_loss += loss.item() * images.size(0)
            _, preds = torch.max(outputs, 1)
            train_correct += torch.sum(preds == labels.data)
            total_train += labels.size(0)
            
        epoch_train_loss = train_loss / total_train
        epoch_train_acc  = (train_correct.double() / total_train).item() * 100
        
        # --- VALIDATION ---
        model.eval()
        val_loss, val_correct, total_val = 0.0, 0, 0
        with torch.no_grad():
            for images, labels in tqdm(val_loader, desc="Validation"):
                images, labels = images.to(device), labels.to(device)
                outputs = model(images)
                loss = criterion(outputs, labels)
                
                val_loss += loss.item() * images.size(0)
                _, preds = torch.max(outputs, 1)
                val_correct += torch.sum(preds == labels.data)
                total_val += labels.size(0)
                
        epoch_val_loss = val_loss / total_val
        epoch_val_acc  = (val_correct.double() / total_val).item() * 100
        
        scheduler.step()
        
        history['train_loss'].append(epoch_train_loss)
        history['train_acc'].append(epoch_train_acc)
        history['val_loss'].append(epoch_val_loss)
        history['val_acc'].append(epoch_val_acc)
        
        print(f" 🔹 Train Loss: {epoch_train_loss:.4f} | Train Acc: {epoch_train_acc:.2f}%")
        print(f" 🔸 Val Loss:   {epoch_val_loss:.4f} | Val Acc:   {epoch_val_acc:.2f}%")
        
        if epoch_val_acc > best_val_acc:
            best_val_acc = epoch_val_acc
            torch.save(model.state_dict(), best_model_path)
            print(f" 🏆 Đã lưu Mô hình Tốt nhất vào: {best_model_path}")

    print(f"\n✅ Hoàn thành Huấn luyện! Thời gian: {(time.time() - start_time)/60:.2f} phút.")

    # ==============================================================================
    # 5. XUẤT BÁO CÁO & ĐÁNH GIÁ TRÊN TẬP TEST
    # ==============================================================================
    print("\n📊 Đang xuất biểu đồ huấn luyện và đánh giá trên tập Test...")

    plt.figure(figsize=(12, 5))
    plt.subplot(1, 2, 1)
    plt.plot(range(1, EPOCHS+1), history['train_loss'], label='Train Loss', color='blue')
    plt.plot(range(1, EPOCHS+1), history['val_loss'], label='Val Loss', color='orange')
    plt.title('Loss Curve')
    plt.xlabel('Epochs')
    plt.ylabel('Loss')
    plt.legend()
    plt.grid(True)

    plt.subplot(1, 2, 2)
    plt.plot(range(1, EPOCHS+1), history['train_acc'], label='Train Acc', color='blue')
    plt.plot(range(1, EPOCHS+1), history['val_acc'], label='Val Acc', color='orange')
    plt.title('Accuracy Curve (%)')
    plt.xlabel('Epochs')
    plt.ylabel('Accuracy (%)')
    plt.legend()
    plt.grid(True)

    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, "training_curves.png"), dpi=300)
    plt.close()

    model.load_state_dict(torch.load(best_model_path))
    model.eval()

    y_true, y_pred = [], []
    with torch.no_grad():
        for images, labels in tqdm(test_loader, desc="Testing"):
            images = images.to(device)
            outputs = model(images)
            _, preds = torch.max(outputs, 1)
            y_true.extend(labels.numpy())
            y_pred.extend(preds.cpu().numpy())

    target_names = [idx_to_class[i] for i in range(NUM_CLASSES)]
    report_str = classification_report(y_true, y_pred, target_names=target_names, digits=4)
    print("\n📋 Kết quả chi tiết trên tập Test:")
    print(report_str)

    with open(os.path.join(OUTPUT_DIR, "classification_report.txt"), "w", encoding="utf-8") as f:
        f.write(report_str)

    cm = confusion_matrix(y_true, y_pred)
    plt.figure(figsize=(9, 7))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', xticklabels=target_names, yticklabels=target_names)
    plt.title('Confusion Matrix on Test Set')
    plt.xlabel('Predicted Label')
    plt.ylabel('True Label')
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, "confusion_matrix.png"), dpi=300)
    plt.close()

    print(f"\n🎉 TẤT CẢ KẾT QUẢ ĐÃ ĐƯỢC LƯU TẠI THƯ MỤC: {os.path.abspath(OUTPUT_DIR)}")

# 🛑 BẮT BUỘC TRÊN WINDOWS ĐỂ XỬ LÝ MULTIPROCESSING
if __name__ == '__main__':
    main()