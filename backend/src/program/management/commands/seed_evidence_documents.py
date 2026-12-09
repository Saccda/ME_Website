"""File the documents behind the FutureFit reason, with their covers.

The covers travel in the repository, rendered once from page one of each PDF
and small enough to carry (under 70 KB apiece). The documents themselves do
not: the four Ministry publications are better linked to the Directorate
General of Higher Education's own pages than copied, and the program
specification is the program's own file, uploaded in Wagtail or passed here
with --pdf-dir.

Safe to run twice. A document already filed keeps everything an editor has
changed; only a cover that is missing is attached.
"""

from pathlib import Path

from django.core.files import File
from django.core.management.base import BaseCommand
from wagtail.documents import get_document_model
from wagtail.images import get_image_model

from program.models import WhyChooseEvidence, WhyChooseItem

COVERS = Path(__file__).resolve().parents[2] / "evidence_covers"

REASON_SLUG = "cambodia-futurefit-framework"

DGHE = (
    "Ministry of Education, Youth and Sport · "
    "Directorate General of Higher Education"
)

MOEYS = "https://moeys.gov.kh/en/higher-educations/doc-"

INTRO = (
    "The Mechanical Engineering program specification is developed to "
    "follow the FutureFit Educational Framework for Outcome-Based "
    "Education, together with the official FEF-OBE documents issued by the "
    "Ministry of Education, Youth and Sport."
)

# Introductions this command has written before, and the one migration 0033
# wrote. The line is replaced only while it is still one of these: anything
# else on the record is an editor's and stays theirs.
SUPERSEDED_INTROS = {
    "The program is built against the Ministry's FutureFit framework for "
    "outcome-based education, and against the guidelines and playbooks "
    "issued with it. Each is published by the Directorate General of "
    "Higher Education and opens on the Ministry's own site.",
    "The program's own specification, written to the Ministry's FutureFit "
    "framework for outcome-based education, and the framework, guidelines "
    "and playbooks it is written to. The specification opens here; the rest "
    "open on the Ministry's own site.",
}

# Every address below was read off the ministry's own page for that document,
# one at a time, because the set is not in the order it looks: doc-1001 is
# the framework and doc-1007 is the Transformative Curriculum playbook, not
# the other way round. Migration 0033 had the framework at doc-1007 on that
# wrong assumption; 0034 corrects it.
#
# cover stem, kind, title, publisher, issued, summary, published-at, pdf name
DOCUMENTS = [
    (
        "me-program-specification",
        "specification",
        "Mechanical Engineering Program Specification",
        "Royal University of Phnom Penh · Faculty of Engineering",
        "Approved 26 September 2025",
        "The approved specification of the program: the degree, its "
        "structure, its intended outcomes and the courses that deliver "
        "them, written to the FutureFit framework.",
        "",
        "me-program-specification.pdf",
    ),
    (
        "futurefit-framework",
        "framework",
        "FutureFit Educational Framework for Outcome-Based Education in "
        "Cambodian Higher Education",
        DGHE,
        "September 2025",
        "The framework this program is built against: outcome-based "
        "education for Cambodian higher education.",
        MOEYS + "1001",
        "",
    ),
    (
        "guideline-transformative-curriculum",
        "guideline",
        "Guideline on Transformative Curriculum",
        DGHE,
        "",
        "How a curriculum is written against the framework.",
        MOEYS + "1004",
        "",
    ),
    (
        "guideline-innovative-pedagogy",
        "guideline",
        "Guideline on Innovative Pedagogy",
        DGHE,
        "",
        "How the framework is taught.",
        MOEYS + "1002",
        "",
    ),
    (
        "guideline-holistic-assessment",
        "guideline",
        "Guideline on Holistic Assessment",
        DGHE,
        "",
        "How learning against the framework is assessed.",
        MOEYS + "1003",
        "",
    ),
    (
        "playbook-transformative-curriculum",
        "playbook",
        "Playbook on Transformative Curriculum",
        DGHE,
        "",
        "The curriculum guideline put into practice.",
        MOEYS + "1007",
        "",
    ),
    (
        "playbook-innovative-pedagogy",
        "playbook",
        "Playbook on Innovative Pedagogy",
        DGHE,
        "",
        "The pedagogy guideline put into practice.",
        MOEYS + "1006",
        "",
    ),
    (
        "playbook-holistic-assessment",
        "playbook",
        "Playbook on Holistic Assessment",
        DGHE,
        "",
        "The assessment guideline put into practice.",
        MOEYS + "1005",
        "",
    ),
]


class Command(BaseCommand):
    help = "File the FutureFit evidence documents and attach their covers."

    def add_arguments(self, parser):
        parser.add_argument(
            "--pdf-dir",
            type=Path,
            default=None,
            help=(
                "A folder holding copies to host on this site, named as the "
                "eighth column of DOCUMENTS. Omitted, nothing is uploaded "
                "and a document keeps whatever link or file it already has."
            ),
        )
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Say what would change and change nothing.",
        )

    def handle(self, *args, **options):
        dry_run = options["dry_run"]
        pdf_dir = options["pdf_dir"]
        if pdf_dir is not None:
            pdf_dir = pdf_dir.resolve()
            if not pdf_dir.is_dir():
                self.stderr.write(self.style.ERROR(f"No such folder: {pdf_dir}"))
                return

        reason = WhyChooseItem.objects.filter(slug=REASON_SLUG).first()
        if reason is None:
            self.stderr.write(
                self.style.ERROR(
                    f"No 'why choose' item with the slug {REASON_SLUG}. Apply "
                    "migration 0033 first."
                )
            )
            return

        if reason.evidence_intro.strip() in SUPERSEDED_INTROS and not dry_run:
            reason.evidence_intro = INTRO
            reason.save(update_fields=["evidence_intro"])

        Image = get_image_model()
        Document = get_document_model()
        filed = covered = hosted = linked = 0

        for order, entry in enumerate(DOCUMENTS):
            stem, kind, title, publisher, issued, summary, url, pdf_name = entry
            record = WhyChooseEvidence.objects.filter(
                reason=reason, title=title
            ).first()
            created = record is None

            if dry_run:
                self.stdout.write(
                    f"{'add ' if created else 'keep'} {title[:58]}"
                )
                continue

            if created:
                record = WhyChooseEvidence(reason=reason, title=title)
                record.kind = kind
                record.publisher = publisher
                record.issued = issued
                record.summary = summary
                record.external_url = url
                filed += 1
            elif url and not record.external_url and record.document is None:
                # A gap, not an override: a document with nowhere to open is
                # of no use to a reader, and an address an editor has put
                # there is theirs.
                record.external_url = url
                linked += 1
            record.sort_order = order

            if record.cover is None:
                source = COVERS / f"{stem}.webp"
                if source.exists():
                    image = Image.objects.filter(title=f"Cover: {title}").first()
                    if image is None:
                        with source.open("rb") as handle:
                            image = Image(title=f"Cover: {title}")
                            image.file.save(source.name, File(handle), save=True)
                    record.cover = image
                    covered += 1
                else:
                    self.stderr.write(
                        self.style.WARNING(f"No cover file for {stem}")
                    )

            if pdf_dir is not None and pdf_name and record.document is None:
                source = pdf_dir / pdf_name
                if source.exists():
                    document = Document.objects.filter(title=title).first()
                    if document is None:
                        with source.open("rb") as handle:
                            document = Document(title=title)
                            document.file.save(source.name, File(handle), save=True)
                    record.document = document
                    hosted += 1

            record.save()

        if dry_run:
            self.stdout.write(self.style.WARNING("Dry run: nothing written."))
            return

        self.stdout.write(
            self.style.SUCCESS(
                f"{filed} document(s) filed, {linked} linked, "
                f"{covered} cover(s) attached, {hosted} copy(ies) hosted. "
                f"{reason.evidence.count()} document(s) on the reason."
            )
        )
