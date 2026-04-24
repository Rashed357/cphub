"""
forms.py
--------
Django forms for CPHub user input.

Forms:
    RegisterForm  — creates a new User + Profile on submit
    LoginForm     — authenticates an existing user
    ProfileForm   — updates profile info and triggers CF sync
"""

from django import forms
from django.contrib.auth.models import User
from .models import Profile


class RegisterForm(forms.ModelForm):
    """
    Registration form that creates a Django User.
    Validates that password1 and password2 match.
    Hashes password via set_password() before saving.
    Profile is auto-created via post_save signal in models.py.
    """
    password1 = forms.CharField(
        widget=forms.PasswordInput(attrs={'placeholder': '••••••••'})
    )
    password2 = forms.CharField(
        widget=forms.PasswordInput(attrs={'placeholder': '••••••••'})
    )

    class Meta:
        model  = User
        fields = ['username', 'email']
        widgets = {
            'username': forms.TextInput(attrs={'placeholder': 'e.g. tourist'}),
            'email':    forms.EmailInput(attrs={'placeholder': 'you@email.com'}),
        }

    def clean(self):
        """Validate that both password fields match."""
        cleaned_data = super().clean()
        p1 = cleaned_data.get('password1')
        p2 = cleaned_data.get('password2')
        if p1 and p2 and p1 != p2:
            raise forms.ValidationError("Passwords do not match.")
        return cleaned_data

    def save(self, commit=True):
        """Hash password before saving to database."""
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password1'])
        if commit:
            user.save()
        return user


class LoginForm(forms.Form):
    """
    Plain form for login — not a ModelForm.
    Credentials are validated in login_view via authenticate().
    """
    username = forms.CharField(
        widget=forms.TextInput(attrs={'placeholder': 'your username'})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'placeholder': '••••••••'})
    )


class ProfileForm(forms.ModelForm):
    """
    Allows users to update their profile info.
    On save, the edit_profile view calls sync_cf_data()
    to fetch fresh Codeforces data for the new/updated handle.
    """
    class Meta:
        model  = Profile
        fields = ['cf_handle', 'university', 'bio', 'github', 'linkedin']
        widgets = {
            'cf_handle':  forms.TextInput(attrs={'placeholder': 'e.g. tourist'}),
            'university': forms.TextInput(attrs={'placeholder': 'e.g. BUET'}),
            'bio':        forms.Textarea(attrs={'placeholder': 'Tell the community about yourself...', 'rows': 3}),
            'github':     forms.URLInput(attrs={'placeholder': 'https://github.com/username'}),
            'linkedin':   forms.URLInput(attrs={'placeholder': 'https://linkedin.com/in/username'}),
        }