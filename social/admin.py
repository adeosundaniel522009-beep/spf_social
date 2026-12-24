from django.contrib import admin
from .models import Profile, Post, Comment
admin.site.register([Profile, Post, Comment])
