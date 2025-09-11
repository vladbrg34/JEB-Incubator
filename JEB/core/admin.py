from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import mark_safe
from .models import Event, Startup, Founder, Investor, Partner, News, User

# Register your models here.

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    ordering = ("email",)
    list_display = ('email', 'role', 'first_name', 'last_name', 'get_image')
    list_filter = ('role',)

    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Personal information', {'fields': ('first_name', 'last_name', 'role', 'image', 'image_preview')}),
        ('Permission', {'fields': ('is_active', 'is_staff', 'is_superuser')}),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
    )

    readonly_fields = ('image_preview',)

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'password1', 'password2', 'first_name', 'last_name', 'role', 'image'),
        }),
    )

    def get_image(self, obj):
        if obj.image:
            return mark_safe(f'<img src="{obj.image.url}" width="auto" height="60" />')
        return "No Image"
    get_image.short_description = 'Image'

    def image_preview(self, obj):
        if obj.image:
            return mark_safe(f'<img src="{obj.image.url}" width="150" style="object-fit:cover; border-radius:8px; margin-top:5px;" />')
        return "No image"

    image_preview.short_description = 'Preview'

@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ('name', 'date', 'location', 'event_type', 'get_image')
    search_fields = ('name', 'location')
    list_filter = ('event_type', 'target_audience')

    def get_image(self, obj):
        if obj.image:
            return mark_safe(f'<img src="{obj.image.url}" width="auto" height="60" />')
        return "Aucune image"
    get_image.short_description = 'Image'

@admin.register(News)
class NewsAdmin(admin.ModelAdmin):
    list_display = ('title', 'news_date', 'category', 'startup', 'get_image')
    search_fields = ('title', 'description')
    list_filter = ('category', 'startup')

    def get_image(self, obj):
        if obj.image:
            return mark_safe(f'<img src="{obj.image.url}" width="auto" height="60" />')
        return "Aucune image"
    get_image.short_description = 'Image'

@admin.register(Founder)
class FounderAdmin(admin.ModelAdmin):
    list_display = ('name', 'get_startups')
    search_fields = ('name',)
    
    def get_startups(self, obj):
        return ", ".join([startup.name for startup in obj.startups.all()])
    get_startups.short_description = 'Startups'

@admin.register(Startup)
class StartupAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'sector', 'maturity', 'created_at', 'get_founders')
    search_fields = ('name', 'email')
    list_filter = ('sector', 'maturity', 'project_status')
    filter_horizontal = ('founders',)

    def get_founders(self, obj):
        return ", ".join([founder.name for founder in obj.founders.all()])
    get_founders.short_description = 'Fondateurs'

@admin.register(Investor)
class InvestorAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'investor_type', 'created_at')
    search_fields = ('name', 'email')
    list_filter = ('investor_type',)

@admin.register(Partner)
class PartnerAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'partnership_type', 'created_at')
    search_fields = ('name', 'email')
    list_filter = ('partnership_type',)