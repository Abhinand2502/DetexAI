# Detex AI — Trash Detection

Detex AI is an AI-powered real-time object detection system capable of identifying objects in both underwater environments and land scenarios. The system integrates the YOLOv8 deep learning model with a Django web interface, allowing users to upload images or stream input and detect objects efficiently. It is designed for marine research, safety surveillance, environmental monitoring, and general object recognition tasks.

---

## 🚀 Features
- Real-time object detection using **YOLOv8**
- Detects objects in **underwater** and **land** environments
- **Django web interface** for image upload & results display
- Bounding box visualization with confidence score
- Support for custom datasets & model retraining
- Clean UI and efficient performance

---

## 🛠 Tech Stack
| Technology | Purpose |
|------------|---------|
| Python | Backend & model integration |
| Django | Web framework |
| YOLOv8 | Object detection model |
| OpenCV | Image processing |
| SQLite | Local database |
| HTML / CSS / Bootstrap | Frontend UI |

---

## 📁 Project Structure
DetexAI/
│── detector/ # Detection logic (YOLO integration)
│── media/ # Uploaded dataset & images
│── mysite/ # Django project files, templates & settings
│── yolov8n.pt # YOLOv8 pre-trained model weights
│── db.sqlite3 # Local DB
│── manage.py # Django server script
│── requirements.txt # Dependencies



---

## ⚙️ How It Works
1. User uploads an image
2. The system preprocesses the image via OpenCV
3. The YOLOv8 model detects visual objects and generates bounding boxes
4. The detected objects & confidence percentages are displayed in the web UI

---

## ▶️ Installation & Setup
```bash
git clone https://github.com/Abhinand2502/DetexAI
cd DetexAI
pip install -r requirements.txt
python manage.py runserver
