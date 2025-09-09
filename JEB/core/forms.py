from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm, UserChangeForm, PasswordChangeForm
from .models import User, Startup, Founder


class CustomUserCreationForm(UserCreationForm):
    class Meta:
        model = User
        fields = ("email", "first_name", "last_name", "password1", "password2")

class CustomAuthenticationForm(AuthenticationForm):
    username = forms.EmailField(label="Email")

class ProfileUpdateForm(UserChangeForm):
    password = None

    class Meta:
        model = User
        fields = ("email", "first_name", "last_name", "image")

class CustomPasswordChangeForm(PasswordChangeForm):
    pass

# Forms for Startup management

def get_startup_choices(field_name):
    values = Startup.objects.values_list(field_name, flat=True).distinct()
    return [("", f"Select {field_name.replace('_',' ').title()}")] + [(v, v) for v in values if v]

class StartupForm(forms.ModelForm):
    sector = forms.ChoiceField(required=False)
    maturity = forms.ChoiceField(required=False)
    legal_status = forms.ChoiceField(required=False)
    
    founders = forms.ModelMultipleChoiceField(
        queryset=Founder.objects.all(),
        required=False,
        widget=forms.SelectMultiple
    )

    class Meta:
        model = Startup
        fields = [
            "name", "email", "address", "legal_status", "phone",
            "description", "website_url", "social_media_url",
            "project_status", "needs", "sector", "maturity"
        ]

    def __init__(self, *args, **kwargs):
        user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)

        for field in ["sector", "maturity", "legal_status"]:
            self.fields[field].choices = get_startup_choices(field)

        if user and hasattr(user, "founder"):
            self.fields.pop("founders")


class StartupUpdateForm(StartupForm):
    founders_to_add = forms.ModelMultipleChoiceField(
        queryset=Founder.objects.all(),
        required=False,
        widget=forms.SelectMultiple
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance:
            self.fields["founders_to_add"].queryset = Founder.objects.exclude(
                id__in=self.instance.founders.all().values_list('id', flat=True)
            )