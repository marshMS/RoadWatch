import re

from django.db.models.fields.files import FieldFile

from maps.models import Incident
from moderation.models import AIAnalysis, RepairRecord, Status, StatusHistory
from moderation.tests.base import ModerationTestCase, make_incident

INCIDENT_URL = "/admin/maps/incident/"


class IncidentAdminTestCase(ModerationTestCase):

    def changelist(self, query=None):
        response = self.client.get(INCIDENT_URL, query or {})
        self.assertEqual(response.status_code, 200)
        return response

    def listed(self, query=None):
        return list(self.changelist(query).context["cl"].result_list)

    def change_url(self, incident):
        return f"{INCIDENT_URL}{incident.pk}/change/"

    def run_action(self, action, *incidents, **extra):
        data = {"action": action, "_selected_action": [i.pk for i in incidents], **extra}
        return self.client.post(INCIDENT_URL, data, follow=True)

    def change_form_data(self, incident):
        """POST data that re-submits the change form, inlines included, unchanged."""
        response = self.client.get(self.change_url(incident))
        forms = [response.context["adminform"].form]
        data = {}
        for inline in response.context["inline_admin_formsets"]:
            formset = inline.formset
            data.update({f"{formset.prefix}-{k}": v for k, v in formset.management_form.initial.items()})
            forms += formset.initial_forms
        for form in forms:
            for name, field in form.fields.items():
                value = form.initial.get(name, field.initial)
                # Empty file fields are left out, as a browser would
                if value is not None and not (isinstance(value, FieldFile) and not value):
                    data[form.add_prefix(name)] = getattr(value, "pk", value)
        return data


class IncidentListTests(IncidentAdminTestCase):

    def test_unconfirmed_reports_come_first_newest_first(self):
        self.assertEqual(self.listed(), [self.new, self.old, self.checked])

    def test_filter_by_status(self):
        self.assertEqual(self.listed({"review__status__exact": "confirmed"}), [self.checked])

    def test_filter_by_category(self):
        self.assertEqual(self.listed({"category__exact": "waterlogging"}), [self.new])

    def test_filter_by_severity(self):
        self.assertEqual(self.listed({"review__severity__exact": 3}), [self.checked])

    def test_search_by_reporter_name(self):
        self.assertEqual(len(self.listed({"q": "sadia"})), 3)
        self.assertEqual(self.listed({"q": "rahim"}), [])

    def test_shows_photo_reporter_and_status(self):
        response = self.changelist()
        self.assertContains(response, self.old.photo.url)
        self.assertContains(response, "Sadia Islam")
        self.assertContains(response, 'class="rw-pill rw-pill--confirmed"')
        self.assertNotContains(response, 'style="color:')

    def test_report_from_a_deleted_account_still_lists(self):
        self.citizen.delete()
        self.assertContains(self.changelist(), "Deleted account")

    def test_report_without_a_photo_still_lists(self):
        make_incident("No photo", photo="")
        self.assertContains(self.changelist(), "No photo")

    def test_incidents_cannot_be_added_by_hand(self):
        self.assertEqual(self.client.get(f"{INCIDENT_URL}add/").status_code, 403)


class AISuggestionTests(IncidentAdminTestCase):

    def setUp(self):
        super().setUp()
        AIAnalysis.objects.create(
            incident=self.old, status=AIAnalysis.Status.DONE, suggested_category="damaged_surface", confidence=0.6
        )
        AIAnalysis.objects.create(
            incident=self.new, status=AIAnalysis.Status.DONE, suggested_category="waterlogging", confidence=0.82
        )

    def test_shows_the_suggestion_with_confidence(self):
        self.assertContains(self.changelist(), "Waterlogging · 82%")

    def test_flags_disagreement_without_inline_styles(self):
        self.assertContains(self.changelist(), '<span class="rw-flag" title="Differs from the reporter">')

    def test_finished_check_without_confidence_still_lists(self):
        AIAnalysis.objects.filter(incident=self.new).update(confidence=None)
        self.assertContains(self.changelist(), "Waterlogging")

    def test_filter_by_ai_check(self):
        self.assertEqual(self.listed({"ai": "disagrees"}), [self.old])
        self.assertEqual(self.listed({"ai": "agrees"}), [self.new])
        self.assertEqual(self.listed({"ai": "unchecked"}), [self.checked])


class StatusActionTests(IncidentAdminTestCase):

    def test_confirm(self):
        response = self.run_action("confirm_incidents", self.old, self.new)
        self.assertContains(response, "2 incidents marked as Confirmed.")
        self.assertEqual({self.status_of(self.old), self.status_of(self.new)}, {Status.CONFIRMED})

    def test_resolve_and_expire(self):
        self.run_action("resolve_incidents", self.checked)
        self.run_action("expire_incidents", self.old)
        self.assertEqual(self.status_of(self.checked), Status.RESOLVED)
        self.assertEqual(self.status_of(self.old), Status.EXPIRED)

    def test_skips_incidents_already_in_that_status(self):
        response = self.run_action("confirm_incidents", self.old, self.checked)
        self.assertContains(response, "1 incident marked as Confirmed.")
        self.assertEqual(list(StatusHistory.objects.values_list("incident", flat=True)), [self.old.pk])

    def test_each_change_is_recorded_with_the_moderator(self):
        self.run_action("confirm_incidents", self.old)
        entry = StatusHistory.objects.get()
        self.assertEqual((entry.from_status, entry.to_status, entry.changed_by), ("unconfirmed", "confirmed", self.moderator))


class RejectActionTests(IncidentAdminTestCase):

    def test_first_step_asks_why_without_changing_anything(self):
        response = self.run_action("reject_incidents", self.old)
        self.assertTemplateUsed(response, "admin/moderation/reject_incidents.html")
        self.assertContains(response, "#%d Pothole at Farmgate" % self.old.pk)
        self.assertEqual(self.status_of(self.old), Status.UNCONFIRMED)

    def test_confirming_rejects_with_the_reason(self):
        response = self.run_action("reject_incidents", self.old, confirm="yes", note="The photo is too dark.")
        self.assertContains(response, "1 incident marked as Rejected.")
        self.assertEqual(self.status_of(self.old), Status.REJECTED)
        self.assertEqual(StatusHistory.objects.get().note, "The photo is too dark.")

    def test_a_reason_is_required(self):
        response = self.run_action("reject_incidents", self.old, confirm="yes", note="  ")
        self.assertTrue(response.context["form"].errors)
        self.assertEqual(self.status_of(self.old), Status.UNCONFIRMED)


class IncidentPageTests(IncidentAdminTestCase):

    def test_evidence_is_read_only(self):
        response = self.client.get(self.change_url(self.old))
        self.assertEqual(set(response.context["adminform"].form.fields), {"title", "category"})
        self.assertEqual(response.context["subtitle"], f"#{self.old.pk} Pothole at Farmgate")

    def test_sections_read_in_working_order(self):
        html = self.client.get(self.change_url(self.old)).content.decode().split('id="content-main"', 1)[1]
        headings = ["Reporter", "On the map", "Review", "AI check", "Status changes", "Repairs"]
        positions = [re.search(rf">\s*{heading}\s*<", html).start() for heading in headings]
        self.assertEqual(positions, sorted(positions))

    def test_changing_the_status_records_it(self):
        data = self.change_form_data(self.old)
        data.update({"review-0-status": Status.CONFIRMED, "review-0-severity": 2})
        response = self.client.post(self.change_url(self.old), data)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.status_of(self.old), Status.CONFIRMED)
        entry = StatusHistory.objects.get()
        self.assertEqual((entry.incident, entry.to_status, entry.changed_by), (self.old, "confirmed", self.moderator))

    def test_saving_without_a_status_change_records_nothing(self):
        data = self.change_form_data(self.old)
        data["title"] = "Pothole near Farmgate"
        self.assertEqual(self.client.post(self.change_url(self.old), data).status_code, 302)
        self.assertFalse(StatusHistory.objects.exists())

    def test_correcting_the_category(self):
        data = {**self.change_form_data(self.old), "category": Incident.Category.DAMAGED_SURFACE}
        self.client.post(self.change_url(self.old), data)
        self.old.refresh_from_db()
        self.assertEqual(self.old.category, "damaged_surface")

    def test_adding_a_repair_records_who_logged_it(self):
        data = self.change_form_data(self.checked)
        data.update({"repairs-TOTAL_FORMS": 1, "repairs-0-stage": "planned", "repairs-0-note": "DNCC notified."})
        self.assertEqual(self.client.post(self.change_url(self.checked), data).status_code, 302)
        record = RepairRecord.objects.get()
        self.assertEqual((record.incident, record.created_by, record.note), (self.checked, self.moderator, "DNCC notified."))

    def test_history_inline_is_read_only(self):
        StatusHistory.objects.create(incident=self.old, from_status="unconfirmed", to_status="confirmed")
        response = self.client.get(self.change_url(self.old))
        inline = next(i for i in response.context["inline_admin_formsets"] if i.formset.model is StatusHistory)
        self.assertFalse(inline.has_change_permission)


class OtherAdminTests(ModerationTestCase):

    def setUp(self):
        super().setUp()
        self.analysis = AIAnalysis.objects.create(incident=self.old, status=AIAnalysis.Status.DONE, confidence=0.91)
        StatusHistory.objects.create(incident=self.checked, from_status="unconfirmed", to_status="confirmed")

    def test_lists_link_to_the_incident(self):
        for url in ("/admin/moderation/aianalysis/", "/admin/moderation/statushistory/"):
            with self.subTest(url=url):
                self.assertContains(self.client.get(url), f"{INCIDENT_URL}")

    def test_ai_checks_and_history_are_read_only(self):
        for url in ("/admin/moderation/aianalysis/", "/admin/moderation/statushistory/"):
            with self.subTest(url=url):
                self.assertEqual(self.client.get(f"{url}add/").status_code, 403)
        change_url = f"/admin/moderation/aianalysis/{self.analysis.pk}/change/"
        self.assertEqual(self.client.post(change_url, {"confidence": 0.1}).status_code, 403)

    def test_adding_a_repair_from_its_list_records_who_logged_it(self):
        self.client.post("/admin/moderation/repairrecord/add/", {
            "incident": self.checked.pk, "stage": "planned", "note": "Added to the patching list.",
        })
        self.assertEqual(RepairRecord.objects.get().created_by, self.moderator)
