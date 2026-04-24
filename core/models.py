"""
models.py
---------
Database models for CPHub.

Models:
    Profile        — extends Django's built-in User with CP-specific fields
    CFData         — stores live Codeforces stats for a profile
    ContestHistory — one row per contest per user, pulled from CF API
    Follow         — one-directional follow relationship between users
    Notification   — in-app notifications for follows and rating events
"""

from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver


class Profile(models.Model):
    """
    Extends Django's built-in User model via OneToOneField.
    Created automatically when a User is registered via post_save signal.
    Stores personal info and Codeforces handle.
    """
    user       = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    cf_handle  = models.CharField(max_length=100, blank=True)
    university = models.CharField(max_length=200, blank=True)
    bio        = models.TextField(blank=True)
    github     = models.URLField(blank=True)
    linkedin   = models.URLField(blank=True)
    avatar_url = models.URLField(blank=True)

    def __str__(self):
        return self.user.username


class CFData(models.Model):
    """
    Stores the latest Codeforces statistics for a profile.
    Populated and updated by sync_cf_data() in cf_api.py.
    OneToOne with Profile — each profile has exactly one CFData record.
    """
    profile         = models.OneToOneField(Profile, on_delete=models.CASCADE, related_name='cf_data')
    current_rating  = models.IntegerField(default=0)
    max_rating      = models.IntegerField(default=0)
    rank            = models.CharField(max_length=50, blank=True)
    max_rank        = models.CharField(max_length=50, blank=True)
    problems_solved = models.IntegerField(default=0)
    contests        = models.IntegerField(default=0)
    contribution    = models.IntegerField(default=0)
    last_synced     = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.profile.cf_handle} — {self.current_rating}"


class ContestHistory(models.Model):
    """
    Stores one record per Codeforces contest per user.
    Populated by sync_cf_data() using the user.rating CF API endpoint.
    Ordered by most recent contest first.
    """
    profile      = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name='contest_history')
    contest_id   = models.IntegerField()
    contest_name = models.CharField(max_length=300)
    rank         = models.IntegerField()
    old_rating   = models.IntegerField()
    new_rating   = models.IntegerField()
    change       = models.IntegerField()
    date         = models.DateTimeField()

    class Meta:
        ordering = ['-date']

    def __str__(self):
        return f"{self.profile.cf_handle} — {self.contest_name}"


class Follow(models.Model):
    """
    One-directional follow relationship between two users.
    follower  → the user who pressed Follow
    following → the user being followed
    unique_together prevents duplicate follows.
    """
    follower   = models.ForeignKey(User, on_delete=models.CASCADE, related_name='following')
    following  = models.ForeignKey(User, on_delete=models.CASCADE, related_name='followers')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('follower', 'following')

    def __str__(self):
        return f"{self.follower.username} → {self.following.username}"


class Notification(models.Model):
    """
    In-app notification sent to a user when:
    - someone follows them (follow)
    - someone they follow participates in a contest (contest)
    - someone they follow gains/loses rating (rating)
    - someone hits a rank milestone (milestone)

    Ordered by most recent first.
    is_read toggles False → True when the user visits /notifications/.
    """
    NOTIF_TYPES = [
        ('follow',    'New Follower'),
        ('contest',   'Contest Participated'),
        ('rating',    'Rating Changed'),
        ('milestone', 'Milestone Reached'),
    ]
    recipient  = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    sender     = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_notifications', null=True, blank=True)
    notif_type = models.CharField(max_length=20, choices=NOTIF_TYPES)
    message    = models.TextField()
    is_read    = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.recipient.username} — {self.notif_type}"


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    """
    Signal: automatically creates a Profile whenever a new User is saved.
    Uses get_or_create to safely handle edge cases (e.g. admin-created users).
    """
    if created:
        Profile.objects.get_or_create(user=instance)