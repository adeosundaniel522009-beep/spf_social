from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator, RegexValidator
from django.db import models
from django.db.models.signals import pre_save
from django.dispatch import receiver

VIDEO = ("mp4", "webm", "mov")
IMAGE = ("jpg", "jpeg", "png", "gif", "webp")

class Profile(models.Model):
    user = models.OneToOneField(User, models.CASCADE)
    bio = models.TextField(blank=True, max_length=500)
    phone = models.CharField(max_length=20, blank=True, validators=[
        RegexValidator(r"^\+?[0-9 ]{7,19}$", "Enter a phone number using digits only.")])
    photo = models.ImageField(upload_to="profiles/", blank=True)

class Post(models.Model):
    KINDS = [("post", "Post"), ("story", "Story (24 hours)"), ("reel", "Reel (video)")]
    author = models.ForeignKey(User, models.CASCADE, related_name="posts")
    kind = models.CharField(max_length=5, choices=KINDS, default="post")
    text = models.TextField(blank=True, max_length=2000)
    media = models.FileField(upload_to="posts/", blank=True, validators=[FileExtensionValidator(IMAGE + VIDEO)])
    likes = models.ManyToManyField(User, blank=True, related_name="liked")
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created"]

    def is_video(self):
        return self.media.name.lower().endswith(VIDEO)

    def clean(self):
        if not self.text and not self.media:
            raise ValidationError("Write something or choose a photo or video.")
        if self.kind == "reel" and not (self.media and self.is_video()):
            raise ValidationError("A reel needs a video.")

class Comment(models.Model):
    post = models.ForeignKey(Post, models.CASCADE, related_name="comments")
    author = models.ForeignKey(User, models.CASCADE)
    text = models.CharField(max_length=500)

class FriendRequest(models.Model):
    sender = models.ForeignKey(User, models.CASCADE, related_name="sent")
    receiver = models.ForeignKey(User, models.CASCADE, related_name="received")
    accepted = models.BooleanField(default=False)

class Message(models.Model):
    sender = models.ForeignKey(User, models.CASCADE, related_name="outbox")
    receiver = models.ForeignKey(User, models.CASCADE, related_name="inbox")
    text = models.CharField(max_length=1000)
    created = models.DateTimeField(auto_now_add=True)

@receiver(pre_save, sender=User)
def only_one_admin(sender, instance, **kwargs):
    if instance.is_superuser and User.objects.filter(is_superuser=True).exclude(pk=instance.pk).exists():
        raise ValidationError("This app can have only one admin.")
