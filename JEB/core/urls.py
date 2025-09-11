from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'events', views.EventViewSet)
router.register(r'startups', views.StartupViewSet)
router.register(r'founders', views.FounderViewSet)
router.register(r'investors', views.InvestorViewSet)
router.register(r'partners', views.PartnerViewSet)
router.register(r'news', views.NewsViewSet)
router.register(r'users', views.UserViewSet)

urlpatterns = [
    path('api/', views.api_redirect_home, name='api-home'),
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("startups/", views.startup_page, name="startup_list"),
    path("startups/<int:startups_id>/", views.startup_detail_page, name="startup_detail"),
    path("news/", views.news_page, name="news_list"),
    path("news/<int:news_id>/", views.news_detail_page, name="news_detail"),
    path("events/", views.events_page, name="events"),
    path("events/<int:event_id>/", views.events_detail_page, name="events_detail"),
    path("login/", views.login_page, name="login"),
    path("register/", views.register_page, name="register"),
    path("logout/", views.logout_page, name="logout"),

    path('dashboard/', views.dashboard, name='dashboard'),
    path("dashboard/startups", views.dashboard_startups, name="dashboard_startups"),
    path("dashboard/startups/<int:startup_id>/", views.dashboard_startup_detail, name="dashboard_startup_detail"),
    path("dashboard/messages/", views.messages_inbox, name="messages_inbox"),
    path("dashboard/messages/<int:pk>/", views.messages_thread, name="messages_thread"),
    path("dashboard/messages/new/<int:user_id>/", views.start_conversation, name="messages_new"),
    path("dashboard/opportunities/", views.dashboard_opportunities, name="dashboard_opportunities"),
    path("profile/", views.profile_page, name="profile"),

    path("api/", include(router.urls)),

]