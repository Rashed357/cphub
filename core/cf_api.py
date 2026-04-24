"""
cf_api.py
---------
Codeforces API integration for CPHub.

All functions cache their results for 1 hour (CACHE_TTL).
Cache is cleared automatically when sync_cf_data() is called,
ensuring fresh data on manual sync.

Public API base: https://codeforces.com/apiHelp
No authentication required for the endpoints used here.

Functions:
    get_user_info(handle)         — fetch user profile data
    get_user_rating(handle)       — fetch full contest history
    get_user_submissions(handle)  — fetch all submissions
    count_solved_problems(subs)   — count unique accepted problems
    get_tag_stats(subs)           — count solved problems per tag
    sync_cf_data(profile)         — master sync: calls all above, saves to DB
"""

import requests
import datetime
from django.utils import timezone
from django.core.cache import cache

CF_BASE   = "https://codeforces.com/api"
CACHE_TTL = 60 * 60  # 1 hour in seconds


def get_user_info(handle):
    """
    Fetch basic profile info for a CF handle.
    Returns a dict with keys: handle, rating, maxRating, rank, maxRank,
    avatar, contribution — or None if handle not found.
    """
    key    = f"cf_info_{handle}"
    cached = cache.get(key)
    if cached:
        return cached
    try:
        res  = requests.get(f"{CF_BASE}/user.info?handles={handle}", timeout=10)
        data = res.json()
        if data['status'] == 'OK':
            cache.set(key, data['result'][0], CACHE_TTL)
            return data['result'][0]
        return None
    except Exception:
        return None


def get_user_rating(handle):
    """
    Fetch full contest rating history for a CF handle.
    Returns a list of dicts, each containing:
    contestId, contestName, rank, oldRating, newRating, ratingUpdateTimeSeconds.
    Returns empty list if handle not found or API fails.
    """
    key    = f"cf_rating_{handle}"
    cached = cache.get(key)
    if cached:
        return cached
    try:
        res  = requests.get(f"{CF_BASE}/user.rating?handle={handle}", timeout=10)
        data = res.json()
        if data['status'] == 'OK':
            cache.set(key, data['result'], CACHE_TTL)
            return data['result']
        return []
    except Exception:
        return []


def get_user_submissions(handle):
    """
    Fetch all submissions for a CF handle (up to 10,000).
    Returns a list of submission dicts.
    Results are cached for 1 hour to avoid slow page loads.
    Returns empty list if handle not found or API fails.
    """
    key    = f"cf_subs_{handle}"
    cached = cache.get(key)
    if cached:
        return cached
    try:
        res  = requests.get(
            f"{CF_BASE}/user.status?handle={handle}&from=1&count=10000",
            timeout=20
        )
        data = res.json()
        if data['status'] == 'OK':
            cache.set(key, data['result'], CACHE_TTL)
            return data['result']
        return []
    except Exception:
        return []


def count_solved_problems(submissions):
    """
    Count unique accepted problems from a list of submissions.
    Uses (contestId, index) as the unique key to avoid
    counting the same problem multiple times.
    """
    solved = set()
    for sub in submissions:
        if sub.get('verdict') == 'OK':
            p = sub['problem']
            solved.add((p.get('contestId'), p.get('index')))
    return len(solved)


def get_tag_stats(submissions):
    """
    Count how many unique accepted problems a user has solved per tag.
    Returns a dict: { tag_name: count }
    Used for the radar chart on the compare page.
    """
    tag_counts = {}
    solved     = set()
    for sub in submissions:
        if sub.get('verdict') == 'OK':
            p   = sub['problem']
            key = (p.get('contestId'), p.get('index'))
            if key not in solved:
                solved.add(key)
                for tag in p.get('tags', []):
                    tag_counts[tag] = tag_counts.get(tag, 0) + 1
    return tag_counts


def sync_cf_data(profile):
    """
    Master sync function. Fetches fresh data from Codeforces and
    saves it to the database for the given profile.

    Flow:
    1. Clear cache for this handle (forces fresh API calls)
    2. Fetch user info, rating history, submissions
    3. Save/update CFData record
    4. Update profile avatar_url
    5. Delete old ContestHistory, bulk create new records
    6. Return True on success, False if handle not found on CF

    Called by:
    - edit_profile view (on profile save)
    - sync_cf view (manual sync button)
    """
    from .models import CFData, ContestHistory
    handle = profile.cf_handle
    if not handle:
        return False

    # clear cache so we always get fresh data on sync
    cache.delete(f"cf_info_{handle}")
    cache.delete(f"cf_rating_{handle}")
    cache.delete(f"cf_subs_{handle}")

    info        = get_user_info(handle)
    contests    = get_user_rating(handle)
    submissions = get_user_submissions(handle)

    if not info:
        return False

    # update or create CFData
    cf_data, _ = CFData.objects.get_or_create(profile=profile)
    cf_data.current_rating  = info.get('rating', 0)
    cf_data.max_rating      = info.get('maxRating', 0)
    cf_data.rank            = info.get('rank', '')
    cf_data.max_rank        = info.get('maxRank', '')
    cf_data.contests        = len(contests)
    cf_data.problems_solved = count_solved_problems(submissions)
    cf_data.contribution    = info.get('contribution', 0)
    cf_data.last_synced     = timezone.now()
    cf_data.save()

    # update avatar
    if info.get('avatar'):
        profile.avatar_url = info['avatar']
        profile.save()

    # replace contest history with fresh data
    ContestHistory.objects.filter(profile=profile).delete()
    history = []
    for c in contests:
        history.append(ContestHistory(
            profile      = profile,
            contest_id   = c['contestId'],
            contest_name = c['contestName'],
            rank         = c['rank'],
            old_rating   = c['oldRating'],
            new_rating   = c['newRating'],
            change       = c['newRating'] - c['oldRating'],
            date         = datetime.datetime.fromtimestamp(
                               c['ratingUpdateTimeSeconds'],
                               tz=datetime.timezone.utc
                           )
        ))
    ContestHistory.objects.bulk_create(history)
    return True