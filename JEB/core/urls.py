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
    path("api/", include(router.urls)),
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("startups/", views.startup_page, name="startup_list"),
    path("startups/<int:startups_id>/", views.startup_detail_page, name="startup_detail"),
    path("news/", views.news_page, name="news_list"),
    path("news/<int:news_id>/", views.news_detail_page, name="news_detail"),
]