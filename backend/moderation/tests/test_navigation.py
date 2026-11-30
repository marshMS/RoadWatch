from django.contrib import admin
from django.urls import reverse

from moderation.tests.base import ModerationTestCase


class SidebarTests(ModerationTestCase):
    """The sidebar is grouped by the job at hand, not by Django app."""

    def sections(self, url="/admin/"):
        return self.client.get(url).context["available_apps"]

    def names(self, section):
        return [item["name"] for item in section["models"]]

    def test_sections_in_order(self):
        moderation, follow_up, people, community = self.sections()
        self.assertEqual(
            [moderation["name"], follow_up["name"], people["name"], community["name"]],
            ["Moderation", "Follow-up", "People", "Community"],
        )
        self.assertEqual(self.names(moderation), ["Dashboard", "Incidents", "AI checks", "Live map"])
        self.assertEqual(self.names(follow_up), ["Status changes", "Repairs"])
        self.assertEqual(self.names(people), ["Users"])
        self.assertEqual(self.names(community), ["Messages"])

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
        for url in ("/admin/core/", "/admin/moderation/", "/admin/users/"):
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
