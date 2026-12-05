"""Numbers behind the moderation dashboard."""

from dataclasses import dataclass
from datetime import timedelta

from django.db.models import Count, F, Min, Q
from django.db.models.functions import TruncDate
from django.utils import timezone

from maps.models import Incident
from moderation.models import AIAnalysis, Review, Status, StatusHistory

WEEK = 7
TREND_DAYS = 2 * WEEK


@dataclass(frozen=True)
class Trend:
    """Daily counts over two weeks, oldest first."""

    series: list

    @property
    def current(self):
        return sum(self.series[-WEEK:])

    @property
    def previous(self):
        return sum(self.series[:-WEEK])

    @property
    def change(self):
        """Percent change against the week before; None without a baseline."""
        if not self.previous:
            return None
        return round((self.current - self.previous) / self.previous * 100)


def last_days(now=None):
    today = timezone.localdate(now)
    return [today - timedelta(days=offset) for offset in range(TREND_DAYS - 1, -1, -1)]


def daily_counts(queryset, field, days):
    rows = (
        queryset.filter(**{f"{field}__date__gte": days[0], f"{field}__date__lte": days[-1]})
        .annotate(day=TruncDate(field))
        .order_by()
        .values("day")
        .annotate(total=Count("pk"))
        .values_list("day", "total")
    )
    counts = dict(rows)
    return [counts.get(day, 0) for day in days]


def _rate(part, total):
    return {"percent": round(part / total * 100) if total else None, "total": total}


def start_of(now):
    """Midnight at the start of `now`'s day, in the site's time zone."""
    return timezone.localtime(now).replace(hour=0, minute=0, second=0, microsecond=0)


def week_ago(now):
    return start_of(now) - timedelta(days=WEEK - 1)


def ai_disagrees():
    """Incidents the AI has checked and filed under a different category than the reporter."""
    return (
        Incident.objects.filter(ai_analysis__status=AIAnalysis.Status.DONE)
        .exclude(ai_analysis__suggested_category=F("category"))
    )


def overview_counts(now=None):
    """What needs doing right now, for the admin dashboard tiles."""
    now = now or timezone.now()
    start_of_day = start_of(now)
    unconfirmed = Q(status=Status.UNCONFIRMED)
    counts = Review.objects.aggregate(
        unconfirmed=Count("pk", filter=unconfirmed),
        waiting_before_today=Count("pk", filter=unconfirmed & Q(received_at__lt=start_of_day)),
        received_today=Count("pk", filter=Q(received_at__gte=start_of_day)),
        confirmed=Count("pk", filter=Q(status=Status.CONFIRMED)),
        incidents=Count("pk"),
    )
    return {
        **counts,
        "ai_disagrees": ai_disagrees().filter(review__status=Status.UNCONFIRMED).count(),
        "resolved_this_week": StatusHistory.objects.filter(
            to_status=Status.RESOLVED, created_at__gte=week_ago(now)
        ).count(),
    }


def oldest_unconfirmed(limit=8):
    return (
        Incident.objects.filter(review__status=Status.UNCONFIRMED)
        .select_related("user", "review", "ai_analysis")
        .order_by("review__received_at")[:limit]
    )


def recent_changes(limit=8):
    return StatusHistory.objects.select_related("incident", "changed_by").order_by("-created_at")[:limit]


def build_dashboard(now=None):
    """Two weeks of moderation activity, for the mobile dashboard."""
    days = last_days(now)
    unconfirmed = Review.objects.filter(status=Status.UNCONFIRMED)
    reviewed = Review.objects.exclude(status=Status.UNCONFIRMED)

    by_status = dict(Review.objects.order_by().values_list("status").annotate(total=Count("pk")))
    incident_total = sum(by_status.values())
    analyses = AIAnalysis.objects.filter(status=AIAnalysis.Status.DONE).aggregate(
        total=Count("pk"),
        agreed=Count("pk", filter=Q(suggested_category=F("incident__category"))),
    )

    return {
        "days": days,
        "pending_count": unconfirmed.count(),
        "oldest_pending_at": unconfirmed.aggregate(oldest=Min("received_at"))["oldest"],
        "new_reports": Trend(daily_counts(Review.objects.all(), "received_at", days)),
        "reviewed": Trend(daily_counts(
            StatusHistory.objects.filter(from_status=Status.UNCONFIRMED), "created_at", days
        )),
        "resolved": Trend(daily_counts(StatusHistory.objects.filter(to_status=Status.RESOLVED), "created_at", days)),
        "active_incidents": by_status.get(Status.CONFIRMED, 0),
        "incident_total": incident_total,
        "status_breakdown": [
            {
                "status": status,
                "label": label,
                "count": by_status.get(status, 0),
                "percent": round(by_status.get(status, 0) / incident_total * 100) if incident_total else 0,
            }
            for status, label in Status.choices
        ],
        "ai_agreement": _rate(analyses["agreed"], analyses["total"]),
        "acceptance": _rate(reviewed.exclude(status=Status.REJECTED).count(), reviewed.count()),
        "oldest_pending": oldest_unconfirmed(limit=5),
        "recent_changes": recent_changes(limit=6),
    }
