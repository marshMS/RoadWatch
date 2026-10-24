import random
from datetime import timedelta

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from core.models import Category, Incident, RepairRecord, StatusHistory
from reports import demo_data as data
from reports.demo_photos import make_photo
from reports.models import AIAnalysis, Report

Status = Incident.Status
ReviewStatus = Report.ReviewStatus

STATUS_MIX = [Status.UNCONFIRMED] * 9 + [Status.CONFIRMED] * 12 + [Status.RESOLVED] * 8 + [Status.EXPIRED] * 5
DEMO_USERNAMES = [username for username, _, _ in data.CITIZENS + data.MODERATORS]


class Command(BaseCommand):
    help = "Replace demo data with realistic Dhaka incidents, reports and moderation history."

    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError("Only allowed when DEBUG is True.")

        self.rng = random.Random(327)
        self.now = timezone.now()
        statuses = list(STATUS_MIX)
        self.rng.shuffle(statuses)

        with transaction.atomic():
            self.clear()
            self.categories = self.seed_categories()
            self.citizens, self.moderators = self.seed_users()
            for status in statuses:
                self.seed_incident(status)
            self.seed_rejected_reports()

        self.stdout.write(self.style.SUCCESS(
            f"Created {Incident.objects.count()} incidents and {Report.objects.count()} reports."
        ))

    # -- setup ---------------------------------------------------------------

    def clear(self):
        for report in Report.objects.all():
            report.photo.delete(save=False)
        Report.objects.all().delete()
        Incident.objects.all().delete()
        get_user_model().objects.filter(username__in=DEMO_USERNAMES).delete()
        Category.objects.exclude(slug__in=[slug for slug, _ in data.CATEGORIES]).delete()

    def seed_categories(self):
        return {
            slug: Category.objects.update_or_create(slug=slug, defaults={"name": name})[0]
            for slug, name in data.CATEGORIES
        }

    def seed_users(self):
        # No password, so demo accounts can't be used to log in
        def make(username, first_name, last_name, is_staff=False):
            return get_user_model().objects.create_user(
                username=username,
                email=f"{username}@example.com",
                first_name=first_name,
                last_name=last_name,
                is_staff=is_staff,
            )

        citizens = [make(*person) for person in data.CITIZENS]
        moderators = [make(*person, is_staff=True) for person in data.MODERATORS]
        return citizens, moderators

    # -- incidents -----------------------------------------------------------

    def seed_incident(self, status):
        slug = self.pick_category(status)
        place, lat, lng = self.rng.choice(data.PLACES)
        times, confirmed_at, closed_at = self.plan_timeline(status)
        moderator = self.rng.choice(self.moderators)

        incident = Incident.objects.create(
            category=self.categories[slug],
            severity=self.rng.choices(Incident.Severity.values, weights=data.SEVERITY_WEIGHTS[slug])[0],
            status=status,
            place_name=place,
            latitude=lat + self.jitter(0.0015),
            longitude=lng + self.jitter(0.0015),
            first_seen=times[0],
            last_seen=times[-1],
        )
        reports = []
        for created_at, reporter in zip(times, self.rng.sample(self.citizens, len(times))):
            review = self.review(created_at, not reports, confirmed_at, moderator)
            reports.append(self.seed_report(
                slug, incident.latitude, incident.longitude, created_at, reporter, incident=incident, **review
            ))
        incident.report_count = sum(r.review_status != ReviewStatus.REJECTED for r in reports)
        incident.save(update_fields=["report_count"])

        self.seed_history(incident, reports[0], confirmed_at, closed_at, moderator)
        self.seed_repairs(incident, confirmed_at, closed_at, moderator)

    def pick_category(self, status):
        if status == Status.EXPIRED:
            return self.rng.choice(sorted(data.SELF_CLEARING))
        if status == Status.RESOLVED and self.rng.random() < 0.7:
            return self.rng.choice(sorted(data.REPAIRABLE))
        slugs = list(data.CATEGORY_WEIGHTS)
        return self.rng.choices(slugs, weights=list(data.CATEGORY_WEIGHTS.values()))[0]

    def plan_timeline(self, status):
        """Return report times plus when the incident was confirmed and closed."""
        now, hours = self.now, self.hours
        if status == Status.UNCONFIRMED:
            start = now - hours(0.3, 16)
            return self.spread(start, now - timedelta(minutes=2), self.rng.randint(1, 2)), None, None
        if status == Status.CONFIRMED:
            start = now - hours(4, 144)
            times = self.spread(start, min(now - timedelta(minutes=5), start + hours(1, 48)), self.rng.randint(2, 6))
            return times, min(times[1] + hours(0.2, 1.5), now - timedelta(minutes=1)), None
        if status == Status.RESOLVED:
            start = now - hours(7 * 24, 14 * 24)
            times = self.spread(start, start + hours(2, 48), self.rng.randint(2, 5))
            return times, times[1] + hours(0.2, 1.5), times[-1] + hours(24, 96)

        start = now - hours(24, 240)
        times = self.spread(start, start + hours(0.5, 5), self.rng.randint(1, 3))
        confirmed_at = times[-1] + hours(0.2, 1) if len(times) > 1 and self.rng.random() < 0.5 else None
        return times, confirmed_at, times[-1] + timedelta(hours=6)

    def review(self, created_at, is_first, confirmed_at, moderator):
        """Moderation fields for a report, consistent with the incident timeline."""
        if confirmed_at is None:
            return {}
        # Reports already in when the incident was confirmed get reviewed together
        reviewed_at = confirmed_at if created_at < confirmed_at else created_at + self.hours(0.25, 3)
        if reviewed_at >= self.now:
            return {}
        if not is_first and self.rng.random() < 0.1:
            return {
                "review_status": ReviewStatus.REJECTED,
                "reviewed_by": moderator,
                "reviewed_at": reviewed_at,
                "moderator_note": data.REJECTION_NOTES[-1],
            }
        return {"review_status": ReviewStatus.ACCEPTED, "reviewed_by": moderator, "reviewed_at": reviewed_at}

    def seed_history(self, incident, first_report, confirmed_at, closed_at, moderator):
        entries = [(Status.UNCONFIRMED, None, f"Created from report R-{first_report.pk}.", incident.first_seen)]
        if confirmed_at:
            entries.append((Status.CONFIRMED, moderator, self.rng.choice(data.CONFIRM_NOTES), confirmed_at))
        if incident.status == Status.RESOLVED:
            entries.append((Status.RESOLVED, moderator, data.RESOLVE_NOTES[incident.category.slug], closed_at))
        elif incident.status == Status.EXPIRED:
            entries.append((Status.EXPIRED, None, data.EXPIRE_NOTE, closed_at))

        previous = ""
        for to_status, changed_by, note, created_at in entries:
            StatusHistory.objects.create(
                incident=incident,
                from_status=previous,
                to_status=to_status,
                changed_by=changed_by,
                note=note,
                created_at=created_at,
            )
            previous = to_status

    def seed_repairs(self, incident, confirmed_at, closed_at, moderator):
        steps = data.REPAIR_STEPS.get(incident.category.slug)
        if not steps or confirmed_at is None:
            return
        if incident.status == Status.RESOLVED:
            times = self.spread(confirmed_at + timedelta(hours=1), closed_at - timedelta(hours=1), len(steps))
        elif incident.status == Status.CONFIRMED and self.rng.random() < 0.6:
            start = confirmed_at + timedelta(hours=1)
            if start >= self.now:
                return
            steps = steps[:self.rng.randint(1, 2)]
            times = self.spread(start, self.now, len(steps))
        else:
            return

        agency = self.agency_for(incident)
        for (stage, note), created_at in zip(steps, times):
            RepairRecord.objects.create(
                incident=incident,
                stage=stage,
                note=note.format(agency=agency),
                created_by=moderator,
                created_at=created_at,
            )

    def agency_for(self, incident):
        if incident.category.slug in {"road_digging", "broken_drainage"} and self.rng.random() < 0.5:
            return "WASA"
        return "DNCC" if incident.latitude > data.DNCC_SOUTH_EDGE else "DSCC"

    # -- reports -------------------------------------------------------------

    def seed_rejected_reports(self):
        """Reports moderators turned down before they joined any incident."""
        for note in data.REJECTION_NOTES[:-1]:
            slug = self.rng.choice(list(data.CATEGORY_WEIGHTS))
            _, lat, lng = self.rng.choice(data.PLACES)
            created_at = self.now - self.hours(1, 240)
            self.seed_report(
                slug, lat, lng, created_at, self.rng.choice(self.citizens),
                review_status=ReviewStatus.REJECTED,
                reviewed_by=self.rng.choice(self.moderators),
                reviewed_at=min(created_at + self.hours(0.3, 5), self.now - timedelta(minutes=1)),
                moderator_note=note,
            )

    def seed_report(self, slug, lat, lng, created_at, user, incident=None, **review):
        report = Report.objects.create(
            user=user,
            category=self.categories[slug],
            incident=incident,
            photo=make_photo(slug, self.rng),
            description=self.rng.choice(data.DESCRIPTIONS[slug]),
            latitude=lat + self.jitter(0.0004),
            longitude=lng + self.jitter(0.0004),
            gps_accuracy_m=round(self.rng.uniform(4, 25), 1),
            created_at=created_at,
            **review,
        )
        self.seed_analysis(report, incident.severity if incident else Incident.Severity.MEDIUM)
        return report

    def seed_analysis(self, report, severity):
        if self.now - report.created_at < timedelta(minutes=20):
            AIAnalysis.objects.create(report=report)
            return
        completed_at = report.created_at + timedelta(seconds=self.rng.uniform(3, 9))
        if self.rng.random() < 0.05:
            AIAnalysis.objects.create(
                report=report,
                status=AIAnalysis.Status.FAILED,
                raw_response={"error": "Gemini request timed out"},
                completed_at=completed_at,
            )
            return

        slug = report.category.slug
        matches = self.rng.random() < 0.88
        suggested = slug if matches else data.LOOKALIKES[slug]
        confidence = round(self.rng.uniform(0.72, 0.97) if matches else self.rng.uniform(0.45, 0.7), 2)
        severity = min(3, max(1, severity + self.rng.choice([0, 0, 0, -1, 1])))
        AIAnalysis.objects.create(
            report=report,
            status=AIAnalysis.Status.DONE,
            suggested_category=self.categories[suggested],
            suggested_severity=severity,
            confidence=confidence,
            raw_response={
                "model": "gemini-2.5-flash",
                "category": suggested,
                "severity": Incident.Severity(severity).label.lower(),
                "confidence": confidence,
                "image_quality": self.rng.choice(["good", "good", "fair"]),
            },
            completed_at=completed_at,
        )

    # -- helpers -------------------------------------------------------------

    def hours(self, low, high):
        return timedelta(hours=self.rng.uniform(low, high))

    def jitter(self, spread):
        return self.rng.uniform(-spread, spread)

    def spread(self, start, end, count):
        """`count` sorted times from start to end, starting exactly at start."""
        span = (end - start).total_seconds()
        return [start] + sorted(start + timedelta(seconds=self.rng.uniform(0, span)) for _ in range(count - 1))
