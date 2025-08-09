from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import UserRegisterForm, UserLoginForm, UserUpdateForm
from .models import DetectionHistory
from django.shortcuts import render
from django.core.files.storage import FileSystemStorage
from ultralytics import YOLO
import os
import cv2
import requests
from PIL import Image
from django.conf import settings
from django.core.files.storage import FileSystemStorage
from django.core.files import File
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .models import DetectionHistory

# Load YOLOv8 once
yolo_model = YOLO("yolov8x.pt")

# Roboflow API setup
ROBOFLOW_API_KEY = "your api key roboflow dataset"
ROBOFLOW_MODEL = "neural_ocean-i1emw"
ROBOFLOW_VERSION = "2"

@login_required
def index(request):
    context = {}
    if request.method == 'POST' and request.FILES.get('image'):
        fs = FileSystemStorage()
        image_file = request.FILES['image']
        filename = fs.save(image_file.name, image_file)
        uploaded_image_path = fs.path(filename)
        uploaded_image_url = fs.url(filename)

        # ✅ Step 1: Ensure supported format (convert AVIF/WEBP/etc. to JPG)
        try:
            with Image.open(uploaded_image_path) as img:
                if img.format.lower() not in ["jpeg", "jpg", "png"]:
                    converted_filename = os.path.splitext(filename)[0] + ".jpg"
                    converted_path = os.path.join(fs.location, converted_filename)
                    img.convert("RGB").save(converted_path, "JPEG")
                    # Use converted image for further processing
                    uploaded_image_path = converted_path
                    uploaded_image_url = fs.url(converted_filename)
                    filename = converted_filename
        except Exception as e:
            context["error"] = f"Image conversion failed: {e}"
            return render(request, "index.html", context)

        # ✅ Step 2: YOLO detection
        yolo_results = yolo_model(uploaded_image_path)
        yolo_boxes = yolo_results[0].boxes
        yolo_names = yolo_model.names
        yolo_detections = []
        for box in yolo_boxes:
            cls_id = int(box.cls[0])
            conf = float(box.conf[0])
            xyxy = box.xyxy[0].tolist()
            yolo_detections.append({
                "label": yolo_names[cls_id],
                "confidence": conf,
                "bbox": xyxy
            })

        # ✅ Step 3: Roboflow detection
        with open(uploaded_image_path, "rb") as img_file:
            response = requests.post(
                f"https://detect.roboflow.com/{ROBOFLOW_MODEL}/{ROBOFLOW_VERSION}",
                params={"api_key": ROBOFLOW_API_KEY},
                files={"file": img_file}
            )
        roboflow_data = response.json()

        roboflow_detections = []
        for pred in roboflow_data.get("predictions", []):
            x, y, w, h = pred["x"], pred["y"], pred["width"], pred["height"]
            x1, y1 = int(x - w / 2), int(y - h / 2)
            x2, y2 = int(x + w / 2), int(y + h / 2)
            roboflow_detections.append({
                "label": pred["class"],
                "confidence": pred["confidence"],
                "bbox": [x1, y1, x2, y2]
            })

        # ✅ Step 4: Combine & draw results
        combined_img = cv2.imread(uploaded_image_path)
        if combined_img is None:
            context["error"] = "Failed to read image after conversion."
            return render(request, "index.html", context)

        for det in yolo_detections:
            x1, y1, x2, y2 = map(int, det["bbox"])
            cv2.rectangle(combined_img, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv2.putText(combined_img, f"{det['label']} ({det['confidence']:.2f})",
                        (x1, y1 - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

        for det in roboflow_detections:
            x1, y1, x2, y2 = det["bbox"]
            cv2.rectangle(combined_img, (x1, y1), (x2, y2), (255, 0, 0), 2)
            cv2.putText(combined_img, f"{det['label']} ({det['confidence']:.2f})",
                        (x1, y1 - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 2)

        # ✅ Step 5: Save combined image
        combined_filename = "combined_" + filename
        combined_path = os.path.join(fs.location, combined_filename)
        cv2.imwrite(combined_path, combined_img)
        combined_image_url = fs.url(combined_filename)

        # ✅ Step 6: Save detection history
        all_labels = yolo_detections + roboflow_detections
        labels_str = ", ".join([f"{d['label']} ({d['confidence']:.2f})" for d in all_labels]) or "No objects detected"

        with open(uploaded_image_path, "rb") as up_img, open(combined_path, "rb") as det_img:
            DetectionHistory.objects.create(
                user=request.user,
                uploaded_image=File(up_img, name=filename),
                detected_image=File(det_img, name=combined_filename),
                detected_labels=labels_str
            )

        # ✅ Step 7: Pass to template
        context = {
            "uploaded_image": uploaded_image_url,
            "detected_image": combined_image_url,
            "detected_labels": labels_str
        }

    return render(request, "index.html", context)



def register(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()
            login(request, user)
            return redirect('login')
    else:
        form = UserRegisterForm()
    return render(request, 'register.html', {'form': form})


def user_login(request):
    if request.method == 'POST':
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            email = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(request, email=email, password=password)
            if user is not None:
                login(request, user)
                return redirect('custom_home')
            else:
                messages.error(request, 'Invalid email or password.')
    else:
        form = UserLoginForm()
    return render(request, 'login.html', {'form': form})


def user_logout(request):
    logout(request)
    return redirect('login')


@login_required
def user_dashboard(request):
    return render(request, 'dashboard.html')

@login_required
def view_profile(request):
    if request.method == 'POST':
        form = UserUpdateForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully.')
            return redirect('view_profile')
    else:
        form = UserUpdateForm(instance=request.user)
    return render(request, 'profile.html', {'form': form})


@login_required
def user_history(request):
    detections = DetectionHistory.objects.filter(user=request.user).order_by('-timestamp')
    return render(request, 'user_history.html', {'detections': detections})


from django.contrib.auth.decorators import login_required
from .models import Complaint

@login_required
def user_complaint(request):
    if request.method == 'POST':
        subject = request.POST.get('subject')
        message = request.POST.get('message')

        Complaint.objects.create(user=request.user, subject=subject, message=message)

        return redirect('user_complaint')

    complaints = Complaint.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'user/user_complaint.html', {'complaints': complaints})




#ADMIN
# detector/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from .models import CustomUser, DetectionResult, Complaint

# Admin authentication

def admin_login(request):
    if request.method == 'POST':
        email = request.POST['email']
        password = request.POST['password']
        user = authenticate(request, email=email, password=password)
        if user is not None and user.is_admin:
            login(request, user)
            return redirect('admin_dashboard')
        else:
            return render(request, 'admin/admin_login.html', {'error': 'Invalid credentials or not admin'})
    return render(request, 'admin/admin_login.html')

@login_required
@user_passes_test(lambda u: u.is_admin)
def admin_dashboard(request):
    return render(request, 'admin/admin_dashboard.html')

@login_required
@user_passes_test(lambda u: u.is_admin)
def view_users(request):
    users = CustomUser.objects.filter(is_admin=False)
    return render(request, 'admin/view_users.html', {'users': users})

@login_required
@user_passes_test(lambda u: u.is_admin)
def view_user_history(request, user_id):
    user = get_object_or_404(CustomUser, id=user_id)
    detections = DetectionResult.objects.filter(user=user).order_by('-created_at')
    return render(request, 'admin/view_user_history.html', {'user': user, 'detections': detections})

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import Complaint
@login_required
@user_passes_test(lambda u: u.is_admin)
def view_user_complaints(request, user_id):
    user = get_object_or_404(CustomUser, id=user_id)
    complaints = Complaint.objects.filter(user=user).order_by('-created_at')

    if request.method == 'POST':
        complaint_id = request.POST.get('complaint_id')
        reply_text = request.POST.get('reply')

        try:
            complaint = Complaint.objects.get(id=complaint_id)
            complaint.reply = reply_text
            complaint.save()
        except Complaint.DoesNotExist:
            pass

        return redirect('view_user_complaints', user_id=user.id)

    return render(request, 'admin/view_user_complaints.html', {
        'user': user,
        'complaints': complaints,
    })


from django.contrib.admin.views.decorators import staff_member_required

@staff_member_required
def reply_to_complaint(request, complaint_id):
    complaint = Complaint.objects.get(id=complaint_id)

    if request.method == 'POST':
        reply = request.POST.get('reply')
        complaint.reply = reply
        complaint.save()
        return redirect('admin_complaint_list')

    return render(request, 'admin/reply_complaint.html', {'complaint': complaint})


# Admin login

def admin_login(request):
    if request.method == 'POST':
        email = request.POST['email']
        password = request.POST['password']
        user = authenticate(request, email=email, password=password)
        if user is not None and user.is_admin:
            login(request, user)
            return redirect('admin_dashboard')
        else:
            return render(request, 'admin/admin_login.html', {'error': 'Invalid credentials or not admin'})
    return render(request, 'admin/admin_login.html')

@login_required
@user_passes_test(lambda u: u.is_admin)
def admin_dashboard(request):
    return render(request, 'admin/admin_dashboard.html')

@login_required
@user_passes_test(lambda u: u.is_admin)
def view_users(request):
    users = CustomUser.objects.filter(is_admin=False)
    return render(request, 'admin/view_users.html', {'users': users})


from django.shortcuts import get_object_or_404
from .models import CustomUser, DetectionHistory

@staff_member_required
def view_user_history(request, user_id):
    user = get_object_or_404(CustomUser, id=user_id)
    history = DetectionHistory.objects.filter(user=user).order_by('-timestamp')
    return render(request, 'admin/view_user_history.html', {'user': user, 'history': history})

@login_required
def logout_view(request):
    logout(request)
    return redirect('admin_login')

from django.contrib.auth.decorators import login_required
from django.shortcuts import render

@login_required
def user_home(request):
    return render(request, 'user/user_home.html')  # ✅ Ensure this file exists



# detectionapp/views.py

from django.shortcuts import render

def custom_home(request):
    return render(request, 'user/home.html')








