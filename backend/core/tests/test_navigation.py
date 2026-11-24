import re

from django.contrib import admin
from django.urls import reverse

from core.models import Category, Incident
from reports.models import AIAnalysis
from reports.tests.test_admin import ReportAdminTestBase


class SidebarTests(ReportAdminTestBase):
    """The sidebar is grouped by the job at hand, not by Django app."""

    def sections(self, url="/admin/"):
        return self.client.get(url).context["available_apps"]

    def names(self, section):
        return [item["name"] for item in section["models"]]

    def test_sections_follow_the_work(self):
        self.assertEqual([s["name"] for s in self.sections()], ["Moderation", "Incidents", "Setup", "People"])

    def test_each_section_in_order(self):
        moderation, incidents, setup, people = self.sections()
        self.assertEqual(self.names(moderation), ["Dashboard", "Review queue", "AI checks", "Live map"])
        self.assertEqual(self.names(incidents), ["Incidents", "Status changes", "Repairs"])
        self.assertEqual(self.names(setup), ["Categories"])
        self.assertEqual(self.names(people), ["Users"])

    def test_every_registered_model_is_reachable(self):
        urls = {item["admin_url"] for section in self.sections() for item in section["models"]}
        for model in admin.site._registry:
            opts = model._meta
            self.assertIn(reverse(f"admin:{opts.app_label}_{opts.model_name}_changelist"), urls)

    def test_marks_the_current_page_only(self):
        current = [item["name"] for s in self.sections("/admin/core/incident/") for item in s["models"] if item["current"]]
        self.assertEqual(current, ["Incidents"])
        current = [item["name"] for s in self.sections() for item in s["models"] if item["current"]]
        self.assertEqual(current, ["Dashboard"])

    def test_add_links_only_where_adding_makes_sense(self):
        moderation, incidents, setup, _ = self.sections()
        self.assertIsNone(moderation["models"][1]["add_url"])
        self.assertIsNone(incidents["models"][0]["add_url"])
        self.assertEqual(setup["models"][0]["add_url"], "/admin/core/category/add/")

    def test_app_pages_still_open(self):
        for url in ("/admin/core/", "/admin/reports/", "/admin/users/"):
            self.assertEqual(self.client.get(url).status_code, 200, url)


class ListDescriptionTests(ReportAdminTestBase):

    def test_lists_open_with_a_line_on_what_they_are_for(self):
        for url, words in (
            ("/admin/reports/report/", "reject it with a note"),
            ("/admin/core/incident/", "Change the status as it moves"),
            ("/admin/core/category/", "kinds of problem"),
            ("/admin/reports/aianalysis/", "never changes a report"),
        ):
            with self.subTest(url=url):
                self.assertContains(self.client.get(url), words)


class StatusPillTests(ReportAdminTestBase):

    def test_statuses_use_one_pill_style_without_inline_colours(self):
        Incident.objects.filter(pk=self.incident.pk).update(status=Incident.Status.CONFIRMED)
        for url, pill in (
            ("/admin/core/incident/", "rw-pill--confirmed"),
            ("/admin/reports/report/", "rw-pill--pending"),
        ):
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertContains(response, f'class="rw-pill {pill}"')
                self.assertNotContains(response, "style=\"color:#fff")


class AICheckFilterTests(ReportAdminTestBase):

    def setUp(self):
        super().setUp()
        water = Category.objects.create(slug="waterlogging", name="Waterlogging")
        AIAnalysis.objects.create(report=self.old_pending, status=AIAnalysis.Status.DONE, suggested_category=water)
        AIAnalysis.objects.create(report=self.new_pending, status=AIAnalysis.Status.DONE, suggested_category=self.pothole)

    def listed(self, value):
        response = self.client.get("/admin/reports/report/", {"ai": value})
        return {report.pk for report in response.context["cl"].result_list}

    def test_disagrees(self):
        self.assertEqual(self.listed("disagrees"), {self.old_pending.pk})

    def test_agrees(self):
        self.assertEqual(self.listed("agrees"), {self.new_pending.pk})

    def test_not_checked(self):
        self.assertEqual(self.listed("unchecked"), {self.accepted.pk})

    def test_disagreement_is_flagged_without_inline_styles(self):
        response = self.client.get("/admin/reports/report/")
        self.assertContains(response, 'class="rw-flag"')

    def test_finished_check_without_confidence_still_lists(self):
        AIAnalysis.objects.filter(report=self.new_pending).update(confidence=None)
        self.assertContains(self.client.get("/admin/reports/report/"), "Pothole")


class IncidentPageTests(ReportAdminTestBase):

    def test_sections_read_in_working_order(self):
        response = self.client.get(f"/admin/core/incident/{self.incident.pk}/change/")
        html = response.content.decode().split('id="content-main"', 1)[1]
        headings = ["Where", "Reports", "On the map", "Status changes", "Repairs"]
        positions = [re.search(rf">\s*{heading}\s*<", html).start() for heading in headings]
        self.assertEqual(positions, sorted(positions))
        self.assertEqual(response.context["subtitle"], f"#{self.incident.pk} Farmgate")
