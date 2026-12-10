import json
import tempfile
from types import SimpleNamespace
from datetime import date, timedelta
from io import StringIO

from django.core import mail
from django.core.cache import cache
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone
from django.core.files.base import ContentFile
from wagtail import hooks
from wagtail.documents import get_document_model
from wagtail.images import get_image_model
from wagtail.images.tests.utils import get_test_image_file
from wagtail.models import Collection, Site

from .blocks import NewsBodyBlock, ResearchBodyBlock, ResearchProjectBodyBlock
from .serializers import (
    BODY_IMAGE,
    CARD_IMAGE,
    HERO_IMAGE,
    LOGO_IMAGE,
    PANEL_IMAGE,
    PORTRAIT_IMAGE,
    POSTER_IMAGE,
    rendition_url,
    WIDE_IMAGE,
    FocusAreaSerializer,
    PartnerSerializer,
    ProgramSettingsSerializer,
)
from .management.commands.fix_article_dates import CONFIRMED, UNDATED
from .management.commands.seed_article_bank import ARTICLES, PUBLISHED_ON
from .management.commands.seed_cnc_student_training import (
    SLUG as CNC_STUDENT_SLUG,
)
from .models import (
    Course,
    CurriculumYear,
    Facility,
    FacultyMember,
    FacultyWorkItem,
    FaqItem,
    FocusArea,
    FocusAreaDetailItem,
    Inquiry,
    NewsEvent,
    NewsEventGalleryImage,
    Opportunity,
    Partner,
    ProgramSettings,
    ResearchProject,
    WhyChooseEvidence,
    WhyChooseItem,
)
from .photo_titles import gallery_photo_title, is_device_name, name_story_gallery
from .wagtail_hooks import name_story_gallery_photos


class PublicApiTests(TestCase):
    def setUp(self):
        self.site = Site.objects.filter(is_default_site=True).first()
        ProgramSettings.objects.get_or_create(site=self.site)

    def test_health_endpoint(self):
        response = self.client.get(reverse("health"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "ok")

    def test_home_endpoint(self):
        response = self.client.get(reverse("home-data"))
        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertEqual(body["settings"]["program_short_name"], "ME")
        self.assertIn("focus_areas", body)
        self.assertIn("partners", body)
        self.assertIn("opportunities", body)
        self.assertEqual(
            body["settings"]["research_hero_eyebrow"], "Research at ME RUPP"
        )
        self.assertEqual(
            body["settings"]["research_areas_heading"],
            "Investigate our four research areas",
        )

    def test_home_endpoint_exposes_focus_area_research_editorial(self):
        focus = FocusArea.objects.create(
            code="TES",
            title="Thermofluid and Energy System",
            slug="thermofluid-and-energy-system",
            description="Engineer systems that use energy responsibly.",
            research_question="How can energy systems work more efficiently?",
            research_overview="TES research investigates heat, fluids, and energy conversion.",
        )
        FocusAreaDetailItem.objects.create(
            focus_area=focus,
            item_type="theme",
            title="Renewable energy and storage",
        )
        FocusAreaDetailItem.objects.create(
            focus_area=focus,
            item_type="career",
            title="Energy Engineer",
        )

        response = self.client.get(reverse("home-data"))
        self.assertEqual(response.status_code, 200)
        area = response.json()["focus_areas"][0]
        self.assertEqual(
            area["research_question"], "How can energy systems work more efficiently?"
        )
        self.assertEqual(
            area["research_overview"],
            "TES research investigates heat, fluids, and energy conversion.",
        )
        self.assertEqual(
            [theme["title"] for theme in area["research_themes"]],
            ["Renewable energy and storage"],
        )
        self.assertEqual(
            [career["title"] for career in area["career_paths"]], ["Energy Engineer"]
        )

    def test_home_endpoint_only_returns_current_published_opportunities(self):
        partner = Partner.objects.create(
            name="Industry Partner",
            partner_type="industry",
        )
        current = Opportunity.objects.create(
            title="Graduate Mechanical Engineer",
            slug="graduate-mechanical-engineer",
            partner=partner,
            summary="An entry-level engineering opportunity.",
            application_deadline=timezone.localdate() + timedelta(days=14),
            is_published=True,
        )
        Opportunity.objects.create(
            title="Expired Internship",
            slug="expired-internship",
            partner=partner,
            summary="An opportunity whose deadline has passed.",
            application_deadline=timezone.localdate() - timedelta(days=1),
            is_published=True,
        )
        Opportunity.objects.create(
            title="Draft Scholarship",
            slug="draft-scholarship",
            partner=partner,
            summary="An unpublished opportunity.",
            is_published=False,
        )

        response = self.client.get(reverse("home-data"))
        self.assertEqual(response.status_code, 200)
        opportunities = response.json()["opportunities"]
        self.assertEqual([item["slug"] for item in opportunities], [current.slug])
        self.assertIsNone(opportunities[0]["announcement_image"])

    def test_focus_area_detail_endpoint(self):
        focus = FocusArea.objects.create(
            code="DMP",
            title="Design and Manufacturing Process",
            slug="design-and-manufacturing-process",
            description="Turn ideas into manufactured products.",
        )
        year = CurriculumYear.objects.create(
            year=2,
            theme="Core engineering systems",
            credit_count=36,
        )
        course = Course.objects.create(
            curriculum_year=year,
            code="ME 219",
            title="Materials & Manufacturing",
            credits=4,
        )
        course.focus_areas.add(focus)
        facility = Facility.objects.create(
            name="CNC Machine",
            description="Precision manufacturing equipment.",
        )
        facility.focus_areas.add(focus)
        FocusAreaDetailItem.objects.create(
            focus_area=focus,
            item_type="activity",
            title="CNC workshop practice",
            description="Plan and machine a component safely.",
        )
        project = ResearchProject.objects.create(
            title="Automated Cooling",
            slug="automated-cooling",
            summary="A cross-disciplinary cooling and control project.",
        )
        project.focus_areas.add(focus)

        response = self.client.get(
            reverse("focus-area-detail", args=(focus.slug,))
        )
        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertEqual(body["code"], "DMP")
        self.assertEqual(body["courses"][0]["code"], "ME 219")
        self.assertEqual(body["facilities"][0]["name"], "CNC Machine")
        self.assertEqual(
            body["learning_activities"][0]["title"], "CNC workshop practice"
        )
        self.assertEqual(body["research_projects"][0]["focus_areas"][0]["code"], "DMP")

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    def test_faculty_endpoint_exposes_profile_fields_as_lists(self):
        focus = FocusArea.objects.create(
            code="DMP",
            title="Design and Manufacturing Process",
            slug="design-and-manufacturing-process",
            description="Focus area.",
        )
        member = FacultyMember.objects.create(
            name="Sok Dara",
            credentials="Ph.D.",
            role="Head of Mechanical Engineering",
            bio="Teaches design and manufacturing.",
            email="sok.dara@example.org",
            phone="+855 12 000 000",
            office="Engineering Building, Room 204",
            research_interests="Additive manufacturing\n\nPrecision machining\n",
            education="Ph.D. Mechanical Engineering, 2016\nM.Eng. Manufacturing, 2011",
            courses_taught="Manufacturing Processes",
            publications="Dara, S. (2023) A paper title. Journal 10:1-12.",
            profile_url="https://scholar.example.org/dara",
        )
        member.focus_areas.add(focus)

        response = self.client.get("/api/v1/faculty/")
        self.assertEqual(response.status_code, 200)
        body = response.json()["results"][0]

        self.assertEqual(body["slug"], "sok-dara")
        self.assertEqual(body["credentials"], "Ph.D.")
        self.assertEqual(body["office"], "Engineering Building, Room 204")
        self.assertEqual(body["phone"], "+855 12 000 000")
        self.assertEqual(body["profile_url"], "https://scholar.example.org/dara")
        # Blank lines and stray whitespace must not become empty list entries.
        self.assertEqual(
            body["research_interests"],
            ["Additive manufacturing", "Precision machining"],
        )
        self.assertEqual(len(body["education"]), 2)
        self.assertEqual(body["courses_taught"], ["Manufacturing Processes"])
        self.assertEqual(len(body["publications"]), 1)
        self.assertEqual(body["focus_areas"][0]["code"], "DMP")

    def test_faculty_profile_lists_default_to_empty(self):
        FacultyMember.objects.create(name="Chan Sophea", role="Lecturer")
        response = self.client.get("/api/v1/faculty/")
        body = response.json()["results"][0]
        for field in (
            "research_interests",
            "education",
            "courses_taught",
            "publications",
        ):
            self.assertEqual(body[field], [], field)

    def test_inquiry_submission(self):
        response = self.client.post(
            reverse("inquiry-create"),
            data={
                "inquiry_type": "admission",
                "name": "Prospective Student",
                "email": "student@example.com",
                "subject": "Admission information",
                "message": "Please share the application requirements.",
                "website": "",
            },
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Inquiry.objects.count(), 1)
        self.assertEqual(len(mail.outbox), 1)

    def test_honeypot_rejects_spam(self):
        response = self.client.post(
            reverse("inquiry-create"),
            data={
                "name": "Spam",
                "email": "spam@example.com",
                "subject": "Spam",
                "message": "Spam message",
                "website": "https://spam.example.com",
            },
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(Inquiry.objects.count(), 0)


class FacultyWorkItemTests(TestCase):
    """Selected work cards are authored per member and exposed in order."""

    def test_work_items_are_serialized_in_sort_order(self):
        member = FacultyMember.objects.create(
            name="Sok Dara",
            role="Lecturer",
        )
        FacultyWorkItem.objects.create(
            member=member,
            sort_order=2,
            badge="Mentorship",
            title="Supervising final-year capstone teams",
            meta="Teaching · Supervision",
            summary="Guiding student teams through the capstone process.",
            link_url="/curriculum",
            link_label="See the curriculum",
        )
        FacultyWorkItem.objects.create(
            member=member,
            sort_order=1,
            badge="Research project",
            title="Automated cooling",
            link_url="https://example.org/project",
        )

        response = self.client.get(reverse("faculty-list"))
        self.assertEqual(response.status_code, 200)
        items = response.json()["results"][0]["work_items"]
        self.assertEqual(
            [item["title"] for item in items],
            ["Automated cooling", "Supervising final-year capstone teams"],
        )
        self.assertEqual(items[1]["badge"], "Mentorship")
        self.assertEqual(items[1]["link_label"], "See the curriculum")

    def test_member_without_work_items_returns_an_empty_list(self):
        FacultyMember.objects.create(name="Chan Sopheak", role="Lecturer")

        response = self.client.get(reverse("faculty-list"))
        self.assertEqual(response.json()["results"][0]["work_items"], [])


class StoryBodyTests(TestCase):
    """Story bodies are sent as typed blocks, not one slab of HTML."""

    def setUp(self):
        cache.clear()

    def test_body_blocks_are_serialized_by_type(self):
        NewsEvent.objects.create(
            content_type="news",
            category="Projects & Community",
            title="From site assessment to long-term support",
            slug="site-assessment-to-long-term-support",
            excerpt="Working with a farm to install an automated system.",
            body=json.dumps(
                [
                    {"type": "heading", "value": "What we built"},
                    {"type": "paragraph", "value": "<p>An automated system.</p>"},
                    {
                        "type": "quote",
                        "value": {
                            "text": "The students handled the commissioning.",
                            "attribution": "Site supervisor",
                        },
                    },
                    {
                        "type": "video",
                        "value": {
                            "url": "https://www.youtube.com/watch?v=abc123",
                            "caption": "Commissioning day",
                        },
                    },
                ]
            ),
        )

        response = self.client.get(reverse("news-list"))
        self.assertEqual(response.status_code, 200)
        story = response.json()["results"][0]
        self.assertEqual(story["category"], "Projects & Community")

        blocks = story["body"]
        self.assertEqual(
            [block["type"] for block in blocks],
            ["heading", "paragraph", "quote", "video"],
        )
        self.assertEqual(blocks[0]["value"], "What we built")
        self.assertIn("An automated system.", blocks[1]["value"])
        self.assertEqual(blocks[2]["attribution"], "Site supervisor")
        self.assertEqual(blocks[3]["caption"], "Commissioning day")

    def test_card_and_lead_images_are_sized_renditions(self):
        """Cards must not be served the full-size original.

        Uploads and renditions go to a temporary directory so the suite does
        not leave test images behind in the project's media folder.
        """
        with tempfile.TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                image = get_image_model().objects.create(
                    title="Laboratory",
                    file=get_test_image_file(size=(3000, 2000)),
                )
                NewsEvent.objects.create(
                    content_type="news",
                    title="A story with a photograph",
                    slug="story-with-a-photograph",
                    excerpt="It has a picture.",
                    image=image,
                )

                story = self.client.get(reverse("news-list")).json()["results"][0]
                self.assertNotIn("original_images", story["image"])
                self.assertNotIn("original_images", story["image_wide"])
                self.assertNotEqual(story["image"], story["image_wide"])

                card = image.get_rendition("fill-900x563")
                self.assertEqual((card.width, card.height), (900, 563))
                self.assertEqual(image.get_rendition("width-2400").width, 2400)

    def test_media_gallery_and_card_media(self):
        """Galleries carry images and videos; cards get stills from the story."""
        with tempfile.TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                Image = get_image_model()
                lead = Image.objects.create(
                    title="Lead", file=get_test_image_file(size=(2000, 1400))
                )
                shot = Image.objects.create(
                    title="Day one", file=get_test_image_file(size=(2000, 1400))
                )
                NewsEvent.objects.create(
                    content_type="news",
                    title="A three day activity",
                    slug="a-three-day-activity",
                    excerpt="It ran over several days.",
                    image=lead,
                    body=json.dumps(
                        [
                            {
                                "type": "media_gallery",
                                "value": {
                                    "heading": "Day one",
                                    "caption": "The whole set.",
                                    "items": [
                                        {
                                            "type": "image",
                                            "value": {
                                                "image": shot.pk,
                                                "caption": "Setting up",
                                                "alt_text": "Students setting up",
                                            },
                                        },
                                        {
                                            "type": "video",
                                            "value": {
                                                "url": "https://youtu.be/abc123",
                                                "caption": "Time lapse",
                                            },
                                        },
                                    ],
                                },
                            }
                        ]
                    ),
                )

                story = self.client.get(reverse("news-list")).json()["results"][0]

                gallery = story["body"][0]
                self.assertEqual(gallery["type"], "media_gallery")
                self.assertEqual(gallery["heading"], "Day one")
                self.assertEqual(
                    [item["kind"] for item in gallery["items"]], ["image", "video"]
                )
                self.assertIsNotNone(gallery["items"][0]["thumb"])
                self.assertEqual(gallery["items"][1]["url"], "https://youtu.be/abc123")

                # The card slideshow picks up the lead plus the gallery still.
                self.assertEqual(len(story["card_media"]), 2)
                self.assertTrue(story["has_video"])

    def test_story_without_video_is_not_flagged(self):
        NewsEvent.objects.create(
            content_type="news",
            title="A story with no video",
            slug="a-story-with-no-video",
            excerpt="Text only.",
        )
        story = self.client.get(reverse("news-list")).json()["results"][0]
        self.assertFalse(story["has_video"])
        self.assertEqual(story["card_media"], [])

    def test_gallery_without_images_is_dropped(self):
        NewsEvent.objects.create(
            content_type="news",
            title="A story with an unfilled image row",
            slug="story-with-unfilled-image-row",
            excerpt="The author added the block but chose no pictures.",
            body=json.dumps(
                [
                    {"type": "gallery", "value": {"images": [], "caption": "Row"}},
                    {"type": "heading", "value": "Still here"},
                ]
            ),
        )

        response = self.client.get(reverse("news-list"))
        blocks = response.json()["results"][0]["body"]
        self.assertEqual([block["type"] for block in blocks], ["heading"])

    def test_empty_body_serializes_as_an_empty_list(self):
        NewsEvent.objects.create(
            content_type="event",
            title="Laboratory open house",
            slug="laboratory-open-house",
            excerpt="Tour the laboratories.",
        )

        response = self.client.get(reverse("news-list"))
        self.assertEqual(response.json()["results"][0]["body"], [])


class ResearchBodyTests(TestCase):
    """A research write-up carries structures a news story does not."""

    def test_structured_blocks_are_serialized(self):
        ResearchProject.objects.create(
            title="Metal Recycling",
            slug="metal-recycling",
            summary="Recovering workshop metal for teaching stock.",
            body=json.dumps(
                [
                    {
                        "type": "key_facts",
                        "value": {
                            "heading": "Project facts",
                            "facts": [
                                {"label": "Team", "value": "Four students"},
                                {"label": "Status", "value": "Ongoing"},
                            ],
                        },
                    },
                    {
                        "type": "stats",
                        "value": {
                            "heading": "Results",
                            "stats": [
                                {"value": "42%", "label": "Material recovered"},
                                {"value": "1.8 kW", "label": "Furnace draw"},
                            ],
                        },
                    },
                    {
                        "type": "steps",
                        "value": {
                            "heading": "Method",
                            "steps": [
                                {"title": "Collect", "description": "Sort by alloy."},
                                {"title": "Melt", "description": ""},
                            ],
                        },
                    },
                    {
                        "type": "callout",
                        "value": {"label": "Safety", "text": "Hot metal handling."},
                    },
                    {
                        "type": "references",
                        "value": {
                            "heading": "Publications",
                            "entries": [
                                {
                                    "citation": "Dara, S. (2026) Recovery rates.",
                                    "url": "https://example.org/paper",
                                }
                            ],
                        },
                    },
                ]
            ),
        )

        response = self.client.get(reverse("research-list"))
        self.assertEqual(response.status_code, 200)
        blocks = response.json()["results"][0]["body"]

        self.assertEqual(
            [block["type"] for block in blocks],
            ["key_facts", "stats", "steps", "callout", "references"],
        )
        self.assertEqual(blocks[0]["facts"][1], {"label": "Status", "value": "Ongoing"})
        self.assertEqual(blocks[1]["stats"][0]["value"], "42%")
        self.assertEqual(blocks[2]["steps"][1]["description"], "")
        self.assertEqual(blocks[3]["value"], "Hot metal handling.")
        self.assertEqual(blocks[4]["entries"][0]["url"], "https://example.org/paper")

    def test_table_block_reports_its_header_flags(self):
        ResearchProject.objects.create(
            title="Load Monitoring",
            slug="load-monitoring",
            summary="Appliance-level energy use.",
            body=json.dumps(
                [
                    {
                        "type": "table",
                        "value": {
                            "heading": "Test conditions",
                            "caption": "Measured at 25C.",
                            "table": {
                                "first_row_is_table_header": True,
                                "first_col_is_header": False,
                                "data": [
                                    {"data": ["Load", "Power"]},
                                    {"data": ["Kettle", "2.0 kW"]},
                                ],
                            },
                        },
                    }
                ]
            ),
        )

        block = self.client.get(reverse("research-list")).json()["results"][0]["body"][0]
        self.assertEqual(block["type"], "table")
        self.assertTrue(block["first_row_is_header"])
        self.assertFalse(block["first_col_is_header"])
        self.assertEqual(block["rows"], [["Load", "Power"], ["Kettle", "2.0 kW"]])
        self.assertEqual(block["caption"], "Measured at 25C.")

    def test_platform_marker_is_serialized_where_it_sits(self):
        """The screens belong to the frontend; the API reports only their place."""
        ResearchProject.objects.create(
            title="Automated Cooling & Spraying System",
            slug="automated-cooling-spraying-system",
            summary="Misting and cooling for farms.",
            body=json.dumps(
                [
                    {"type": "heading", "value": "The software"},
                    {"type": "platform", "value": None},
                    {"type": "heading", "value": "In the field"},
                ]
            ),
        )

        blocks = self.client.get(reverse("research-list")).json()["results"][0]["body"]
        self.assertEqual(
            [block["type"] for block in blocks], ["heading", "platform", "heading"]
        )
        self.assertEqual(blocks[1], {"type": "platform"})

    def test_only_project_write_ups_offer_the_platform_marker(self):
        """Machine pages share the research blocks but have no software side."""
        self.assertIn("platform", ResearchProjectBodyBlock().child_blocks)
        self.assertNotIn("platform", ResearchBodyBlock().child_blocks)
        self.assertNotIn("platform", NewsBodyBlock().child_blocks)

    def test_empty_research_body_serializes_as_an_empty_list(self):
        ResearchProject.objects.create(
            title="Composite Particle Board",
            slug="composite-particle-board",
            summary="Residue as an engineered material.",
        )
        story = self.client.get(reverse("research-list")).json()["results"][0]
        self.assertEqual(story["body"], [])

    def test_structured_blocks_without_content_are_dropped(self):
        ResearchProject.objects.create(
            title="Draft Project",
            slug="draft-project",
            summary="Blocks added but not filled in.",
            body=json.dumps(
                [
                    {"type": "stats", "value": {"heading": "Results", "stats": []}},
                    {"type": "heading", "value": "Still here"},
                ]
            ),
        )
        blocks = self.client.get(reverse("research-list")).json()["results"][0]["body"]
        self.assertEqual([block["type"] for block in blocks], ["heading"])


class MediaAndDateRangeTests(TestCase):
    """Uploaded video, collection galleries, and multi-day events."""

    def setUp(self):
        cache.clear()

    def test_video_block_exposes_an_uploaded_file(self):
        with tempfile.TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                document = get_document_model().objects.create(
                    title="Site walkthrough",
                    file=ContentFile(b"not really a video", name="walkthrough.mp4"),
                )
                NewsEvent.objects.create(
                    content_type="news",
                    title="A story with an uploaded clip",
                    slug="story-with-uploaded-clip",
                    excerpt="Short clip hosted here.",
                    body=json.dumps(
                        [
                            {
                                "type": "video",
                                "value": {
                                    "url": "",
                                    "video_file": document.pk,
                                    "caption": "Walkthrough",
                                },
                            }
                        ]
                    ),
                )

                block = self.client.get(reverse("news-list")).json()["results"][0][
                    "body"
                ][0]
                self.assertEqual(block["type"], "video")
                self.assertEqual(block["url"], "")
                self.assertIn("walkthrough", block["file_url"])

    def test_video_block_with_neither_link_nor_file_is_dropped(self):
        NewsEvent.objects.create(
            content_type="news",
            title="A story with an empty video block",
            slug="story-with-empty-video",
            excerpt="Author added the block but filled nothing in.",
            body=json.dumps(
                [
                    {"type": "video", "value": {"url": "", "caption": ""}},
                    {"type": "heading", "value": "Still here"},
                ]
            ),
        )
        blocks = self.client.get(reverse("news-list")).json()["results"][0]["body"]
        self.assertEqual([block["type"] for block in blocks], ["heading"])

    def test_collection_gallery_returns_every_image_in_the_collection(self):
        with tempfile.TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                collection = Collection.get_first_root_node().add_child(
                    name="Learning Express 2026"
                )
                Image = get_image_model()
                for index in range(3):
                    Image.objects.create(
                        title=f"Day {index + 1}",
                        collection=collection,
                        file=get_test_image_file(size=(900, 600)),
                    )
                # An image outside the collection must not appear.
                Image.objects.create(
                    title="Unrelated", file=get_test_image_file(size=(900, 600))
                )

                NewsEvent.objects.create(
                    content_type="news",
                    title="A three day activity",
                    slug="a-three-day-activity",
                    excerpt="Photographs uploaded in one go.",
                    body=json.dumps(
                        [
                            {
                                "type": "collection_gallery",
                                "value": {
                                    "heading": "Every day",
                                    "collection": str(collection.pk),
                                    "caption": "Uploaded as a set.",
                                },
                            }
                        ]
                    ),
                )

                block = self.client.get(reverse("news-list")).json()["results"][0][
                    "body"
                ][0]
                # Serialized as a media_gallery so the frontend needs no second
                # renderer.
                self.assertEqual(block["type"], "media_gallery")
                self.assertEqual(block["heading"], "Every day")
                self.assertEqual(len(block["items"]), 3)
                self.assertEqual(
                    [item["alt_text"] for item in block["items"]],
                    ["Day 1", "Day 2", "Day 3"],
                )

    def test_story_gallery_is_serialized_in_order(self):
        """Images picked in one pass keep the order they were arranged in."""
        with tempfile.TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                story = NewsEvent.objects.create(
                    content_type="news",
                    title="A story with a gallery",
                    slug="story-with-a-gallery",
                    excerpt="Photographs chosen in one pass.",
                )
                Image = get_image_model()
                for index in range(3):
                    NewsEventGalleryImage.objects.create(
                        story=story,
                        sort_order=index,
                        caption=f"Frame {index + 1}",
                        image=Image.objects.create(
                            title=f"Shot {index + 1}",
                            file=get_test_image_file(size=(1200, 800)),
                        ),
                    )

                payload = self.client.get(reverse("news-list")).json()["results"][0]
                gallery = payload["gallery"]
                self.assertEqual(len(gallery), 3)
                self.assertEqual(
                    [item["caption"] for item in gallery],
                    ["Frame 1", "Frame 2", "Frame 3"],
                )
                self.assertTrue(all(item["kind"] == "image" for item in gallery))
                self.assertNotIn("original_images", gallery[0]["thumb"])
                # The gallery also feeds the card slideshow.
                self.assertEqual(len(payload["card_media"]), 3)

    def test_body_can_position_the_story_gallery(self):
        """The placeholder renders the panel's images at that point."""
        with tempfile.TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                story = NewsEvent.objects.create(
                    content_type="news",
                    title="A story that places its gallery",
                    slug="story-that-places-its-gallery",
                    excerpt="Gallery sits mid-article.",
                    body=json.dumps(
                        [
                            {"type": "heading", "value": "Before"},
                            {
                                "type": "story_gallery",
                                "value": {"heading": "Day one", "caption": "Set."},
                            },
                            {"type": "heading", "value": "After"},
                        ]
                    ),
                )
                Image = get_image_model()
                for index in range(2):
                    NewsEventGalleryImage.objects.create(
                        story=story,
                        sort_order=index,
                        image=Image.objects.create(
                            title=f"Shot {index + 1}",
                            file=get_test_image_file(size=(900, 600)),
                        ),
                    )

                payload = self.client.get(reverse("news-list")).json()["results"][0]
                blocks = payload["body"]
                self.assertEqual(
                    [block["type"] for block in blocks],
                    ["heading", "media_gallery", "heading"],
                )
                self.assertEqual(blocks[1]["heading"], "Day one")
                self.assertEqual(len(blocks[1]["items"]), 2)
                # The page must not also render it at the end.
                self.assertTrue(payload["gallery_in_body"])
                self.assertEqual(len(payload["gallery"]), 2)

    def test_placeholder_without_gallery_images_is_dropped(self):
        NewsEvent.objects.create(
            content_type="news",
            title="A story with an unfilled gallery placeholder",
            slug="story-unfilled-gallery-placeholder",
            excerpt="Block added but no images chosen.",
            body=json.dumps(
                [
                    {"type": "story_gallery", "value": {"heading": "Gallery"}},
                    {"type": "heading", "value": "Still here"},
                ]
            ),
        )
        payload = self.client.get(reverse("news-list")).json()["results"][0]
        self.assertEqual([b["type"] for b in payload["body"]], ["heading"])
        # Nothing to place and nothing to append.
        self.assertTrue(payload["gallery_in_body"])
        self.assertEqual(payload["gallery"], [])

    def test_story_without_the_placeholder_reports_gallery_outside_body(self):
        NewsEvent.objects.create(
            content_type="news",
            title="A story with a trailing gallery",
            slug="story-with-trailing-gallery",
            excerpt="Gallery renders after the body.",
            body=json.dumps([{"type": "heading", "value": "Only text"}]),
        )
        payload = self.client.get(reverse("news-list")).json()["results"][0]
        self.assertFalse(payload["gallery_in_body"])

    def test_story_without_a_gallery_returns_an_empty_list(self):
        NewsEvent.objects.create(
            content_type="news",
            title="A story with no gallery",
            slug="story-with-no-gallery",
            excerpt="Text only.",
        )
        payload = self.client.get(reverse("news-list")).json()["results"][0]
        self.assertEqual(payload["gallery"], [])

    def test_event_end_date_is_exposed(self):
        start = timezone.now() + timedelta(days=10)
        NewsEvent.objects.create(
            content_type="event",
            title="Learning Express",
            slug="learning-express",
            excerpt="Runs over three days.",
            event_date=start,
            event_end_date=start + timedelta(days=2),
        )
        story = self.client.get(reverse("news-list")).json()["results"][0]
        self.assertIsNotNone(story["event_end_date"])
        self.assertGreater(story["event_end_date"], story["event_date"])

    def test_single_day_event_has_no_end_date(self):
        NewsEvent.objects.create(
            content_type="event",
            title="Open house",
            slug="open-house-single",
            excerpt="One day only.",
            event_date=timezone.now() + timedelta(days=5),
        )
        story = self.client.get(reverse("news-list")).json()["results"][0]
        self.assertIsNone(story["event_end_date"])


class SeedNewsEventsTests(TestCase):
    """The homepage news and events bands are fed by seeded starter entries."""

    def run_seed(self):
        """The targeted command, which is what the deployed backend can run."""
        call_command("seed_news_events", verbosity=0)

    def test_seed_creates_starter_news_and_events(self):
        self.run_seed()

        news = NewsEvent.objects.filter(content_type="news")
        events = NewsEvent.objects.filter(content_type="event")
        self.assertEqual(news.count(), 3)
        self.assertEqual(events.count(), 3)

        # Every seeded event must still be ahead of the seed run, otherwise the
        # homepage would open with a band of events that have already happened.
        now = timezone.now()
        for event in events:
            self.assertIsNotNone(event.event_date)
            self.assertGreater(event.event_date, now)

    def test_reseeding_keeps_author_edits(self):
        self.run_seed()

        entry = NewsEvent.objects.filter(content_type="news").first()
        entry.title = "Rewritten by an author in Wagtail"
        entry.save()

        self.run_seed()

        entry.refresh_from_db()
        self.assertEqual(entry.title, "Rewritten by an author in Wagtail")
        self.assertEqual(NewsEvent.objects.filter(content_type="news").count(), 3)


class SeedArticleBankTests(TestCase):
    """The drafted article bank, seeded without disturbing published work."""

    def run_seed(self):
        call_command("seed_article_bank", verbosity=0)

    def test_seed_creates_every_bank_article(self):
        self.run_seed()

        self.assertEqual(NewsEvent.objects.count(), len(ARTICLES))
        for entry in NewsEvent.objects.all():
            self.assertTrue(entry.excerpt)
            self.assertTrue(entry.category)
            self.assertEqual(len(entry.body), 3)

    def test_only_dated_articles_are_published(self):
        """An undated article cannot be placed among real ones.

        The site orders its feeds by published_at and shows only the newest
        few, so publishing an article whose activity date is unknown means
        guessing where it belongs -- and guessing wrongly once pushed the
        program's own recent news off the homepage entirely.
        """
        self.run_seed()

        for entry in NewsEvent.objects.all():
            self.assertEqual(
                entry.is_published,
                entry.slug in PUBLISHED_ON,
                f"{entry.slug} published={entry.is_published} "
                f"but dated={entry.slug in PUBLISHED_ON}",
            )

    def test_an_undated_article_never_claims_to_be_the_newest(self):
        """The run time is what buried the real articles. No live article may
        carry it."""
        self.run_seed()

        newest_dated = max(PUBLISHED_ON.values())
        for entry in NewsEvent.objects.filter(is_published=True):
            self.assertLessEqual(
                entry.published_at.date(),
                newest_dated,
                f"{entry.slug} is live with a date later than any the source "
                "document states",
            )

    def test_a_held_article_keeps_its_body_for_later(self):
        """Held back, not discarded: the text is written and waits in Wagtail
        for its date."""
        self.run_seed()

        held = NewsEvent.objects.filter(is_published=False)
        self.assertTrue(held.exists())
        for entry in held:
            self.assertEqual(len(entry.body), 3)
            self.assertTrue(entry.excerpt)

    def test_unapproved_personal_names_stay_out_of_the_body(self):
        """The document asks for these two names to be approved first, and a
        name published without consent cannot be taken back."""
        self.run_seed()

        for entry in NewsEvent.objects.all():
            self.assertNotIn("Liv Yi", str(entry.body))
            self.assertNotIn("Meas Sreypich", str(entry.body))

    def test_editorial_notes_never_reach_the_article_body(self):
        """`Suggested media` and `Publication check` are instructions to the
        author, not copy: they must not be published."""
        self.run_seed()

        for entry in NewsEvent.objects.all():
            body = str(entry.body)
            for phrase in ("Publication check", "Suggested media", "Card description"):
                self.assertNotIn(phrase, body, msg=f"{phrase} leaked into {entry.slug}")

    def test_existing_articles_are_left_untouched(self):
        """The four already on the site must survive a run unchanged."""
        live = NewsEvent.objects.create(
            sort_order=0,
            title="ME Lab Open House 2026",
            slug="staff-training-on-cnc-milling-machine",
            excerpt="Already written by an author.",
            body=[],
        )

        self.run_seed()

        live.refresh_from_db()
        self.assertEqual(live.title, "ME Lab Open House 2026")
        self.assertEqual(live.excerpt, "Already written by an author.")
        self.assertEqual(NewsEvent.objects.count(), len(ARTICLES))

    def test_reseeding_keeps_author_edits(self):
        self.run_seed()

        entry = NewsEvent.objects.get(slug="tuesday-weekly-seminar-technical-exchange")
        entry.title = "Rewritten in Wagtail"
        entry.save()

        self.run_seed()

        entry.refresh_from_db()
        self.assertEqual(entry.title, "Rewritten in Wagtail")
        self.assertEqual(NewsEvent.objects.count(), len(ARTICLES))


class SeedCompositeBoardProjectTests(TestCase):
    """The worked example, and the rename it has to survive.

    The project existed under a sugarcane slug before the study widened, so
    the command has to carry that record across rather than leave it stranded
    or create a second one beside it.
    """

    def run_seed(self):
        call_command("seed_composite_board_project", verbosity=0)

    def test_an_existing_sugarcane_project_is_renamed_not_duplicated(self):
        project = ResearchProject.objects.create(
            title="Sugarcane Particle Board",
            slug="sugarcane-particle-board",
            summary="Residue as an engineered material.",
        )

        self.run_seed()

        project.refresh_from_db()
        self.assertEqual(ResearchProject.objects.count(), 1)
        self.assertEqual(project.slug, "composite-particle-board")
        self.assertEqual(project.title, "Composite Particle Board")

    def test_seeding_twice_does_not_create_a_second_project(self):
        ResearchProject.objects.create(
            title="Sugarcane Particle Board",
            slug="sugarcane-particle-board",
            summary="Residue as an engineered material.",
        )

        self.run_seed()
        self.run_seed()

        self.assertEqual(ResearchProject.objects.count(), 1)

    def test_the_body_names_all_three_feedstocks(self):
        ResearchProject.objects.create(
            title="Composite Particle Board",
            slug="composite-particle-board",
            summary="Placeholder.",
        )

        self.run_seed()

        body = str(ResearchProject.objects.get(slug="composite-particle-board").body)
        for material in ("bagasse", "Coconut shell", "waste plastics"):
            self.assertIn(material, body)

    def test_no_performance_figure_is_claimed(self):
        """Nothing has been measured yet, so the page must not read as though
        a feedstock has already won."""
        ResearchProject.objects.create(
            title="Composite Particle Board",
            slug="composite-particle-board",
            summary="Placeholder.",
        )

        self.run_seed()

        project = ResearchProject.objects.get(slug="composite-particle-board")
        self.assertNotIn("stats", [block.block_type for block in project.body])
        self.assertIn("No performance figures are published", str(project.body))

    def test_an_empty_gallery_is_dropped_rather_than_published_blank(self):
        ResearchProject.objects.create(
            title="Composite Particle Board",
            slug="composite-particle-board",
            summary="Placeholder.",
        )

        self.run_seed()

        project = ResearchProject.objects.get(slug="composite-particle-board")
        self.assertNotIn(
            "media_gallery", [block.block_type for block in project.body]
        )

    def test_a_missing_project_is_reported_not_invented(self):
        self.run_seed()

        self.assertEqual(ResearchProject.objects.count(), 0)


class FixArticleDatesTests(TestCase):
    """Repairing the dates the first seeding run got wrong.

    The command runs against live data, so what it must not touch matters as
    much as what it corrects.
    """

    def setUp(self):
        call_command("seed_article_bank", verbosity=0)
        # Recreate the defect: undated articles live, stamped with the run time.
        NewsEvent.objects.filter(slug__in=UNDATED).update(
            is_published=True, published_at=timezone.now()
        )

    def test_an_authored_article_is_never_touched(self):
        """The one property that matters on production data."""
        authored = NewsEvent.objects.create(
            title="ME Team Leads the First Learning Express Program",
            slug="learning-express-2026",
            excerpt="Written by an author.",
            published_at=timezone.now() - timedelta(days=23),
            is_published=True,
        )
        before = (authored.title, authored.published_at, authored.is_published)

        call_command("fix_article_dates", verbosity=0)

        authored.refresh_from_db()
        self.assertEqual(
            (authored.title, authored.published_at, authored.is_published), before
        )

    def test_undated_articles_are_held_and_dated_ones_published(self):
        call_command("fix_article_dates", verbosity=0)

        for slug in UNDATED:
            self.assertFalse(
                NewsEvent.objects.get(slug=slug).is_published,
                f"{slug} should be held until it has a date",
            )
        for slug in CONFIRMED:
            entry = NewsEvent.objects.get(slug=slug)
            self.assertTrue(entry.is_published)
            self.assertEqual(entry.published_at.date(), CONFIRMED[slug])

    def test_no_live_article_still_carries_the_run_time(self):
        """The actual bug: an article claiming to be today's news."""
        call_command("fix_article_dates", verbosity=0)

        today = timezone.now().date()
        for entry in NewsEvent.objects.filter(is_published=True):
            self.assertNotEqual(
                entry.published_at.date(),
                today,
                f"{entry.slug} still claims to have been published today",
            )

    def test_running_twice_changes_nothing_further(self):
        call_command("fix_article_dates", verbosity=0)
        snapshot = {
            e.slug: (e.published_at, e.is_published) for e in NewsEvent.objects.all()
        }

        call_command("fix_article_dates", verbosity=0)

        self.assertEqual(
            {e.slug: (e.published_at, e.is_published) for e in NewsEvent.objects.all()},
            snapshot,
        )


class NewsEventPeriodTests(TestCase):
    """A span in words, for work that ran over months rather than on a day.

    published_at orders the feeds and has to stay a single timestamp, so an
    article covering a year of work had nowhere to say so and had to pick one
    date. `period` is that missing line.
    """

    def test_the_period_reaches_the_api(self):
        NewsEvent.objects.create(
            title="Supporting FairFarms in Kampot",
            slug="fairfarms-long-term-support",
            excerpt="Two years of work.",
            period="March 2024 - June 2025",
        )

        story = self.client.get(reverse("news-list")).json()["results"][0]
        self.assertEqual(story["period"], "March 2024 - June 2025")

    def test_a_single_day_article_leaves_it_empty(self):
        """Most articles happened on a day. They must not be made to carry an
        empty span, so the field stays blank and the date is used instead."""
        NewsEvent.objects.create(
            title="Battambang High School Visit",
            slug="battambang-visit",
            excerpt="One afternoon.",
        )

        story = self.client.get(reverse("news-list")).json()["results"][0]
        self.assertEqual(story["period"], "")

    def test_the_period_does_not_disturb_ordering(self):
        """It is a label, not a sort key: the feeds still order by published_at,
        so setting a period cannot move an article up the page."""
        early = NewsEvent.objects.create(
            title="Earlier",
            slug="earlier",
            excerpt="x",
            published_at=timezone.now() - timedelta(days=30),
            period="2020 - 2026",
        )
        late = NewsEvent.objects.create(
            title="Later",
            slug="later",
            excerpt="x",
            published_at=timezone.now() - timedelta(days=1),
        )

        slugs = [
            item["slug"]
            for item in self.client.get(reverse("news-list")).json()["results"]
        ]
        self.assertEqual(slugs.index(late.slug), 0)
        self.assertLess(slugs.index(late.slug), slugs.index(early.slug))


class ImagesAreServedResizedTests(TestCase):
    """No public image may be served at its uploaded size.

    The landing page once shipped 12 MB of pictures, nearly 7 MB of it
    originals the CMS handed over untouched: a 1.7 MB hero, four focus cards
    approaching a megabyte each. Wagtail will resize on request, and the
    specs to do it were already defined -- these fields simply were not
    wired to them.
    """

    def setUp(self):
        self.image = get_image_model().objects.create(
            title="Test", file=get_test_image_file()
        )

    def assert_resized(self, url, field):
        self.assertIsNotNone(url, f"{field} returned nothing")
        self.assertNotIn(
            "original_images", url, f"{field} is still served at its full size"
        )

    def test_the_hero_is_resized(self):
        # ProgramSettings is a per-site setting, so it needs the site Wagtail
        # creates in its own migrations.
        settings_obj = ProgramSettings.objects.create(
            site=Site.objects.first(), hero_image=self.image
        )
        data = ProgramSettingsSerializer(settings_obj).data
        self.assert_resized(data["hero_image"], "hero_image")

    def test_focus_area_images_are_resized(self):
        area = FocusArea.objects.create(
            code="DMP", title="Design", slug="design", image=self.image
        )
        self.assert_resized(FocusAreaSerializer(area).data["image"], "focus image")

    def test_partner_logos_are_resized_but_never_cropped(self):
        partner = Partner.objects.create(name="ACME", logo=self.image)
        self.assert_resized(PartnerSerializer(partner).data["logo"], "partner logo")
        # A cropped logo loses an edge, so the logo spec must fit rather than fill.
        self.assertTrue(LOGO_IMAGE.startswith("max-"), LOGO_IMAGE)

    def test_every_spec_asks_for_webp(self):
        """The format change is most of the saving; a spec that forgets it
        keeps a photograph in PNG."""
        for name, spec in [
            ("CARD_IMAGE", CARD_IMAGE),
            ("WIDE_IMAGE", WIDE_IMAGE),
            ("BODY_IMAGE", BODY_IMAGE),
            ("HERO_IMAGE", HERO_IMAGE),
            ("PANEL_IMAGE", PANEL_IMAGE),
            ("POSTER_IMAGE", POSTER_IMAGE),
            ("PORTRAIT_IMAGE", PORTRAIT_IMAGE),
            ("LOGO_IMAGE", LOGO_IMAGE),
        ]:
            self.assertIn("format-webp", spec, f"{name} does not ask for WebP")

    def test_a_rendition_failure_falls_back_rather_than_breaking(self):
        """A bad upload should degrade to a large image, not a missing one.

        Wagtail measures an image as it is saved, so a file this broken cannot
        be created through the ORM at all -- the contract is tested directly
        instead: when resizing raises, the original's URL is returned rather
        than the exception reaching the endpoint. Willow raises
        UnrecognisedImageFormatError, which subclasses IOError and so is
        already covered by the OSError arm.
        """

        class Unresizable:
            file = SimpleNamespace(url="/media/original_images/broken.png")

            def get_rendition(self, spec):
                raise OSError("cannot identify image file")

        self.assertEqual(
            rendition_url(Unresizable(), PANEL_IMAGE),
            "/media/original_images/broken.png",
        )


class FaqTests(TestCase):
    """An unanswered question must never reach the site.

    The questions are seeded ahead of their answers, so the published tick
    alone cannot be the gate: a half-finished entry would otherwise appear as a
    question the program declines to answer.
    """

    def test_an_answered_published_question_is_served(self):
        FaqItem.objects.create(
            category="admissions",
            question="How long is the program?",
            answer="<p>Four years.</p>",
            is_published=True,
        )
        results = self.client.get(reverse("faq-list")).json()["results"]
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["question"], "How long is the program?")
        self.assertEqual(results[0]["category_label"], "Admissions")

    def test_a_published_question_with_no_answer_is_withheld(self):
        FaqItem.objects.create(
            category="support",
            question="How much does it cost?",
            answer="",
            is_published=True,
        )
        self.assertEqual(self.client.get(reverse("faq-list")).json()["count"], 0)

    def test_an_answered_but_unpublished_question_is_withheld(self):
        FaqItem.objects.create(
            category="careers",
            question="What jobs do graduates take?",
            answer="<p>Drafted, not approved.</p>",
            is_published=False,
        )
        self.assertEqual(self.client.get(reverse("faq-list")).json()["count"], 0)

    def test_seeding_files_questions_without_answering_them(self):
        call_command("seed_faq_questions", verbosity=0)

        self.assertTrue(FaqItem.objects.exists())
        for item in FaqItem.objects.all():
            self.assertEqual(item.answer, "")
            self.assertFalse(item.is_published)
        # None of them are on the site, which is the whole point.
        self.assertEqual(self.client.get(reverse("faq-list")).json()["count"], 0)

    def test_reseeding_never_overwrites_an_answer(self):
        call_command("seed_faq_questions", verbosity=0)
        answered = FaqItem.objects.first()
        answered.answer = "<p>Written by an author.</p>"
        answered.is_published = True
        answered.save()
        before = FaqItem.objects.count()

        call_command("seed_faq_questions", verbosity=0)

        answered.refresh_from_db()
        self.assertEqual(answered.answer, "<p>Written by an author.</p>")
        self.assertTrue(answered.is_published)
        self.assertEqual(FaqItem.objects.count(), before)


class FacultySelectedWorkTests(TestCase):
    """Selected work is chosen, never inferred.

    The row used to be assembled from the focus areas a member belonged to, so
    every member of an area got the same cards under a heading naming them
    personally -- the page asserted something untrue about a real person.
    """

    def setUp(self):
        self.area = FocusArea.objects.create(
            code="DMP", title="Design and Manufacturing Process", slug="dmp"
        )
        self.member = FacultyMember.objects.create(
            name="Dr Example", role="Lecturer", is_published=True
        )
        self.member.focus_areas.add(self.area)

    def fetch(self):
        results = self.client.get(reverse("faculty-list")).json()["results"]
        return next(r for r in results if r["name"] == "Dr Example")

    def test_a_member_with_nothing_ticked_offers_no_work(self):
        """Sharing a focus area with a project is not the same as working on
        it, so an untouched record contributes nothing."""
        ResearchProject.objects.create(
            title="Someone Else's Project",
            slug="someone-elses-project",
            summary="Shares this member's focus area, but not their work.",
        ).focus_areas.add(self.area)

        self.assertEqual(self.fetch()["research_projects"], [])

    def test_ticked_projects_are_served(self):
        project = ResearchProject.objects.create(
            title="Metal Recycling",
            slug="metal-recycling",
            summary="Recovering and reusing metal.",
        )
        project.focus_areas.add(self.area)
        self.member.research_projects.add(project)

        served = self.fetch()["research_projects"]
        self.assertEqual([p["title"] for p in served], ["Metal Recycling"])
        self.assertEqual(served[0]["slug"], "metal-recycling")
        self.assertEqual([a["code"] for a in served[0]["focus_areas"]], ["DMP"])

    def test_the_card_payload_stays_small(self):
        """A profile draws three cards; it must not pull the full body of every
        project to do it."""
        project = ResearchProject.objects.create(
            title="Heavy Project",
            slug="heavy-project",
            summary="Short.",
            body=json.dumps([{"type": "heading", "value": "A body block"}]),
        )
        self.member.research_projects.add(project)

        served = self.fetch()["research_projects"][0]
        self.assertNotIn("body", served)
        self.assertEqual(
            sorted(served),
            ["focus_areas", "id", "image", "slug", "status", "summary", "title"],
        )

    def test_a_member_carries_only_their_own_projects(self):
        mine = ResearchProject.objects.create(
            title="Mine", slug="mine", summary="x"
        )
        theirs = ResearchProject.objects.create(
            title="Theirs", slug="theirs", summary="x"
        )
        self.member.research_projects.add(mine)

        other = FacultyMember.objects.create(
            name="Dr Other", role="Lecturer", is_published=True
        )
        other.research_projects.add(theirs)

        self.assertEqual([p["title"] for p in self.fetch()["research_projects"]], ["Mine"])


class SeedCncStudentTrainingTests(TestCase):
    """The student CNC training article, added from the program's own post."""

    def seed(self, *args):
        call_command("seed_cnc_student_training", *args, stdout=StringIO())

    def test_an_undated_activity_is_created_as_a_draft(self):
        """The post gives no date, and an invented one decides what the
        homepage drops."""
        self.seed()

        article = NewsEvent.objects.get(slug=CNC_STUDENT_SLUG)
        self.assertFalse(article.is_published)
        self.assertEqual(article.category, "Student Learning")
        self.assertTrue(article.excerpt)
        self.assertEqual(
            [block.block_type for block in article.body],
            [
                "paragraph",
                "story_gallery",
                "heading",
                "paragraph",
                "heading",
                "paragraph",
                "paragraph",
            ],
        )

    def test_the_draft_carries_none_of_the_social_post_furniture(self):
        self.seed()

        article = NewsEvent.objects.get(slug=CNC_STUDENT_SLUG)
        text = " ".join(str(block.value) for block in article.body)
        for unwanted in ("#", "http", "Think Like an Engineer", "⚙"):
            self.assertNotIn(unwanted, text)

    def test_a_date_publishes_it(self):
        self.seed("--date", "2026-03-14")

        article = NewsEvent.objects.get(slug=CNC_STUDENT_SLUG)
        self.assertTrue(article.is_published)
        self.assertEqual(article.published_at.date(), date(2026, 3, 14))

    def test_a_date_publishes_an_existing_draft(self):
        self.seed()
        self.seed("--date", "2026-03-14")

        self.assertEqual(NewsEvent.objects.filter(slug=CNC_STUDENT_SLUG).count(), 1)
        article = NewsEvent.objects.get(slug=CNC_STUDENT_SLUG)
        self.assertTrue(article.is_published)
        self.assertEqual(article.published_at.date(), date(2026, 3, 14))

    def test_re_running_never_overwrites_an_edit_made_in_wagtail(self):
        self.seed()
        article = NewsEvent.objects.get(slug=CNC_STUDENT_SLUG)
        article.title = "Retitled in Wagtail"
        article.save(update_fields=["title"])

        self.seed()

        self.assertEqual(NewsEvent.objects.filter(slug=CNC_STUDENT_SLUG).count(), 1)
        self.assertEqual(
            NewsEvent.objects.get(slug=CNC_STUDENT_SLUG).title,
            "Retitled in Wagtail",
        )

    def test_a_bad_date_is_refused_rather_than_guessed(self):
        with self.assertRaises(CommandError):
            self.seed("--date", "March 2026")
        self.assertFalse(NewsEvent.objects.filter(slug=CNC_STUDENT_SLUG).exists())


class GalleryPhotoNamingTests(TestCase):
    """Photos still titled with a device's file name are named after their story.

    Wagtail copies an uploaded file's name into the image title, so a gallery
    built from a Telegram export reads photo_1_2026-08-21_17-13-07 in the image
    library and to a screen reader. Nobody renames forty photos by hand.
    """

    def setUp(self):
        cache.clear()

    def make_gallery(self, story, titles):
        Image = get_image_model()
        for index, title in enumerate(titles):
            NewsEventGalleryImage.objects.create(
                story=story,
                sort_order=index,
                image=Image.objects.create(
                    title=title, file=get_test_image_file(size=(900, 600))
                ),
            )

    def titles(self, story):
        return [
            entry.image.title
            for entry in NewsEventGalleryImage.objects.filter(story=story).order_by(
                "sort_order"
            )
        ]

    def test_device_file_names_are_told_apart_from_typed_names(self):
        for title in (
            "photo_1_2026-08-21_17-13-07",
            "photo_2024-04-10_21-57-00",
            "IMG_8617",
            "IMG_8617.JPG",
            "IMG_E0042",
            "IMG_20260821_171307",
            "IMG-20260821-WA0003",
            "PXL_20260821_101500123",
            "DSC_0042",
            "20260821_171307",
            "WhatsApp Image 2026-08-21 at 17.13.07",
            "Screenshot 2026-08-21 171307",
            "image",
            "unnamed (1)",
        ):
            with self.subTest(title=title):
                self.assertTrue(is_device_name(title))

        # Names someone chose, however terse, say what their author meant.
        for title in (
            "Communities_10",
            "RUPP_CJDM8",
            "Day 1",
            "Shot 1",
            "Trainees setting the work offset",
            "Staff training with CJDM – photo 3",
        ):
            with self.subTest(title=title):
                self.assertFalse(is_device_name(title))

    def test_a_gallery_is_named_after_its_story_in_gallery_order(self):
        with tempfile.TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                story = NewsEvent.objects.create(
                    content_type="news",
                    title="Staff training with CJDM",
                    slug="staff-training-with-cjdm",
                    excerpt="Photographs exported from Telegram.",
                )
                self.make_gallery(
                    story, ["photo_1_2026-08-21_17-13-07", "RUPP_CJDM8", "IMG_8617"]
                )

                self.assertEqual(len(name_story_gallery(story)), 2)

                # Numbered by place in the gallery, so the typed name in the
                # middle still counts as photo 2.
                self.assertEqual(
                    self.titles(story),
                    [
                        "Staff training with CJDM – photo 1",
                        "RUPP_CJDM8",
                        "Staff training with CJDM – photo 3",
                    ],
                )
                # The API's name for an uncaptioned photo follows the title.
                gallery = self.client.get(reverse("news-list")).json()["results"][0][
                    "gallery"
                ]
                self.assertEqual(
                    gallery[0]["alt_text"], "Staff training with CJDM – photo 1"
                )
                # A named photo no longer looks like a device's file name.
                self.assertEqual(name_story_gallery(story), [])

    def test_saving_a_story_in_wagtail_names_its_gallery(self):
        with tempfile.TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                story = NewsEvent.objects.create(
                    content_type="news",
                    title="A day on the shop floor",
                    slug="a-day-on-the-shop-floor",
                    excerpt="Uploaded straight from a phone.",
                )
                self.make_gallery(story, ["IMG_0001", "IMG_0002"])

                for hook_name in ("after_create_snippet", "after_edit_snippet"):
                    self.assertIn(name_story_gallery_photos, hooks.get_hooks(hook_name))

                # Any other snippet passes through untouched.
                self.assertIsNone(name_story_gallery_photos(None, SimpleNamespace()))
                self.assertEqual(self.titles(story), ["IMG_0001", "IMG_0002"])

                self.assertIsNone(name_story_gallery_photos(None, story))
                self.assertEqual(
                    self.titles(story),
                    [
                        "A day on the shop floor – photo 1",
                        "A day on the shop floor – photo 2",
                    ],
                )

    def test_the_command_previews_then_names_existing_galleries(self):
        with tempfile.TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                story = NewsEvent.objects.create(
                    content_type="news",
                    title="Learning Express",
                    slug="learning-express",
                    excerpt="Built before photos were named.",
                )
                self.make_gallery(story, ["photo_2024-04-10_21-57-00", "Communities_10"])

                call_command("name_gallery_photos", "--dry-run", stdout=StringIO())
                self.assertEqual(
                    self.titles(story), ["photo_2024-04-10_21-57-00", "Communities_10"]
                )

                out = StringIO()
                call_command("name_gallery_photos", stdout=out)
                self.assertEqual(
                    self.titles(story), ["Learning Express – photo 1", "Communities_10"]
                )
                self.assertIn("Renamed 1 photo(s).", out.getvalue())

    def test_a_long_story_title_is_cut_to_fit_the_image_title(self):
        title = gallery_photo_title("A" * 300, 12)
        self.assertEqual(len(title), 255)
        self.assertTrue(title.endswith(" – photo 12"))


class WhyChooseEvidenceTests(TestCase):
    """A claim on the homepage carries what a reader can check it against."""

    def setUp(self):
        cache.clear()
        self.reason = WhyChooseItem.objects.create(
            title="Adopt Cambodia FutureFit Framework",
            slug="cambodia-futurefit-framework",
            description="Built against the national framework.",
            evidence_intro="What the program is held to.",
        )

    def test_a_reason_publishes_its_documents(self):
        WhyChooseEvidence.objects.create(
            reason=self.reason,
            kind="framework",
            title="FutureFit Educational Framework",
            publisher="Ministry of Education, Youth and Sport",
            issued="September 2025",
            external_url="https://moeys.gov.kh/en/higher-educations/doc-1007",
        )

        response = self.client.get(
            reverse("why-choose-detail", kwargs={"slug": self.reason.slug})
        )
        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertEqual(body["evidence_intro"], "What the program is held to.")
        self.assertEqual(len(body["evidence"]), 1)

        document = body["evidence"][0]
        self.assertEqual(document["kind_label"], "Framework")
        self.assertEqual(
            document["file_url"], "https://moeys.gov.kh/en/higher-educations/doc-1007"
        )
        # Nothing is hosted here, so the page must not offer a download.
        self.assertFalse(document["is_hosted"])
        self.assertIsNone(document["file_size"])

    def test_the_listing_counts_documents_without_carrying_them(self):
        """The homepage links only the reasons that have evidence, and it
        decides that from the count rather than by fetching nine pages."""
        WhyChooseEvidence.objects.create(
            reason=self.reason, title="One", external_url="https://example.org/a"
        )
        WhyChooseEvidence.objects.create(
            reason=self.reason, title="Two", external_url="https://example.org/b"
        )
        empty = WhyChooseItem.objects.create(
            title="Member of CDIO Community",
            slug="cdio-community",
            description="Nothing filed yet.",
        )

        counts = {
            item["slug"]: item["evidence_count"]
            for item in self.client.get(reverse("home-data")).json()["why_choose"]
        }
        self.assertEqual(counts[self.reason.slug], 2)
        self.assertEqual(counts[empty.slug], 0)

        listed = self.client.get(reverse("why-choose-list")).json()["results"][0]
        self.assertNotIn("evidence", listed)

    def test_the_seeding_command_files_the_set_with_covers(self):
        """The eight FutureFit documents, each with the cover rendered from
        its own first page, and each pointing at the address that document
        actually lives at."""
        aunqa = WhyChooseItem.objects.create(
            title="Aligned with AUN-QA criteria",
            slug="aun-qa-criteria",
            description="Written to the regional criteria.",
        )
        cdio = WhyChooseItem.objects.create(
            title="Member of CDIO Community",
            slug="cdio-community",
            description="A member school of the initiative.",
        )

        with tempfile.TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                call_command(
                    "seed_evidence_documents",
                    stdout=StringIO(),
                    stderr=StringIO(),
                )

                # Each of the other two shelves carries the criteria or
                # standards the claim names, and the public register that
                # shows the university is recognised by that body.
                for reason, host in ((aunqa, "aunsec.org"), (cdio, "cdio.org")):
                    # The command wrote the introduction to the row, not to
                    # this object.
                    reason.refresh_from_db()
                    documents = list(reason.evidence.all())
                    self.assertEqual(len(documents), 2, reason.slug)
                    self.assertTrue(reason.evidence_intro.strip(), reason.slug)
                    self.assertTrue(
                        all(host in item.external_url for item in documents),
                        reason.slug,
                    )
                    listing = next(
                        item for item in documents if item.kind == "listing"
                    )
                    # A register entry has no front cover of its own, so its
                    # card carries the register: the page itself, cropped to
                    # where the body prints this university's name.
                    self.assertIsNotNone(listing.cover_id)

                filed = list(self.reason.evidence.all())
                self.assertEqual(len(filed), 8)
                self.assertTrue(all(item.cover_id for item in filed))

                by_title = {item.title: item for item in filed}
                framework = next(
                    item for item in filed if item.kind == "framework"
                )
                # The one that was wrong first time round: doc-1007 is the
                # Transformative Curriculum playbook, not the framework.
                self.assertTrue(framework.external_url.endswith("doc-1001"))
                self.assertTrue(
                    by_title[
                        "Playbook on Transformative Curriculum"
                    ].external_url.endswith("doc-1007")
                )

                # Nothing is hosted here, so no document is attached and the
                # specification has nowhere to open yet.
                self.assertFalse(any(item.document_id for item in filed))

                # Run twice, change nothing.
                call_command(
                    "seed_evidence_documents",
                    stdout=StringIO(),
                    stderr=StringIO(),
                )
                self.assertEqual(self.reason.evidence.count(), 8)
                self.assertEqual(aunqa.evidence.count(), 2)
                self.assertEqual(cdio.evidence.count(), 2)

    def test_an_unknown_reason_is_not_found(self):
        response = self.client.get(
            reverse("why-choose-detail", kwargs={"slug": "not-a-reason"})
        )
        self.assertEqual(response.status_code, 404)


class MissionAlignmentTests(TestCase):
    """Which mission an activity delivers travels with the story.

    The mission pages are the program's own record of what it has done against
    what it said it would do, so the field has to reach the frontend; a page
    that decided this for itself by reading titles would file the next story
    wrong and nobody could correct it.
    """

    def setUp(self):
        cache.clear()

    def story(self, slug, **kwargs):
        return NewsEvent.objects.create(
            content_type="news",
            title=slug.replace("-", " ").title(),
            slug=slug,
            excerpt="An activity.",
            **kwargs,
        )

    def payload(self):
        response = self.client.get(reverse("news-list"))
        self.assertEqual(response.status_code, 200)
        return {item["slug"]: item for item in response.json()["results"]}

    def test_the_alignment_is_published_with_the_story(self):
        self.story("students-on-the-machines", mission="teaching")
        self.story("a-field-trial", mission="research")
        self.story("an-open-week", mission="society")

        stories = self.payload()
        self.assertEqual(stories["students-on-the-machines"]["mission"], "teaching")
        self.assertEqual(stories["a-field-trial"]["mission"], "research")
        self.assertEqual(stories["an-open-week"]["mission"], "society")

    def test_an_unfiled_story_says_so_rather_than_guessing(self):
        """Blank is a real answer: a notice that records no activity.

        It has to arrive as an empty string rather than null, because the
        frontend reads it as "not filed here" for both pages.
        """
        self.story("a-notice")
        self.assertEqual(self.payload()["a-notice"]["mission"], "")

    def test_the_choices_are_the_three_missions(self):
        field = NewsEvent._meta.get_field("mission")
        self.assertEqual(
            [value for value, _ in field.choices],
            ["teaching", "research", "society"],
        )

    def test_all_three_mission_statements_are_published(self):
        """The site has a page per mission, so a missing third statement
        would leave one of them headed but empty."""
        ProgramSettings.objects.get_or_create(
            site=Site.objects.filter(is_default_site=True).first()
        )
        settings = self.client.get(reverse("home-data")).json()["settings"]
        self.assertIn("mission_three", settings)
        for field in ("mission_one", "mission_two", "mission_three"):
            self.assertTrue(settings[field].strip(), field)
