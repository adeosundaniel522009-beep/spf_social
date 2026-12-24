from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include
from social import views as v

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("django.contrib.auth.urls")),
    path("register/", v.register, name="register"),
    path("", v.feed, name="feed"),
    path("reels/", v.reels, name="reels"),
    path("post/<int:pk>/like/", v.like, name="like"),
    path("post/<int:pk>/comment/", v.comment, name="comment"),
    path("people/", v.people, name="people"),
    path("friend/<int:pk>/", v.friend, name="friend"),
    path("profile/<int:pk>/", v.profile, name="profile"),
    path("profile/edit/", v.edit_profile, name="edit_profile"),
    path("chat/<int:pk>/", v.chat, name="chat"),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
