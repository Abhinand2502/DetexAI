from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.conf import settings


# -------------------------------
# ✅ Custom User Manager
# -------------------------------
class CustomUserManager(BaseUserManager):
    def create_user(self, email, name=None, password=None, **extra_fields):
        if not email:
            raise ValueError("Users must have an email address")
        email = self.normalize_email(email)
        user = self.model(email=email, name=name, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, name=None, password=None, **extra_fields):
        extra_fields.setdefault('is_admin', True)
        extra_fields.setdefault('is_staff', True)        # ✅ Needed for admin login
        extra_fields.setdefault('is_superuser', True)    # ✅ Required for full admin access

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')

        return self.create_user(email, name, password, **extra_fields)


# -------------------------------
# ✅ Custom User Model
# -------------------------------
class CustomUser(AbstractBaseUser, PermissionsMixin):
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    profile_pic = models.ImageField(upload_to='profiles/', null=True, blank=True)
    address = models.TextField()
    phone = models.CharField(max_length=15)

    is_admin = models.BooleanField(default=False)       # 👈 Your custom admin logic
    is_active = models.BooleanField(default=True)       # 👈 Needed for login
    is_staff = models.BooleanField(default=False)       # 👈 Required by Django admin

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['name']

    objects = CustomUserManager()

    def __str__(self):
        return self.email


# -------------------------------
# ✅ Trash Detection History
# -------------------------------
class DetectionHistory(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    uploaded_image = models.ImageField(upload_to='detections/')
    detected_image = models.ImageField(upload_to='detections/')
    detected_labels = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.email} at {self.timestamp}"


# -------------------------------
# ✅ Complaint Model (user ↔ admin chat)
# -------------------------------
class Complaint(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    subject = models.CharField(max_length=200)
    message = models.TextField()
    reply = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Complaint from {self.user.email}"


# -------------------------------
# ✅ Additional Detection Result Model
# -------------------------------
class DetectionResult(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    image = models.ImageField(upload_to='detection_images/')
    result = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
