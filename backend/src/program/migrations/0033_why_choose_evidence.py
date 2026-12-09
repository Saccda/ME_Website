import django.db.models.deletion
import modelcluster.fields
from django.db import migrations, models
from django.utils.text import slugify

# The nine reasons as they stand, with the address each one's evidence page
# gets. Written out rather than slugified blindly: "Aligned with AUN-QA
# criteria" slugifies to "aligned-with-aun-qa-criteria", and the en dash in
# the live title would quietly drop a hyphen.
SLUGS = {
    "Aligned with AUN–QA criteria": "aun-qa-criteria",
    "Job-ready Knowledge, Experiences, Skills and Attitudes": "job-ready-graduates",
    "Strong Collaboration with Industrial & Academic Partner": "industry-and-academic-collaboration",
    "Member of CDIO Community": "cdio-community",
    "Infused Technology into Teaching & Learning": "technology-in-teaching",
    "On par with emerging trends and Technologies: ML, AI, EV": "emerging-technologies",
    "Adopt Cambodia FutureFit Framework": "cambodia-futurefit-framework",
    "Social Engagement and Community Services": "social-engagement",
    "Active Experiential Learning beyond memorization": "experiential-learning",
}

# The four documents whose addresses are confirmed from the ministry's own
# site. The rest of the FutureFit set, and the program specification, are
# filed in Wagtail by whoever holds them -- this is a starting point, not the
# whole shelf.
FUTUREFIT_DOCUMENTS = [
    (
        "framework",
        "FutureFit Educational Framework for Outcome-Based Education in "
        "Cambodian Higher Education",
        "September 2025",
        "The framework this program is built against: outcome-based "
        "education for Cambodian higher education, issued by the Directorate "
        "General of Higher Education.",
        "https://moeys.gov.kh/en/higher-educations/doc-1007",
    ),
    (
        "guideline",
        "Guideline on Transformative Curriculum",
        "",
        "How a curriculum is written against the framework.",
        "https://moeys.gov.kh/en/higher-educations/doc-1004",
    ),
    (
        "playbook",
        "Playbook on Innovative Pedagogy",
        "",
        "How the framework is taught.",
        "https://moeys.gov.kh/en/higher-educations/doc-1006",
    ),
    (
        "playbook",
        "Playbook on Holistic Assessment",
        "",
        "How learning against the framework is assessed.",
        "https://moeys.gov.kh/en/higher-educations/doc-1005",
    ),
]

PUBLISHER = "Ministry of Education, Youth and Sport · Directorate General of Higher Education"


def fill_slugs(apps, schema_editor):
    """Every reason needs an address before the column can be unique."""
    WhyChooseItem = apps.get_model("program", "WhyChooseItem")
    used = set()
    for item in WhyChooseItem.objects.all().order_by("sort_order", "pk"):
        slug = SLUGS.get(item.title) or slugify(item.title)[:180] or f"reason-{item.pk}"
        candidate, n = slug, 2
        while candidate in used:
            candidate, n = f"{slug}-{n}", n + 1
        used.add(candidate)
        item.slug = candidate
        item.save(update_fields=["slug"])


def file_futurefit_documents(apps, schema_editor):
    WhyChooseItem = apps.get_model("program", "WhyChooseItem")
    WhyChooseEvidence = apps.get_model("program", "WhyChooseEvidence")

    reason = WhyChooseItem.objects.filter(slug="cambodia-futurefit-framework").first()
    if reason is None or reason.evidence.exists():
        return

    reason.evidence_intro = (
        "The program is built against the Ministry's FutureFit framework for "
        "outcome-based education, and against the guidelines and playbooks "
        "issued with it. Each is published by the Directorate General of "
        "Higher Education and opens on the Ministry's own site."
    )
    reason.save(update_fields=["evidence_intro"])

    for order, (kind, title, issued, summary, url) in enumerate(FUTUREFIT_DOCUMENTS):
        WhyChooseEvidence.objects.create(
            reason=reason,
            sort_order=order,
            kind=kind,
            title=title,
            publisher=PUBLISHER,
            issued=issued,
            summary=summary,
            external_url=url,
        )


def unfile_futurefit_documents(apps, schema_editor):
    WhyChooseEvidence = apps.get_model("program", "WhyChooseEvidence")
    WhyChooseEvidence.objects.filter(
        reason__slug="cambodia-futurefit-framework",
        external_url__in=[entry[4] for entry in FUTUREFIT_DOCUMENTS],
    ).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("program", "0032_three_missions"),
        ("wagtaildocs", "0014_alter_document_file_size"),
        ("wagtailimages", "0027_image_description"),
    ]

    operations = [
        migrations.AddField(
            model_name="whychooseitem",
            name="slug",
            field=models.SlugField(
                default="",
                help_text=(
                    "The address of this reason's evidence page, for example "
                    "adopt-cambodia-futurefit-framework."
                ),
                max_length=200,
            ),
            preserve_default=False,
        ),
        migrations.RunPython(fill_slugs, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="whychooseitem",
            name="slug",
            field=models.SlugField(
                help_text=(
                    "The address of this reason's evidence page, for example "
                    "adopt-cambodia-futurefit-framework."
                ),
                max_length=200,
                unique=True,
            ),
        ),
        migrations.AddField(
            model_name="whychooseitem",
            name="evidence_intro",
            field=models.TextField(
                blank=True,
                help_text=(
                    "One or two sentences under the title of the evidence "
                    "page, saying what the documents below it show."
                ),
                verbose_name="Evidence page introduction",
            ),
        ),
        migrations.CreateModel(
            name="WhyChooseEvidence",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                (
                    "sort_order",
                    models.IntegerField(blank=True, editable=False, null=True),
                ),
                (
                    "kind",
                    models.CharField(
                        choices=[
                            ("framework", "Framework"),
                            ("guideline", "Guideline"),
                            ("playbook", "Playbook"),
                            ("specification", "Program specification"),
                            ("report", "Report"),
                            ("certificate", "Certificate or membership"),
                            ("other", "Other document"),
                        ],
                        default="other",
                        max_length=20,
                    ),
                ),
                ("title", models.CharField(max_length=240)),
                (
                    "publisher",
                    models.CharField(
                        blank=True,
                        help_text=(
                            "Who published it, for example Ministry of "
                            "Education, Youth and Sport."
                        ),
                        max_length=180,
                    ),
                ),
                (
                    "issued",
                    models.CharField(
                        blank=True,
                        help_text="When it was published, for example September 2025.",
                        max_length=60,
                        verbose_name="Issued",
                    ),
                ),
                (
                    "summary",
                    models.TextField(
                        blank=True,
                        help_text="A line or two on what the document contains.",
                    ),
                ),
                (
                    "external_url",
                    models.URLField(
                        blank=True,
                        help_text=(
                            "Where the publisher keeps it, used when no copy "
                            "is uploaded above. A ministry document is better "
                            "linked than copied."
                        ),
                        verbose_name="Published at",
                    ),
                ),
                (
                    "cover",
                    models.ForeignKey(
                        blank=True,
                        help_text=(
                            "The document's own front cover. Without one the "
                            "card shows a plain panel with the title on it."
                        ),
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="+",
                        to="wagtailimages.image",
                    ),
                ),
                (
                    "document",
                    models.ForeignKey(
                        blank=True,
                        help_text=(
                            "A copy held on this site. Leave empty to link "
                            "out instead."
                        ),
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="+",
                        to="wagtaildocs.document",
                    ),
                ),
                (
                    "reason",
                    modelcluster.fields.ParentalKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="evidence",
                        to="program.whychooseitem",
                    ),
                ),
            ],
            options={
                "verbose_name": "Evidence document",
                "verbose_name_plural": "Evidence documents",
                "ordering": ["sort_order"],
                "abstract": False,
            },
        ),
        migrations.RunPython(file_futurefit_documents, unfile_futurefit_documents),
    ]
