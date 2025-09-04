from django.shortcuts import render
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
