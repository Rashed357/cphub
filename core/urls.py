"""
urls.py
-------
URL configuration for the core app.

All URLs are prefixed from the root (defined in cphub/urls.py).

Pattern                  View               Name
/                        home               home
/register/               register_view      register
/login/                  login_view         login
/logout/                 logout_view        logout
/dashboard/              dashboard          dashboard
/profile/edit/           edit_profile       edit_profile
/profile/sync/           sync_cf            sync_cf
/user/<username>/        user_profile       user_profile
/follow/<username>/      follow_user        follow_user
/leaderboard/            leaderboard        leaderboard
/compare/                compare            compare
/notifications/          notifications      notifications
/notifications/read/     mark_all_read      mark_all_read
"""

from django.urls import path
from . import views

urlpatterns = [
    path('',                      views.home,          name='home'),
    path('register/',             views.register_view, name='register'),
    path('login/',                views.login_view,    name='login'),
    path('logout/',               views.logout_view,   name='logout'),
    path('dashboard/',            views.dashboard,     name='dashboard'),
    path('profile/edit/',         views.edit_profile,  name='edit_profile'),
    path('profile/sync/',         views.sync_cf,       name='sync_cf'),
    path('user/<str:username>/',  views.user_profile,  name='user_profile'),
    path('follow/<str:username>/',views.follow_user,   name='follow_user'),
    path('leaderboard/',          views.leaderboard,   name='leaderboard'),
    path('compare/',              views.compare,       name='compare'),
    path('notifications/',        views.notifications, name='notifications'),
    path('notifications/read/',   views.mark_all_read, name='mark_all_read'),
]   