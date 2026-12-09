import { unstable_cache } from "next/cache";
import { getResearchImage } from "./editorialImages";

export const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000/api/v1";

export type ProgramSettings = {
  program_name: string;
  program_short_name: string;
  established_year: number;
  hero_title: string;
  hero_emphasis: string;
  hero_description: string;
  hero_image: string | null;
  what_is_me_eyebrow: string;
  what_is_me_heading: string;
  what_is_me_intro: string;
  focus_section_eyebrow: string;
  focus_section_heading: string;
  focus_section_intro: string;
  why_section_eyebrow: string;
  why_section_heading: string;
  why_section_intro: string;
  partners_section_eyebrow: string;
  partners_section_heading: string;
  partners_section_intro: string;
  news_section_eyebrow: string;
  news_section_heading: string;
  news_section_intro: string;
  news_section_cta_label: string;
  research_hero_eyebrow: string;
  research_hero_title: string;
  research_hero_description: string;
  research_quote: string;
  research_quote_attribution: string;
  research_areas_eyebrow: string;
  research_areas_heading: string;
  research_areas_intro: string;
  research_projects_eyebrow: string;
  research_projects_heading: string;
  research_projects_intro: string;
  research_collaboration_eyebrow: string;
  research_collaboration_heading: string;
  research_area_projects_eyebrow: string;
  research_area_projects_intro: string;
  research_boundaries_eyebrow: string;
  research_boundaries_heading: string;
  vision: string;
  mission_one: string;
  mission_two: string;
  /** Empty on a backend that predates the program's third mission. */
  mission_three: string;
  program_years: number;
  credit_hours: number;
  address: string;
  email: string;
  phone: string;
  facebook_url: string;
  telegram_url: string;
  youtube_url: string;
  linkedin_url: string;
  application_url: string;
  /** Empty hides the entrance preparation link everywhere on the site. */
  entrance_prep_url: string;
};

export type WhyChooseItem = {
  id?: number;
  title: string;
  /** Empty on a backend that predates the evidence pages. */
  slug: string;
  description: string;
  media_kind: "photo" | "logo";
  image: string | null;
  /**
   * How many documents stand behind the claim. The homepage links a card only
   * when this is above zero: a reason with nothing filed under it would open
   * an empty page, which is worse than not offering the link.
   */
  evidence_count: number;
};

/** One published document behind a reason to choose the program. */
export type WhyChooseEvidence = {
  id?: number;
  kind: string;
  kind_label: string;
  title: string;
  publisher: string;
  issued: string;
  summary: string;
  cover: string | null;
  cover_wide: string | null;
  /** The copy held here, or the publisher's own address. Empty if neither. */
  file_url: string;
  /** Bytes, for a copy held here; null for a link, whose size is not ours to state. */
  file_size: number | null;
  is_hosted: boolean;
};

export type WhyChooseDetail = WhyChooseItem & {
  evidence_intro: string;
  evidence: WhyChooseEvidence[];
};

export type FocusArea = {
  code: string;
  title: string;
  slug: string;
  description: string;
  accent_color: string;
  image: string | null;
  overview_heading: string;
  overview_intro: string;
  facility_heading: string;
  facility_intro: string;
  curriculum_heading: string;
  curriculum_intro: string;
  learning_heading: string;
  learning_intro: string;
  careers_heading: string;
  careers_intro: string;
  research_heading: string;
  research_intro: string;
  research_question: string;
  research_overview: string;
  career_paths: FocusDetailItem[];
  research_themes: FocusDetailItem[];
};

export type Course = {
  code: string;
  title: string;
  credits: number;
  semester: string;
};

export type CurriculumYear = {
  year: number;
  theme: string;
  credit_count: number;
  description: string;
  courses: Course[];
};

/** One step of the story a featured project tells on the landing page. */
export type LandingStoryPoint = { title: string; description: string };

export type ResearchProject = {
  title: string;
  slug: string;
  status: "ongoing" | "completed" | "proposed";
  period: string;
  keywords: string;
  summary: string;
  body: StoryBlock[];
  image: string | null;
  focus_areas: FocusArea[];
  is_featured: boolean;
  landing_story: LandingStoryPoint[];
  /** Falls back to `image` on the backend, so this is set whenever one is. */
  showcase_image: string | null;
  platform_url: string;
  platform_label: string;
};

type ResearchProjectApi = Omit<ResearchProject, "focus_areas"> & {
  focus_areas?: FocusArea[];
  focus_area?: FocusArea | null;
};

export type Partner = {
  name: string;
  partner_type: string;
  website: string;
  logo: string | null;
};

export type OpportunityFocusArea = Pick<
  FocusArea,
  "code" | "title" | "slug" | "accent_color"
>;

export type Opportunity = {
  id?: number;
  title: string;
  slug: string;
  opportunity_type: "job" | "internship" | "scholarship" | "training";
  opportunity_type_label: string;
  partner: Partner | null;
  announcement_image: string | null;
  focus_areas: OpportunityFocusArea[];
  summary: string;
  body: string;
  responsibilities: string;
  requirements: string;
  how_to_apply: string;
  employment_type: string;
  positions: number | null;
  location: string;
  source_name: string;
  source_url: string;
  application_deadline: string | null;
  application_url: string;
  is_featured: boolean;
};

export type FacultyWorkItem = {
  id: number;
  badge: string;
  title: string;
  meta: string;
  summary: string;
  image: string | null;
  link_url: string;
  link_label: string;
};

/** Enough of a project to draw a card on someone's profile. */
export type FacultyProject = {
  id: number;
  title: string;
  slug: string;
  summary: string;
  status: ResearchProject["status"];
  focus_areas: OpportunityFocusArea[];
  image: string | null;
};

export type FacultyMember = {
  id: number;
  name: string;
  slug: string;
  credentials: string;
  role: string;
  statement: string;
  bio: string;
  email: string;
  phone: string;
  office: string;
  profile_url: string;
  research_interests: string[];
  education: string[];
  courses_taught: string[];
  publications: string[];
  photo: string | null;
  focus_areas: FocusArea[];
  work_items: FacultyWorkItem[];
  /**
   * Projects ticked on this person's record. Empty on a backend that predates
   * the field, which reads the same as "none chosen" -- the Selected work row
   * is then left out rather than invented.
   */
  research_projects: FacultyProject[];
};

export type GalleryItem = {
  kind: "image" | "video";
  url: string;
  /** Set when the video was uploaded here rather than linked to a host. */
  file_url: string | null;
  thumb: string | null;
  caption: string;
  alt_text: string;
};

export type StoryBlock =
  | { type: "heading"; value: string }
  | { type: "paragraph"; value: string }
  | { type: "image"; url: string; caption: string; alt_text: string }
  | {
      type: "gallery";
      images: { url: string; alt_text: string }[];
      caption: string;
    }
  | { type: "quote"; value: string; attribution: string }
  | {
      type: "media_gallery";
      heading: string;
      caption: string;
      items: GalleryItem[];
    }
  | {
      type: "video";
      url: string;
      file_url: string | null;
      caption: string;
      poster: string | null;
    }
  | { type: "document"; url: string; label: string; filename: string }
  // Research bodies add structured blocks that read badly as prose.
  | {
      type: "key_facts";
      heading: string;
      facts: { label: string; value: string }[];
    }
  | {
      type: "stats";
      heading: string;
      stats: { value: string; label: string }[];
    }
  | {
      type: "team";
      heading: string;
      members: {
        name: string;
        role: string;
        detail: string;
        /** Null unless written consent was recorded against this person. */
        photo: string | null;
      }[];
    }
  | {
      type: "timeline";
      heading: string;
      entries: {
        period: string;
        title: string;
        detail: string;
        status: "done" | "current" | "planned";
      }[];
    }
  | {
      type: "steps";
      heading: string;
      steps: { title: string; description: string }[];
    }
  | {
      type: "table";
      heading: string;
      caption: string;
      first_row_is_header: boolean;
      first_col_is_header: boolean;
      rows: string[][];
    }
  | { type: "callout"; label: string; value: string }
  | {
      type: "references";
      heading: string;
      entries: { citation: string; url: string }[];
    }
  // Where a project's software screens go. The screens themselves live in
  // lib/projectPlatform.ts, so the marker carries nothing.
  | { type: "platform" };

export type FaqItem = {
  id: number;
  sort_order: number;
  category: string;
  category_label: string;
  question: string;
  /** Rich text from Wagtail, already expanded to HTML by the serializer. */
  answer: string;
};

export type NewsEvent = {
  id: number;
  content_type: "news" | "event";
  /**
   * Which mission this activity delivers, filed by its author in Wagtail.
   * Empty for a story that records no activity, and on a backend that
   * predates the field -- `lib/missions.ts` covers that second case.
   */
  mission: "teaching" | "research" | "society" | "";
  category: string;
  title: string;
  slug: string;
  author: string;
  excerpt: string;
  body: StoryBlock[];
  /** Card-sized crop. `image_wide` is the same photograph for a full-bleed lead. */
  image: string | null;
  image_wide: string | null;
  /** The story's own gallery, chosen in one pass on its record. */
  gallery: GalleryItem[];
  /** True when the body places the gallery itself, so the page must not repeat it. */
  gallery_in_body: boolean;
  /** Stills for the card slideshow, drawn from the story's own pictures. */
  card_media: string[];
  has_video: boolean;
  announce: boolean;
  announcement_cta: string;
  announcement_url: string;
  venue: string;
  event_date: string | null;
  /** Only set for an event running over more than one day. */
  event_end_date: string | null;
  published_at: string;
  /**
   * A span in words, for work that ran over months rather than on a day.
   * Displayed in place of the date when set. Free text, so it is never a
   * machine-readable datetime.
   */
  period: string;
};

export type Facility = {
  id?: number;
  name: string;
  /** Empty on a backend that predates the machine pages. */
  slug: string;
  description: string;
  reference_url: string;
  availability_status: "available" | "new" | "commissioning" | "planned";
  availability_label: string;
  /** Empty on a backend that predates the field being serialised. */
  focus_areas: OpportunityFocusArea[];
  image: string | null;
  /** Whether this machine has a write-up worth linking to. */
  has_detail: boolean;
};

/** A machine with its write-up. The catalogue sends everything but `detail`. */
export type FacilityDetail = Facility & {
  detail: StoryBlock[];
};

export type FocusDetailItem = {
  id?: number;
  title: string;
  description: string;
};

export type FocusCourse = Course & {
  year: number;
  year_theme: string;
};

export type FocusAreaDetail = FocusArea & {
  courses: FocusCourse[];
  facilities: Facility[];
  outcomes: FocusDetailItem[];
  learning_activities: FocusDetailItem[];
  career_paths: FocusDetailItem[];
  research_projects: ResearchProject[];
};

export type HomeData = {
  settings: ProgramSettings;
  why_choose: WhyChooseItem[];
  focus_areas: FocusArea[];
  curriculum: CurriculumYear[];
  research: ResearchProject[];
  partners: Partner[];
  opportunities: Opportunity[];
  facilities: Facility[];
};

function focusSectionCopy(facilityHeading: string) {
  return {
    overview_heading: "Knowledge that becomes engineering ability.",
    overview_intro:
      "Connect classroom fundamentals with practical investigation, modern tools, teamwork, and evidence-based engineering decisions.",
    facility_heading: facilityHeading,
    facility_intro:
      "Learning, research, prototyping, testing, and engineering services.",
    curriculum_heading: "A progressive four-year study path.",
    curriculum_intro:
      "Foundation subjects lead to specialist work, integrated projects, industry experience, and the final capstone.",
    learning_heading: "Active learning beyond memorization.",
    learning_intro:
      "Activities combine technical knowledge with communication, iteration, safety, and reflection.",
    careers_heading: "Where this focus can take you.",
    careers_intro:
      "Graduates can move across technical and leadership roles as their experience grows.",
    research_heading: "Research connected to this focus.",
    research_intro:
      "Explore current projects in Research & Innovation for full project details and related focus areas.",
  };
}

function researchThemes(titles: string[]): FocusDetailItem[] {
  return titles.map((title, index) => ({
    id: index + 1,
    title,
    description: "",
  }));
}

const focusAreas: FocusArea[] = [
  {
    code: "DMP",
    title: "Design and Manufacturing Process",
    slug: "design-and-manufacturing-process",
    description:
      "Learn how ideas become real products—from creative design to modern manufacturing methods that shape everything we use.",
    accent_color: "#061b2b",
    image: "/assets/focus-dmp.webp",
    ...focusSectionCopy("Design & Manufacturing Lab"),
    research_question:
      "How can an idea become a reliable, manufacturable, and more sustainable product?",
    research_overview:
      "Design and Manufacturing Process research connects product development, materials, digital engineering, and production. The work moves from defining a need to modelling, making, measuring, and improving a physical solution.",
    research_themes: researchThemes([
      "Product and machine design",
      "Digital engineering and simulation",
      "Advanced and additive manufacturing",
      "Materials recovery and circular production",
    ]),
    career_paths: [
      { title: "Design Engineer", description: "Develop products, mechanisms, and production-ready engineering documentation." },
      { title: "Manufacturing Engineer", description: "Improve processes, tooling, quality, efficiency, and production capability." },
      { title: "Process Engineer", description: "Design and optimize reliable industrial processes." },
      { title: "Product Engineer", description: "Guide a product from concept and testing through manufacture and improvement." },
    ],
  },
  {
    code: "TES",
    title: "Thermofluid and Energy System",
    slug: "thermofluid-and-energy-system",
    description:
      "Engineer systems to utilize energy through generation, transfer, and storage—from cooling and heating to sustainable energy.",
    accent_color: "#dcae42",
    image: "/assets/focus-tes.webp",
    ...focusSectionCopy("Thermofluid & Energy Systems Lab"),
    research_question:
      "How can energy and thermal systems work more efficiently in Cambodia’s climate?",
    research_overview:
      "Thermofluid and Energy System research investigates heat, fluids, energy conversion, and environmental control. Projects connect fundamental analysis with cooling, renewable energy, storage, and practical efficiency.",
    research_themes: researchThemes([
      "Thermal and fluid systems",
      "Cooling and heat-transfer technology",
      "Renewable energy and storage",
      "Energy measurement and efficiency",
    ]),
    career_paths: [
      { title: "Energy Engineer", description: "Improve energy generation, conversion, efficiency, and sustainability." },
      { title: "Power Engineer", description: "Support reliable energy and power systems across facilities and industry." },
      { title: "HVAC Engineer", description: "Design and manage heating, ventilation, refrigeration, and cooling systems." },
      { title: "Plant Engineer", description: "Operate and improve complex thermal, fluid, and utility systems." },
    ],
  },
  {
    code: "MAS",
    title: "Mechatronic and Automation System",
    slug: "mechatronic-and-automation-system",
    description:
      "Discover how mechanical, electrical, and computer systems work together—building smart machines for Industry 4.0.",
    accent_color: "#176ab5",
    image: "/assets/focus-mas.webp",
    ...focusSectionCopy("Mechatronics & Automation Lab"),
    research_question:
      "How can machines sense, decide, and act with greater accuracy and autonomy?",
    research_overview:
      "Mechatronic and Automation System research brings mechanical systems together with electronics, control, computing, and data. The aim is to create useful intelligent machines for industry, infrastructure, and communities.",
    research_themes: researchThemes([
      "Mechatronic and embedded systems",
      "Robotics and machine vision",
      "Automation and industrial control",
      "Intelligent monitoring and machine data",
    ]),
    career_paths: [
      { title: "Mechatronics Engineer", description: "Create integrated electromechanical products and intelligent machines." },
      { title: "Automation Engineer", description: "Design, program, commission, and improve automated systems." },
      { title: "Control Systems Engineer", description: "Develop reliable control strategies for machines, vehicles, and processes." },
      { title: "Systems Engineer", description: "Coordinate technical requirements, interfaces, verification, and delivery." },
    ],
  },
  {
    code: "ECM",
    title: "Engineering Compliance and Management",
    slug: "engineering-compliance-and-management",
    description:
      "Gain skills in safety, standards, and project management—ensuring solutions are reliable, efficient, and ready for the real world.",
    accent_color: "#3e8b56",
    image: "/assets/focus-ecm.webp",
    ...focusSectionCopy("Engineering Compliance & Management Lab"),
    research_question:
      "How can engineering solutions remain safe, dependable, compliant, and well managed?",
    research_overview:
      "Engineering Compliance and Management research studies the systems around successful engineering: safety, standards, quality, reliability, project delivery, and responsible decision-making across a product or facility lifecycle.",
    research_themes: researchThemes([
      "Safety, standards, and compliance",
      "Quality and reliability engineering",
      "Engineering project management",
      "Responsible and sustainable delivery",
    ]),
    career_paths: [
      { title: "Project Engineer", description: "Coordinate technical work, resources, risk, quality, and stakeholder delivery." },
      { title: "Quality Engineer", description: "Build systems that prevent defects and improve process capability." },
      { title: "Compliance Engineer", description: "Ensure products and operations meet standards, regulations, and documented requirements." },
      { title: "Facility Engineer", description: "Manage safe, reliable, and efficient engineering services and assets." },
    ],
  },
];

// Keeps newly introduced CMS fields populated while an older production API
// is still being upgraded. API values continue to win.
function withFocusAreaFallbacks(areas: FocusArea[]): FocusArea[] {
  return areas.map((area) => {
    const fallbackArea = focusAreas.find((item) => item.code === area.code);
    return fallbackArea ? { ...fallbackArea, ...area } : area;
  });
}

const whyTitles = [
  ["Aligned with AUN–QA criteria", "Program quality is guided by recognized regional quality-assurance criteria.", "logo"],
  ["Job-ready Knowledge, Experiences, Skills and Attitudes", "Build practical knowledge, experience, technical skills, and professional attitudes through real engineering work.", "photo"],
  ["Strong Collaboration with Industrial & Academic Partner", "Learn through active relationships with industrial and academic partners, from joint projects to professional exchange.", "photo"],
  ["Member of CDIO Community", "Connect ideas to working outcomes by learning to conceive, design, implement, and operate real systems.", "logo"],
  ["Infused Technology into Teaching & Learning", "Use modern laboratory equipment, digital tools, and manufacturing technology throughout the learning experience.", "photo"],
  ["On par with emerging trends and Technologies: ML, AI, EV", "Explore machine learning, artificial intelligence, electric vehicles, automation, and Industry 4.0 applications.", "photo"],
  ["Adopt Cambodia FutureFit Framework", "Develop adaptable, resilient, and socially responsible engineering capabilities grounded in Cambodia’s future needs.", "logo"],
  ["Social Engagement and Community Services", "Connect engineering education with community service, empathy, teamwork, and meaningful social contribution.", "logo"],
  ["Active Experiential Learning beyond memorization", "Learn by building, testing, discussing, and improving through laboratories, workshops, site visits, and team projects.", "photo"],
] as const;

const courseSets: Array<[number, string, number, string, Array<[string, string, number]>]> = [
  [1, "Foundations & discovery", 36, "Develop mathematical confidence, engineering intuition, and essential workshop skills.", [["MTH 101", "Calculus for Engineers I", 5], ["PHY 101", "Engineering Physics I", 5], ["ME 103", "Engineering Drawing & CAD", 4], ["ME 105", "Introduction to Mechanical Engineering", 3], ["ME 107", "Workshop Practice & Safety", 4], ["ENG 101", "Academic English for Engineers", 3], ["CHM 101", "General Chemistry", 4], ["GEN 101", "Khmer Culture & Society", 3]]],
  [2, "Core engineering systems", 36, "Connect mechanics, materials, thermofluids, electronics, and computation through lab-based study.", [["MTH 203", "Engineering Mathematics III", 4], ["ME 211", "Thermodynamics I", 4], ["ME 213", "Mechanics of Materials", 4], ["ME 215", "Dynamics of Machinery", 4], ["ME 217", "Fluid Mechanics", 4], ["ME 219", "Materials & Manufacturing", 4], ["EE 201", "Electrical Systems for ME", 4], ["ME 221", "Computational Methods", 4]]],
  [3, "Integration & specialization", 35, "Choose a focus area while integrating analysis, experimentation, design, and control.", [["ME 311", "Heat Transfer", 4], ["ME 313", "Machine Design", 4], ["ME 315", "Control Systems", 4], ["ME 317", "Mechatronics Laboratory", 4], ["ME 319", "Numerical Simulation", 4], ["ME 3E1", "Focus Area Elective I", 4], ["ME 3E2", "Focus Area Elective II", 4], ["GEN 301", "Engineering Economics", 3]]],
  [4, "Practice, leadership & impact", 36, "Apply the full engineering process through professional practice, research, and a major capstone project.", [["ME 401", "Capstone Design Project I", 5], ["ME 402", "Capstone Design Project II", 5], ["ME 403", "Industrial Internship", 6], ["ME 405", "Applied Research Methods", 3], ["ME 4E1", "Focus Area Elective III", 4], ["ME 4E2", "Focus Area Elective IV", 4], ["ME 411", "Sustainable Engineering", 3], ["GEN 401", "Leadership & Professional Ethics", 3]]],
];

const fallbackData: HomeData = {
  settings: {
    program_name: "Mechanical Engineering",
    program_short_name: "ME",
    established_year: 2015,
    hero_title: "Engineer Tomorrow,",
    hero_emphasis: "Serve Cambodia.",
    hero_description:
      "Build the machines, energy systems, and intelligent technologies that move our nation forward.",
    hero_image: "/assets/hero-lab.webp",
    what_is_me_eyebrow: "What is mechanical engineering?",
    what_is_me_heading: "Designed by engineers. Built for the world.",
    what_is_me_intro:
      "From drones and vehicles to satellites, robots, and the cooling systems behind AI, mechanical engineers shape how modern products move, work, and endure.",
    focus_section_eyebrow: "Areas of focus",
    focus_section_heading: "Four paths. One purpose.",
    focus_section_intro:
      "Move fluently between theory, simulation, fabrication, testing, and responsible engineering practice.",
    why_section_eyebrow: "Why choose ME at RUPP?",
    why_section_heading: "Nine reasons. One future-ready program.",
    why_section_intro:
      "Our learning model brings technology, social responsibility, and active practice together so graduates leave ready to contribute from day one.",
    partners_section_eyebrow: "Quadruple helix partnership",
    partners_section_heading: "Four partners. One engineering ecosystem.",
    partners_section_intro:
      "Academia, government, industry, and society each shape what engineering is for. ME works across all four so our teaching, research, and graduates answer real national needs.",
    news_section_eyebrow: "Latest news & activities",
    news_section_heading: "Mechanical Engineering in action",
    news_section_intro:
      "Explore our latest projects, learning experiences, partnerships, and contributions to industry and the community.",
    news_section_cta_label: "View all stories",
    research_hero_eyebrow: "Research at ME RUPP",
    research_hero_title: "Engineering research at the interface of ideas",
    research_hero_description:
      "Our work connects design, energy, automation, and responsible engineering to practical challenges in Cambodia and beyond.",
    research_quote:
      "Mechanical engineering research is strongest where disciplines meet and useful solutions begin to take shape.",
    research_quote_attribution:
      "Design · Energy · Automation · Responsible engineering",
    research_areas_eyebrow: "Explore research",
    research_areas_heading: "Investigate our four research areas",
    research_areas_intro:
      "Each area organizes expertise without limiting collaboration across disciplines.",
    research_projects_eyebrow: "Current research",
    research_projects_heading: "Explore current research projects",
    research_projects_intro:
      "Open a project through its primary area to see its full context and connected disciplines.",
    research_collaboration_eyebrow: "Research collaboration",
    research_collaboration_heading:
      "Good research grows through shared expertise.",
    research_area_projects_eyebrow: "Current investigations",
    research_area_projects_intro:
      "Projects may also appear in another research area when the work depends on shared expertise.",
    research_boundaries_eyebrow: "Connected by the problem",
    research_boundaries_heading:
      "Research areas guide collaboration. They do not limit it.",
    vision:
      "To become a leader in Mechanical Engineering Education by infusing technology and social engagement into teaching and learning, research, and innovation for the advancement of society",
    mission_one:
      "Equipping students with rigorous engineering fundamentals, practical hands-on competence, ethical values, and lifelong learning attitudes across all ME primary focuses.",
    mission_two:
      "Conducting high-quality, industry-relevant research and technological innovation to advance sustainable industrial productivity and engineering practices.",
    mission_three:
      "Collaborating actively with industry, government, and local communities to develop practical, resilient engineering solutions.",
    program_years: 4,
    credit_hours: 120,
    address:
      "Faculty of Engineering, Royal University of Phnom Penh, Russian Federation Boulevard (110), Phnom Penh, Cambodia",
    email: "me.fe.rupp@gmail.com",
    phone: "+855 78 727 085",
    facebook_url: "https://www.facebook.com/profile.php?id=61589041923041",
    telegram_url: "https://t.me/mechanical_rupp",
    youtube_url: "",
    linkedin_url: "",
    application_url: "",
    // Empty on purpose: the link appears only once the address is set in Wagtail.
    entrance_prep_url: "",
  },
  why_choose: whyTitles.map(([title, description, kind], index) => ({
    id: index + 1,
    title,
    // The same addresses migration 0033 gives them, so the links survive an
    // outage. No evidence offline: the documents are CMS records.
    slug: [
      "aun-qa-criteria",
      "job-ready-graduates",
      "industry-and-academic-collaboration",
      "cdio-community",
      "technology-in-teaching",
      "emerging-technologies",
      "cambodia-futurefit-framework",
      "social-engagement",
      "experiential-learning",
    ][index],
    description,
    media_kind: kind,
    image: `/assets/why/${String(index + 1).padStart(2, "0")}-${["aunqa", "job-ready", "collaboration", "cdio", "technology", "emerging-tech", "futurefit", "social-engagement", "active-learning"][index]}.webp`,
    evidence_count: 0,
  })),
  focus_areas: focusAreas,
  curriculum: courseSets.map(([year, theme, credit_count, description, courses]) => ({
    year,
    theme,
    credit_count,
    description,
    courses: courses.map(([code, title, credits], index) => ({
      code,
      title,
      credits,
      semester: index < 4 ? "1" : "2",
    })),
  })),
  research: ([
    ["Metal Recycling", ["DMP"], "Exploring practical processes for recovering, sorting, and reusing metal resources to support more sustainable manufacturing."],
    ["Automated Cooling & Spraying System", ["TES", "MAS"], "Developing sensor-based cooling and spraying controls for consistent, efficient environmental management."],
    ["Composite Particle Board", ["DMP", "ECM"], "Comparing sugarcane bagasse, coconut shell and small waste plastics as raw materials for lower-impact engineered particle board."],
    ["Non-Intrusive Load Monitoring System", ["TES", "MAS"], "Using electrical measurements and intelligent analysis to identify appliance-level energy use without individual sensors."],
  ] as Array<[string, string[], string]>).map(([title, codes, summary]) => {
    const relatedFocusAreas = focusAreas.filter((area) =>
      codes.includes(area.code),
    );
    return {
      title,
      slug: title.toLowerCase().replaceAll(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, ""),
      // Sample content stands in only when the API is unreachable, so it
      // claims nothing: no period, no keywords, and the least committal status.
      status: "ongoing" as const,
      period: "",
      keywords: "",
      summary,
      body: [],
      // Its own picture, not its focus area's. Borrowing the area image gave
      // two DMP projects the same photograph and showed a wind farm for a
      // spraying rig -- so whenever the CMS was unreachable the research band
      // filled with pictures of the wrong thing, twice over.
      image: getResearchImage(title) || relatedFocusAreas[0]?.image || null,
      focus_areas: relatedFocusAreas,
      // Never featured. The landing band is a claim about what this program
      // built; sample content must not make it.
      is_featured: false,
      landing_story: [],
      showcase_image: getResearchImage(title) || relatedFocusAreas[0]?.image || null,
      platform_url: "",
      platform_label: "",
    };
  }),
  partners: [
    ["CJDM Digitalized Manufacturing", "industry", "cjdm.webp"],
    ["Dynamic Engineering Steels", "industry", "des.webp"],
    ["GGEAR Group", "industry", "ggear.webp"],
    ["Legrand", "industry", "legrand.webp"],
    ["LG", "industry", "lg.webp"],
    ["Université Sorbonne Paris Nord", "academic", "universite-sorbonne-paris-nord.webp"],
    ["Saint-Gobain", "industry", "saint-gobain.webp"],
    ["Singapore Polytechnic", "academic", "singapore-polytechnic.webp"],
    ["Solar Green Energy Cambodia", "industry", "soge.webp"],
    ["VP.Start", "industry", "vp-start.webp"],
  ].map(([name, partner_type, file]) => ({
    name,
    partner_type,
    website: "",
    logo: `/assets/partners/${file}`,
  })),
  opportunities: [],
  facilities: [],
};

const fallbackFocusDetails: Record<
  string,
  {
    outcomes: Array<[string, string]>;
    activities: Array<[string, string]>;
    careers: Array<[string, string]>;
    courseCodes: string[];
    equipment: Array<
      [string, string, string, Facility["availability_status"]]
    >;
  }
> = {
  DMP: {
    outcomes: [
      ["Design for manufacture", "Translate user needs into manufacturable components, assemblies, drawings, and specifications."],
      ["Digital engineering workflow", "Use CAD, simulation, CAM, and data to move confidently from concept to production."],
      ["Materials and process selection", "Choose suitable materials and processes using performance, cost, and sustainability criteria."],
      ["Quality through testing", "Measure, inspect, test, and improve products using evidence from the workshop and laboratory."],
    ],
    activities: [
      ["CAD-to-component design sprint", "Develop a part from an initial brief, validate it digitally, and prepare it for manufacture."],
      ["CNC and workshop practice", "Set up machining operations while applying safe working methods and process controls."],
      ["Materials testing investigation", "Compare material behavior and connect test results to practical design decisions."],
      ["Industry design challenge", "Respond to a partner problem through teamwork, prototyping, review, and iteration."],
    ],
    careers: [
      ["Design Engineer", "Develop products, mechanisms, and production-ready engineering documentation."],
      ["Manufacturing Engineer", "Improve processes, tooling, quality, efficiency, and production capability."],
      ["Process Engineer", "Design and optimize reliable industrial processes."],
      ["Product Engineer", "Guide a product from concept and testing through manufacture and improvement."],
    ],
    courseCodes: ["ME 103", "ME 107", "ME 213", "ME 219", "ME 313", "ME 319", "ME 3E1", "ME 3E2", "ME 401", "ME 402", "ME 403", "ME 4E1", "ME 4E2"],
    equipment: [
      ["Excetek V400G Plus Wire-Cut EDM", "Cut complex profiles through controlled wire electrical-discharge machining.", "https://www.excetek.com/shop/v400g-plus-17#attr=", "available"],
      ["Rownd Desktop CNC Lathe", "Support compact CNC turning, small-part production, and manufacturing training.", "https://rowndprecision.com/en-us/products/rownd-desktop-cnc-lathe-compact-modular-high-precision-3", "available"],
      ["DMC2 Mini CNC", "Provide compact CNC machining for prototyping, setup, tooling, and process planning.", "https://shariffdmc.com/product/dmc2-mini-cnc/", "available"],
      ["Carbolite HTF High-Temperature Chamber Furnace", "Support high-temperature heat treatment, annealing, calcination, and sintering.", "https://www.carbolite.com/products/chamber-furnaces/laboratory-furnaces/htf-high-temperature-chamber-furnaces/", "available"],
      ["DECHANG GH4230 Metal Band Saw", "Prepare metal stock before turning, milling, forming, or fabrication.", "https://www.alibaba.com/product-detail/DECHANG-GH4230-High-Efficiency-Mini-Metal_1601387433469.html", "new"],
      ["InssTek MX-Lab Six-Nozzle Metal Additive Manufacturing System", "Build and investigate metal components through additive manufacturing.", "https://www.insstek.com/products/mx-lab?ckattempt=3", "new"],
      ["SYIL L3 CNC Lathe", "Support precision CNC turning, toolpath development, setup, and production.", "https://syil.com/L3", "new"],
      ["SYIL X9 5-Axis Vertical Machining Center", "Enable advanced multi-axis milling and complex-part production.", "https://syil.com/x9", "new"],
      ["500-Ton Servo CNC Hydraulic Press", "Compact metal powder and support forming research before sintering.", "https://www.yihui-press.com/dongguan-yihui-hydraulic-press-machine-for-metal-deep-drawing.html", "new"],
      ["Metal Powder Water Atomization System", "Produce metal powder feedstock through controlled water atomization.", "https://en.hncpie.com/products_detail/17.html", "new"],
      ["Anycubic FDM 3D Printing System with ACE Pro", "Support rapid prototyping and multicolor filament workflows.", "https://store.anycubic.com/products/anycubic-ace-pro", "available"],
    ],
  },
  TES: {
    outcomes: [
      ["Thermal system analysis", "Model heat, work, energy conversion, and system performance using engineering fundamentals."],
      ["Fluid and heat-transfer design", "Evaluate flow, pressure, cooling, heating, and heat-exchanger behavior."],
      ["Energy performance improvement", "Measure consumption, identify losses, and propose practical efficiency improvements."],
      ["Sustainable energy integration", "Assess renewable generation, storage, and responsible energy use for Cambodian needs."],
    ],
    activities: [
      ["Thermal and fluid laboratory", "Test real systems, compare measurements with theory, and communicate uncertainty."],
      ["Cooling-system build", "Design and test a controlled cooling or spraying solution for a practical application."],
      ["Campus energy audit", "Collect energy-use evidence and turn it into prioritized improvement recommendations."],
      ["Renewable-energy field study", "Evaluate operating conditions, performance, maintenance, and community context on site."],
    ],
    careers: [
      ["Energy Engineer", "Improve energy generation, conversion, efficiency, and sustainability."],
      ["Power Engineer", "Support reliable energy and power systems across facilities and industry."],
      ["HVAC Engineer", "Design and manage heating, ventilation, refrigeration, and cooling systems."],
      ["Plant Engineer", "Operate and improve complex thermal, fluid, and utility systems."],
    ],
    courseCodes: ["PHY 101", "ME 211", "ME 217", "ME 311", "ME 319", "ME 3E1", "ME 3E2", "ME 401", "ME 402", "ME 403", "ME 4E1", "ME 4E2", "ME 411"],
    equipment: [
      ["Automated Cooling and Spraying System", "Investigate cooling, spraying control, sensing, actuation, and efficient operation.", "", "available"],
      ["Solar Tracking System", "Study tracking control, energy capture, measurement, and renewable-system performance.", "", "available"],
      ["Wind Turbine System", "Extend future learning and research in wind-energy conversion and control.", "", "planned"],
    ],
  },
  MAS: {
    outcomes: [
      ["Integrated system design", "Combine mechanical, electrical, sensing, control, and software elements into working machines."],
      ["Automation and control", "Develop control logic and tune automated systems for reliable performance."],
      ["Sensors and intelligent data", "Acquire, interpret, and use machine data for monitoring and decision-making."],
      ["Robotics and Industry 4.0", "Apply robotics, artificial vision, connected systems, and digital manufacturing concepts."],
    ],
    activities: [
      ["Sensor-and-actuator prototype", "Build a closed-loop system that senses its environment and responds predictably."],
      ["Robot vision programming", "Configure a vision-assisted robot task and improve its accuracy through testing."],
      ["PLC automation challenge", "Create, document, and troubleshoot an industrial sequence using safe automation practice."],
      ["EV control experiment", "Investigate electric mobility subsystems, control behavior, and system integration."],
    ],
    careers: [
      ["Mechatronics Engineer", "Create integrated electromechanical products and intelligent machines."],
      ["Automation Engineer", "Design, program, commission, and improve automated systems."],
      ["Control Systems Engineer", "Develop reliable control strategies for machines, vehicles, and processes."],
      ["Systems Engineer", "Coordinate complex technical requirements, interfaces, verification, and delivery."],
    ],
    courseCodes: ["ME 105", "ME 215", "EE 201", "ME 221", "ME 315", "ME 317", "ME 319", "ME 3E1", "ME 3E2", "ME 401", "ME 402", "ME 403", "ME 4E1", "ME 4E2"],
    equipment: [
      ["Robot with Artificial Vision System", "Combine robotics, machine vision, sensing, and control for Industry 4.0.", "", "available"],
      ["Four-Station Automation Simulation System", "Practice sequencing, sensing, handling, control, and troubleshooting.", "", "available"],
      ["Robot with Warehouse Automation System", "Explore robotic material handling, storage, retrieval, and coordination.", "", "available"],
      ["Industrial Electronic Circuit System", "Build and diagnose industrial circuits used in machines and automation.", "", "available"],
      ["PLC Panel with Simulation System", "Program, simulate, commission, and troubleshoot industrial controls.", "", "available"],
    ],
  },
  ECM: {
    outcomes: [
      ["Standards and compliance", "Interpret relevant standards and translate them into clear engineering requirements."],
      ["Safety and risk management", "Identify hazards, evaluate risk, and design practical controls throughout a project."],
      ["Quality and reliability", "Plan inspection, verification, documentation, and continuous improvement activities."],
      ["Engineering project leadership", "Balance scope, time, cost, people, quality, and professional responsibility."],
    ],
    activities: [
      ["Safety and risk assessment", "Inspect an engineering activity and prepare a practical hierarchy of controls."],
      ["Standards compliance review", "Assess a design or process against selected requirements and document evidence."],
      ["Project planning simulation", "Build a delivery plan with resources, schedule, risk, quality, and stakeholder actions."],
      ["Industry quality audit", "Observe a real process and report improvement opportunities using structured evidence."],
    ],
    careers: [
      ["Project Engineer", "Coordinate technical work, resources, risk, quality, and stakeholder delivery."],
      ["Quality Engineer", "Build systems that prevent defects and improve process capability."],
      ["Compliance Engineer", "Ensure products and operations meet standards, regulations, and documented requirements."],
      ["Facility Engineer", "Manage safe, reliable, and efficient engineering services and assets."],
    ],
    courseCodes: ["ME 107", "GEN 301", "ME 401", "ME 402", "ME 403", "ME 405", "ME 411", "GEN 401", "ME 4E1", "ME 4E2"],
    equipment: [
      ["Universal Testing Machine", "Measure mechanical properties and material strength through controlled testing.", "https://www.insize.com/testingmachines/UTM-GB.html", "available"],
      ["Handheld LIBS Spectrometer", "Identify and evaluate material composition through rapid LIBS analysis.", "https://m.insize.com/page-35-2542.html", "available"],
      ["Precision Metrology Equipment Package", "Verify dimensions, tolerances, quality, and engineering compliance.", "https://insizeus.com/tool.html", "available"],
    ],
  },
};

function getFallbackFocusArea(slug: string): FocusAreaDetail | null {
  const focusArea = focusAreas.find((area) => area.slug === slug);
  if (!focusArea) return null;
  const detail = fallbackFocusDetails[focusArea.code];
  const courses = fallbackData.curriculum.flatMap((year) =>
    year.courses
      .filter((course) => detail.courseCodes.includes(course.code))
      .map((course) => ({
        ...course,
        year: year.year,
        year_theme: year.theme,
      })),
  );
  const toItems = (items: Array<[string, string]>): FocusDetailItem[] =>
    items.map(([title, description], index) => ({
      id: index + 1,
      title,
      description,
    }));

  return {
    ...focusArea,
    courses,
    facilities: detail.equipment.map((
      [name, description, reference_url, availability_status],
    ) => ({
      name,
      description,
      reference_url,
      availability_status,
      availability_label: {
        available: "Available",
        new: "New equipment",
        commissioning: "Commissioning",
        planned: "Planned",
      }[availability_status],
      // This equipment is already listed under the focus area whose page it
      // appears on, so repeating the badge on every card says nothing.
      focus_areas: [],
      image: null,
      // Sample content has no machine page behind it, so the card stays a
      // card rather than linking somewhere that cannot be rendered.
      slug: "",
      has_detail: false,
    })),
    outcomes: toItems(detail.outcomes),
    learning_activities: toItems(detail.activities),
    career_paths: toItems(detail.careers),
    research_projects: fallbackData.research.filter(
      (project) =>
        project.focus_areas.some((area) => area.code === focusArea.code),
    ),
  };
}

/**
 * One request to the CMS, retried once -- but only when the first attempt
 * failed quickly.
 *
 * The budget is generous because the API answers in about 300ms warm while a
 * first request over a freshly opened connection has been measured at nearly
 * seven seconds. The previous 2.5s cut those off, and since a failed
 * collection fetch reads as "no content", the landing page silently dropped
 * its news and events bands rather than reporting anything.
 *
 * A timeout is not retried. If the backend spent the whole budget without
 * answering it is slow rather than absent, and a second attempt would spend
 * the budget again -- so the reader waits sixteen seconds to be shown the same
 * fallback. Quick failures are different: a dropped connection or a tunnel
 * that is down (Cloudflare answers 530 in milliseconds when the school's
 * internet is out) costs nothing to try again, and often succeeds.
 *
 * Full-page caching was tried here and removed. Vercel prerenders a cached
 * page during the build, from a US container that cannot reach the lab backend
 * reliably, so each deploy published a landing page with its news bands
 * missing until the first revalidation. Caching the data instead, below, has
 * none of that problem.
 */
const REQUEST_TIMEOUT_MS = 8000;
const RETRY_DELAY_MS = 150;

type Attempt = { response: Response | null; timedOut: boolean };

async function fetchOnce(url: string): Promise<Attempt> {
  try {
    const response = await fetch(url, {
      cache: "no-store",
      signal: AbortSignal.timeout(REQUEST_TIMEOUT_MS),
    });
    // A 4xx is a real answer and must not be retried; only 5xx is worth a
    // second attempt.
    return {
      response: response.status < 500 ? response : null,
      timedOut: false,
    };
  } catch (error) {
    const timedOut = (error as Error | undefined)?.name === "TimeoutError";
    return { response: null, timedOut };
  }
}

async function fetchCms(url: string): Promise<Response | null> {
  const first = await fetchOnce(url);
  if (first.response) return first.response;
  if (first.timedOut) return null;

  await new Promise((resolve) => setTimeout(resolve, RETRY_DELAY_MS));
  return (await fetchOnce(url)).response;
}

/**
 * Remember a successful answer for a minute.
 *
 * The lab backend goes down with the school's internet, and every page is
 * rendered fresh, so an outage used to reach the reader immediately: the news
 * and events bands vanished on the first request that failed. A cached answer
 * keeps the site whole through a blip and through the cold-connection spells,
 * and spares the lab machine most of the traffic.
 *
 * A failure is never cached. The wrapped function throws instead of returning
 * an empty result, because storing "nothing" would turn a moment's outage into
 * a full minute of missing content, and would be indistinguishable from a
 * program that genuinely has no news.
 *
 * This is not protection against a long outage: once the minute is up the
 * answer has to be fetched again, and if the tunnel is still down the bands go
 * with it. It buys a minute, not an afternoon.
 */
const CACHE_SECONDS = 60;

function remembered<T>(key: string, load: () => Promise<T | null>) {
  const cached = unstable_cache(
    async () => {
      const value = await load();
      if (value === null) throw new Error(`cms:${key} unavailable`);
      return value;
    },
    ["cms", key],
    { revalidate: CACHE_SECONDS, tags: ["cms"] },
  );

  return async (): Promise<T | null> => {
    try {
      return await cached();
    } catch {
      return null;
    }
  };
}

async function loadHomeData(): Promise<Partial<HomeData> | null> {
  try {
    const response = await fetchCms(`${API_BASE_URL}/home/`);
    if (!response || !response.ok) return null;
    const data = (await response.json()) as Partial<HomeData>;
    // Settings are what every page needs; a payload without them is not an
    // answer worth remembering.
    return data.settings ? data : null;
  } catch {
    return null;
  }
}

const rememberedHomeData = remembered("home", loadHomeData);

export async function getHomeData(): Promise<HomeData> {
  const data = await rememberedHomeData();
  if (!data) return fallbackData;

  return {
    ...fallbackData,
    ...data,
    settings: {
      ...fallbackData.settings,
      ...data.settings,
    },
    why_choose: (data.why_choose ?? fallbackData.why_choose).map((item) => ({
      ...item,
      // Absent on a backend that predates the evidence pages, which reads
      // the same as "nothing filed": the card simply is not a link.
      slug: item.slug ?? "",
      evidence_count: item.evidence_count ?? 0,
    })),
    focus_areas: data.focus_areas?.length
      ? withFocusAreaFallbacks(data.focus_areas)
      : fallbackData.focus_areas,
    opportunities: data.opportunities ?? fallbackData.opportunities,
  };
}

export async function getFocusArea(
  slug: string,
): Promise<FocusAreaDetail | null> {
  const fallback = getFallbackFocusArea(slug);
  if (!fallback) return null;

  try {
    const response = await fetchCms(
      `${API_BASE_URL}/focus-areas/${encodeURIComponent(slug)}/`,
    );
    if (!response || !response.ok) return fallback;

    const data = (await response.json()) as FocusAreaDetail;

    // Preserve newly introduced CMS presentation defaults while an older
    // production API is still being upgraded. API values continue to win.
    return { ...fallback, ...data };
  } catch {
    return fallback;
  }
}

/**
 * Returns null when the request could not be completed, and an array — possibly
 * empty — when it could.
 *
 * The distinction matters: an empty result is a truthful answer ("this area has
 * no projects") and must not be replaced with sample content, while a failed
 * request is the case fallbacks exist for.
 */
/**
 * Every page of a collection, not just the first.
 *
 * The API paginates at twenty. Reading only the first page silently truncated
 * anything longer: the facilities catalogue holds thirty machines, so ten of
 * them had never appeared on the site at all -- present in the CMS, served by
 * the API, and unreachable from every page.
 *
 * The cap exists so a runaway `next` chain cannot hang a page render. Twenty
 * pages is four hundred records, far beyond anything this CMS holds.
 */
const MAX_PAGES = 20;

async function loadCollection<T>(path: string): Promise<T[] | null> {
  try {
    const [pathname, query] = path.split("?", 2);
    let url = `${API_BASE_URL}/${pathname}/${query ? `?${query}` : ""}`;
    const all: T[] = [];

    for (let page = 0; page < MAX_PAGES; page += 1) {
      const response = await fetchCms(url);
      if (!response || !response.ok) return all.length > 0 ? all : null;

      const data = (await response.json()) as
        | T[]
        | { results?: T[]; next?: string | null };
      if (Array.isArray(data)) return [...all, ...data];

      all.push(...(data.results ?? []));
      if (!data.next) return all;
      url = data.next;
    }

    return all;
  } catch {
    return null;
  }
}

// One cache entry per path, built once and reused, so `research` and
// `news?type=event` never share an answer.
const collectionLoaders = new Map<string, () => Promise<unknown[] | null>>();

async function fetchCollection<T>(path: string): Promise<T[] | null> {
  let loader = collectionLoaders.get(path);
  if (!loader) {
    loader = remembered(path, () => loadCollection<T>(path));
    collectionLoaders.set(path, loader);
  }
  return (await loader()) as T[] | null;
}

async function getCollection<T>(path: string): Promise<T[]> {
  return (await fetchCollection<T>(path)) ?? [];
}

/**
 * Profile fields were added after the first release, so a backend that has not
 * yet run migration 0009 omits them. Normalising here keeps every consumer able
 * to read the arrays and strings without guarding each one.
 */
async function fetchFacultyMembers(): Promise<FacultyMember[] | null> {
  const members = await fetchCollection<Partial<FacultyMember>>("faculty");
  if (members === null) return null;

  const list = (value: unknown): string[] =>
    Array.isArray(value) ? value.filter((item): item is string => !!item) : [];

  return members.map((member, index) => ({
    id: member.id ?? index,
    name: member.name ?? "",
    slug: member.slug || slugifyName(member.name ?? String(index)),
    credentials: member.credentials ?? "",
    role: member.role ?? "",
    statement: member.statement ?? "",
    bio: member.bio ?? "",
    email: member.email ?? "",
    phone: member.phone ?? "",
    office: member.office ?? "",
    profile_url: member.profile_url ?? "",
    research_interests: list(member.research_interests),
    education: list(member.education),
    courses_taught: list(member.courses_taught),
    publications: list(member.publications),
    photo: member.photo ?? null,
    focus_areas: member.focus_areas ?? [],
    work_items: (member.work_items ?? []).map((item, position) => ({
      id: item.id ?? position,
      badge: item.badge ?? "",
      title: item.title ?? "",
      meta: item.meta ?? "",
      summary: item.summary ?? "",
      image: item.image ?? null,
      link_url: item.link_url ?? "",
      link_label: item.link_label ?? "",
    })),
    // Absent on a backend that has not been rebuilt yet, which reads the same
    // as no project ticked: the Selected work row is simply left out.
    research_projects: Array.isArray(member.research_projects)
      ? member.research_projects
      : [],
  }));
}

export async function getFacultyMembers(): Promise<FacultyMember[]> {
  return (await fetchFacultyMembers()) ?? [];
}

export type ResearchProjectLookup =
  | { status: "found"; project: ResearchProject }
  | { status: "not-found" }
  | { status: "unavailable" };

/**
 * Resolved from the collection rather than a detail endpoint, so it works
 * against the currently deployed backend without waiting on a viewset change.
 * An empty list means the fetch failed, which is reported separately so a slow
 * API does not present a real project as missing.
 */
export async function getResearchProject(
  slug: string,
): Promise<ResearchProjectLookup> {
  const projects = await fetchCollection<ResearchProjectApi>("research");
  if (projects === null) return { status: "unavailable" };

  const project = projects.find((item) => item.slug === slug);
  if (!project) return { status: "not-found" };

  const fallbackProject = fallbackData.research.find(
    (item) => item.slug === project.slug,
  );
  const relatedAreas =
    project.focus_areas && project.focus_areas.length > 0
      ? project.focus_areas
      : fallbackProject?.focus_areas.length
        ? fallbackProject.focus_areas
        : project.focus_area
          ? [project.focus_area]
          : [];

  return {
    status: "found",
    project: {
      ...project,
      body: Array.isArray(project.body) ? project.body : [],
      focus_areas: withFocusAreaFallbacks(relatedAreas),
    },
  };
}

export type FacultyLookup =
  | { status: "found"; member: FacultyMember }
  | { status: "not-found" }
  | { status: "unavailable" };

/**
 * Looked up from the list rather than a detail endpoint: `slug` only exists on
 * the backend once migration 0009 is applied, and the normaliser above derives
 * one from the name until then, so this keeps profile links working either way.
 *
 * An empty list means the fetch failed or timed out — a site with no faculty
 * would not be linking to a profile — so that case is reported as unavailable
 * rather than not-found. Otherwise a slow API would tell visitors that a real
 * member of staff does not exist.
 */
export async function getFacultyMember(slug: string): Promise<FacultyLookup> {
  const members = await fetchFacultyMembers();
  if (members === null) return { status: "unavailable" };

  const member = members.find((item) => item.slug === slug);
  return member ? { status: "found", member } : { status: "not-found" };
}

function slugifyName(value: string): string {
  return value
    .toLowerCase()
    .normalize("NFD")
    .replace(/[̀-ͯ]/g, "")
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "");
}

async function fetchNewsEvents(): Promise<NewsEvent[] | null> {
  const items = await fetchCollection<Partial<NewsEvent>>("news");
  if (items === null) return null;

  return items.map((item, index) => ({
    id: item.id ?? index,
    content_type: item.content_type ?? "news",
    mission: item.mission ?? "",
    category: item.category ?? "",
    title: item.title ?? "",
    slug: item.slug ?? "",
    author: item.author ?? "",
    excerpt: item.excerpt ?? "",
    // `body` was rich-text HTML before it became a list of blocks; anything
    // that is not already a list is ignored rather than rendered as a string.
    body: Array.isArray(item.body) ? item.body : [],
    image: item.image ?? null,
    image_wide: item.image_wide ?? item.image ?? null,
    gallery: Array.isArray(item.gallery) ? item.gallery : [],
    gallery_in_body: item.gallery_in_body ?? false,
    card_media: Array.isArray(item.card_media)
      ? item.card_media.filter((url): url is string => !!url)
      : [item.image].filter((url): url is string => !!url),
    has_video: item.has_video ?? false,
    announce: item.announce ?? false,
    announcement_cta: item.announcement_cta ?? "",
    announcement_url: item.announcement_url ?? "",
    venue: item.venue ?? "",
    event_date: item.event_date ?? null,
    event_end_date: item.event_end_date ?? null,
    published_at: item.published_at ?? "",
    period: item.period ?? "",
  }));
}

/**
 * Questions this site already answers elsewhere.
 *
 * The CMS holds the full list, filed by `seed_faq_questions`, and every entry
 * there arrives with a blank answer on purpose: tuition, entry requirements,
 * intake numbers and accreditation are facts about this program, and guessing
 * at them on a public university page is worse than saying nothing. Those stay
 * blank until the program writes them.
 *
 * These are the other kind -- questions whose answers are already published on
 * this site, in the curriculum, the focus areas, the research pages and the
 * footer. Restating them here invents nothing, and it means the page is useful
 * before anyone has opened Wagtail and while the API is unreachable.
 *
 * The CMS wins whenever it has anything to say: one answered question there
 * replaces this list entirely, rather than the two being merged, so an author
 * never has to fight a hard-coded answer they cannot see.
 */
const fallbackFaqs: FaqItem[] = [
  [
    "program",
    "Program",
    "Is mechanical engineering still relevant in the age of artificial intelligence?",
    "<p>Yes. AI is transforming many fields, but the core principles and applications of mechanical engineering remain vital, for several reasons.</p>" +
      "<p><strong>Design and manufacturing.</strong> Mechanical engineers design and develop physical products, machinery and systems. AI can optimise those processes, but the fundamental expertise in materials, mechanics, thermodynamics and manufacturing technique is what makes the object exist.</p>" +
      "<p><strong>Integration with AI technologies.</strong> Mechanical engineers contribute to intelligent systems — autonomous robots, intelligent manufacturing equipment, aerospace vehicles — working alongside AI specialists to embed sensors, actuate systems and develop control algorithms for physical devices.</p>" +
      "<p><strong>Robotics and automation.</strong> Robotics is the clearest intersection of the two. Mechanical engineers design the robotic systems, the mechanical components and the automation processes that AI then controls, perceives with and decides through.</p>" +
      "<p><strong>Energy and sustainable technologies.</strong> Mechanical engineers are central to renewable energy — solar, wind, geothermal — as well as storage and efficient thermodynamic systems. AI adds predictive maintenance, optimisation and data analysis on top; the domain expertise stays essential.</p>" +
      "<p><strong>Physical systems and materials.</strong> Understanding physical properties, material behaviour and thermodynamics is fundamental to the discipline. AI supports that work rather than removing the need for it.</p>" +
      "<p><strong>Innovation and problem solving.</strong> Engineers use physical principles to solve real problems. AI assists data-driven decisions, but human insight rooted in mechanical principles is indispensable.</p>" +
      "<p>In short, AI is a powerful tool that complements and enhances mechanical engineering rather than replacing it — and the engineers who use it will be at the forefront of what comes next.</p>",
  ],
  [
    "program",
    "Program",
    "Why should I choose mechanical engineering as my major?",
    "<p>Each of the program's four areas of focus answers that differently.</p>" +
      "<p><strong>Design and Manufacturing Process.</strong> You get to create innovative products and solutions, designing everything from everyday objects to complex machines. The skills are valued across automotive, aerospace, robotics and consumer electronics, and the work is hands-on — you see your ideas become prototypes and finished products.</p>" +
      "<p><strong>Thermofluid and Energy Systems.</strong> The science behind generating and transferring energy: renewables, HVAC, thermal management. You can contribute to global energy challenges by designing efficient systems that reduce waste, and as the world shifts toward greener solutions this opens work on solar power, wind turbines and energy-efficient buildings.</p>" +
      "<p><strong>Mechatronic and Automation Systems.</strong> You learn to integrate mechanical, electronic and computer systems, leading toward robotics, automation and smart manufacturing. As industry moves toward Industry 4.0 these skills are in demand, and you develop the ability to build intelligent machines that improve productivity and safety.</p>" +
      "<p><strong>Engineering Compliance and Management.</strong> Engineers also ensure designs and products meet safety standards, regulations and environmental requirements, and can take on managerial roles overseeing projects, teams and production. That combination of technical and management skill prepares you for leadership.</p>" +
      "<p>Taken together: creative design, sustainable energy, cutting-edge automation and the leadership to carry them — a versatile field with real room to make a difference.</p>",
  ],
  [
    "program",
    "Program",
    "How long is the ME program?",
    "Four years, taught over eight semesters. The first year is Foundations and discovery, worth 36 credits, and is designed to build mathematical confidence, engineering intuition and essential workshop skills before the later years move toward integrated design and professional practice.",
  ],
  [
    "program",
    "Program",
    "What are DMP, TES, MAS and ECM, and do I have to choose one?",
    "They are the program's four areas of focus: Design and Manufacturing Process, Thermofluid and Energy System, Mechatronic and Automation System, and Engineering Compliance and Management. They organise expertise without limiting collaboration across disciplines, and they are taught as course families you will meet as classes with credits — not as a track you must pick at the door.",
  ],
  [
    "learning",
    "Teaching & learning",
    "Will I do practical work, or is it mostly theory?",
    "Both. The four areas of focus run through the laboratories as well as the curriculum, and the first year already includes essential workshop skills. The program's research is built and tested in the ME laboratory rather than only written about.",
  ],
  [
    "learning",
    "Teaching & learning",
    "Can I do research as an undergraduate?",
    "The program runs active research projects in all four areas — among them an automated cooling and spraying system, composite particle board from agricultural residue and waste plastics, non-intrusive load monitoring, and metal recycling. Each project is published on the research pages with what it is trying to do.",
  ],
  [
    "careers",
    "Careers",
    "What kind of work does this prepare me for?",
    "The four areas point at different directions of practice: design and manufacturing, thermofluids and energy systems, mechatronics and automation, and engineering compliance and management. Current research spans agricultural machinery, materials made from local residue, and energy monitoring, which is a fair picture of the range.",
  ],
  [
    "careers",
    "Careers",
    "Does the program work with industry?",
    "Yes. The program works with academic institutions, industry, government and the communities around it under a quadruple-helix model, so that teaching, research and graduates answer real national needs. Industry partners scope real problems as student projects, host internships, and use the laboratories for testing and prototyping.",
  ],
  [
    "facilities",
    "Facilities",
    "Where is the ME program based?",
    "Mechanical Engineering sits in the Faculty of Engineering at the Royal University of Phnom Penh, on Russian Federation Boulevard (110), Phnom Penh, Cambodia.",
  ],
].map(([category, category_label, question, answer], index) => ({
  id: -(index + 1),
  sort_order: index,
  category,
  category_label,
  question,
  // Longer answers arrive as their own markup; short ones are a bare sentence
  // and get the paragraph the page expects.
  answer: answer.startsWith("<") ? answer : `<p>${answer}</p>`,
}));

/**
 * Only answered, published questions ever leave the API -- the backend
 * withholds a question whose answer is blank -- so an empty result means the
 * program has not written any answer yet, or the API could not be reached.
 * Either way the approved set above is better than a blank page.
 */
export async function getFaqs(): Promise<FaqItem[]> {
  const faqs = await getCollection<FaqItem>("faqs");
  return faqs.length > 0 ? faqs : fallbackFaqs;
}

export function getNewsEvents(): Promise<NewsEvent[]> {
  return fetchNewsEvents().then((items) => items ?? []);
}

/**
 * The event the corner announcement card should show, or nothing.
 *
 * The rule was already written in the CMS field's own help text -- "surfaces
 * this entry in the small card... an event stops showing once its date has
 * passed" -- it simply was never applied. The card used to carry a hard-coded
 * date, which is how it came to be advertising an open house five days after
 * it happened.
 *
 * Soonest first among those still to come, so ticking a second event queues it
 * rather than fighting over the corner.
 */
export async function getAnnouncedEvent(): Promise<NewsEvent | null> {
  const items = await fetchNewsEvents();
  if (items === null) return null;

  const startOfToday = new Date();
  startOfToday.setHours(0, 0, 0, 0);

  const when = (item: NewsEvent) => Date.parse(item.event_date ?? "");
  // A multi-day event is still on while it runs, so the end date decides.
  const finishes = (item: NewsEvent) =>
    Date.parse(item.event_end_date ?? "") || when(item);

  const upcoming = items
    .filter((item) => item.announce && item.content_type === "event")
    .filter((item) => !Number.isNaN(when(item)))
    .filter((item) => finishes(item) >= startOfToday.getTime())
    .sort((a, b) => when(a) - when(b));

  return upcoming[0] ?? null;
}

export type NewsEventLookup =
  | { status: "found"; story: NewsEvent }
  | { status: "not-found" }
  | { status: "unavailable" };

/**
 * An empty list means the fetch failed rather than that the story is missing,
 * so a slow API reports a temporary problem instead of a 404 for real content.
 */
export async function getNewsEvent(slug: string): Promise<NewsEventLookup> {
  const items = await fetchNewsEvents();
  if (items === null) return { status: "unavailable" };

  const story = items.find((item) => item.slug === slug);
  return story ? { status: "found", story } : { status: "not-found" };
}

export type OpportunityLookup =
  | { status: "found"; opportunity: Opportunity }
  | { status: "not-found" }
  | { status: "unavailable" };

/**
 * Fetched from the collection rather than the home payload, which falls back
 * to sample data on failure and so cannot tell a broken API from a missing
 * posting. A null list means the fetch failed, and a slow API must never turn
 * a real posting into a 404.
 */
export async function getOpportunity(slug: string): Promise<OpportunityLookup> {
  const items = await fetchCollection<Opportunity>("opportunities");
  if (items === null) return { status: "unavailable" };

  const opportunity = items.find((item) => item.slug === slug);
  return opportunity
    ? { status: "found", opportunity }
    : { status: "not-found" };
}

export async function getFacilities(): Promise<Facility[]> {
  const items = await getCollection<Partial<Facility>>("facilities");
  // focus_areas is absent on a backend that has not yet been rebuilt, and the
  // catalogue filters on it, so it is normalised to an array here rather than
  // guarded at every use.
  return items.map((item, index) => ({
    id: item.id ?? index,
    name: item.name ?? "",
    description: item.description ?? "",
    reference_url: item.reference_url ?? "",
    availability_status: item.availability_status ?? "available",
    availability_label: item.availability_label ?? "Available",
    focus_areas: Array.isArray(item.focus_areas) ? item.focus_areas : [],
    image: item.image ?? null,
    // Both absent until the backend carrying machine pages is deployed, which
    // reads as "no page to link to" -- the catalogue then behaves as it did.
    slug: item.slug ?? "",
    has_detail: item.has_detail ?? false,
  }));
}

export type FacilityLookup =
  | { status: "found"; facility: FacilityDetail }
  | { status: "not-found" }
  | { status: "unavailable" };

/**
 * One machine and its write-up.
 *
 * Fetched from the detail endpoint rather than filtered out of the catalogue,
 * because the write-up is only sent for a single machine: thirty of them would
 * make the catalogue response many times its useful size.
 */
export async function getFacility(slug: string): Promise<FacilityLookup> {
  const response = await fetchCms(`${API_BASE_URL}/facilities/${slug}/`);
  if (!response) return { status: "unavailable" };
  if (response.status === 404) return { status: "not-found" };
  if (!response.ok) return { status: "unavailable" };

  try {
    const item = (await response.json()) as Partial<FacilityDetail>;
    if (!item.name) return { status: "not-found" };
    return {
      status: "found",
      facility: {
        id: item.id,
        name: item.name,
        slug: item.slug ?? slug,
        description: item.description ?? "",
        reference_url: item.reference_url ?? "",
        availability_status: item.availability_status ?? "available",
        availability_label: item.availability_label ?? "Available",
        focus_areas: Array.isArray(item.focus_areas) ? item.focus_areas : [],
        image: item.image ?? null,
        has_detail: item.has_detail ?? false,
        detail: Array.isArray(item.detail) ? item.detail : [],
      },
    };
  } catch {
    return { status: "unavailable" };
  }
}

export async function getResearchProjects(
  focusCode?: string,
): Promise<ResearchProject[]> {
  const query = focusCode ? `?focus=${encodeURIComponent(focusCode)}` : "";
  const projects = await fetchCollection<ResearchProjectApi>(`research${query}`);

  // Only substitute sample content when the request itself failed. A focus area
  // that genuinely has no published projects must report zero, not borrow one.
  if (projects === null) {
    if (!focusCode) return fallbackData.research;
    return fallbackData.research.filter((project) =>
      project.focus_areas.some((area) => area.code === focusCode),
    );
  }

  return projects.map((project) => {
    const fallbackProject = fallbackData.research.find(
      (item) => item.slug === project.slug,
    );
    const relatedAreas =
      project.focus_areas && project.focus_areas.length > 0
        ? project.focus_areas
        : fallbackProject?.focus_areas.length
          ? fallbackProject.focus_areas
          : project.focus_area
            ? [project.focus_area]
            : [];

    return {
      ...project,
      focus_areas: withFocusAreaFallbacks(relatedAreas),
      // Absent on a backend that predates the landing-page panel, which reads
      // the same as "not featured": the band is simply left out.
      is_featured: project.is_featured ?? false,
      landing_story: Array.isArray(project.landing_story)
        ? project.landing_story
        : [],
      showcase_image: project.showcase_image ?? project.image ?? null,
      platform_url: project.platform_url ?? "",
      platform_label: project.platform_label ?? "",
    };
  });
}

/**
 * Projects for the landing page's research band.
 *
 * The landing page explains the discipline with borrowed pictures of
 * telescopes, Mars rovers and a 3D-printed car -- all credited to somebody
 * else. What it lacked was anything this program built itself, which is what
 * the band is for.
 *
 * Every project is a candidate, because the band is a sample of the research
 * page rather than a separate editorial selection; the band itself decides how
 * many it shows and puts a featured one first. So this is `getResearchProjects`
 * under a name that says what the landing page wants it for.
 */
export async function getFeaturedResearch(): Promise<ResearchProject[]> {
  return getResearchProjects();
}

export type WhyChooseLookup =
  | { status: "found"; reason: WhyChooseDetail }
  | { status: "not-found" }
  | { status: "unavailable" };

/**
 * One reason to choose the program, with the documents behind it.
 *
 * Unlike most of this file there is no offline fallback: the documents are
 * CMS records and an invented one would be the opposite of evidence. When the
 * API cannot be reached the page says so rather than showing a shelf that may
 * not exist.
 */
export async function getWhyChooseItem(slug: string): Promise<WhyChooseLookup> {
  const response = await fetchCms(
    `${API_BASE_URL}/why-choose/${encodeURIComponent(slug)}/`,
  );
  if (!response) return { status: "unavailable" };
  if (response.status === 404) return { status: "not-found" };
  if (!response.ok) return { status: "unavailable" };

  try {
    const data = (await response.json()) as Partial<WhyChooseDetail>;
    return {
      status: "found",
      reason: {
        id: data.id,
        title: data.title ?? "",
        slug: data.slug ?? slug,
        description: data.description ?? "",
        media_kind: data.media_kind ?? "photo",
        image: data.image ?? null,
        evidence_count: data.evidence_count ?? 0,
        evidence_intro: data.evidence_intro ?? "",
        evidence: Array.isArray(data.evidence)
          ? data.evidence.filter((item) => !!item.title)
          : [],
      },
    };
  } catch {
    return { status: "unavailable" };
  }
}
