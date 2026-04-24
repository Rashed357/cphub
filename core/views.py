"""
views.py
--------
All view functions for CPHub.

Views:
    home            — landing page
    register_view   — user registration
    login_view      — user login
    logout_view     — user logout
    dashboard       — logged-in user's personal dashboard
    edit_profile    — update profile + trigger CF sync
    sync_cf         — manual CF data refresh
    user_profile    — public profile page for any user
    follow_user     — follow or unfollow a user
    leaderboard     — global / following / university standings
    compare         — head-to-head comparison of two CF handles
    notifications   — list all notifications, mark as read
    mark_all_read   — mark all notifications read via POST
"""


import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from .models import Profile, Follow, Notification, CFData
from .forms import RegisterForm, LoginForm, ProfileForm
from .cf_api import sync_cf_data, get_user_info, get_user_rating, get_tag_stats, get_user_submissions


def home(request):
    return render(request, 'home.html')


def register_view(request):
    form = RegisterForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        return redirect('dashboard')
    return render(request, 'register.html', {'form': form})


def login_view(request):
    form = LoginForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = authenticate(
            username=form.cleaned_data['username'],
            password=form.cleaned_data['password']
        )
        if user:
            login(request, user)
            return redirect('dashboard')
        else:
            form.add_error(None, 'Invalid credentials.')
    return render(request, 'login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('home')


@login_required
def dashboard(request):
    profile = request.user.profile
    cf_data = getattr(profile, 'cf_data', None)
    history = profile.contest_history.all()[:5]
    return render(request, 'dashboard.html', {
        'profile': profile,
        'cf_data': cf_data,
        'history': history,
    })


@login_required
def edit_profile(request):
    profile = request.user.profile
    form    = ProfileForm(request.POST or None, instance=profile)
    if request.method == 'POST' and form.is_valid():
        form.save()
        if profile.cf_handle:
            ok = sync_cf_data(profile)
            if ok:
                messages.success(request, 'Profile updated and CF data synced!')
            else:
                messages.error(request, 'CF handle not found on Codeforces. Check the handle and try again.')
        else:
            messages.success(request, 'Profile updated.')
        return redirect('dashboard')
    return render(request, 'edit_profile.html', {'form': form})


@login_required
def sync_cf(request):
    profile = request.user.profile
    if profile.cf_handle:
        ok = sync_cf_data(profile)
        if ok:
            messages.success(request, 'CF data synced successfully!')
        else:
            messages.error(request, 'Sync failed. Check your CF handle.')
    return redirect('dashboard')


def user_profile(request, username):
    user            = get_object_or_404(User, username=username)
    profile, _      = Profile.objects.get_or_create(user=user)
    cf_data         = getattr(profile, 'cf_data', None)
    history         = profile.contest_history.all()[:10]
    is_following    = False
    followers_count = Follow.objects.filter(following=user).count()
    following_count = Follow.objects.filter(follower=user).count()

    # problem rating distribution
    rating_dist = {}
    if profile.cf_handle:
        submissions = get_user_submissions(profile.cf_handle)
        solved = set()
        for sub in submissions:
            if sub.get('verdict') == 'OK':
                p   = sub['problem']
                key = (p.get('contestId'), p.get('index'))
                if key not in solved:
                    solved.add(key)
                    rating = p.get('rating')
                    if rating:
                        rating_dist[rating] = rating_dist.get(rating, 0) + 1

    rating_dist_json = json.dumps([
        {'rating': k, 'count': v}
        for k, v in sorted(rating_dist.items())
    ])

    if request.user.is_authenticated and request.user != user:
        is_following = Follow.objects.filter(
            follower=request.user, following=user
        ).exists()

    return render(request, 'profile.html', {
        'profile':          profile,
        'cf_data':          cf_data,
        'history':          history,
        'is_following':     is_following,
        'followers_count':  followers_count,
        'following_count':  following_count,
        'rating_dist_json': rating_dist_json,
    })


@login_required
def follow_user(request, username):
    if request.method == 'POST':
        target = get_object_or_404(User, username=username)
        if request.user == target:
            return redirect('user_profile', username=username)
        follow, created = Follow.objects.get_or_create(
            follower=request.user, following=target
        )
        if not created:
            follow.delete()
        else:
            Notification.objects.create(
                recipient  = target,
                sender     = request.user,
                notif_type = 'follow',
                message    = f"{request.user.username} started following you."
            )
    return redirect('user_profile', username=username)


def leaderboard(request):
    tab      = request.GET.get('tab', 'global')
    uni      = request.GET.get('university', '').strip()
    profiles = Profile.objects.filter(
        cf_data__isnull=False
    ).select_related('user', 'cf_data').order_by('-cf_data__max_rating')

    if tab == 'following' and request.user.is_authenticated:
        following_ids = list(Follow.objects.filter(
            follower=request.user
        ).values_list('following_id', flat=True))
        following_ids.append(request.user.id)
        profiles = profiles.filter(user_id__in=following_ids)

    elif tab == 'university' and uni:
        profiles = profiles.filter(university__icontains=uni)

    return render(request, 'leaderboard.html', {
        'profiles': profiles,
        'tab':      tab,
        'uni':      uni,
    })


def compare(request):
    h1 = request.GET.get('h1', '').strip()
    h2 = request.GET.get('h2', '').strip()
    user1 = user2 = None
    shared_contests = []
    rating1_json = rating2_json = '[]'
    tags1 = tags2 = {}

    if h1 and h2:
        user1 = get_user_info(h1)
        user2 = get_user_info(h2)

        if user1 and user2:
            r1 = get_user_rating(h1)
            r2 = get_user_rating(h2)

            rating1_json = json.dumps([
                {'rating': c['newRating']} for c in r1
            ])
            rating2_json = json.dumps([
                {'rating': c['newRating']} for c in r2
            ])

            r1_map = {c['contestId']: c for c in r1}
            r2_map = {c['contestId']: c for c in r2}
            for cid, c1 in r1_map.items():
                if cid in r2_map:
                    c2 = r2_map[cid]
                    shared_contests.append({
                        'name':   c1['contestName'],
                        'rank1':  c1['rank'],
                        'rank2':  c2['rank'],
                        'r1_won': c1['rank'] < c2['rank'],
                    })
            shared_contests = shared_contests[-10:]

            s1    = get_user_submissions(h1)
            s2    = get_user_submissions(h2)
            tags1 = get_tag_stats(s1)
            tags2 = get_tag_stats(s2)

    TOP_TAGS = ['dp', 'graphs', 'math', 'greedy', 'strings', 'implementation']
    radar1   = [tags1.get(t, 0) for t in TOP_TAGS]
    radar2   = [tags2.get(t, 0) for t in TOP_TAGS]

    return render(request, 'compare.html', {
        'h1': h1, 'h2': h2,
        'user1': user1, 'user2': user2,
        'shared_contests': shared_contests,
        'rating1_json':    rating1_json,
        'rating2_json':    rating2_json,
        'radar1_json':     json.dumps(radar1),
        'radar2_json':     json.dumps(radar2),
        'top_tags':        json.dumps(TOP_TAGS),
    })


@login_required
def notifications(request):
    notifs = request.user.notifications.all()
    notifs.filter(is_read=False).update(is_read=True)
    return render(request, 'notifications.html', {'notifications': notifs})


@login_required
def mark_all_read(request):
    if request.method == 'POST':
        request.user.notifications.filter(is_read=False).update(is_read=True)
    return redirect('notifications')