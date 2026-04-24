"""
admin.py
--------
Registers all CPHub models with Django's admin panel.
Accessible at /admin/ for superusers.
Useful for manually inspecting and managing data during development.
"""

from django.contrib import admin
from .models import Profile, CFData, ContestHistory, Follow, Notification

admin.site.register(Profile)
admin.site.register(CFData)
admin.site.register(ContestHistory)
admin.site.register(Follow)
admin.site.register(Notification)