from datetime import timedelta
from django import forms
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.db.models import Q
from django.http import Http404
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.views.decorators.http import require_POST
from .models import Profile, Post, Comment, FriendRequest, Message

PostForm = forms.modelform_factory(Post, fields=["kind", "text", "media"])
ProfileForm = forms.modelform_factory(Profile, fields=["phone", "bio", "photo"])

def friend_ids(user):
    pairs = FriendRequest.objects.filter(Q(sender=user) | Q(receiver=user), accepted=True)
    return {r.receiver_id if r.sender_id == user.id else r.sender_id for r in pairs}

def visible(user):
    return Post.objects.filter(author_id__in=friend_ids(user) | {user.id})

class SignUpForm(UserCreationForm):
    email = forms.EmailField()
    phone = forms.CharField(label="Phone number", max_length=20,
                            validators=Profile._meta.get_field("phone").validators)

    class Meta(UserCreationForm.Meta):
        fields = ("username", "email")

def register(request):
    form = SignUpForm(request.POST or None)
    if form.is_valid():
        user = form.save()
        Profile.objects.create(user=user, phone=form.cleaned_data["phone"])
        login(request, user)
        return redirect("edit_profile")
    return render(request, "form.html", {"form": form, "title": "Create your account"})

@login_required
def feed(request):
    form = PostForm(request.POST or None, request.FILES or None, instance=Post(author=request.user))
    if form.is_valid():
        form.save()
        return redirect("feed")
    day_ago = timezone.now() - timedelta(hours=24)
    return render(request, "feed.html", {"form": form,
        "stories": visible(request.user).filter(kind="story", created__gte=day_ago),
        "posts": visible(request.user).filter(kind="post")})

@login_required
def reels(request):
    return render(request, "feed.html", {"posts": visible(request.user).filter(kind="reel")})

def back(request):
    return redirect("reels" if request.POST.get("from") == "/reels/" else "feed")

@login_required
@require_POST
def like(request, pk):
    post = get_object_or_404(visible(request.user), pk=pk)
    if post.likes.filter(pk=request.user.pk).exists():
        post.likes.remove(request.user)
    else:
        post.likes.add(request.user)
    return back(request)

@login_required
@require_POST
def comment(request, pk):
    post = get_object_or_404(visible(request.user), pk=pk)
    text = request.POST.get("text", "").strip()[:500]
    if text:
        Comment.objects.create(post=post, author=request.user, text=text)
    return back(request)

@login_required
def people(request):
    return render(request, "people.html", {
        "people": User.objects.exclude(pk=request.user.pk),
        "waiting": FriendRequest.objects.filter(receiver=request.user, accepted=False)})

@login_required
@require_POST
def friend(request, pk):
    other = get_object_or_404(User.objects.exclude(pk=request.user.pk), pk=pk)
    link = FriendRequest.objects.filter(Q(sender=request.user, receiver=other) | Q(sender=other, receiver=request.user)).first()
    if not link:
        FriendRequest.objects.create(sender=request.user, receiver=other)
        messages.success(request, "Friend request sent.")
    elif link.receiver == request.user and not link.accepted:
        link.accepted = True
        link.save()
        messages.success(request, "You are now friends.")
    else:
        messages.info(request, "You're already friends or the request is waiting.")
    return redirect("people")

@login_required
def profile(request, pk):
    person = get_object_or_404(User, pk=pk)
    return render(request, "profile.html", {"person": person,
        "info": Profile.objects.filter(user=person).first(),
        "is_friend": person.pk in friend_ids(request.user),
        "posts": visible(request.user).filter(author=person, kind="post")})

@login_required
def edit_profile(request):
    obj, _ = Profile.objects.get_or_create(user=request.user)
    form = ProfileForm(request.POST or None, request.FILES or None, instance=obj)
    if form.is_valid():
        form.save()
        return redirect("profile", request.user.pk)
    return render(request, "form.html", {"form": form, "title": "Your profile"})

@login_required
def chat(request, pk):
    if pk not in friend_ids(request.user):
        raise Http404
    other = get_object_or_404(User, pk=pk)
    if request.method == "POST":
        text = request.POST.get("text", "").strip()[:1000]
        if text:
            Message.objects.create(sender=request.user, receiver=other, text=text)
        return redirect("chat", pk)
    thread = Message.objects.filter(Q(sender=request.user, receiver=other) | Q(sender=other, receiver=request.user)).order_by("created")
    return render(request, "chat.html", {"other": other, "thread": thread})
