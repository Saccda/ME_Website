from django.db import migrations

# Migration 0033 sent the FutureFit framework to doc-1007. It does not live
# there: the ministry's document pages are not in the order the listing
# suggests, and doc-1007 is the Playbook on Transformative Curriculum. The
# framework is doc-1001, read off the ministry's own page for it.
#
# Corrected here rather than only in the seeding command, so a site that
# never runs that command does not keep a link to the wrong document.
WRONG = "https://moeys.gov.kh/en/higher-educations/doc-1007"
RIGHT = "https://moeys.gov.kh/en/higher-educations/doc-1001"
TITLE_STARTS = "FutureFit Educational Framework"


def correct_the_link(apps, schema_editor):
    WhyChooseEvidence = apps.get_model("program", "WhyChooseEvidence")
    WhyChooseEvidence.objects.filter(
        title__startswith=TITLE_STARTS, external_url=WRONG
    ).update(external_url=RIGHT)


def restore_the_wrong_link(apps, schema_editor):
    WhyChooseEvidence = apps.get_model("program", "WhyChooseEvidence")
    WhyChooseEvidence.objects.filter(
        title__startswith=TITLE_STARTS, external_url=RIGHT
    ).update(external_url=WRONG)


class Migration(migrations.Migration):

    dependencies = [
        ("program", "0033_why_choose_evidence"),
    ]

    operations = [
        migrations.RunPython(correct_the_link, restore_the_wrong_link),
    ]
