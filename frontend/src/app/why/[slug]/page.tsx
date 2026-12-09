/* eslint-disable @next/next/no-img-element */
import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import Breadcrumbs from "@/components/Breadcrumbs";
import SiteFooter from "@/components/SiteFooter";
import SiteHeader from "@/components/SiteHeader";
import {
  getHomeData,
  getWhyChooseItem,
  type WhyChooseEvidence,
} from "@/lib/api";

export const dynamic = "force-dynamic";

type WhyPageProps = { params: Promise<{ slug: string }> };

export async function generateMetadata({
  params,
}: WhyPageProps): Promise<Metadata> {
  const { slug } = await params;
  const lookup = await getWhyChooseItem(slug);

  if (lookup.status !== "found") {
    return { title: "Evidence | Mechanical Engineering RUPP" };
  }

  return {
    title: `${lookup.reason.title} | Mechanical Engineering RUPP`,
    description:
      lookup.reason.evidence_intro || lookup.reason.description || undefined,
  };
}

/** Bytes as a reader reads them. Only ever called for a file held here. */
function fileSize(bytes: number) {
  const mb = bytes / (1024 * 1024);
  if (mb >= 1) return `${mb.toFixed(mb >= 10 ? 0 : 1)} MB`;
  return `${Math.max(1, Math.round(bytes / 1024))} KB`;
}

/**
 * One document, led by its cover.
 *
 * A cover is how a reader recognises an official document they have seen
 * before, so it is the largest thing on the card. Without one the card shows
 * a titled panel rather than a grey box: a document with no cover uploaded
 * yet is still a document worth opening.
 */
function EvidenceCard({ item }: { item: WhyChooseEvidence }) {
  const href = item.file_url;
  const body = (
    <>
      <span className="evidence-cover">
        {item.cover ? (
          <img alt={`Cover of ${item.title}`} loading="lazy" src={item.cover} />
        ) : (
          // Ruled lines, not the title again: the title is already the
          // largest thing in the body directly below, and a cover panel that
          // repeats it reads as a mistake rather than as a placeholder.
          <span className="evidence-cover-blank" aria-hidden="true" />
        )}
      </span>
      <span className="evidence-body">
        <span className="evidence-kind">{item.kind_label}</span>
        <strong className="evidence-title">{item.title}</strong>
        {item.publisher ? (
          <span className="evidence-publisher">{item.publisher}</span>
        ) : null}
        {item.summary ? (
          <span className="evidence-summary">{item.summary}</span>
        ) : null}
        <span className="evidence-cue">
          {/* Said plainly, because the three are different promises: one
              downloads from this site, one leaves it, and one cannot be
              opened at all yet and must not pretend otherwise. */}
          {!item.file_url ? (
            <>Not published here yet</>
          ) : item.is_hosted ? (
            <>
              Open the document
              {item.file_size ? ` · PDF, ${fileSize(item.file_size)}` : " · PDF"}
            </>
          ) : (
            <>
              Read it where it is published <i aria-hidden="true">↗</i>
            </>
          )}
          {item.issued ? <em>{item.issued}</em> : null}
        </span>
      </span>
    </>
  );

  if (!href) {
    // Filed but not yet linked. Shown rather than hidden, so an editor can
    // see what is missing on the page itself.
    return (
      <li className="evidence-card is-unlinked">
        <span>{body}</span>
      </li>
    );
  }

  return (
    <li className="evidence-card">
      <a
        href={href}
        {...(item.is_hosted
          ? {}
          : { rel: "noreferrer noopener", target: "_blank" })}
      >
        {body}
      </a>
    </li>
  );
}

export default async function WhyChoosePage({ params }: WhyPageProps) {
  const { slug } = await params;
  const [home, lookup] = await Promise.all([
    getHomeData(),
    getWhyChooseItem(slug),
  ]);

  // A reason the shelf could not be read for is still a reason: its title and
  // description are in the homepage payload, so the page renders and says the
  // documents are not available. Only a slug that names no reason at all is a
  // 404 -- which is also what a backend too old to know this endpoint gets,
  // and it answers 404 for every reason until it is rebuilt.
  const listed = home.why_choose.find((item) => item.slug === slug);
  if (lookup.status !== "found" && !listed) notFound();

  const reason =
    lookup.status === "found"
      ? lookup.reason
      : {
          title: listed?.title ?? "",
          description: listed?.description ?? "",
          image: listed?.image ?? null,
          evidence_intro: "",
          evidence: [] as WhyChooseEvidence[],
        };

  const position = home.why_choose.findIndex((item) => item.slug === slug);
  const ordinal = position >= 0 ? String(position + 1).padStart(2, "0") : "";

  return (
    <>
      <SiteHeader settings={home.settings} />
      <main className="editorial-page why-evidence-page" id="main-content">
        <Breadcrumbs
          trail={[
            { label: "Why choose ME", href: "/#why-me" },
            { label: reason.title },
          ]}
        />

        <section className="directory-hero is-compact">
          <div className="shell">
            <p className="eyebrow light">
              {ordinal ? `${ordinal} · ` : ""}Why choose ME at RUPP
            </p>
            <h1>{reason.title}</h1>
          </div>
        </section>

        <section className="section white why-evidence-section">
          <div className="shell">
            {/* No section heading above the documents. The page is one
                shelf, the title of it is the title of the page, and "The
                evidence / What this claim rests on" cost 220px of the first
                screen to say what the breadcrumb already said -- pushing the
                covers, which are the point, below the fold. */}
            <p className="why-evidence-lead">
              {reason.evidence_intro || reason.description}
            </p>

            {reason.evidence.length > 0 ? (
              <ol className="evidence-grid">
                {reason.evidence.map((item, index) => (
                  <EvidenceCard item={item} key={item.id ?? index} />
                ))}
              </ol>
            ) : (
              <div className="content-empty-state">
                <h3>
                  {lookup.status === "found"
                    ? "No documents have been published for this reason yet"
                    : "The documents behind this cannot be reached right now"}
                </h3>
                <p>
                  {lookup.status === "found"
                    ? "Frameworks, guidelines, approvals and reports are published here as they are filed in the Mechanical Engineering content system."
                    : "The claim stands; the papers behind it are held in the program's content system, which is not answering at the moment. Please try again shortly."}
                </p>
              </div>
            )}
          </div>
        </section>

        <section className="why-back-band">
          <div className="shell">
            <p>Every reason, with what stands behind it</p>
            <Link className="button button-gold" href="/#why-me">
              Back to all nine reasons
            </Link>
          </div>
        </section>
      </main>
      <SiteFooter focusAreas={home.focus_areas} settings={home.settings} />
    </>
  );
}
