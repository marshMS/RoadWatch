import random
from datetime import timedelta

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from maps.management.commands.seed_map_demo import PASSWORD, create_demo_users, demo_photo
from maps.models import Incident
from moderation import demo_data as data
from moderation.models import AIAnalysis, RepairRecord, Review, Severity, Status, StatusHistory

STATUS_MIX = (
    [Status.UNCONFIRMED] * 10 + [Status.CONFIRMED] * 12 + [Status.RESOLVED] * 8
    + [Status.EXPIRED] * 5 + [Status.REJECTED] * 5
)
# Demo users from older versions of this command; removed so only the gmail demo users remain
OLD_DEMO_EMAILS = [f"{handle}@example.com" for handle, _, _ in data.CITIZENS + data.MODERATORS]


class Command(BaseCommand):
    help = "Replace every incident with realistic Dhaka reports and their moderation history."

    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError("Only allowed when DEBUG is True.")

        self.rng = random.Random(327)
        self.now = timezone.now()
        statuses = list(STATUS_MIX)
        self.rng.shuffle(statuses)

        with transaction.atomic():
            self.clear()
            self.citizens, self.moderators = self.seed_users()
            for status in statuses:
                self.seed_incident(status)

        self.stdout.write(self.style.SUCCESS(f"Created {Incident.objects.count()} incidents."))
        self.stdout.write(f"Log in as any demo user with the password {PASSWORD}, e.g. fazly@gmail.com")

    # -- setup ---------------------------------------------------------------

    def clear(self):
        for incident in Incident.objects.exclude(photo=""):
            incident.photo.delete(save=False)
        Incident.objects.all().delete()
        get_user_model().objects.filter(email__in=OLD_DEMO_EMAILS).delete()

    def seed_users(self):
        # The same demo users as seed_map_demo (fazly, sadia and rafi @gmail.com, password 123).
        # They send the reports and also appear as the moderators in the history.
        users = list(create_demo_users().values())
        return users, users

    # -- incidents -----------------------------------------------------------

    def seed_incident(self, status):
        category = self.pick_category(status)
        place, lat, lng = self.rng.choice(data.PLACES)
        received_at, confirmed_at, closed_at = self.plan_timeline(status)
        moderator = self.rng.choice(self.moderators)
        severity = self.rng.choices(Severity.values, weights=data.SEVERITY_WEIGHTS[category])[0]

        incident = Incident.objects.create(
            user=self.rng.choice(self.citizens),
            title=f"{Incident.Category(category).label} at {place}",
            description=self.rng.choice(data.DESCRIPTIONS[category]),
            category=category,
            photo=demo_photo(category),  # the real photo for this category, from maps/demo_photos
            latitude=lat + self.jitter(0.0015),
            longitude=lng + self.jitter(0.0015),
        )
        Review.objects.filter(incident=incident).update(
            status=status,
            # Moderators set the severity when they confirm a report
            severity=severity if confirmed_at else None,
            received_at=received_at,
        )
        self.seed_history(incident, status, confirmed_at, closed_at, moderator)
        self.seed_repairs(incident, status, confirmed_at, closed_at, moderator)
        self.seed_analysis(incident, status, received_at, severity)

    def pick_category(self, status):
        if status == Status.EXPIRED:
            return self.rng.choice(sorted(data.SELF_CLEARING))
        if status == Status.RESOLVED and self.rng.random() < 0.7:
            return self.rng.choice(sorted(data.REPAIRABLE))
        categories = list(data.CATEGORY_WEIGHTS)
        return self.rng.choices(categories, weights=list(data.CATEGORY_WEIGHTS.values()))[0]

    def plan_timeline(self, status):
        """When the report arrived, when it was confirmed and when it was closed (resolved, expired, rejected)."""
        now, hours = self.now, self.hours
        if status == Status.UNCONFIRMED:
            return now - hours(0.3, 30), None, None
        if status == Status.REJECTED:
            received_at = now - hours(1, 240)
            return received_at, None, min(received_at + hours(0.3, 5), now - timedelta(minutes=1))
        if status == Status.CONFIRMED:
            received_at = now - hours(4, 144)
            return received_at, min(received_at + hours(0.2, 3), now - timedelta(minutes=1)), None
        if status == Status.RESOLVED:
            received_at = now - hours(7 * 24, 14 * 24)
            confirmed_at = received_at + hours(0.2, 3)
            return received_at, confirmed_at, confirmed_at + hours(24, 96)

        received_at = now - hours(24, 240)
        confirmed_at = received_at + hours(0.2, 1) if self.rng.random() < 0.5 else None
        return received_at, confirmed_at, received_at + timedelta(hours=6)

    def seed_history(self, incident, status, confirmed_at, closed_at, moderator):
        entries = []
        if confirmed_at:
            entries.append((Status.CONFIRMED, moderator, self.rng.choice(data.CONFIRM_NOTES), confirmed_at))
        if status == Status.RESOLVED:
            entries.append((Status.RESOLVED, moderator, data.RESOLVE_NOTES[incident.category], closed_at))
        elif status == Status.EXPIRED:
            entries.append((Status.EXPIRED, None, data.EXPIRE_NOTE, closed_at))
        elif status == Status.REJECTED:
            entries.append((Status.REJECTED, moderator, self.rng.choice(data.REJECTION_NOTES), closed_at))

        previous = Status.UNCONFIRMED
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

    def seed_repairs(self, incident, status, confirmed_at, closed_at, moderator):
        steps = data.REPAIR_STEPS.get(incident.category)
        if not steps or confirmed_at is None:
            return
        if status == Status.RESOLVED:
            times = self.spread(confirmed_at + timedelta(hours=1), closed_at - timedelta(hours=1), len(steps))
        elif status == Status.CONFIRMED and self.rng.random() < 0.6:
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
        if incident.category in {"road_digging", "broken_drainage"} and self.rng.random() < 0.5:
            return "WASA"
        return "DNCC" if incident.latitude > data.DNCC_SOUTH_EDGE else "DSCC"

    def seed_analysis(self, incident, status, received_at, severity):
        if self.now - received_at < timedelta(minutes=20):
            AIAnalysis.objects.create(incident=incident)
            return
        completed_at = received_at + timedelta(seconds=self.rng.uniform(3, 9))
        if self.rng.random() < 0.05:
            AIAnalysis.objects.create(
                incident=incident,
                status=AIAnalysis.Status.FAILED,
                raw_response={"error": "Gemini request timed out"},
                completed_at=completed_at,
            )
            return

        # Reviewed reports have had a wrong category fixed; the queue still holds the doubtful ones
        matches = self.rng.random() < (0.7 if status == Status.UNCONFIRMED else 0.9)
        suggested = incident.category if matches else data.LOOKALIKES[incident.category]
        confidence = round(self.rng.uniform(0.72, 0.97) if matches else self.rng.uniform(0.45, 0.7), 2)
        severity = min(3, max(1, severity + self.rng.choice([0, 0, 0, -1, 1])))
        AIAnalysis.objects.create(
            incident=incident,
            status=AIAnalysis.Status.DONE,
            suggested_category=suggested,
            suggested_severity=severity,
            confidence=confidence,
            raw_response={
                "model": "gemini-2.5-flash",
                "category": suggested,
                "severity": Severity(severity).label.lower(),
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
