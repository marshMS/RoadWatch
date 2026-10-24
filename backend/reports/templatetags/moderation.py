from django import template
from django.urls import reverse

from reports import charts
from reports.dashboard import build_dashboard

register = template.Library()


def _tone(change, up_is_good):
    """Colour a delta by whether the movement is good news."""
    if not change or up_is_good is None:
        return "neutral"
    return "good" if (change > 0) == up_is_good else "bad"


def _tile(label, trend, url, up_is_good, columns=False):
    return {
        "label": label,
        "trend": trend,
        "url": url,
        "tone": _tone(trend.change, up_is_good),
        "magnitude": abs(trend.change or 0),
        "columns": charts.mini_columns(trend.series) if columns else None,
        "sparkline": None if columns else charts.sparkline(trend.series),
    }


def _activity_chart(data):
    chart = charts.column_chart([data["new_reports"].series, data["reviewed"].series])
    last = len(data["days"]) - 1
    for i, (group, day) in enumerate(zip(chart["groups"], data["days"])):
        group["day"] = day
        # Label every other day, always including today
        group["labelled"] = (last - i) % 2 == 0
        group["submitted"] = data["new_reports"].series[i]
        group["reviewed"] = data["reviewed"].series[i]
    return chart


@register.simple_tag
def moderation_dashboard():
    data = build_dashboard()
    reports_url = reverse("admin:reports_report_changelist")
    incidents_url = reverse("admin:core_incident_changelist")

    data["tiles"] = [
        _tile("New reports", data["new_reports"], reports_url, up_is_good=None),
        _tile("Reviewed", data["reviewed"], reports_url, up_is_good=True),
        _tile("New incidents", data["new_incidents"], incidents_url, up_is_good=None),
        _tile("Resolved", data["resolved"], f"{incidents_url}?status__exact=resolved", up_is_good=True, columns=True),
    ]
    data["activity_chart"] = _activity_chart(data)
    data["status_chart"] = charts.donut([row["count"] for row in data["status_breakdown"]])
    for segment in data["status_chart"]["segments"]:
        segment.update(data["status_breakdown"][segment["index"]])
    data["ai_ring"] = charts.ring(data["ai_agreement"]["percent"])
    data["acceptance_ring"] = charts.ring(data["acceptance"]["percent"])
    return data
