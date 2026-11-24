"""Numbers behind the moderation dashboard."""

from dataclasses import dataclass
from datetime import timedelta

from django.db.models import Count, F, Min, Q
from django.db.models.functions import TruncDate
from django.utils import timezone

from core.models import Incident, StatusHistory
from reports.models import AIAnalysis, Report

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


def overview_counts(now=None):
    """What needs doing right now, for the admin dashboard tiles."""
    now = now or timezone.now()
    start_of_day = start_of(now)
    pending = Q(review_status=Report.ReviewStatus.PENDING)
    disagrees = (
        pending
        & Q(ai_analysis__status=AIAnalysis.Status.DONE)
        & ~Q(ai_analysis__suggested_category=F("category"))
    )
    reports = Report.objects.aggregate(
        pending=Count("pk", filter=pending),
        pending_before_today=Count("pk", filter=pending & Q(created_at__lt=start_of_day)),
        ai_disagrees=Count("pk", filter=disagrees),
        reports_today=Count("pk", filter=Q(created_at__gte=start_of_day)),
    )
    incidents = Incident.objects.aggregate(
        incidents=Count("pk"),
        unconfirmed=Count("pk", filter=Q(status=Incident.Status.UNCONFIRMED)),
        confirmed=Count("pk", filter=Q(status=Incident.Status.CONFIRMED)),
    )
    resolved_this_week = StatusHistory.objects.filter(
        to_status=Incident.Status.RESOLVED, created_at__gte=week_ago(now)
    ).count()
    return {**reports, **incidents, "resolved_this_week": resolved_this_week}


def start_of(now):
    """Midnight at the start of `now`'s day, in the site's time zone."""
    return timezone.localtime(now).replace(hour=0, minute=0, second=0, microsecond=0)


def week_ago(now):
    return start_of(now) - timedelta(days=WEEK - 1)


def oldest_pending(limit=8):
    return (
        Report.objects.filter(review_status=Report.ReviewStatus.PENDING)
        .select_related("category", "incident", "user", "ai_analysis__suggested_category")
        .order_by("created_at")[:limit]
    )


def recent_changes(limit=8):
    return StatusHistory.objects.select_related("incident", "changed_by").order_by("-created_at")[:limit]


def build_dashboard(now=None):
    days = last_days(now)
    pending = Report.objects.filter(review_status=Report.ReviewStatus.PENDING)
    reviewed = Report.objects.exclude(review_status=Report.ReviewStatus.PENDING)

    by_status = dict(Incident.objects.order_by().values_list("status").annotate(total=Count("pk")))
    incident_total = sum(by_status.values())
    analyses = AIAnalysis.objects.filter(status=AIAnalysis.Status.DONE).aggregate(
        total=Count("pk"),
        agreed=Count("pk", filter=Q(suggested_category=F("report__category"))),
    )

    return {
        "days": days,
        "pending_count": pending.count(),
        "oldest_pending_at": pending.aggregate(oldest=Min("created_at"))["oldest"],
        "new_reports": Trend(daily_counts(Report.objects.all(), "created_at", days)),
        "reviewed": Trend(daily_counts(reviewed, "reviewed_at", days)),
        "new_incidents": Trend(daily_counts(Incident.objects.all(), "first_seen", days)),
        "resolved": Trend(daily_counts(
            StatusHistory.objects.filter(to_status=Incident.Status.RESOLVED), "created_at", days
        )),
        "active_incidents": by_status.get(Incident.Status.CONFIRMED, 0),
        "incident_total": incident_total,
        "status_breakdown": [
            {
                "status": status,
                "label": label,
                "count": by_status.get(status, 0),
                "percent": round(by_status.get(status, 0) / incident_total * 100) if incident_total else 0,
            }
            for status, label in Incident.Status.choices
        ],
        "ai_agreement": _rate(analyses["agreed"], analyses["total"]),
        "acceptance": _rate(
            reviewed.filter(review_status=Report.ReviewStatus.ACCEPTED).count(), reviewed.count()
        ),
        "oldest_pending": pending.select_related("category", "incident").order_by("created_at")[:5],
        "recent_changes": StatusHistory.objects.select_related("incident", "changed_by").order_by("-created_at")[:6],
    }
