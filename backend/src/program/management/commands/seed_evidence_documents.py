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


DGHE = (
    "Ministry of Education, Youth and Sport · "
    "Directorate General of Higher Education"
)

MOEYS = "https://moeys.gov.kh/en/higher-educations/doc-"

FEF_INTRO = (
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
FEF_DOCUMENTS = [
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

AUN = "ASEAN University Network"

AUNQA_INTRO = (
    "The program is written to the AUN-QA criteria for programme "
    "assessment. The Royal University of Phnom Penh is a core member of the "
    "ASEAN University Network and affiliated to AUN-QA, and the criteria "
    "themselves are published by the network."
)

AUNQA_DOCUMENTS = [
    (
        "aun-qa-programme-guide",
        "guideline",
        "Guide to AUN-QA Assessment at Programme Level, Version 4.0",
        AUN + " · AUN-QA",
        "",
        "The criteria a programme is written to and assessed against: "
        "expected outcomes, programme structure, teaching and learning "
        "approach, assessment, staff, support and the quality of graduates.",
        "https://www.aunsec.org/application/files/2816/7290/3752/"
        "Guide_to_AUN-QA_Assessment_at_Programme_Level_Version_4.0_4.pdf",
        "",
    ),
    (
        "aun-rupp-listing",
        "listing",
        "RUPP in the AUN membership",
        AUN,
        "",
        "The network's own membership list, where the Royal University of "
        "Phnom Penh is a Core Member University and AUN-QA is the first of "
        "its thematic network affiliations.",
        "https://www.aunsec.org/discover-aun/membership",
        "",
    ),
]

CDIO = "Worldwide CDIO Initiative"

CDIO_INTRO = (
    "The Royal University of Phnom Penh is a member school of the worldwide "
    "CDIO Initiative, and the program is taught to the CDIO standards: "
    "conceive, design, implement, operate."
)

CDIO_DOCUMENTS = [
    (
        "cdio-rupp-listing",
        "listing",
        "RUPP in the CDIO member schools",
        CDIO,
        "",
        "The initiative's own register of member schools, where the Royal "
        "University of Phnom Penh is listed with the Faculty of Engineering "
        "as its address.",
        "https://cdio.org/cdio-action/school-profiles/royal-university-phnom-penh",
        "",
    ),
    (
        "cdio-standards",
        "framework",
        "CDIO Standards 3.0",
        CDIO,
        "",
        "The twelve standards a CDIO programme works to, from integrated "
        "curriculum and design-implement experiences to learning workspaces "
        "and programme evaluation.",
        "https://cdio.org/content/cdio-standards-30",
        "",
    ),
]

# Reason slug -> the line above its shelf, and what stands on it.
SHELVES = {
    "cambodia-futurefit-framework": (FEF_INTRO, FEF_DOCUMENTS),
    "aun-qa-criteria": (AUNQA_INTRO, AUNQA_DOCUMENTS),
    "cdio-community": (CDIO_INTRO, CDIO_DOCUMENTS),
}


class Command(BaseCommand):
    help = "File the evidence documents behind the reasons, with their covers."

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

        Image = get_image_model()
        Document = get_document_model()
        filed = covered = hosted = linked = 0
        shelves = 0

        for slug, (intro, documents) in SHELVES.items():
            reason = WhyChooseItem.objects.filter(slug=slug).first()
            if reason is None:
                self.stderr.write(
                    self.style.WARNING(
                        f"No 'why choose' item with the slug {slug}; skipped."
                    )
                )
                continue
            shelves += 1
            self.file_shelf(
                reason, intro, documents, Image, Document, pdf_dir, dry_run
            )

        if dry_run:
            self.stdout.write(self.style.WARNING("Dry run: nothing written."))
            return

        self.stdout.write(
            self.style.SUCCESS(
                f"{shelves} reason(s): {self.filed} document(s) filed, "
                f"{self.linked} linked, {self.covered} cover(s) attached, "
                f"{self.hosted} copy(ies) hosted."
            )
        )

    filed = linked = covered = hosted = 0

    def file_shelf(self, reason, intro, documents, Image, Document, pdf_dir, dry_run):
        if (
            not dry_run
            and (not reason.evidence_intro.strip()
                 or reason.evidence_intro.strip() in SUPERSEDED_INTROS)
        ):
            reason.evidence_intro = intro
            reason.save(update_fields=["evidence_intro"])

        for order, entry in enumerate(documents):
            stem, kind, title, publisher, issued, summary, url, pdf_name = entry
            record = WhyChooseEvidence.objects.filter(
                reason=reason, title=title
            ).first()
            created = record is None

            if dry_run:
                self.stdout.write(
                    f"{'add ' if created else 'keep'} {reason.slug[:24]:26s} "
                    f"{title[:52]}"
                )
                continue

            if created:
                record = WhyChooseEvidence(reason=reason, title=title)
                record.kind = kind
                record.publisher = publisher
                record.issued = issued
                record.summary = summary
                record.external_url = url
                self.filed += 1
            elif url and not record.external_url and record.document is None:
                # A gap, not an override: a document with nowhere to open is
                # of no use to a reader, and an address an editor has put
                # there is theirs.
                record.external_url = url
                self.linked += 1
            record.sort_order = order

            if stem and record.cover is None:
                source = COVERS / f"{stem}.webp"
                if source.exists():
                    image = Image.objects.filter(title=f"Cover: {title}").first()
                    if image is None:
                        with source.open("rb") as handle:
                            image = Image(title=f"Cover: {title}")
                            image.file.save(source.name, File(handle), save=True)
                    record.cover = image
                    self.covered += 1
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
                    self.hosted += 1

            record.save()
