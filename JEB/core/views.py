from django.shortcuts import render
import requests
from rest_framework import viewsets
from .models import Event, Startup, Founder, Investor, Partner, News, User
from .serializers import (
    EventSerializer, StartupSerializer, FounderSerializer,
    InvestorSerializer, PartnerSerializer, NewsSerializer, UserSerializer
)

# Create your views here.

def home(request):
    return render(request, 'core/homepage.html')

def about(request):
    return render(request, 'core/about.html')

def startup_page(request):
    try:
        response = requests.get(f"{request.build_absolute_uri('/api/startups/')}")
        response.raise_for_status()
        startups = response.json()
    except requests.RequestException:
        startups = []

    return render(request, "core/startups.html", {"startups": startups})

def startup_detail_page(request, startups_id):
    try:
        response = requests.get(request.build_absolute_uri(f'/api/startups/{startups_id}/'))
        response.raise_for_status()
        startup_item = response.json()
    except requests.RequestException:
        startup_item = None 
    
    return render(request, "core/startups_detail.html", {"startup": startup_item})

def news_page(request):
    try:
        response = requests.get(f"{request.build_absolute_uri('/api/news/')}")
        response.raise_for_status()
        news = response.json()
    except requests.RequestException:
        news = []

    return render(request, "core/news.html", {"news": news})

def news_detail_page(request, news_id):
    try:
        response = requests.get(request.build_absolute_uri(f'/api/news/{news_id}/'))
        response.raise_for_status()
        news_item = response.json()
    except requests.RequestException:
        news_item = None 
    
    return render(request, "core/news_detail.html", {"news": news_item})

class EventViewSet(viewsets.ModelViewSet):
    queryset = Event.objects.all()
    serializer_class = EventSerializer

class StartupViewSet(viewsets.ModelViewSet):
    queryset = Startup.objects.all()
    serializer_class = StartupSerializer

class FounderViewSet(viewsets.ModelViewSet):
    queryset = Founder.objects.all()
    serializer_class = FounderSerializer

class InvestorViewSet(viewsets.ModelViewSet):
    queryset = Investor.objects.all()
    serializer_class = InvestorSerializer

class PartnerViewSet(viewsets.ModelViewSet):
    queryset = Partner.objects.all()
    serializer_class = PartnerSerializer

class NewsViewSet(viewsets.ModelViewSet):
    queryset = News.objects.all()
    serializer_class = NewsSerializer

class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer