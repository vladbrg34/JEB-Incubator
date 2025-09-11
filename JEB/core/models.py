from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.db.models.signals import post_save, m2m_changed
from django.dispatch import receiver
import os
from django.utils.text import slugify

# Create your models here.

class CustomUserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("Email must be set")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("role", "admin")

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser need is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser need is_superuser=True.")

        return self.create_user(email, password, **extra_fields)

def user_image_path(instance, filename):
    ext = filename.split('.')[-1]
    safe_email = slugify(instance.email)
    filename = f"image_{safe_email}.{ext}"
    return os.path.join("profiles", filename)


class User(AbstractUser):
    ROLE_CHOICES = (
        ("admin", "Admin"),
        ("founder", "Founder"),
        ("investor", "Investor"),
        ("viewer", "Viewer"),
    )

    username = None
    email = models.EmailField(unique=True)
    role = models.CharField(max_length=30, choices=ROLE_CHOICES, default="viewer")
    image = models.ImageField(upload_to="profiles/", null=True, blank=True, verbose_name="Profile Picture")
    external_id = models.PositiveIntegerField(unique=True, null=True, blank=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    objects = CustomUserManager()

    def __str__(self):
        return self.email
    
    def save(self, *args, **kwargs):
        try:
            old = User.objects.get(pk=self.pk)
            if old.image and old.image != self.image:
                old.image.delete(save=False)
        except User.DoesNotExist:
            pass

        super().save(*args, **kwargs)

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
        if instance.role == "founder":
            founder, _ = Founder.objects.get_or_create(user=instance)
            founder.name = f"{instance.first_name} {instance.last_name}".strip() or instance.email
            founder.save()
        elif instance.role == "investor":
            investor, _ = Investor.objects.get_or_create(user=instance)
            investor.name = f"{instance.first_name} {instance.last_name}".strip() or instance.email
            investor.email = instance.email
            investor.save()

class Event(models.Model):
    name = models.CharField(max_length=255, null=False, blank=False)
    date = models.DateTimeField(null=True, blank=True)
    location = models.CharField(max_length=255, null=True, blank=True)
    description = models.TextField(null=True, blank=True)
    event_type = models.CharField(max_length=100, null=True, blank=True)
    target_audience = models.CharField(max_length=100, null=True, blank=True)
    image = models.ImageField(upload_to="events_image/", null=True, blank=True, verbose_name="event image")
    external_id = models.PositiveIntegerField(unique=True, null=True, blank=True)

    def __str__(self):
        return self.name

class Founder(models.Model):
    name = models.CharField(max_length=255)
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    external_id = models.PositiveIntegerField(unique=True, null=True, blank=True)

    def __str__(self):
        return self.name

class Startup(models.Model):
    name = models.CharField(max_length=255, null=False, blank=False)
    legal_status = models.CharField(max_length=100, null=True, blank=True)
    address = models.TextField(null=True, blank=True)
    email = models.EmailField(null=False, blank=False)
    phone = models.CharField(max_length=20, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, null=True)
    description = models.TextField(null=True, blank=True)
    website_url = models.URLField(null=True, blank=True)
    social_media_url = models.URLField(null=True, blank=True)
    project_status = models.CharField(max_length=100, null=True, blank=True)
    needs = models.TextField(null=True, blank=True)
    sector = models.CharField(max_length=100, null=True, blank=True)
    maturity = models.CharField(max_length=100, null=True, blank=True)
    founders = models.ManyToManyField(Founder, related_name='startups', blank=False)
    external_id = models.PositiveIntegerField(unique=True, null=True, blank=True)

    def __str__(self):
        return self.name

class Investor(models.Model):
    name = models.CharField(max_length=255, null=False, blank=False)
    legal_status = models.CharField(max_length=100, null=True, blank=True)
    address = models.TextField(null=True, blank=True)
    email = models.EmailField(null=False, blank=False)
    phone = models.CharField(max_length=20, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, null=True)
    description = models.TextField(null=True, blank=True)
    investor_type = models.CharField(max_length=100, null=True, blank=True)
    investment_focus = models.TextField(null=True, blank=True)
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    external_id = models.PositiveIntegerField(unique=True, null=True, blank=True)

    def __str__(self):
        return self.name

class Partner(models.Model):
    name = models.CharField(max_length=255, null=False, blank=False)
    legal_status = models.CharField(max_length=100, null=True, blank=True)
    address = models.TextField(null=True, blank=True)
    email = models.EmailField(null=False, blank=False)
    phone = models.CharField(max_length=20, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, null=True)
    description = models.TextField(null=True, blank=True)
    partnership_type = models.CharField(max_length=100, null=True, blank=True)
    external_id = models.PositiveIntegerField(unique=True, null=True, blank=True)

    def __str__(self):
        return self.name

class News(models.Model):
    news_date = models.DateTimeField(null=True, blank=True)
    location = models.CharField(max_length=255, null=True, blank=True)
    title = models.CharField(max_length=255, null=False, blank=False)
    category = models.CharField(max_length=100, null=True, blank=True)
    startup = models.ForeignKey(Startup, on_delete=models.SET_NULL, null=True, blank=True)
    description = models.TextField(null=False, blank=False)
    image = models.ImageField(upload_to="news_image/", null=True, blank=True, verbose_name="news image")
    external_id = models.PositiveIntegerField(unique=True, null=True, blank=True)

    class Meta:
        verbose_name = "News"
        verbose_name_plural = "News"

    def __str__(self):
        return self.title

class Conversation(models.Model):
    participants = models.ManyToManyField(User, related_name="conversations")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def last_message(self):
        return self.messages.order_by("-created_at").first()

    def __str__(self):
        return f"Conversation {self.pk}"

class Message(models.Model):
    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name="messages")
    sender = models.ForeignKey(User, on_delete=models.CASCADE)
    body = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    read_by = models.ManyToManyField(User, related_name='read_messages', blank=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"Message {self.pk} by {self.sender}"