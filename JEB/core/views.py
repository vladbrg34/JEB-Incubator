from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import CustomUserCreationForm, CustomAuthenticationForm
from rest_framework import viewsets
from django.utils.decorators import method_decorator
from django.http import HttpResponseForbidden
from .models import Event, Startup, Founder, Investor, Partner, News, User
from .serializers import (
    EventSerializer, StartupSerializer, FounderSerializer,
    InvestorSerializer, PartnerSerializer, NewsSerializer, UserSerializer
)
from .decorators import role_required
import requests

# AUTHENTICATION VIEWS

def register_page(request):
    if request.user.is_authenticated:
        return redirect("home")
    form = CustomUserCreationForm(request.POST or None)
    if request.method == "POST":
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("home")
        messages.error(request, "Please correct the errors below.")
    return render(request, "core/register.html", {"form": form})

def login_page(request):
    if request.user.is_authenticated:
        return redirect("home")
    form = CustomAuthenticationForm(request, data=request.POST or None)
    if request.method == "POST":
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect("home")
        messages.error(request, "Invalid email or password.")
    return render(request, "core/login.html", {"form": form})

def logout_page(request):
    logout(request)
    return redirect("home")

@login_required(login_url='login')
def dashboard(request):
    return render(request, 'core/dashboard.html')

# PUBLIC AREA VIEWS

def home(request):
    startups = Startup.objects.order_by('-created_at')[:5]
    news = News.objects.order_by('-news_date')[:5]
    partners = Partner.objects.all()
    events = Event.objects.order_by('-date')[:5]
    return render(request, "core/homepage.html", {
        "startups": startups,
        "news": news,
        "partners": partners,
        "events": events,
    })

def about(request):
    partners = Partner.objects.all()
    return render(request, "core/about.html", {"partners": partners})

def startup_page(request):
    startups = Startup.objects.all()
    return render(request, "core/startups.html", {"startups": startups})

def startup_detail_page(request, startups_id):
    try:
        startup_item = Startup.objects.get(pk=startups_id)
    except Startup.DoesNotExist:
        startup_item = None
    return render(request, "core/startups_detail.html", {"startup": startup_item})

def news_page(request):
    news = News.objects.all()
    return render(request, "core/news.html", {"news": news})

def news_detail_page(request, news_id):
    try:
        news_item = News.objects.get(pk=news_id)
    except News.DoesNotExist:
        news_item = None
    return render(request, "core/news_detail.html", {"news": news_item})

def events_page(request):
    events = Event.objects.all()
    return render(request, "core/event.html", {"event" : events})

def events_detail_page(request, event_id):
    try:
        events_item = Event.objects.get(pk=event_id)
    except Event.DoesNotExist:
        events_item = None
    return render(request, "core/event_detail.html", {"event": events_item})


# ADMIN / STARTUP AREA: API ViewSets

@method_decorator(role_required(roles=["admin"]), name='dispatch')
class EventViewSet(viewsets.ModelViewSet):
    queryset = Event.objects.all()
    serializer_class = EventSerializer

@method_decorator(role_required(roles=["admin", "founder"]), name='dispatch')
class StartupViewSet(viewsets.ModelViewSet):
    queryset = Startup.objects.all()
    serializer_class = StartupSerializer

@method_decorator(role_required(roles=["admin"]), name='dispatch')
class FounderViewSet(viewsets.ModelViewSet):
    queryset = Founder.objects.all()
    serializer_class = FounderSerializer

@method_decorator(role_required(roles=["admin"]), name='dispatch')
class InvestorViewSet(viewsets.ModelViewSet):
    queryset = Investor.objects.all()
    serializer_class = InvestorSerializer

@method_decorator(role_required(roles=["admin"]), name='dispatch')
class PartnerViewSet(viewsets.ModelViewSet):
    queryset = Partner.objects.all()
    serializer_class = PartnerSerializer

@method_decorator(role_required(roles=["admin"]), name='dispatch')
class NewsViewSet(viewsets.ModelViewSet):
    queryset = News.objects.all()
    serializer_class = NewsSerializer

@method_decorator(role_required(roles=["admin"]), name='dispatch')
class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer

def api_redirect_home(request):
    """
    Cette view est associée à /api/ et retourne la homepage HTML
    """
    startups = Startup.objects.order_by('-created_at')[:3]
    news = News.objects.order_by('-news_date')[:3]
    partners = Partner.objects.all()
    
    return render(request, "core/homepage.html", {
        "startups": startups,
        "news": news,
        "partners": partners,
    })

# CUSTOM 404 HTML

def custom_404_view(request, exception):
    return render(request, 'core/404.html', status=404)
