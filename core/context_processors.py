"""
context_processors.py
---------------------
Custom Django context processors for CPHub.

Processors:
    notif_count — injects unread notification count into every
                  template context so the navbar bell icon always
                  shows the correct badge number without each view
                  having to pass it manually.
"""


def notif_count(request):
    """
    Returns the number of unread notifications for the current user.
    Returns 0 for anonymous users.
    Injected into every template automatically via settings.py TEMPLATES config.
    """
    if request.user.is_authenticated:
        count = request.user.notifications.filter(is_read=False).count()
    else:
        count = 0
    return {'notif_count': count}