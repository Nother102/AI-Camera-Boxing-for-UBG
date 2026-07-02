# 🥊 AI Camera Boxing for UBG (Untitled Boxing Game - Roblox)

ใช้กล้องเว็บแคมร่วมกับ **YOLO Pose Estimation** เพื่อควบคุมตัวละครในเกม **Untitled Boxing Game** บน Roblox ด้วยท่าทางร่างกายจริง!

## 🎮 วิธีควบคุม

| ท่าทาง | ผลในเกม |
|---|---|
| เอียงหัว **ซ้าย** (ออกจอฝั่งขวา) | กดปุ่ม **A** (เดินซ้าย) |
| เอียงหัว **ขวา** (ออกจอฝั่งซ้าย) | กดปุ่ม **D** (เดินขวา) |
| **ยกมือ** เหนือหัว | **คลิกซ้าย** (ต่อย) |
| ยกมือเหนือหัว + มืออยู่ขอบจอ (0-15% / 85-100%) | **คลิกขวา** (ต่อยพิเศษ) |
| **ประกบมือ** เข้าหากัน (ระยะ < 80px) | กดปุ่ม **F** ค้าง (บล็อก) |
| **ก้มหัว** ต่ำกว่าครึ่งจอ | กดปุ่ม **Space** (หลบ) |

## 📂 ไฟล์ในโปรเจกต์

| ไฟล์ | รายละเอียด |
|---|---|
| `Boxing_Roblox.py` | เวอร์ชันหลัก ใช้ `keyboard` + `mouse` library |
| `Main.py` | เวอร์ชัน GPU + ใช้ `pynput` แทน |

---

## ⚙️ วิธีติดตั้ง

### 1. ติดตั้ง Python

ต้องใช้ **Python 3.10 - 3.12** (แนะนำ 3.11)

ดาวน์โหลดได้จาก: https://www.python.org/downloads/

> ⚠️ ตอนติดตั้ง **ให้ติ๊กเลือก "Add Python to PATH"** ด้วย!

### 2. Clone โปรเจกต์

```bash
git clone https://github.com/Nother102/AI-Camera-Boxing-for-UBG.git
cd AI-Camera-Boxing-for-UBG
```

### 3. สร้าง Virtual Environment

```bash
python -m venv venv
```

### 4. เปิดใช้งาน Virtual Environment

**PowerShell:**
```powershell
.\venv\Scripts\Activate.ps1
```

**Command Prompt (CMD):**
```cmd
.\venv\Scripts\activate.bat
```

### 5. ติดตั้ง PyTorch (พร้อม CUDA สำหรับ GPU)

ถ้ามีการ์ดจอ **NVIDIA** (แนะนำ เร็วกว่ามาก):
```bash
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu130
```

ถ้าใช้ **CPU** อย่างเดียว:
```bash
pip install torch torchvision
```

### 6. ติดตั้ง Library ที่เหลือ

```bash
pip install -r requirements.txt
```

### 7. ดาวน์โหลด YOLO Model

ตัวโปรแกรมจะดาวน์โหลดไฟล์ `yolo11m-pose.pt` **อัตโนมัติ** ในครั้งแรกที่รัน

หรือจะดาวน์โหลดเองจาก: https://docs.ultralytics.com/models/yolo11/#supported-tasks-and-modes

วางไฟล์ `yolo11m-pose.pt` ไว้ในโฟลเดอร์เดียวกับโค้ด

---

## 🚀 วิธีรัน

> ⚠️ **ต้องรันด้วยสิทธิ์ Administrator** เพราะ `keyboard` / `mouse` library ต้องการสิทธิ์ในการกดปุ่ม

```bash
python Boxing_Roblox.py
```

หรือเวอร์ชัน GPU (ใช้ `pynput`):
```bash
python Main.py
```

### กด `Q` ที่หน้าต่าง YOLO เพื่อปิดโปรแกรม

---

## 💻 System Requirements

- **OS:** Windows 10/11
- **Python:** 3.10 - 3.12
- **Webcam:** USB / Built-in (รองรับ 1080p แนะนำ)
- **GPU (Optional):** NVIDIA GPU + CUDA 13.0 สำหรับ `Main.py`

---

## 📜 License

MIT License - ใช้งานได้อิสระ
