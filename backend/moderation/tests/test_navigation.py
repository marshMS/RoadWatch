from django.contrib import admin
from django.urls import reverse

from moderation.tests.base import ModerationTestCase

# The job-based sections, in the order the sidebar shows them.
# Other apps (e.g. places) may add their own sections; they don't change these three.
JOB_SECTIONS = ["Moderation", "Follow-up", "People"]


class SidebarTests(ModerationTestCase):
    """The sidebar is grouped by the job at hand, not by Django app."""

    def sections(self, url="/admin/"):
        return self.client.get(url).context["available_apps"]

    def section(self, name):
        return next(s for s in self.sections() if s["name"] == name)

    def names(self, section):
        return [item["name"] for item in section["models"]]

    def test_sections_in_order(self):
        shown = [s["name"] for s in self.sections()]
        # the three job sections all exist and keep their order
        self.assertEqual([name for name in shown if name in JOB_SECTIONS], JOB_SECTIONS)
        self.assertEqual(self.names(self.section("Moderation")), ["Dashboard", "Incidents", "AI checks", "Live map"])
        self.assertEqual(self.names(self.section("Follow-up")), ["Status changes", "Repairs"])
        self.assertEqual(self.names(self.section("People")), ["Users"])

    def test_areas_are_in_the_sidebar(self):
        all_names = [name for s in self.sections() for name in self.names(s)]
        self.assertIn("Areas", all_names)

    def test_community_messages_are_in_the_sidebar(self):
        self.assertEqual(self.names(self.section("Community")), ["Messages"])

    def test_every_registered_model_is_reachable(self):
        urls = {item["admin_url"] for section in self.sections() for item in section["models"]}
        for model in admin.site._registry:
            opts = model._meta
            self.assertIn(reverse(f"admin:{opts.app_label}_{opts.model_name}_changelist"), urls)

    def test_marks_the_current_page_only(self):
        def current(url):
            return [item["name"] for s in self.sections(url) for item in s["models"] if item["current"]]

        self.assertEqual(current("/admin/core/incident/"), ["Incidents"])
        self.assertEqual(current("/admin/"), ["Dashboard"])

    def test_add_links_only_where_adding_makes_sense(self):
        add_urls = {item["name"]: item["add_url"] for s in self.sections() for item in s["models"]}
        self.assertIsNone(add_urls["Incidents"])
        self.assertIsNone(add_urls["AI checks"])
        self.assertEqual(add_urls["Repairs"], "/admin/moderation/repairrecord/add/")

    def test_app_pages_still_open(self):
        for url in ("/admin/core/", "/admin/moderation/", "/admin/users/", "/admin/places/"):
            self.assertEqual(self.client.get(url).status_code, 200, url)


class ListDescriptionTests(ModerationTestCase):

    def test_lists_open_with_a_line_on_what_they_are_for(self):
        for url, words in (
            ("/admin/core/incident/", "reject it with a reason"),
            ("/admin/moderation/aianalysis/", "never changes an incident"),
            ("/admin/moderation/statushistory/", "nothing to edit here"),
            ("/admin/moderation/repairrecord/", "Add them from the incident"),
        ):
            with self.subTest(url=url):
                self.assertContains(self.client.get(url), words)