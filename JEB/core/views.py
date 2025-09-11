from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import CustomUserCreationForm, CustomAuthenticationForm, ProfileUpdateForm, CustomPasswordChangeForm, StartupForm, StartupUpdateForm
from rest_framework import viewsets
from django.utils.decorators import method_decorator
from django.http import HttpResponseForbidden, JsonResponse
from django.shortcuts import get_object_or_404
from .models import Event, Startup, Founder, Investor, Partner, News, User, Conversation, Message
from .serializers import (
    EventSerializer, StartupSerializer, FounderSerializer,
    InvestorSerializer, PartnerSerializer, NewsSerializer, UserSerializer
)
from django.core.paginator import Paginator
from django.db.models import Q
from .decorators import role_required
from django.utils import timezone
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

# PUBLIC AREA VIEWS

def home(request):
    startups = Startup.objects.order_by('-created_at')[:4]
    news = News.objects.order_by('-news_date')[:4]
    partners = Partner.objects.all()
    events = Event.objects.order_by('-date')[:4]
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
    query = request.GET.get("q")
    sector = request.GET.get("sector")
    maturity = request.GET.get("maturity")
    status = request.GET.get("status")

    if query:
        startups = startups.filter(
            Q(name__icontains=query) |
            Q(description__icontains=query) |
            Q(sector__icontains=query) |
            Q(maturity__icontains=query) |
            Q(project_status__icontains=query) |
            Q(legal_status__icontains=query) |
            Q(address__icontains=query)
        )
    if sector and sector != "All sectors":
        startups = startups.filter(sector=sector)
    if maturity and maturity != "All maturities":
        startups = startups.filter(maturity=maturity)
    if status and status != "All statuses":
        startups = startups.filter(legal_status=status)

    paginator = Paginator(startups, 10)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    context = {
        "page_obj": page_obj,
        "sectors": ["All sectors"] + list(Startup.objects.values_list("sector", flat=True).distinct()),
        "maturities": ["All maturities"] + list(Startup.objects.values_list("maturity", flat=True).distinct()),
        "statuses": ["All statuses"] + list(Startup.objects.values_list("legal_status", flat=True).distinct()),
    }
    return render(request, "core/startups.html", context)

def startup_detail_page(request, startups_id):
    try:
        startup_item = Startup.objects.get(pk=startups_id)
    except Startup.DoesNotExist:
        startup_item = None
    return render(request, "core/startups_detail.html", {"startup": startup_item})

def news_page(request):
    news = News.objects.all()
    news = news.order_by('-news_date')

    return render(request, "core/news.html", {"news": news})

def news_detail_page(request, news_id):
    try:
        news_item = News.objects.get(pk=news_id)
    except News.DoesNotExist:
        news_item = None
    return render(request, "core/news_detail.html", {"news": news_item})

def events_page(request):
    events = Event.objects.all()
    events = events.order_by('date')
    
    return render(request, "core/event.html", {"events" : events})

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
    startups = Startup.objects.order_by('created_at')[:4]
    news = News.objects.order_by('news_date')[:4]
    partners = Partner.objects.all()
    
    return render(request, "core/homepage.html", {
        "startups": startups,
        "news": news,
        "partners": partners,
    })

# CUSTOM 404 HTML

def custom_404_view(request, exception):
    return render(request, 'core/404.html', status=404)

# DASHBOARD / PROFILE VIEWS

@login_required(login_url='login')
def dashboard(request):
    user = request.user

    if user.role == "admin":
        return render(request, 'core/dashboard.html', { "is_admin": True, "is_founder": False, "is_investor": False, "is_viewers": False, })
    if user.role == "founder":
        return render(request, 'core/dashboard.html', { "is_admin": False, "is_founder": True, "is_investor": False, "is_viewers": False, })
    if user.role == "investor":
        return render(request, 'core/dashboard.html', { "is_admin": False, "is_founder": False, "is_investor": True, "is_viewers": False, })
    
    return render(request, 'core/dashboard.html', { "is_admin": False, "is_founder": False, "is_investor": False, "is_viewers": True, })

@login_required
def profile_page(request):
    user = request.user

    if request.method == "POST":
        form = ProfileUpdateForm(request.POST, request.FILES, instance=user)
        password_form = CustomPasswordChangeForm(user, request.POST)

        if "update_profile" in request.POST and form.is_valid():
            form.save()
            messages.success(request, "Profil mis à jour avec succès.")
            return redirect("profile")

        elif "change_password" in request.POST and password_form.is_valid():
            password_form.save()
            update_session_auth_hash(request, user)
            messages.success(request, "Mot de passe mis à jour avec succès.")
            return redirect("profile")
    else:
        form = ProfileUpdateForm(instance=user)
        password_form = CustomPasswordChangeForm(user)

    return render(request, "core/profile.html", { "form": form, "password_form": password_form, })

@login_required
def dashboard_startups(request):
    user = request.user
    startups = []

    if user.role not in ["admin", "founder"]:
        return HttpResponseForbidden("You do not have permission to access this page.")
    
    if user.role == "founder":
        startups = Startup.objects.filter(founders__user=user).distinct().prefetch_related('founders')
    else:
        startups = Startup.objects.all()

    query = request.GET.get("q")
    sector = request.GET.get("sector")
    maturity = request.GET.get("maturity")
    status = request.GET.get("status")

    if query:
        startups = startups.filter(
            Q(name__icontains=query) |
            Q(description__icontains=query) |
            Q(sector__icontains=query) |
            Q(maturity__icontains=query) |
            Q(project_status__icontains=query)
        )
    if sector and sector != "All sectors":
        startups = startups.filter(sector=sector)
    if maturity and maturity != "All maturities":
        startups = startups.filter(maturity=maturity)
    if status and status != "All statuses":
        startups = startups.filter(legal_status=status)

    paginator = Paginator(startups, 10)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    if request.method == "POST":
        form = StartupForm(request.POST, user=request.user)
        if form.is_valid():
            startup = form.save(commit=False)
            startup.save()
            if hasattr(request.user, "founder"):
                startup.founders.add(request.user.founder)
            else:
                startup.founders.set(form.cleaned_data.get("founders", []))
            return redirect("dashboard_startups")
    else:
        form = StartupForm(user=request.user)

    context = {
        "page_obj": page_obj,
        "sectors": ["All sectors"] + list(Startup.objects.values_list("sector", flat=True).distinct()),
        "maturities": ["All maturities"] + list(Startup.objects.values_list("maturity", flat=True).distinct()),
        "statuses": ["All statuses"] + list(Startup.objects.values_list("legal_status", flat=True).distinct()),
        "form": form,
    }

    return render(request, "core/dashboard_startups.html", context)

@role_required(roles=["admin", "founder"])
def dashboard_startup_detail(request, startup_id):
    startup = get_object_or_404(Startup, pk=startup_id)

    if request.user.role == "founder" and not startup.founders.filter(user=request.user).exists():
        return HttpResponseForbidden("You do not have permission to edit this startup.")

    if request.method == "POST":
        if "delete" in request.POST:
            startup.delete()
            return redirect("dashboard_startups")

        form = StartupUpdateForm(request.POST, instance=startup)
        if form.is_valid():
            form.save()
            founders_to_add = form.cleaned_data.get("founders_to_add")
            if founders_to_add:
                for founder in founders_to_add:
                    startup.founders.add(founder)
            return redirect("dashboard_startup_detail", startup_id=startup.pk)
    else:
        form = StartupUpdateForm(instance=startup)

    return render(
        request,
        "core/dashboard_startup_detail.html",
        {"startup": startup, "form": form}
    )


# MESSAGING SYSTEM

@role_required(roles=["founder", "investor"])
def messages_inbox(request):
    conversations = (
        request.user.conversations
        .prefetch_related("participants", "messages")
        .order_by("-updated_at")
    )
    for c in conversations:
        last = c.messages.order_by("-created_at").first()
        c.last_message = last
        c.is_unread = last and request.user not in last.read_by.all() if last else False
    existing_ids = conversations.values_list("participants__id", flat=True).distinct()
    users = User.objects.exclude(id=request.user.id).exclude(id__in=existing_ids)
    if request.user.role == "founder":
        users = users.filter(role="investor")
    elif request.user.role == "investor":
        users = users.filter(role="founder")
    users = users.values("id", "first_name", "email", "image").order_by("first_name", "email")
    return render(request, "core/messages_inbox.html", {
        "conversations": conversations,
        "users": list(users),
        "image": request.user.image,
    })


@role_required(roles=["founder", "investor"])
def messages_thread(request, pk):
    convo = get_object_or_404(Conversation, pk=pk, participants=request.user)

    unread_messages = convo.messages.exclude(read_by=request.user)
    for msg in unread_messages:
        msg.read_by.add(request.user)
    if request.method == "POST":
        if "delete_conversation" in request.POST:
            convo.delete()
            return redirect("messages_inbox")
        body = request.POST.get("body", "").strip()
        if body:
            Message.objects.create(conversation=convo, sender=request.user, body=body)
            convo.updated_at = timezone.now()
            convo.save(update_fields=["updated_at"])
        return redirect("messages_thread", pk=convo.pk)
    return render(request, "core/messages_thread.html", {
        "conversation": convo,
        "messages": convo.messages.select_related("sender"),
        "others": convo.participants.exclude(id=request.user.id),
    })

@login_required
def start_conversation(request, user_id):
    other = get_object_or_404(User, pk=user_id)
    if other == request.user:
        return redirect("messages_inbox")
    convo = (Conversation.objects
             .filter(participants=request.user)
             .filter(participants=other)
             .first())
    if not convo:
        convo = Conversation.objects.create()
        convo.participants.set([request.user, other])
    return redirect("messages_thread", pk=convo.pk)

# INVESTOR OPPORTUNITIES VIEW

@login_required
def dashboard_opportunities(request):
    if not Founder.objects.filter(user=request.user).exists():
        return render(request, "core/forbidden.html", status=403)

    query = (request.GET.get("q"))
    location = (request.GET.get("location"))
    sectors = (request.GET.get("sectors"))
    page = int(request.GET.get("page", 1))
    per_page = 12

    investors = Investor.objects.select_related("user").all()
    investors = investors.exclude(Q(investor_type__isnull=True))

    if query:
        investors = investors.filter(
            Q(name__icontains=query) |
            Q(email__icontains=query) |
            Q(description__icontains=query) |
            Q(user__first_name__icontains=query) |
            Q(user__last_name__icontains=query)
        )

    if location:
        investors = investors.filter(Q(location__icontains=location) | Q(country__icontains=location))
    if sectors:
        investors = investors.filter(sectors__icontains=sectors)

    investors = investors.order_by("name", "user__email")

    paginator = Paginator(investors, per_page)
    page_obj = paginator.get_page(page)

    return render(request, "core/dashboard_opportunities.html", {
        "page_obj": page_obj,
        "query": query,
        "location": location,
        "sectors": sectors,
    })