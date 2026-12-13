from __future__ import annotations

from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
import hashlib
import json
import re
import sys


ROOT = Path(__file__).resolve().parents[1]
TEXT_CHECKSUM_SUFFIXES = {".css", ".html", ".js", ".json", ".md"}
HTML_FILES = sorted(
    [
        path for path in ROOT.rglob("index.html")
        if ".git" not in path.parts and "work" not in path.parts
    ]
    + [
        ROOT / "full-portfolio.html",
        ROOT / "intelligence-officer" / "core-literacy.html",
        ROOT / "intelligence-officer" / "collection-workbench.html",
        ROOT / "intelligence-officer" / "strategy-investigations.html",
        ROOT / "intelligence-officer" / "influence-analysis.html",
        ROOT / "intelligence-officer" / "study.html",
        ROOT / "intelligence-officer" / "sectors.html",
    ]
)


def manifest_digest(path: Path) -> str:
    data = path.read_bytes()
    if path.suffix.lower() in TEXT_CHECKSUM_SUFFIXES:
        data = data.replace(b"\r\n", b"\n").replace(b"\r", b"\n")
    return hashlib.sha256(data).hexdigest()


class PageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.ids: list[str] = []
        self.references: list[tuple[str, str]] = []
        self.blank_links_without_noopener: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        if values.get("id"):
            self.ids.append(values["id"] or "")
        for attribute in ("href", "src", "poster"):
            if values.get(attribute):
                self.references.append((attribute, values[attribute] or ""))
        if tag == "a" and values.get("target") == "_blank":
            rel = set((values.get("rel") or "").split())
            if "noopener" not in rel:
                self.blank_links_without_noopener.append(values.get("href") or "(missing href)")


def local_target(page: Path, reference: str) -> Path | None:
    if not reference or reference.startswith(("#", "data:", "mailto:", "tel:", "javascript:")):
        return None
    parsed = urlsplit(reference)
    if parsed.scheme or parsed.netloc:
        return None
    clean = unquote(parsed.path)
    if not clean:
        return None
    return (ROOT / clean.lstrip("/")) if clean.startswith("/") else (page.parent / clean)


def validate_html(errors: list[str]) -> None:
    for page in HTML_FILES:
        parser = PageParser()
        text = page.read_text(encoding="utf-8")
        parser.feed(text)
        relative = page.relative_to(ROOT).as_posix()
        duplicates = sorted({item for item in parser.ids if parser.ids.count(item) > 1})
        if duplicates:
            errors.append(f"{relative}: duplicate IDs {duplicates}")
        for attribute, reference in parser.references:
            target = local_target(page, reference)
            if target is not None and not target.exists():
                errors.append(f"{relative}: missing {attribute} target {reference}")
            if attribute == "href" and "placeholder" in reference.lower():
                errors.append(f"{relative}: placeholder link {reference}")
        for reference in parser.blank_links_without_noopener:
            errors.append(f"{relative}: target=_blank without rel=noopener ({reference})")


def validate_home(errors: list[str]) -> None:
    text = (ROOT / "index.html").read_text(encoding="utf-8")
    nav = re.search(r'<ul class="nav-links" id="primary-menu">(.*?)</ul>', text, re.S)
    if not nav or nav.group(1).count("<li>") != 15:
        errors.append("index.html: primary navigation must contain exactly fifteen choices")
    if not nav or nav.group(1).count('<li><a href="sysadmin/">SysAdmin</a></li>') != 1:
        errors.append("index.html: expected one SysAdmin academy navigation link")
    for path in ("index.html", "manifest.json", "src/app.js", "styles/main.css", "data/command-glossary.js"):
        if not (ROOT / "sysadmin" / path).is_file():
            errors.append(f"SysAdmin academy: missing runtime file {path}")
    for marker in (
        'id="featured-projects"',
        'id="project-library"',
        'id="skills"',
        'rel="canonical" href="https://mlavoie6927.github.io/"',
        'projects/operation-glass-meridian/',
        'projects/k12-network-operations/',
        'full-portfolio.html',
        'interview/',
        'general-it/',
        'href="git-mb/">GIT &amp; MB</a>',
        'soc-management/',
        'intelligence-officer/',
        'id="general-it"',
        'id="intelligence-officer"',
        'id="space-science"',
        'href="#space-science">Space Science</a>',
        'space-science/',
        'intelligence-officer/collection-workbench.html',
        'intelligence-officer/strategy-investigations.html',
    ):
        if marker not in text:
            errors.append(f"index.html: missing required recruiter-first marker {marker}")
    if "GitHub Profile" in text:
        errors.append("index.html: public GitHub profile button must not be present")
    if nav and 'href="#contact">Contact</a>' in nav.group(1):
        errors.append("index.html: Contact must be replaced by Space Science in the primary navigation")


def validate_full_portfolio(errors: list[str]) -> None:
    text = (ROOT / "full-portfolio.html").read_text(encoding="utf-8")
    nav = re.search(r'<ul class="nav-links" id="primary-menu">(.*?)</ul>', text, re.S)
    if not nav or nav.group(1).count("<li>") < 23:
        errors.append("full-portfolio.html: complete legacy navigation was not restored")
    for marker in (
        'id="soc-projects"',
        'id="wazuh-elk"',
        'id="detection-rules"',
        'id="gcp-labs"',
        'id="windows-hardening"',
        'id="scripting-projects"',
        'id="cpp-projects"',
        'id="network-server-lab"',
        'id="digital-forensics"',
        'id="ethical-hacking"',
        'id="network-engineering"',
        'id="firewall-security"',
        'id="security-stacks"',
        'id="cryptography"',
        'id="securityplus-study-guide"',
        'id="certificates"',
        'id="public-recognition"',
        'interview/',
        'general-it/',
        'soc-management/',
        'id="general-it"',
        'class8-lab/',
        'id="class8-engineering"',
        'href="#class8-engineering">CDL</a>',
        'science/',
        'id="science"',
        'geology/',
        'id="geology"',
    ):
        if marker not in text:
            errors.append(f"full-portfolio.html: missing recovered section marker {marker}")


def validate_general_it(errors: list[str]) -> None:
    base = ROOT / "general-it"
    html = (base / "index.html").read_text(encoding="utf-8")
    css = (base / "general-it.css").read_text(encoding="utf-8")
    scripts = "\n".join(
        (base / name).read_text(encoding="utf-8")
        for name in ("data.js", "general-it.js")
    )

    for marker in (
        "General IT Field Desk",
        "1,000 common IT problems and fixes",
        "100 interview Q&amp;A",
        "The FIELD troubleshooting loop",
        "Twenty technical domains × ten issue families × five support contexts",
        "Escalate a decision, not a mystery",
        "Do not bypass MFA, endpoint protection, certificate warnings, encryption, access controls, or change approval",
        'id="problem-search"',
        'id="problem-category"',
        'id="problem-context"',
        'id="problem-pattern"',
        'id="interview-search"',
        'id="random-question"',
        'id="it-menu-toggle"',
        'href="../full-portfolio.html#general-it"',
    ):
        if marker not in html:
            errors.append(f"General IT Field Desk: missing marker {marker}")

    for marker in (
        "@media(max-width:850px)",
        ".problem-card",
        ".interview-card",
        ".it-menu.is-open",
    ):
        if marker not in css:
            errors.append(f"General IT Field Desk: missing responsive style marker {marker}")

    for marker in (
        "window.GENERAL_IT_DATA",
        "Expected 1000 IT problems",
        "Expected 100 help-desk interview questions",
        "setLibraryView",
        "filteredProblems",
        "filteredInterviews",
    ):
        if marker not in scripts:
            errors.append(f"General IT Field Desk: missing application marker {marker}")

    without_comments = re.sub(r"/\*.*?\*/|//[^\n]*", "", scripts, flags=re.S)
    for label, pattern in {
        "fetch calls": r"(?<![\w])fetch\s*\(",
        "XMLHttpRequest": r"new\s+XMLHttpRequest",
        "WebSocket": r"new\s+WebSocket\s*\(",
        "localStorage": r"localStorage",
        "sessionStorage": r"sessionStorage",
        "eval": r"(?<![\w])eval\s*\(",
        "Function constructor": r"new\s+Function\s*\(",
    }.items():
        if re.search(pattern, without_comments):
            errors.append(f"General IT Field Desk: forbidden {label}")

    for page_name in ("index.html", "full-portfolio.html"):
        if "general-it/" not in (ROOT / page_name).read_text(encoding="utf-8"):
            errors.append(f"General IT Field Desk: missing navigation link from {page_name}")
    if "https://mlavoie6927.github.io/general-it/" not in (ROOT / "sitemap.xml").read_text(encoding="utf-8"):
        errors.append("General IT Field Desk: sitemap URL is missing")


def validate_class8_lab(errors: list[str]) -> None:
    shell = ROOT / "class8-lab"
    source = ROOT / "atlas-class8"
    academy = ROOT / "atlas-cdl"
    safety = ROOT / "atlas-class-a-cdl"
    hazard = ROOT / "cdl-hazard-map"
    html = (shell / "index.html").read_text(encoding="utf-8")
    css = (shell / "class8-lab.css").read_text(encoding="utf-8")
    script = (shell / "class8-lab.js").read_text(encoding="utf-8")
    data = (shell / "cdl-study-data.js").read_text(encoding="utf-8")

    required_shell_files = (
        shell / "index.html",
        shell / "class8-lab.css",
        shell / "class8-lab.js",
        shell / "cdl-study-data.js",
        shell / "INTEGRATION_NOTES.md",
    )
    for path in required_shell_files:
        if not path.exists():
            errors.append(f"Class 8 lab: missing {path.relative_to(ROOT).as_posix()}")

    for marker in (
        "Class 8 Engineering &amp; CDL Lab",
        'id="class8-menu-toggle"',
        'id="studio"',
        'id="cdl-academy"',
        'id="cdl-study"',
        'id="cdl-safety"',
        'id="cdl-hazard-map"',
        'id="permit-study-path"',
        'id="cdl-results"',
        'id="mini-exam"',
        'id="gallery"',
        'data-atlas-class8',
        'data-atlas-src="../atlas-class8/index.html?embed=1#explorer"',
        'src="../atlas-class8/integration/atlas-embed.js?v=3.0.0"',
        'data-atlas-cdl-embed',
        'src="../atlas-cdl/index.html#dashboard"',
        'src="../atlas-cdl/integration/atlas-cdl-embed.js?v=1.0.0"',
        'src="../atlas-class-a-cdl/index.html"',
        'href="../atlas-class-a-cdl/"',
        'src="../cdl-hazard-map/index.html?embed=1"',
        'href="../cdl-hazard-map/"',
        'href="../full-portfolio.html#class8-engineering"',
        "A1C5004457656C7028584B833BA3F8E2A22E28287716F0C26EB02F5B3FE478F0",
        "2026 CDL Learner's Permit Center",
        "Build from the permit foundation to complete Class A practice.",
        "264 original questions across General Knowledge",
        "Know exactly what this permit guide covers.",
        "Class A endorsements",
        "Confirm class and endorsements",
        "Practice, not an official examination.",
        "COMPLETE QUESTION &amp; ANSWER LIBRARY",
        "Optional random flash drill",
        "Turn CDL knowledge into safer operating decisions.",
        "<strong>222</strong>",
        "Class A operating scenarios",
        "Educational system—not truck GPS.",
        "See the restriction before the road becomes a trap.",
        "Visual atlas—not truck navigation.",
        "Named road profiles",
    ):
        if marker not in html:
            errors.append(f"Class 8 lab: missing page marker {marker}")

    for marker in (
        ".class8-menu-toggle",
        ".studio-frame-shell",
        ".cdl-academy-section",
        ".study-track-comparison",
        ".academy-frame-shell",
        ".safety-studio-section",
        ".safety-capability-grid",
        ".safety-frame-shell",
        ".hazard-atlas-section",
        ".hazard-frame-shell",
        ".cdl-question-card",
        ".question-library-heading",
        ".permit-scope-heading",
        ".permit-study-path",
        ".mini-exam",
        ".preview-gallery",
        "@media (max-width:1120px)",
        "@media (max-width:560px)",
        "prefers-reduced-motion",
    ):
        if marker not in css:
            errors.append(f"Class 8 lab: missing responsive style marker {marker}")

    for marker in (
        "atlas-class8-cdl-reviewed-v1",
        "filteredQuestions",
        "renderQuestions",
        "chooseFlash",
        "renderMiniExam",
        "grade-mini-exam",
        "class8-menu-toggle",
    ):
        if marker not in script:
            errors.append(f"Class 8 lab: missing interaction marker {marker}")
    if "window.scrollTo" in script or "scrollIntoView" in script:
        errors.append("Class 8 lab: navigation must not repeatedly force the page scroll position")

    question_matches = re.findall(r"\[\d+,'(general|air|combination)'", data)
    if len(question_matches) != 70:
        errors.append(f"Class 8 lab: expected 70 CDL study questions, found {len(question_matches)}")
    for category, expected in (("general", 35), ("air", 20), ("combination", 15)):
        actual = question_matches.count(category)
        if actual != expected:
            errors.append(f"Class 8 lab: expected {expected} {category} questions, found {actual}")
    if data.count("Object.freeze({question:") != 5:
        errors.append("Class 8 lab: five-question mini exam is incomplete")
    for marker in (
        "FMCSA — State CDL manuals",
        "49 CFR 393.75 — Tires",
        "Arkansas CDL testing and study guides",
        "Tennessee commercial driver license",
    ):
        if marker not in data:
            errors.append(f"Class 8 lab: missing official source marker {marker}")

    wrapper_without_comments = re.sub(r"/\*.*?\*/|//[^\n]*", "", script + "\n" + data, flags=re.S)
    for label, pattern in {
        "fetch calls": r"(?<![\w])fetch\s*\(",
        "XMLHttpRequest": r"new\s+XMLHttpRequest",
        "WebSocket": r"new\s+WebSocket\s*\(",
        "eval": r"(?<![\w])eval\s*\(",
        "Function constructor": r"new\s+Function\s*\(",
    }.items():
        if re.search(pattern, wrapper_without_comments):
            errors.append(f"Class 8 lab: forbidden {label}")

    required_source_files = (
        "index.html",
        "assets/styles.css",
        "assets/v3.css",
        "js/catalog.js",
        "js/training-data.js",
        "js/blueprints.js",
        "js/component-art.js",
        "js/simulations.js",
        "js/app.js",
        "js/v3-labs.js",
        "js/embed-frame.js",
        "integration/atlas-embed.js",
        "tests/test_math.js",
        "tests/validate_data.js",
        "ARCHITECTURE.md",
        "README.md",
        "SHA256.txt",
    )
    for relative in required_source_files:
        if not (source / relative).exists():
            errors.append(f"Class 8 source package: missing {relative}")

    manifest_path = source / "SHA256.txt"
    manifest_entries: list[tuple[str, str]] = []
    for line in manifest_path.read_text(encoding="utf-8").splitlines():
        match = re.fullmatch(r"([0-9a-f]{64})  (.+)", line.strip())
        if match:
            manifest_entries.append((match.group(1), match.group(2)))
    if len(manifest_entries) != 31:
        errors.append(f"Class 8 source package: expected 31 checksum entries, found {len(manifest_entries)}")
    for expected, relative in manifest_entries:
        path = source / relative
        if not path.is_file():
            errors.append(f"Class 8 source package: manifest target missing {relative}")
            continue
        actual = hashlib.sha256(path.read_bytes()).hexdigest()
        if actual != expected:
            errors.append(f"Class 8 source package: checksum mismatch for {relative}")

    package_scripts = "\n".join(path.read_text(encoding="utf-8") for path in (source / "js").glob("*.js"))
    package_scripts += "\n" + (source / "integration" / "atlas-embed.js").read_text(encoding="utf-8")
    package_without_comments = re.sub(r"/\*.*?\*/|//[^\n]*", "", package_scripts, flags=re.S)
    for label, pattern in {
        "fetch calls": r"(?<![\w])fetch\s*\(",
        "XMLHttpRequest": r"new\s+XMLHttpRequest",
        "WebSocket": r"new\s+WebSocket\s*\(",
        "eval": r"(?<![\w])eval\s*\(",
        "Function constructor": r"new\s+Function\s*\(",
    }.items():
        if re.search(pattern, package_without_comments):
            errors.append(f"Class 8 source package: forbidden {label}")

    required_academy_files = (
        "index.html",
        "app/styles.css",
        "app/app.js",
        "data/questions-source.txt",
        "data/questions.json",
        "data/questions.js",
        "integration/atlas-cdl-embed.js",
        "docs/SOURCES.md",
        "docs/CONTENT_REVIEW.md",
        "tests/validate_bank.py",
        "README.md",
        "CODEX_HANDOFF.md",
        "SHA256SUMS.txt",
        "SHA256SUMS.source.txt",
        "preview-desktop.png",
        "preview-mobile.png",
    )
    for relative in required_academy_files:
        if not (academy / relative).exists():
            errors.append(f"CDL Exam Academy: missing {relative}")

    academy_manifest = academy / "SHA256SUMS.txt"
    academy_source_manifest = academy / "SHA256SUMS.source.txt"
    if academy_source_manifest.exists():
        source_manifest_hash = hashlib.sha256(academy_source_manifest.read_bytes()).hexdigest()
        if source_manifest_hash != "25fbe20d3e30cd757a0ef9a2ce78eb46a7c429fccf515e4483e01859a67efd7b":
            errors.append("CDL Exam Academy: original source manifest was changed")
    if academy_manifest.exists():
        academy_manifest_entries: list[tuple[str, str]] = []
        for line in academy_manifest.read_text(encoding="utf-8").splitlines():
            match = re.fullmatch(r"([0-9a-f]{64})  (.+)", line.strip())
            if match:
                academy_manifest_entries.append((match.group(1), match.group(2)))
        if len(academy_manifest_entries) != 22:
            errors.append(
                f"CDL Exam Academy: expected 22 checksum entries, found {len(academy_manifest_entries)}"
            )
        for expected, relative in academy_manifest_entries:
            path = academy / relative
            if not path.is_file():
                errors.append(f"CDL Exam Academy: manifest target missing {relative}")
                continue
            actual = hashlib.sha256(path.read_bytes()).hexdigest()
            if actual != expected:
                errors.append(f"CDL Exam Academy: checksum mismatch for {relative}")

    academy_json = academy / "data" / "questions.json"
    if academy_json.exists():
        bank = json.loads(academy_json.read_text(encoding="utf-8"))
        questions = bank.get("questions", [])
        if len(questions) != 300:
            errors.append(f"CDL Exam Academy: expected 300 questions, found {len(questions)}")
        expected_sections = {
            "General": 77,
            "Cargo": 25,
            "Air": 49,
            "Combination": 38,
            "Doubles": 15,
            "Tank": 15,
            "Hazmat": 25,
            "Passenger": 18,
            "School": 18,
            "Inspection": 20,
        }
        actual_sections = {
            section: sum(1 for question in questions if question.get("section") == section)
            for section in expected_sections
        }
        if actual_sections != expected_sections:
            errors.append(f"CDL Exam Academy: category counts differ: {actual_sections}")
        class_a_sections = {
            "General", "Cargo", "Air", "Combination", "Doubles", "Tank", "Hazmat", "Inspection"
        }
        class_a_count = sum(1 for question in questions if question.get("section") in class_a_sections)
        if class_a_count != 264:
            errors.append(f"CDL Exam Academy: expected 264 Class A-public questions, found {class_a_count}")
        ids = [question.get("id") for question in questions]
        stems = [str(question.get("question", "")).casefold() for question in questions]
        if len(set(ids)) != len(ids):
            errors.append("CDL Exam Academy: duplicate question IDs")
        if len(set(stems)) != len(stems):
            errors.append("CDL Exam Academy: duplicate question stems")
        for index, question in enumerate(questions, start=1):
            options = question.get("options", [])
            answer = question.get("answer")
            if len(options) != 4 or len(set(options)) != 4:
                errors.append(f"CDL Exam Academy: question {index} needs four unique options")
            if not isinstance(answer, int) or answer not in range(4):
                errors.append(f"CDL Exam Academy: question {index} has an invalid answer index")
            if question.get("original") is not True:
                errors.append(f"CDL Exam Academy: question {index} lacks original-content marker")
            if question.get("reviewStatus") != "author_review_required":
                errors.append(f"CDL Exam Academy: question {index} overstates review status")
            for field in ("topic", "question", "explanation", "sourceId"):
                if not str(question.get(field, "")).strip():
                    errors.append(f"CDL Exam Academy: question {index} missing {field}")

    academy_scripts = []
    for relative in (
        "data/questions.js",
        "app/app.js",
        "integration/atlas-cdl-embed.js",
    ):
        path = academy / relative
        if path.exists():
            academy_scripts.append(path.read_text(encoding="utf-8"))
    academy_without_comments = re.sub(
        r"/\*.*?\*/|//[^\n]*", "", "\n".join(academy_scripts), flags=re.S
    )
    for label, pattern in {
        "fetch calls": r"(?<![\w])fetch\s*\(",
        "XMLHttpRequest": r"new\s+XMLHttpRequest",
        "WebSocket": r"new\s+WebSocket\s*\(",
        "eval": r"(?<![\w])eval\s*\(",
        "Function constructor": r"new\s+Function\s*\(",
    }.items():
        if re.search(pattern, academy_without_comments):
            errors.append(f"CDL Exam Academy: forbidden {label}")

    required_safety_files = (
        "index.html",
        "assets/styles.css",
        "js/catalog.js",
        "js/quiz.js",
        "js/logic.js",
        "js/app.js",
        "docs/catalog.json",
        "docs/desktop-preview.png",
        "docs/mobile-preview.png",
        "docs/reports-preview.png",
        "docs/RESEARCH_NOTES.md",
        "tests/test-logic.cjs",
        "README.md",
        "SHA256SUMS.txt",
    )
    for relative in required_safety_files:
        if not (safety / relative).exists():
            errors.append(f"Class A CDL Safety Studio: missing {relative}")

    safety_manifest = safety / "SHA256SUMS.txt"
    if safety_manifest.exists():
        if hashlib.sha256(safety_manifest.read_bytes()).hexdigest() != (
            "f5394d68b04c20ab8280a73694f4f5c7078a391edfd35b7d87b13ab51572759b"
        ):
            errors.append("Class A CDL Safety Studio: supplied manifest was changed")
        safety_manifest_entries: list[tuple[str, str]] = []
        for line in safety_manifest.read_text(encoding="utf-8").splitlines():
            match = re.fullmatch(r"([0-9a-f]{64})\s+(.+)", line.strip())
            if match:
                safety_manifest_entries.append((match.group(1), match.group(2)))
        if len(safety_manifest_entries) != 20:
            errors.append(
                "Class A CDL Safety Studio: expected 20 checksum entries, "
                f"found {len(safety_manifest_entries)}"
            )
        for expected, relative in safety_manifest_entries:
            path = safety / relative
            if not path.is_file():
                errors.append(f"Class A CDL Safety Studio: manifest target missing {relative}")
                continue
            actual = hashlib.sha256(path.read_bytes()).hexdigest()
            if actual != expected:
                errors.append(f"Class A CDL Safety Studio: checksum mismatch for {relative}")

    safety_catalog = safety / "docs" / "catalog.json"
    if safety_catalog.exists():
        safety_data = json.loads(safety_catalog.read_text(encoding="utf-8"))
        if len(safety_data.get("scenarios", [])) != 222:
            errors.append("Class A CDL Safety Studio: expected 222 scenarios")
        if len(safety_data.get("categories", [])) != 14:
            errors.append("Class A CDL Safety Studio: expected 14 categories")
        if len(safety_data.get("sources", [])) != 16:
            errors.append("Class A CDL Safety Studio: expected 16 source records")

    safety_quiz = safety / "js" / "quiz.js"
    safety_app = safety / "js" / "app.js"
    if safety_quiz.exists() and len(re.findall(r"\{id:'Q\d+'", safety_quiz.read_text(encoding="utf-8"))) != 24:
        errors.append("Class A CDL Safety Studio: expected 24 decision drills")
    if safety_app.exists():
        safety_app_text = safety_app.read_text(encoding="utf-8")
        checklist = re.search(r"const CHECK_ITEMS=\[(.*?)\];", safety_app_text, re.S)
        if not checklist or len(re.findall(r"^\s*'", checklist.group(1), re.M)) != 28:
            errors.append("Class A CDL Safety Studio: expected 28 readiness checks")

    safety_scripts = "\n".join(
        (safety / "js" / name).read_text(encoding="utf-8")
        for name in ("catalog.js", "quiz.js", "logic.js", "app.js")
        if (safety / "js" / name).exists()
    )
    safety_without_comments = re.sub(r"/\*.*?\*/|//[^\n]*", "", safety_scripts, flags=re.S)
    for label, pattern in {
        "fetch calls": r"(?<![\w])fetch\s*\(",
        "XMLHttpRequest": r"new\s+XMLHttpRequest",
        "WebSocket": r"new\s+WebSocket\s*\(",
        "eval": r"(?<![\w])eval\s*\(",
        "Function constructor": r"new\s+Function\s*\(",
    }.items():
        if re.search(pattern, safety_without_comments):
            errors.append(f"Class A CDL Safety Studio: forbidden {label}")

    required_hazard_files = (
        "index.html",
        "assets/css/atlas.css",
        "assets/data/hazards.json",
        "assets/data/road-traps.json",
        "assets/data/us-state-geometry.json",
        "assets/js/geography.js",
        "assets/js/hazards.js",
        "assets/js/road-traps.js",
        "assets/js/atlas.js",
        "assets/js/trap-engine.js",
        "docs/SOURCE_REGISTER.md",
        "docs/GPS_TRAP_SOURCES.md",
        "docs/desktop-v1.1.png",
        "docs/mobile-v1.1.png",
        "tests/test_data.py",
        "tests/test_road_traps.py",
        "README.md",
        "SHA256SUMS.txt",
    )
    for relative in required_hazard_files:
        if not (hazard / relative).exists():
            errors.append(f"Class A CDL Hazard Atlas: missing {relative}")

    hazard_manifest = hazard / "SHA256SUMS.txt"
    if hazard_manifest.exists():
        if hashlib.sha256(hazard_manifest.read_bytes()).hexdigest() != (
            "cacf3faa1270581bc3ea501ad25dff84eb5011a7c6a48a22b3ac024a05cd6611"
        ):
            errors.append("Class A CDL Hazard Atlas: supplied manifest was changed")
        hazard_manifest_entries: list[tuple[str, str]] = []
        for line in hazard_manifest.read_text(encoding="utf-8").splitlines():
            match = re.fullmatch(r"([0-9a-f]{64})\s+(.+)", line.strip())
            if match:
                hazard_manifest_entries.append((match.group(1), match.group(2)))
        if len(hazard_manifest_entries) != 28:
            errors.append(
                "Class A CDL Hazard Atlas: expected 28 checksum entries, "
                f"found {len(hazard_manifest_entries)}"
            )
        for expected, relative in hazard_manifest_entries:
            path = hazard / relative
            if not path.is_file():
                errors.append(f"Class A CDL Hazard Atlas: manifest target missing {relative}")
                continue
            actual = hashlib.sha256(path.read_bytes()).hexdigest()
            if actual != expected:
                errors.append(f"Class A CDL Hazard Atlas: checksum mismatch for {relative}")

    hazard_data_path = hazard / "assets" / "data" / "hazards.json"
    road_data_path = hazard / "assets" / "data" / "road-traps.json"
    geography_path = hazard / "assets" / "data" / "us-state-geometry.json"
    if hazard_data_path.exists() and len(json.loads(hazard_data_path.read_text(encoding="utf-8"))) != 80:
        errors.append("Class A CDL Hazard Atlas: expected 80 mapped location records")
    if road_data_path.exists() and len(json.loads(road_data_path.read_text(encoding="utf-8"))) != 30:
        errors.append("Class A CDL Hazard Atlas: expected 30 named-road profiles")
    if geography_path.exists():
        geography = json.loads(geography_path.read_text(encoding="utf-8"))
        if len(geography.get("states", [])) != 51:
            errors.append("Class A CDL Hazard Atlas: expected 50 states plus Washington, D.C.")

    hazard_scripts = "\n".join(
        (hazard / "assets" / "js" / name).read_text(encoding="utf-8")
        for name in ("geography.js", "hazards.js", "road-traps.js", "atlas.js", "trap-engine.js")
        if (hazard / "assets" / "js" / name).exists()
    )
    hazard_without_comments = re.sub(r"/\*.*?\*/|//[^\n]*", "", hazard_scripts, flags=re.S)
    for label, pattern in {
        "fetch calls": r"(?<![\w])fetch\s*\(",
        "XMLHttpRequest": r"new\s+XMLHttpRequest",
        "WebSocket": r"new\s+WebSocket\s*\(",
        "eval": r"(?<![\w])eval\s*\(",
        "Function constructor": r"new\s+Function\s*\(",
    }.items():
        if re.search(pattern, hazard_without_comments):
            errors.append(f"Class A CDL Hazard Atlas: forbidden {label}")

    academy_html = academy / "index.html"
    academy_css = academy / "app" / "styles.css"
    academy_js = academy / "app" / "app.js"
    for path, markers in (
        (
            academy_html,
            (
                "ATLAS — Class A CDL Exam Academy",
                'id="start-class-a"',
                'id="study-questions"',
                'id="exam-presets"',
                'id="flash-stage"',
                'id="inspection-grid"',
                'id="sources-content"',
                "CENTERED CLASS A QUESTION &amp; ANSWER WORKSPACE",
                'app/styles.css?v=20261117b',
            ),
        ),
        (
            academy_css,
            (
                ".app-shell",
                ".track-grid",
                ".exam-options",
                ".study-library-banner",
                "#page-study .question-stack{grid-template-columns:repeat(2,minmax(0,1fr))",
                "@media(max-width:550px)",
            ),
        ),
        (
            academy_js,
            (
                "atlas-cdl-class-a-progress-v2",
                "CLASS_A_SECTIONS",
                "function beginExam()",
                "function gradeExam()",
                "function renderFlash()",
                "function renderInspection()",
                "const length=20",
            ),
        ),
    ):
        if path.exists():
            value = path.read_text(encoding="utf-8")
            for marker in markers:
                if marker not in value:
                    errors.append(
                        f"CDL Exam Academy: {path.relative_to(ROOT).as_posix()} missing marker {marker}"
                    )

    full_portfolio = (ROOT / "full-portfolio.html").read_text(encoding="utf-8")
    for marker in (
        'id="class8-engineering"',
        'href="#class8-engineering">CDL</a>',
        'href="class8-lab/">CDL</a>',
        'href="class8-lab/">Open the CDL Lab</a>',
        'href="class8-lab/#cdl-safety">Open the Class A Safety Studio</a>',
        'href="class8-lab/#cdl-hazard-map">Open the U.S. CDL Hazard Map</a>',
        'href="class8-lab/#cdl-study">Open the learner\'s-permit foundation</a>',
        'href="class8-lab/#cdl-academy">Open the Class A CDL Academy</a>',
        'href="atlas-cdl/">Launch the full-screen Class A CDL Academy</a>',
        'href="atlas-class-a-cdl/">Launch the full-screen Safety Studio</a>',
        'href="cdl-hazard-map/">Launch the full-screen Hazard Atlas</a>',
        'href="atlas-class8/">Launch the full-screen engineering studio</a>',
    ):
        if marker not in full_portfolio:
            errors.append(f"Full portfolio: missing Class 8 marker {marker}")

    sitemap = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    for url in (
        "https://mlavoie6927.github.io/class8-lab/",
        "https://mlavoie6927.github.io/atlas-class8/",
        "https://mlavoie6927.github.io/atlas-cdl/",
        "https://mlavoie6927.github.io/atlas-class-a-cdl/",
        "https://mlavoie6927.github.io/cdl-hazard-map/",
    ):
        if url not in sitemap:
            errors.append(f"sitemap.xml: missing {url}")


def validate_git_mb(errors: list[str]) -> None:
    base = ROOT / "git-mb"
    html = (base / "index.html").read_text(encoding="utf-8")
    page_css = (base / "page.css").read_text(encoding="utf-8")
    page_script = (base / "page.js").read_text(encoding="utf-8")
    hardware = base / "assets" / "hardware"
    asset_paths = {
        "atlas_css": hardware / "motherboard-atlas.css",
        "atlas_js": hardware / "motherboard-atlas.js",
        "binary_css": hardware / "motherboard-binary.css",
        "binary_js": hardware / "motherboard-binary.js",
        "advanced_css": hardware / "motherboard-advanced.css",
        "advanced_js": hardware / "motherboard-advanced.js",
    }
    assets = {name: path.read_text(encoding="utf-8") for name, path in asset_paths.items()}

    for marker in (
        "GIT &amp; MB",
        "Anatomy of a <span>Computer.</span>",
        "SILICON-TO-SOFTWARE INTERACTIVE REFERENCE",
        "V4.0 · MARC LAVOIE",
        "25</strong> board components",
        "14</strong> chip regions",
        "12</strong> materials",
        "10</strong> milestones",
        "39</strong> binary profiles",
        "Binary &amp; Chip Signals",
        "Explore the circuit board",
        "From <em>0 &amp; 1</em> to an operating computer",
        "Turn markup characters into real UTF-8 bytes",
        "A single action crosses multiple layers of hardware",
        "Assemble instructions, step the processor, inspect registers and RAM",
        "How a logical byte turns into sampled signal edges",
        "Decode actual x86 and RISC-V instruction fields",
        "The chip-to-browser knowledge challenge",
        "Follow the signals. Understand the system.",
        "61 visual learning targets",
        "39 component profiles",
        "6 end-to-end workflows",
        "11 interactive laboratories",
        "15 questions · 35 terms",
        "Evidence boundary",
        "Architecture &amp; data flow",
        "EDU-8 instruction set",
        "The complete visual record, connected to one live model.",
        "38893704296065a3f65f1c60b69b4b96c0f72d5eb2e018c16d10c909b04635d1",
        "a1f8a4b1b9f988eb1779b2feb6dd76a3e113a466cce872483972fb7207310d63",
        'id="hardware-atlas"',
        'id="atlas-menu-toggle"',
        'id="engineering-evidence"',
        'data-hwat-view="board"',
        'data-hwat-view="chip"',
        'data-hwat-view="materials"',
        'data-hwat-view="history"',
        "data-hwat-binary-tab",
        'data-bin-content="html"',
        'data-bin-content="path"',
        'data-bin-content="catalog"',
        'data-bin-content="bits"',
        'data-bin-content="instructions"',
        'data-bin-content="protocols"',
        'data-bin-content="scenarios"',
        'data-bin-content="cpu"',
        'data-bin-content="scope"',
        'data-bin-content="isa"',
        'data-bin-content="academy"',
        'data-hwat-trace="power"',
        'data-hwat-trace="data"',
        'data-hwat-tour',
        'data-v4-scenario-select',
        'data-v4-cpu-source',
        'data-v4-scope-chart',
        'data-v4-isa-mode="x86"',
        'data-v4-quiz-question',
        'data-v4-glossary',
        'href="../index.html"',
        'href="../general-it/"',
        'href="../full-portfolio.html"',
        'href="reference/ARCHITECTURE-AND-DATA-FLOW.md"',
        'href="reference/EDU8-INSTRUCTION-SET.md"',
        'href="reference/CHIP-PROFILES.md"',
        'href="reference/chip-to-binary-map.csv"',
        'href="reference/chip-to-binary-map.json"',
        'href="reference/QA-AND-SECURITY.md"',
        'href="reference/SITE-INTEGRATION-NOTES.md"',
        'href="reference/v2-SHA256SUMS.txt"',
        'href="reference/SHA256SUMS.txt"',
        'src="assets/previews/v4-board-1280.png"',
        'src="assets/previews/v4-academy-1280.png"',
        'src="assets/previews/03-materials-lab.png"',
        'src="assets/previews/07-mobile-full-page.png"',
        'href="assets/previews/v4-board-390.png"',
        'href="assets/previews/v4-academy-390.png"',
    ):
        if marker not in html:
            errors.append(f"GIT & MB atlas: missing page marker {marker}")

    ordered_styles = (
        "motherboard-atlas.css?v=4.0.0",
        "motherboard-binary.css?v=4.0.0",
        "motherboard-advanced.css?v=4.0.0",
    )
    ordered_scripts = (
        "motherboard-atlas.js?v=4.0.0",
        "motherboard-binary.js?v=4.0.0",
        "motherboard-advanced.js?v=4.0.1",
    )
    if list(map(html.index, ordered_styles)) != sorted(map(html.index, ordered_styles)):
        errors.append("GIT & MB atlas: stylesheet extension order is incorrect")
    if list(map(html.index, ordered_scripts)) != sorted(map(html.index, ordered_scripts)):
        errors.append("GIT & MB atlas: script extension order is incorrect")

    for marker in (
        ".atlas-site-header",
        ".atlas-menu.is-open",
        ".atlas-context",
        ".atlas-provenance-grid",
        ".atlas-reference-library",
        ".atlas-proof-grid",
        ".atlas-boundary",
        "@media (max-width: 700px)",
        "prefers-reduced-motion",
    ):
        if marker not in page_css:
            errors.append(f"GIT & MB atlas: missing responsive shell style {marker}")

    for marker in (
        "window.HardwareAtlas",
        "version:'3.0.0'",
        "board:board.length",
        "chip:chip.length",
        "materials:materials.length",
        "history:history.length",
        "data-hwat-part",
        "data-hwat-directory",
        "data-hwat-next-step",
        "updateTraceButtons",
        "zoomTo",
        "startTour",
        "pointerdown",
        "keydown",
    ):
        if marker not in assets["atlas_js"]:
            errors.append(f"GIT & MB atlas: missing interactive module marker {marker}")

    for marker in (
        "window.HardwareBinaryAtlas",
        "profileCount:profiles.length",
        "protocolCount:protocols.length",
        "data-hwat-open-binary",
        "data-bin-html-source",
        "data-bin-path-step",
        "data-bin-profile",
        "data-bin-bit",
        "data-bin-protocol",
        "UTF-8",
        "MOV EAX, 42",
    ):
        if marker not in assets["binary_js"]:
            errors.append(f"GIT & MB atlas: missing binary module marker {marker}")

    for marker in (
        "window.HardwareAdvancedAtlas",
        "scenarioCount:Object.keys(scenarios).length",
        "quizCount:questions.length",
        "glossaryCount:glossary.length",
        "class TinyCPU",
        "data-v4-scenario-next",
        "data-v4-cpu-step",
        "data-v4-scope-preset",
        "data-v4-isa-mode",
        "data-v4-answer",
        "RV32I",
    ):
        if marker not in assets["advanced_js"]:
            errors.append(f"GIT & MB atlas: missing advanced module marker {marker}")

    for marker in (
        "#hardware-atlas",
        ".hwat-hotspot",
        ".hwat-route--power",
        ".hwat-route--data",
        ".hwat-materials-grid",
        ".hwat-timeline",
        "prefers-reduced-motion",
    ):
        if marker not in assets["atlas_css"]:
            errors.append(f"GIT & MB atlas: missing module style marker {marker}")

    for marker in (
        ".hwat-bin-head",
        ".hwat-bin-nav",
        ".hwat-bin-columns",
        ".hwat-bin-waveform",
        ".hwat-bin-pipeline",
    ):
        if marker not in assets["binary_css"]:
            errors.append(f"GIT & MB atlas: missing binary module style {marker}")

    for marker in (
        ".hwat-v4-pane",
        ".hwat-v4-trace-map",
        ".hwat-v4-memory",
        ".hwat-v4-scope-svg",
        ".hwat-v4-isa-bitfields",
        ".hwat-v4-glossary",
    ):
        if marker not in assets["advanced_css"]:
            errors.append(f"GIT & MB atlas: missing advanced module style {marker}")

    expected_hashes = {
        asset_paths["atlas_css"]: "a4e90c482fa6ab990ab7e4ce8607af141fa73dbb3d096a6af5002b8fd114cf8c",
        asset_paths["atlas_js"]: "97ffe220a3d106b0a0bb569e4f9404aee46ea0280a72b971f740f68fe1b8581d",
        asset_paths["binary_css"]: "a6ec0fb517ca7ce9a457b16067540a3def6deb80cbbdc9282e88e3e4e5a05a21",
        asset_paths["binary_js"]: "598a5e043ce6ada4975031bafac9d2be8bdc95f7758ab0665a23249b8d9b17fe",
        asset_paths["advanced_css"]: "2896c4baf7aa6e2b7c3caa3dd0d3b2fcc6a58f689d5692e78c54381ba42a6a90",
        asset_paths["advanced_js"]: "bc24b88cbce7c3cd1719470d04c562a172b016fa2f2c83560cc692be72330c5d",
        base / "reference" / "ARCHITECTURE-AND-DATA-FLOW.md": "d6f696c551e5f778bb2ce321d8e080ab6387346eaa9f0ac7424928012099a575",
        base / "reference" / "EDU8-INSTRUCTION-SET.md": "98fbb8adc146b3b4c76f1c31703ba958289f614fc123098d94e8e5b7a407e81b",
        base / "reference" / "CHIP-PROFILES.md": "15452787251f140aa3ee22d153969d765413ca2ed7ae82756dcd1c9767c9790c",
        base / "reference" / "chip-to-binary-map.csv": "be90da357c1d85de6a24a2ebed78f0f858bdfbb819908d512ec9f01494a7e323",
        base / "reference" / "chip-to-binary-map.json": "f335747e1ada17cc98a91b40156812aa06119a9183f091dd8049044d0b315592",
        base / "reference" / "QA-AND-SECURITY.md": "aeea78f53b32777a2f3f680f9ecb5306f1a154ec8c8ea962ce9fbd44f2be5bec",
        base / "reference" / "SOURCE-REFERENCE-NOTES.md": "b6eb91c49432cf371bcaa2f3f0dc05bb3d01afc96d4ba160945b0510923c1400",
        base / "reference" / "PACKAGE-MANIFEST.json": "973dc28191b637c6ff5256c607fc684b4d94d68c67b373855fe42f4bf8cd0dd6",
        base / "reference" / "v2-README-CODEX.md": "a7dcb4c4414c8fa397aca0ec37049b120ce52e592990ba62ea9e278eb5f5b284",
        base / "reference" / "v2-CHANGELOG.md": "48d355e282aaee341646f259d22ae6d9e317b01be9f26b6e3cea08771267a530",
        base / "reference" / "v2-SHA256SUMS.txt": "8c2ac1f33ef0d23c4a023039fa555e8837959059215eaeb196f3653f7a80ca46",
    }
    for path, expected in expected_hashes.items():
        actual = hashlib.sha256(path.read_bytes()).hexdigest()
        if actual != expected:
            errors.append(f"GIT & MB atlas: imported asset hash changed for {path.name}")

    scripts = "\n".join((assets["atlas_js"], assets["binary_js"], assets["advanced_js"], page_script))
    without_comments = re.sub(r"/\*.*?\*/|//[^\n]*", "", scripts, flags=re.S)
    for label, pattern in {
        "fetch calls": r"(?<![\w])fetch\s*\(",
        "XMLHttpRequest": r"new\s+XMLHttpRequest",
        "WebSocket": r"new\s+WebSocket\s*\(",
        "localStorage": r"localStorage",
        "sessionStorage": r"sessionStorage",
        "eval": r"(?<![\w])eval\s*\(",
        "Function constructor": r"new\s+Function\s*\(",
    }.items():
        if re.search(pattern, without_comments):
            errors.append(f"GIT & MB atlas: forbidden {label}")

    home = (ROOT / "index.html").read_text(encoding="utf-8")
    for marker in (
        'href="git-mb/">GIT &amp; MB</a>',
        "GIT &amp; MB · motherboard and chip atlas",
    ):
        if marker not in home:
            errors.append(f"GIT & MB atlas: missing landing-page marker {marker}")
    if "https://mlavoie6927.github.io/git-mb/" not in (ROOT / "sitemap.xml").read_text(encoding="utf-8"):
        errors.append("GIT & MB atlas: sitemap URL is missing")


def validate_geology(errors: list[str]) -> None:
    base = ROOT / "geology"
    html = (base / "index.html").read_text(encoding="utf-8")
    css = (base / "geology.css").read_text(encoding="utf-8")
    scripts = "\n".join(
        (base / name).read_text(encoding="utf-8")
        for name in ("geology-data.js", "geology.js")
    )

    for marker in (
        "Geology Field Guide",
        "Read the planet",
        "The geology topic atlas",
        "Before the first watt, there is a geological system.",
        "Geologic hydrogen",
        "Geologic energy &amp; carbon storage",
        "Do not confuse “present” with “producible.”",
        "Interactive plate-tectonics laboratory",
        "Twenty field investigations",
        "Observation first. Interpretation second.",
        'id="topic-search"',
        'id="topic-filters"',
        'id="plate-selector"',
        'id="investigation-select"',
        'href="../full-portfolio.html#geology"',
        'href="../index.html"',
    ):
        if marker not in html:
            errors.append(f"Geology Field Guide: missing marker {marker}")
    if html.count('class="energy-card"') != 6:
        errors.append("Geology Field Guide: expected six geologic energy system cards")
    if html.count("<article><span>0") < 11:
        errors.append("Geology Field Guide: method and energy lifecycle architecture is incomplete")

    for marker in (
        ".topic-grid",
        ".energy-system-grid",
        ".energy-decision",
        ".plate-lab",
        ".investigation-card",
        ".nav-links.is-open",
        "@media (max-width: 680px)",
        "prefers-reduced-motion",
    ):
        if marker not in css:
            errors.append(f"Geology Field Guide: missing responsive style marker {marker}")

    for marker in (
        "window.GEOLOGY_DATA",
        "renderTopics",
        "renderPlateSetting",
        "renderInvestigation",
        "searchableDomain",
    ):
        if marker not in scripts:
            errors.append(f"Geology Field Guide: missing application marker {marker}")

    without_comments = re.sub(r"/\*.*?\*/|//[^\n]*", "", scripts, flags=re.S)
    for label, pattern in {
        "fetch calls": r"(?<![\w])fetch\s*\(",
        "XMLHttpRequest": r"new\s+XMLHttpRequest",
        "WebSocket": r"new\s+WebSocket\s*\(",
        "localStorage": r"localStorage",
        "sessionStorage": r"sessionStorage",
        "eval": r"(?<![\w])eval\s*\(",
        "Function constructor": r"new\s+Function\s*\(",
    }.items():
        if re.search(pattern, without_comments):
            errors.append(f"Geology Field Guide: forbidden {label}")

    full_portfolio = (ROOT / "full-portfolio.html").read_text(encoding="utf-8")
    for marker in ('id="geology"', 'href="geology/"', 'href="#geology">Geology</a>'):
        if marker not in full_portfolio:
            errors.append(f"Geology Field Guide: missing Full Portfolio marker {marker}")
    if "https://mlavoie6927.github.io/geology/" not in (ROOT / "sitemap.xml").read_text(encoding="utf-8"):
        errors.append("Geology Field Guide: sitemap URL is missing")


def validate_archaeology(errors: list[str]) -> None:
    base = ROOT / "archaeology"
    html = (base / "index.html").read_text(encoding="utf-8")
    css = (base / "archaeology.css").read_text(encoding="utf-8")
    script = (base / "archaeology.js").read_text(encoding="utf-8")
    pdf = base / "global-archaeological-record-1000-page-reference-edition.pdf"
    cover = base / "assets" / "reference-edition-cover.png"

    for marker in (
        "The Global Archaeological Record",
        "Dig deeper than a list of sites.",
        "A research instrument, not a trophy shelf.",
        "Explore 61 verified entry points.",
        "The critical-evidence method.",
        "Read the record here.",
        "Published with a verifiable boundary.",
        "not a complete census, independently audited excavation catalogue, fieldwork credential",
        'id="archaeology-menu-toggle"',
        'id="record-search"',
        'id="record-grid"',
        'id="pdf-frame"',
        'href="../full-portfolio.html#archaeology"',
        'href="../index.html"',
    ):
        if marker not in html:
            errors.append(f"Archaeology reference: missing marker {marker}")

    for marker in (
        ".cover-stage",
        ".purpose-grid",
        ".record-grid",
        ".method-flow",
        ".evidence-matrix",
        ".pdf-shell",
        ".integrity-grid",
        ".nav-menu.is-open",
        "@media (max-width: 760px)",
        "prefers-reduced-motion",
    ):
        if marker not in css:
            errors.append(f"Archaeology reference: missing responsive style marker {marker}")

    for marker in (
        "var chapters = [",
        "var regionNames = [",
        "renderRecords",
        "openReaderPage",
        "navigator.clipboard.writeText",
        '"Close archaeology navigation"',
        "Math.max(1, Math.min(1000",
    ):
        if marker not in script:
            errors.append(f"Archaeology reference: missing application marker {marker}")

    chapter_block = re.search(r"var chapters = \[(.*?)\]\.map", script, re.S)
    region_block = re.search(r"var regionNames = \[(.*?)\];", script, re.S)
    chapter_count = len(re.findall(r'^\s*"[^"]+",?\s*$', chapter_block.group(1), re.M)) if chapter_block else 0
    region_count = len(re.findall(r'^\s*"[^"]+",?\s*$', region_block.group(1), re.M)) if region_block else 0
    if chapter_count != 39:
        errors.append(f"Archaeology reference: expected 39 research chapters, found {chapter_count}")
    if region_count != 22:
        errors.append(f"Archaeology reference: expected 22 atlas regions, found {region_count}")

    without_comments = re.sub(r"/\*.*?\*/|//[^\n]*", "", script, flags=re.S)
    for label, pattern in {
        "fetch calls": r"(?<![\w])fetch\s*\(",
        "XMLHttpRequest": r"new\s+XMLHttpRequest",
        "WebSocket": r"new\s+WebSocket\s*\(",
        "localStorage": r"localStorage",
        "sessionStorage": r"sessionStorage",
        "eval": r"(?<![\w])eval\s*\(",
        "Function constructor": r"new\s+Function\s*\(",
    }.items():
        if re.search(pattern, without_comments):
            errors.append(f"Archaeology reference: forbidden {label}")

    expected_pdf_sha256 = "0468b3acda34f21c685fdbdf88df0a78f74c46a29de995160eff0ca99f21c6cb"
    if not pdf.exists():
        errors.append("Archaeology reference: published PDF is missing")
    else:
        if pdf.stat().st_size != 3515331:
            errors.append(f"Archaeology reference: PDF size changed to {pdf.stat().st_size} bytes")
        if hashlib.sha256(pdf.read_bytes()).hexdigest() != expected_pdf_sha256:
            errors.append("Archaeology reference: PDF hash does not match the supplied artifact")
    if not cover.exists() or cover.stat().st_size < 50000:
        errors.append("Archaeology reference: rendered cover preview is missing or unexpectedly small")

    full_portfolio = (ROOT / "full-portfolio.html").read_text(encoding="utf-8")
    for marker in ('id="archaeology"', 'href="archaeology/"', 'href="#archaeology">Archaeology</a>'):
        if marker not in full_portfolio:
            errors.append(f"Archaeology reference: missing Full Portfolio marker {marker}")
    if "https://mlavoie6927.github.io/archaeology/" not in (ROOT / "sitemap.xml").read_text(encoding="utf-8"):
        errors.append("Archaeology reference: sitemap URL is missing")


def validate_history(errors: list[str]) -> None:
    base = ROOT / "history"
    html = (base / "index.html").read_text(encoding="utf-8")
    css = (base / "history.css").read_text(encoding="utf-8")
    script = (base / "history.js").read_text(encoding="utf-8")
    data_script = (base / "history-data.js").read_text(encoding="utf-8")
    pdf = base / "five-thousand-years-of-humanity-expanded-2026.pdf"
    cover = base / "assets" / "five-thousand-years-cover.png"

    for marker in (
        "Five thousand years.",
        "Human choices in evidence.",
        "A chronology, then a challenge to the chronology.",
        "Twenty-one eras.",
        "Named influence investigations",
        "Search 378 verified entry points.",
        "Choose an entry route",
        "Do not confuse access with influence.",
        "D / I / M / U evidence scale",
        "Read the full volume here.",
        "The reader receives the supplied volume unchanged.",
        "AI-assisted editorial synthesis",
        'id="history-menu-toggle"',
        'id="history-search"',
        'id="history-clear-search"',
        'id="history-era-mosaic"',
        'id="history-active-context"',
        'id="history-related"',
        'id="history-grid"',
        'id="history-pdf-frame"',
        'href="../full-portfolio.html#history"',
        'href="../index.html"',
    ):
        if marker not in html:
            errors.append(f"History research atlas: missing marker {marker}")

    for marker in (
        ".history-stage",
        ".time-map",
        ".volume-map",
        ".region-wheel",
        ".history-panorama",
        ".era-mosaic",
        ".people-constellation",
        ".explorer-briefing",
        ".related-trails",
        ".record-grid",
        ".influence-chain",
        ".confidence-grid",
        ".case-gallery",
        ".pdf-shell",
        ".integrity-grid",
        ".nav-menu.is-open",
        "@media (max-width: 680px)",
        "prefers-reduced-motion",
    ):
        if marker not in css:
            errors.append(f"History research atlas: missing responsive style marker {marker}")

    for marker in (
        "window.HISTORY_ATLAS",
        "renderRecords",
        "renderEraMosaic",
        "renderRelatedTrails",
        "applyExplorerRoute",
        "setActiveKind",
        "openReaderPage",
        "navigator.clipboard.writeText",
        '"Close history navigation"',
        "Math.max(1, Math.min(530",
        "PAGE_SIZE = 24",
    ):
        if marker not in script:
            errors.append(f"History research atlas: missing application marker {marker}")

    data_match = re.fullmatch(r"\s*window\.HISTORY_ATLAS\s*=\s*(\{.*\});\s*", data_script, re.S)
    if not data_match:
        errors.append("History research atlas: data wrapper is invalid")
    else:
        try:
            payload = json.loads(data_match.group(1))
            records = payload.get("records", [])
            counts = {
                kind: sum(1 for record in records if record.get("kind") == kind)
                for kind in ("generation", "coda", "study", "dossier")
            }
            if payload.get("sourcePages") != 530:
                errors.append("History research atlas: source page count must be 530")
            if payload.get("outlineDestinations") != 491:
                errors.append("History research atlas: outline destination count must be 491")
            if len(records) != 378:
                errors.append(f"History research atlas: expected 378 entry points, found {len(records)}")
            expected_counts = {"generation": 201, "coda": 1, "study": 17, "dossier": 159}
            if counts != expected_counts:
                errors.append(f"History research atlas: unexpected entry counts {counts}")
            era_titles = {
                record.get("title") for record in records if record.get("kind") == "generation"
            }
            if len(era_titles) != 21:
                errors.append(f"History research atlas: expected 21 chronological era bands, found {len(era_titles)}")
            identifiers = [(record.get("kind"), record.get("number")) for record in records]
            if len(identifiers) != len(set(identifiers)):
                errors.append("History research atlas: entry identifiers are not unique")
            for record in records:
                if not {"kind", "number", "title", "period", "page", "lens"}.issubset(record):
                    errors.append("History research atlas: one or more entries are missing required fields")
                    break
                if not 1 <= int(record["page"]) <= 530:
                    errors.append("History research atlas: one or more PDF destinations are out of range")
                    break
        except (TypeError, ValueError, json.JSONDecodeError) as error:
            errors.append(f"History research atlas: data payload could not be parsed: {error}")

    without_comments = re.sub(r"/\*.*?\*/|//[^\n]*", "", script + "\n" + data_script, flags=re.S)
    for label, pattern in {
        "fetch calls": r"(?<![\w])fetch\s*\(",
        "XMLHttpRequest": r"new\s+XMLHttpRequest",
        "WebSocket": r"new\s+WebSocket\s*\(",
        "localStorage": r"localStorage",
        "sessionStorage": r"sessionStorage",
        "eval": r"(?<![\w])eval\s*\(",
        "Function constructor": r"new\s+Function\s*\(",
    }.items():
        if re.search(pattern, without_comments):
            errors.append(f"History research atlas: forbidden {label}")

    expected_pdf_sha256 = "a3bbeda9ef35bfc28de244b0cdfaf8633d23747c62103732ca5e3106f46d9822"
    if not pdf.exists():
        errors.append("History research atlas: published PDF is missing")
    else:
        if pdf.stat().st_size != 2252162:
            errors.append(f"History research atlas: PDF size changed to {pdf.stat().st_size} bytes")
        if hashlib.sha256(pdf.read_bytes()).hexdigest() != expected_pdf_sha256:
            errors.append("History research atlas: PDF hash does not match the supplied artifact")
    if not cover.exists() or cover.stat().st_size < 50000:
        errors.append("History research atlas: rendered cover preview is missing or unexpectedly small")

    full_portfolio = (ROOT / "full-portfolio.html").read_text(encoding="utf-8")
    for marker in ('id="history"', 'href="history/">History</a>', 'href="#history">History</a>'):
        if marker not in full_portfolio:
            errors.append(f"History research atlas: missing Full Portfolio marker {marker}")
    if "https://mlavoie6927.github.io/history/" not in (ROOT / "sitemap.xml").read_text(encoding="utf-8"):
        errors.append("History research atlas: sitemap URL is missing")


def validate_science(errors: list[str]) -> None:
    base = ROOT / "science"
    html = (base / "index.html").read_text(encoding="utf-8")
    css = (base / "science.css").read_text(encoding="utf-8")
    script = (base / "science.js").read_text(encoding="utf-8")
    pdf = base / "general-science-reference-2026-expanded-edition.pdf"
    cover = base / "assets" / "general-science-cover.png"

    for marker in (
        "General Science Reference",
        "A map of science.",
        "Built to connect ideas—not collect trivia.",
        "Explore all 28 disciplines.",
        "Move from signal to explanation without skipping the hard parts.",
        "Turn a broad curiosity into a testable plan.",
        "Read the science here.",
        "Published with a verifiable boundary.",
        "not original laboratory research, a professional credential",
        'id="science-menu-toggle"',
        'id="discipline-search"',
        'id="discipline-grid"',
        'id="investigation-select"',
        'id="pdf-frame"',
        'href="../full-portfolio.html#science"',
        'href="../index.html"',
    ):
        if marker not in html:
            errors.append(f"Science reference: missing marker {marker}")

    for marker in (
        ".cover-stage",
        ".architecture-grid",
        ".discipline-grid",
        ".method-flow",
        ".reasoning-matrix",
        ".workbench-shell",
        ".pdf-shell",
        ".integrity-grid",
        ".nav-menu.is-open",
        "@media (max-width:760px)",
        "prefers-reduced-motion",
    ):
        if marker not in css:
            errors.append(f"Science reference: missing responsive style marker {marker}")

    for marker in (
        "var disciplines = [",
        "var investigations = {",
        "renderDisciplines",
        "renderInvestigation",
        "openReaderPage",
        '"Close science navigation"',
        "Math.max(1,Math.min(1195",
    ):
        if marker not in script:
            errors.append(f"Science reference: missing application marker {marker}")

    discipline_count = len(re.findall(r"\{n:\d+,page:\d+,domain:", script))
    investigation_count = len(re.findall(r"^\s{4}[a-z]+:\{title:", script, re.M))
    if discipline_count != 28:
        errors.append(f"Science reference: expected 28 disciplines, found {discipline_count}")
    if investigation_count != 4:
        errors.append(f"Science reference: expected 4 illustrative investigations, found {investigation_count}")

    without_comments = re.sub(r"/\*.*?\*/|//[^\n]*", "", script, flags=re.S)
    for label, pattern in {
        "fetch calls": r"(?<![\w])fetch\s*\(",
        "XMLHttpRequest": r"new\s+XMLHttpRequest",
        "WebSocket": r"new\s+WebSocket\s*\(",
        "localStorage": r"localStorage",
        "sessionStorage": r"sessionStorage",
        "eval": r"(?<![\w])eval\s*\(",
        "Function constructor": r"new\s+Function\s*\(",
    }.items():
        if re.search(pattern, without_comments):
            errors.append(f"Science reference: forbidden {label}")

    expected_pdf_sha256 = "6ca68598e32dcd4a685d247b917a78ed515828328aec898a6c891776da76b637"
    if not pdf.exists():
        errors.append("Science reference: published PDF is missing")
    else:
        if pdf.stat().st_size != 3806792:
            errors.append(f"Science reference: PDF size changed to {pdf.stat().st_size} bytes")
        if hashlib.sha256(pdf.read_bytes()).hexdigest() != expected_pdf_sha256:
            errors.append("Science reference: PDF hash does not match the supplied artifact")
    if not cover.exists() or cover.stat().st_size < 50000:
        errors.append("Science reference: rendered cover preview is missing or unexpectedly small")

    full_portfolio = (ROOT / "full-portfolio.html").read_text(encoding="utf-8")
    for marker in ('id="science"', 'href="science/"', 'href="#science">Science</a>'):
        if marker not in full_portfolio:
            errors.append(f"Science reference: missing Full Portfolio marker {marker}")
    if "https://mlavoie6927.github.io/science/" not in (ROOT / "sitemap.xml").read_text(encoding="utf-8"):
        errors.append("Science reference: sitemap URL is missing")


def validate_space_science(errors: list[str]) -> None:
    base = ROOT / "space-science"
    html = (base / "index.html").read_text(encoding="utf-8")
    css = (base / "space-science.css").read_text(encoding="utf-8")
    landing_css = (base / "landing-space.css").read_text(encoding="utf-8")
    script = (base / "space-science.js").read_text(encoding="utf-8")
    catalog_script = (base / "catalog-data.js").read_text(encoding="utf-8")
    pdf = base / "complete-encyclopedia-space-science-aerospace-engineering-2026.pdf"
    cover = base / "assets" / "encyclopedia-cover.png"

    for marker in (
        "Space Science &amp; Aerospace Engineering",
        "From starlight",
        "Twenty-six divisions. One connected aerospace system.",
        "Every subject is here.",
        "Eight views of every subject",
        "See how altitude changes a circular Earth orbit.",
        "All 5,294 pages, inside the mission desk.",
        "Complete means verifiable.",
        "650 / 650",
        "not a flight-qualified design, launch authorization",
        'id="space-menu-toggle"',
        'id="division-grid"',
        'id="subject-search"',
        'id="subject-grid"',
        'id="altitude-input"',
        'id="pdf-frame"',
        'href="../index.html#space-science"',
    ):
        if marker not in html:
            errors.append(f"Space Science mission desk: missing marker {marker}")

    for marker in (
        ".space-stage",
        ".division-grid",
        ".subject-grid",
        ".treatment-grid",
        ".orbit-lab",
        ".pdf-shell",
        ".integrity-grid",
        ".nav-menu.is-open",
        "@media(max-width:760px)",
        "prefers-reduced-motion",
    ):
        if marker not in css:
            errors.append(f"Space Science mission desk: missing responsive style marker {marker}")

    for marker in (
        ".space-home-feature",
        ".space-home-art",
        ".space-home-metrics",
        "@media(max-width:560px)",
        "prefers-reduced-motion",
    ):
        if marker not in landing_css:
            errors.append(f"Space Science landing feature: missing responsive style marker {marker}")

    for marker in (
        "window.SPACE_SCIENCE_CATALOG",
        "Expected 26 divisions and 650 Space Science subjects.",
        "renderDivisions",
        "renderSubjects",
        "renderSelectedSubject",
        "openReaderPage",
        "updateOrbit",
        '"Close Space Science navigation"',
        "Math.min(5294",
    ):
        if marker not in catalog_script + "\n" + script:
            errors.append(f"Space Science mission desk: missing application marker {marker}")

    prefix = "window.SPACE_SCIENCE_CATALOG="
    if not catalog_script.startswith(prefix) or not catalog_script.rstrip().endswith(";"):
        errors.append("Space Science mission desk: catalog data wrapper is invalid")
    else:
        catalog = json.loads(catalog_script[len(prefix):].strip().removesuffix(";"))
        divisions = catalog.get("divisions", [])
        subjects = catalog.get("subjects", [])
        if len(divisions) != 26:
            errors.append(f"Space Science mission desk: expected 26 divisions, found {len(divisions)}")
        if len(subjects) != 650:
            errors.append(f"Space Science mission desk: expected 650 subjects, found {len(subjects)}")
        ids = [item.get("id") for item in subjects]
        if len(set(ids)) != 650:
            errors.append("Space Science mission desk: subject IDs are not unique")
        if any(item.get("endPage") != item.get("page", 0) + 7 for item in subjects):
            errors.append("Space Science mission desk: one or more subject ranges are not eight pages")

    scripts = catalog_script + "\n" + script
    without_comments = re.sub(r"/\*.*?\*/|//[^\n]*", "", scripts, flags=re.S)
    for label, pattern in {
        "fetch calls": r"(?<![\w])fetch\s*\(",
        "XMLHttpRequest": r"new\s+XMLHttpRequest",
        "WebSocket": r"new\s+WebSocket\s*\(",
        "localStorage": r"localStorage",
        "sessionStorage": r"sessionStorage",
        "eval": r"(?<![\w])eval\s*\(",
        "Function constructor": r"new\s+Function\s*\(",
    }.items():
        if re.search(pattern, without_comments):
            errors.append(f"Space Science mission desk: forbidden {label}")

    expected_pdf_sha256 = "eeb5c91be0d0daec99d33b9530fa738e69e0a49a6b1ac63c9f464b6b3fccba44"
    if not pdf.exists():
        errors.append("Space Science mission desk: published PDF is missing")
    else:
        if pdf.stat().st_size != 16822339:
            errors.append(f"Space Science mission desk: PDF size changed to {pdf.stat().st_size} bytes")
        if hashlib.sha256(pdf.read_bytes()).hexdigest() != expected_pdf_sha256:
            errors.append("Space Science mission desk: PDF hash does not match the supplied artifact")
    if not cover.exists() or cover.stat().st_size < 50000:
        errors.append("Space Science mission desk: rendered cover preview is missing or unexpectedly small")

    home = (ROOT / "index.html").read_text(encoding="utf-8")
    for marker in (
        'href="#space-science">Space Science</a>',
        'id="space-science"',
        'href="space-science/"',
        'href="space-science/#catalog"',
        'href="space-science/#reader"',
        "5,294-page encyclopedia",
        "650 / 650 MODULES ONLINE",
    ):
        if marker not in home:
            errors.append(f"Space Science landing feature: missing marker {marker}")
    if "https://mlavoie6927.github.io/space-science/" not in (ROOT / "sitemap.xml").read_text(encoding="utf-8"):
        errors.append("Space Science mission desk: sitemap URL is missing")


def validate_soc_management(errors: list[str]) -> None:
    base = ROOT / "soc-management"
    html = (base / "index.html").read_text(encoding="utf-8")
    css = (base / "soc-management.css").read_text(encoding="utf-8")
    script = (base / "soc-management.js").read_text(encoding="utf-8")

    for marker in (
        "Enterprise SOC Management",
        "From alert queue to",
        "90-second recruiter path",
        "A SOC is a decision system",
        "Four views of the same incident",
        "Management oversight",
        "Synthetic incident SOC-2026-1142",
        "Interactive command exercise",
        "Measure security outcomes",
        "Automate enrichment freely",
        "Four reports. One incident.",
        "The incident is not finished when the malware is removed.",
        "NIST CSF 2.0 alignment",
        "No live tenant, employer incident, production rule deployment",
        'id="menu-toggle"',
        'id="decision-room"',
        'href="../index.html"',
        'href="../full-portfolio.html#soc-projects"',
    ):
        if marker not in html:
            errors.append(f"SOC Management: missing marker {marker}")

    expected_counts = {
        'role="tab"': 4,
        'data-tier-panel="': 4,
        'data-decision="': 3,
        'class="metric-card"': 10,
        "<article><time>": 8,
    }
    for marker, expected in expected_counts.items():
        actual = html.count(marker)
        if actual != expected:
            errors.append(
                f"SOC Management: expected {expected} occurrences of {marker}, found {actual}"
            )

    for marker in (
        ".command-card",
        ".operating-map",
        ".role-workbench",
        ".decision-room",
        ".metric-grid",
        ".authority-layout",
        ".soar-flow",
        ".report-stack",
        ".backlog",
        "@media (max-width: 640px)",
        "prefers-reduced-motion",
    ):
        if marker not in css:
            errors.append(f"SOC Management: missing responsive style marker {marker}")

    for marker in (
        "function showTier",
        "function showDecision",
        "function copyText",
        'navigator.clipboard.writeText',
        '"Close navigation menu"',
        "Compromise confirmed; scope evolving",
    ):
        if marker not in script:
            errors.append(f"SOC Management: missing interaction marker {marker}")

    without_comments = re.sub(r"/\*.*?\*/|//[^\n]*", "", script, flags=re.S)
    for label, pattern in {
        "fetch calls": r"(?<![\w])fetch\s*\(",
        "XMLHttpRequest": r"new\s+XMLHttpRequest",
        "WebSocket": r"new\s+WebSocket\s*\(",
        "localStorage": r"localStorage",
        "sessionStorage": r"sessionStorage",
        "eval": r"(?<![\w])eval\s*\(",
        "Function constructor": r"new\s+Function\s*\(",
    }.items():
        if re.search(pattern, without_comments):
            errors.append(f"SOC Management: forbidden {label}")

    for page_name in ("index.html", "full-portfolio.html"):
        if "soc-management/" not in (ROOT / page_name).read_text(encoding="utf-8"):
            errors.append(f"SOC Management: missing navigation link from {page_name}")
    if "https://mlavoie6927.github.io/soc-management/" not in (ROOT / "sitemap.xml").read_text(encoding="utf-8"):
        errors.append("SOC Management: sitemap URL is missing")


def validate_hamburger_navigation(errors: list[str]) -> None:
    for page_name in ("index.html", "full-portfolio.html"):
        text = (ROOT / page_name).read_text(encoding="utf-8")
        if text.count('<button class="nav-toggle"') != 1:
            errors.append(f"{page_name}: expected one persistent hamburger control")
        if text.count('<span class="nav-toggle-line"></span>') != 3:
            errors.append(f"{page_name}: hamburger control must contain exactly three lines")
        for marker in (
            'aria-controls="primary-menu"',
            'navigation-restore.css?v=20261109a',
            'script.js?v=hamburger-menu-20261109a',
        ):
            if marker not in text:
                errors.append(f"{page_name}: missing hamburger marker {marker}")

    css = (ROOT / "navigation-restore.css").read_text(encoding="utf-8")
    for marker in (
        ".nav-ready .landing-page .nav-toggle",
        ".nav-ready .portfolio-library-page .nav-toggle",
        'display: inline-flex !important',
        '.nav-links.is-open',
        '@media (min-width: 1600px)',
        '@media (max-width: 620px)',
    ):
        if marker not in css:
            errors.append(f"Hamburger navigation CSS: missing marker {marker}")

    script = (ROOT / "script.js").read_text(encoding="utf-8")
    for marker in (
        'document.documentElement.classList.add("nav-ready")',
        "var shouldOpen = Boolean(open);",
        '"Close navigation menu"',
        '"--active-header-height"',
    ):
        if marker not in script:
            errors.append(f"Hamburger navigation script: missing marker {marker}")


def validate_atlas_upgrade(errors: list[str]) -> None:
    for page_name in ("index.html", "full-portfolio.html"):
        text = (ROOT / page_name).read_text(encoding="utf-8")
        version = "hamburger-menu-20261109a"
        style_order = (f"styles.css?v={version}", "atlas-enterprise-v2.css?v=2.0.0", "atlas-os-v3.css?v=3.1.0")
        script_order = (f"script.js?v={version}", "atlas-enterprise-v2.js?v=2.0.0", "atlas-os-v3.js?v=3.1.0")
        if 'data-network-server-lab' not in text:
            errors.append(f"{page_name}: ATLAS-NET-01 host section is missing")
        for assets, label in ((style_order, "styles"), (script_order, "scripts")):
            positions = [text.find(asset) for asset in assets]
            if any(position < 0 for position in positions):
                errors.append(f"{page_name}: ATLAS {label} are incomplete")
            elif positions != sorted(positions):
                errors.append(f"{page_name}: ATLAS {label} are in the wrong load order")

    sources = {
        "atlas-enterprise-v2.js": ("window.ATLAS", "Browser-only simulation"),
        "atlas-os-v3.js": ("window.ATLAS_OS", "Static GitHub Pages safe", 'const VERSION = "3.1.0"'),
    }
    forbidden = {
        "fetch calls": r"(?<![\w])fetch\s*\(",
        "XMLHttpRequest": r"new\s+XMLHttpRequest",
        "WebSocket": r"new\s+WebSocket\s*\(",
        "eval": r"(?<![\w])eval\s*\(",
        "Function constructor": r"new\s+Function\s*\(",
        "GitHub API": r"api\.github\.com",
    }
    for name, markers in sources.items():
        source = (ROOT / name).read_text(encoding="utf-8")
        without_comments = re.sub(r"/\*.*?\*/|//[^\n]*", "", source, flags=re.S)
        for marker in markers:
            if marker not in source:
                errors.append(f"{name}: missing ATLAS integration marker {marker}")
        for label, pattern in forbidden.items():
            if re.search(pattern, without_comments):
                errors.append(f"{name}: forbidden {label}")

    atlas_css = (ROOT / "atlas-os-v3.css").read_text(encoding="utf-8")
    for marker in ("--aos-font-md", "ATLAS OS v3.1 readability", "@media (max-width: 800px)"):
        if marker not in atlas_css:
            errors.append(f"atlas-os-v3.css: missing readability marker {marker}")


def validate_glass_meridian(errors: list[str]) -> None:
    base = ROOT / "projects" / "operation-glass-meridian"
    html = (base / "index.html").read_text(encoding="utf-8")
    scripts = "\n".join(
        (base / name).read_text(encoding="utf-8")
        for name in ("glass-meridian.js", "glass-meridian-v4-addon.js")
    )
    required_csp = (
        "script-src 'self'",
        "connect-src 'none'",
        "object-src 'none'",
        "base-uri 'self'",
        "form-action 'none'",
    )
    if any(directive not in html for directive in required_csp):
        errors.append("Glass Meridian: static browser boundary CSP is incomplete")
    if "frame-ancestors" in html:
        errors.append("Glass Meridian: frame-ancestors cannot be enforced from a meta CSP on GitHub Pages")
    if "Portfolio truth boundary" not in html or "synthetic" not in html.lower():
        errors.append("Glass Meridian: public truth boundary is missing")
    buttons = set(re.findall(r'data-gm-view="([^"]+)"', html))
    panels = set(re.findall(r'data-gm-view-panel="([^"]+)"', html))
    if buttons - panels:
        errors.append(f"Glass Meridian: controls without panels {sorted(buttons - panels)}")
    if panels - buttons:
        errors.append(f"Glass Meridian: panels without controls {sorted(panels - buttons)}")
    report_block = scripts.split("const reports = [", 1)[-1].split("const hypotheses =", 1)[0]
    report_count = len(re.findall(r"\{\s*id:\s*\d+", report_block))
    if report_count != 30:
        errors.append(f"Glass Meridian: expected 30 synthetic reports, found {report_count}")
    without_comments = re.sub(r"/\*.*?\*/|//[^\n]*", "", scripts, flags=re.S)
    forbidden = {
        "fetch calls": r"(?<![\w])fetch\s*\(",
        "XMLHttpRequest": r"new\s+XMLHttpRequest",
        "WebSocket": r"new\s+WebSocket\s*\(",
        "eval": r"(?<![\w])eval\s*\(",
        "Function constructor": r"new\s+Function\s*\(",
        "GitHub API": r"api\.github\.com",
        "global localStorage clear": r"localStorage\.clear\s*\(",
    }
    for label, pattern in forbidden.items():
        if re.search(pattern, without_comments):
            errors.append(f"Glass Meridian: forbidden {label}")
    validation = json.loads((base / "VALIDATION.json").read_text(encoding="utf-8"))
    if validation.get("structure", {}).get("reports_preserved") != 30:
        errors.append("Glass Meridian: validation manifest report count is not 30")
    checksums = json.loads((base / "SHA256SUMS.json").read_text(encoding="utf-8-sig"))
    for name, expected in checksums.items():
        target = base / name
        if not target.is_file():
            errors.append(f"Glass Meridian: checksum target is missing ({name})")
            continue
        actual = manifest_digest(target)
        if actual != expected:
            errors.append(f"Glass Meridian: stale checksum for {name}")


def validate_reconstructing_system(errors: list[str]) -> None:
    base = ROOT / "projects" / "reconstructing-the-system"
    manuscript_name = "Reconstructing_the_System_First_Run_HUMINT_Expanded.docx"
    pdf_name = "Reconstructing_the_System_First_Run_HUMINT_Expanded.pdf"
    required_files = (
        "index.html",
        "project.css",
        "preview.svg",
        "README.md",
        "SHA256SUMS.txt",
        pdf_name,
        manuscript_name,
    )
    for name in required_files:
        if not (base / name).is_file():
            errors.append(f"Reconstructing the System: missing required file {name}")
    if any(not (base / name).is_file() for name in required_files):
        return

    html = (base / "index.html").read_text(encoding="utf-8")
    for marker in (
        "Portfolio truth boundary",
        "fictional nation-state",
        "1,000",
        "protected source lines",
        "40",
        pdf_name,
        manuscript_name,
        "Read PDF in browser",
        "connect-src 'none'",
        "object-src 'none'",
        "script-src 'none'",
    ):
        if marker not in html:
            errors.append(f"Reconstructing the System: missing project marker {marker}")

    expected = "D457D797FA5C943D5BB7E7351F62D4A115889B6844F548B8203A301D723B88EB"
    manuscript = base / manuscript_name
    actual = hashlib.sha256(manuscript.read_bytes()).hexdigest().upper()
    if actual != expected:
        errors.append("Reconstructing the System: manuscript SHA-256 mismatch")
    expected_pdf = "76DD6731170EE9D7EC8DB69592C35D60AAD705A6AE0633C97A52EAC42A8DB78D"
    pdf = base / pdf_name
    actual_pdf = hashlib.sha256(pdf.read_bytes()).hexdigest().upper()
    if actual_pdf != expected_pdf:
        errors.append("Reconstructing the System: PDF SHA-256 mismatch")
    checksum_text = (base / "SHA256SUMS.txt").read_text(encoding="utf-8")
    if any(marker not in checksum_text for marker in (expected, manuscript_name, expected_pdf, pdf_name)):
        errors.append("Reconstructing the System: checksum manifest is incomplete")

    for page_name in ("index.html", "full-portfolio.html"):
        page_text = (ROOT / page_name).read_text(encoding="utf-8")
        if "projects/reconstructing-the-system/" not in page_text:
            errors.append(f"{page_name}: HUMINT manuscript project link is missing")


def validate_intelligence_fieldbook(errors: list[str]) -> None:
    fieldbook = ROOT / "intelligence-officer" / "sectors.html"
    text = fieldbook.read_text(encoding="utf-8")
    if text.count('class="sector-brief"') != 22:
        errors.append("Intelligence fieldbook: expected exactly 22 sector briefs")
    if text.count("<dt>") != 110:
        errors.append("Intelligence fieldbook: expected five analytic fields for each of 22 sectors")
    for marker in (
        "Questions to ask",
        "Investigation path",
        "Issues and indicators",
        "Evidence and specialists",
        "Cross-sector investigations",
        "International relations",
        "Environment &amp; climate systems",
        "Water &amp; wastewater",
        "There is no universal “best” source",
        "All 30 source types",
        "88</b> priority questions",
        "66</b> decision gates",
        'id="sector-search"',
        'id="expand-all"',
        'id="collapse-all"',
        'id="fieldbook-menu-toggle"',
        'aria-controls="fieldbook-navigation"',
    ):
        if marker not in text:
            errors.append(f"Intelligence fieldbook: missing marker {marker}")

    fieldbook_script = (ROOT / "intelligence-officer" / "sectors.js").read_text(encoding="utf-8")
    catalog_block, investigation_block = fieldbook_script.split("const sectorInvestigations =", maxsplit=1)
    investigation_block = investigation_block.split("const sourceById", maxsplit=1)[0]
    source_catalog_ids = {
        int(source_id)
        for source_id in re.findall(r'\{ id: (\d+), label:', catalog_block)
    }
    used_source_ids = {
        int(source_id)
        for source_id in re.findall(r'\[(\d+), "', investigation_block)
    }
    if source_catalog_ids != set(range(1, 31)):
        errors.append("Intelligence fieldbook: source effectiveness directory must define source IDs 1 through 30")
    if used_source_ids != set(range(1, 31)):
        errors.append("Intelligence fieldbook: sector source stacks must collectively use all 30 source types")
    for marker, expected in {
        'decision: "': 22,
        "questions: [": 22,
        "sources: [": 22,
        "gates: [": 22,
    }.items():
        actual = investigation_block.count(marker)
        if actual != expected:
            errors.append(
                f"Intelligence fieldbook: expected {expected} sector investigation occurrences of {marker}, found {actual}"
            )
    if fieldbook_script.count('createElement("li", "", question)') != 1:
        errors.append("Intelligence fieldbook: priority-question renderer is missing")
    if fieldbook_script.count('createElement("strong", "", label)') != 1:
        errors.append("Intelligence fieldbook: decision-gate renderer is missing")
    if any(pattern in fieldbook_script for pattern in ("fetch(", "XMLHttpRequest", "WebSocket", "localStorage", "sessionStorage")):
        errors.append("Intelligence fieldbook: interactive fieldbook must remain network- and storage-free")
    study = (ROOT / "intelligence-officer" / "study.html").read_text(encoding="utf-8")
    if study.count('class="question"') != 12:
        errors.append("Intelligence study guide: expected exactly 12 scenario questions")
    for marker in (
        "Operation Glass Meridian",
        "Operation Harbor Lantern",
        "Reconstructing the System",
        "30 intelligence source types",
        "22-sector intelligence investigations",
    ):
        if marker not in study:
            errors.append(f"Intelligence study guide: missing restored project marker {marker}")

    literacy = (ROOT / "intelligence-officer" / "core-literacy.html").read_text(encoding="utf-8")
    if literacy.count('class="literacy-card"') != 22:
        errors.append("Intelligence core literacy lab: expected exactly 22 sector exercises")
    if literacy.count('class="literacy-example"') != 22:
        errors.append("Intelligence core literacy lab: expected one fictional example per sector")
    if literacy.count('class="literacy-question"') != 66:
        errors.append("Intelligence core literacy lab: expected three questions per sector")
    if literacy.count('class="literacy-data"') != 22:
        errors.append("Intelligence core literacy lab: expected one operational data request per sector")
    for marker in (
        "The universal data request",
        "Decision + unit of analysis + baseline",
        "Operational data request",
        "Repetition alone does not prove attribution",
        "Turn the data into a decision product",
    ):
        if marker not in literacy:
            errors.append(f"Intelligence core literacy lab: missing marker {marker}")

    workbench = (ROOT / "intelligence-officer" / "collection-workbench.html").read_text(encoding="utf-8")
    expected_counts = {
        'class="requirement-card"': 3,
        'class="hypothesis-card"': 3,
        'class="evidence-card"': 12,
        'class="collection-row"': 6,
        'class="indicator-card"': 12,
    }
    for marker, expected in expected_counts.items():
        actual = workbench.count(marker)
        if actual != expected:
            errors.append(
                f"Intelligence collection workbench: expected {expected} occurrences of {marker}, found {actual}"
            )
    for marker in (
        "Operation Cascade Line",
        "Portfolio truth boundary",
        "Priority intelligence requirements",
        "Synthetic evidence ledger",
        "Indicator and warning matrix",
        "Interactive analyst lab",
        "Worked decision brief",
        'id="assessment-builder"',
        "entirely fictional",
    ):
        if marker not in workbench:
            errors.append(f"Intelligence collection workbench: missing marker {marker}")

    workbench_script = (ROOT / "intelligence-officer" / "collection-workbench.js").read_text(encoding="utf-8")
    without_comments = re.sub(r"/\*.*?\*/|//[^\n]*", "", workbench_script, flags=re.S)
    forbidden = {
        "fetch calls": r"(?<![\w])fetch\s*\(",
        "XMLHttpRequest": r"new\s+XMLHttpRequest",
        "WebSocket": r"new\s+WebSocket\s*\(",
        "localStorage": r"localStorage",
        "sessionStorage": r"sessionStorage",
        "eval": r"(?<![\w])eval\s*\(",
        "Function constructor": r"new\s+Function\s*\(",
    }
    for label, pattern in forbidden.items():
        if re.search(pattern, without_comments):
            errors.append(f"Intelligence collection workbench: forbidden {label}")

    for page_name in ("index.html", "core-literacy.html", "study.html", "sectors.html"):
        page = ROOT / "intelligence-officer" / page_name
        if "collection-workbench.html" not in page.read_text(encoding="utf-8"):
            errors.append(f"Intelligence collection workbench: missing navigation link from {page_name}")
    if "intelligence-officer/collection-workbench.html" not in (
        ROOT / "full-portfolio.html"
    ).read_text(encoding="utf-8"):
        errors.append("Full portfolio: intelligence collection workbench link is missing")

    influence = (ROOT / "intelligence-officer" / "influence-analysis.html").read_text(encoding="utf-8")
    influence_counts = {
        'class="doctrine-phase"': 6,
        'class="vector-card': 6,
        'class="matrix-row"': 6,
        'class="coercive-domain ': 6,
        'class="coercive-row"': 6,
        'href="#coercive-control"': 2,
        'id="influence-menu-toggle"': 1,
        'class="hamburger-lines"': 1,
        'class="proxy-role"': 6,
        'class="indicator-check"': 12,
    }
    for marker, expected in influence_counts.items():
        actual = influence.count(marker)
        if actual != expected:
            errors.append(
                f"PSYOP analysis division: expected {expected} occurrences of {marker}, found {actual}"
            )
    for marker in (
        "Safety and truth boundary",
        "No legitimate method guarantees control over a person",
        "The function exists—but it is governed, authorized, and assessed",
        "eight-step Target Audience Analysis Model",
        "Six-direction convergence",
        "The Six-Domain Coercive-Control Matrix",
        "Descriptive, not sequential",
        "No domain is required",
        "Observed harm does not prove coordinated authorship",
        "Evidence ladder for coercive-control analysis",
        "Open navigation menu",
        "Operation Mirror Current",
        "Convergence is not control",
        "Mandatory legal and ethical gates",
        "TM3_53x11.pdf",
        "adp3_13.pdf",
        "AJP-10.1%20EDA%20V1%20E.pdf",
    ):
        if marker not in influence:
            errors.append(f"PSYOP analysis division: missing marker {marker}")

    influence_script = (ROOT / "intelligence-officer" / "influence-analysis.js").read_text(encoding="utf-8")
    influence_without_comments = re.sub(r"/\*.*?\*/|//[^\n]*", "", influence_script, flags=re.S)
    influence_forbidden = {
        "fetch calls": r"(?<![\w])fetch\s*\(",
        "XMLHttpRequest": r"new\s+XMLHttpRequest",
        "WebSocket": r"new\s+WebSocket\s*\(",
        "localStorage": r"localStorage",
        "sessionStorage": r"sessionStorage",
        "eval": r"(?<![\w])eval\s*\(",
        "Function constructor": r"new\s+Function\s*\(",
    }
    for label, pattern in influence_forbidden.items():
        if re.search(pattern, influence_without_comments):
            errors.append(f"PSYOP analysis division: forbidden {label}")

    for page_name in (
        "index.html",
        "core-literacy.html",
        "collection-workbench.html",
        "strategy-investigations.html",
        "study.html",
        "sectors.html",
    ):
        page = ROOT / "intelligence-officer" / page_name
        if "influence-analysis.html" not in page.read_text(encoding="utf-8"):
            errors.append(f"PSYOP analysis division: missing navigation link from {page_name}")
    if "intelligence-officer/influence-analysis.html" not in (
        ROOT / "full-portfolio.html"
    ).read_text(encoding="utf-8"):
        errors.append("Full portfolio: PSYOP analysis division link is missing")

    strategy = (ROOT / "intelligence-officer" / "strategy-investigations.html").read_text(encoding="utf-8")
    strategy_counts = {
        'class="level-card ': 4,
        'class="relationship-cycle"': 1,
        'class="pattern-grid"': 1,
        'role="tab"': 4,
        'id="strategy-menu-toggle"': 1,
        'class="hamburger-lines"': 1,
    }
    for marker, expected in strategy_counts.items():
        actual = strategy.count(marker)
        if actual != expected:
            errors.append(
                f"Strategy investigations lab: expected {expected} occurrences of {marker}, found {actual}"
            )
    planning_block = strategy.split('class="planning-board"', maxsplit=1)[1].split(
        'class="decision-equation"', maxsplit=1
    )[0]
    if planning_block.count("<article>") != 9:
        errors.append("Strategy investigations lab: expected exactly nine planning tests")
    pattern_block = strategy.split('class="pattern-grid"', maxsplit=1)[1].split(
        '</section>', maxsplit=1
    )[0]
    if pattern_block.count("<article>") != 8:
        errors.append("Strategy investigations lab: expected exactly eight defensive-recognition patterns")
    relationship_block = strategy.split('class="relationship-cycle"', maxsplit=1)[1].split(
        'class="relationship-comparison"', maxsplit=1
    )[0]
    if relationship_block.count("<article>") != 6:
        errors.append("Strategy investigations lab: expected exactly six ethical relationship stages")
    for marker in (
        "Tactics are not strategy",
        "The nine-test decision matrix",
        "How statecraft moves through institutions",
        "Trust is an intelligence capability—and an obligation",
        "Eight patterns to recognize without overclaiming",
        "Operation Long Ledger",
        "Operation Broken Compass",
        "Operation Civic Bridge",
        "Operation Narrow Gate",
        "Observed, assessed, unproven",
        "No supplied transcript, audio performance, or video imagery is republished here",
    ):
        if marker not in strategy:
            errors.append(f"Strategy investigations lab: missing marker {marker}")

    strategy_script = (ROOT / "intelligence-officer" / "strategy-investigations.js").read_text(
        encoding="utf-8"
    )
    for marker, expected in {
        "hypotheses: [": 4,
        "evidence: [": 4,
        "required: [": 4,
        "leading: ": 4,
        "judgment: ": 4,
        "trigger: ": 4,
    }.items():
        actual = strategy_script.count(marker)
        if actual != expected:
            errors.append(
                f"Strategy investigations lab: expected {expected} case occurrences of {marker}, found {actual}"
            )
    strategy_without_comments = re.sub(r"/\*.*?\*/|//[^\n]*", "", strategy_script, flags=re.S)
    for label, pattern in {
        "fetch calls": r"(?<![\w])fetch\s*\(",
        "XMLHttpRequest": r"new\s+XMLHttpRequest",
        "WebSocket": r"new\s+WebSocket\s*\(",
        "localStorage": r"localStorage",
        "sessionStorage": r"sessionStorage",
        "eval": r"(?<![\w])eval\s*\(",
        "Function constructor": r"new\s+Function\s*\(",
    }.items():
        if re.search(pattern, strategy_without_comments):
            errors.append(f"Strategy investigations lab: forbidden {label}")

    for page_name in (
        "index.html",
        "core-literacy.html",
        "collection-workbench.html",
        "influence-analysis.html",
        "study.html",
        "sectors.html",
    ):
        page = ROOT / "intelligence-officer" / page_name
        if "strategy-investigations.html" not in page.read_text(encoding="utf-8"):
            errors.append(f"Strategy investigations lab: missing navigation link from {page_name}")
    if "intelligence-officer/strategy-investigations.html" not in (
        ROOT / "full-portfolio.html"
    ).read_text(encoding="utf-8"):
        errors.append("Full portfolio: strategy investigations lab link is missing")


def main() -> None:
    errors: list[str] = []
    validate_html(errors)
    validate_home(errors)
    validate_full_portfolio(errors)
    validate_general_it(errors)
    validate_class8_lab(errors)
    validate_git_mb(errors)
    validate_geology(errors)
    validate_archaeology(errors)
    validate_history(errors)
    validate_science(errors)
    validate_space_science(errors)
    validate_soc_management(errors)
    validate_hamburger_navigation(errors)
    validate_atlas_upgrade(errors)
    validate_glass_meridian(errors)
    validate_reconstructing_system(errors)
    validate_intelligence_fieldbook(errors)
    if errors:
        for error in errors:
            print(f"FAIL: {error}")
        raise SystemExit(1)
    print(f"PASS: validated {len(HTML_FILES)} HTML pages")
    print("PASS: local links, IDs, landing and full-portfolio navigation, and external-tab safety")
    print("PASS: General IT Field Desk navigation, responsive UI, searchable libraries, safety boundary, and static-browser boundary")
    print("PASS: CDL Lab has the checksum-preserved Class 8 engineering app, centered 70-question foundation and 264-question Class A Academy, the 222-scenario Safety Studio, the 51-jurisdiction Hazard Atlas with 30 named-road profiles, stable manual scrolling, responsive portfolio shells, and static-browser boundaries")
    print("PASS: GIT & MB atlas has 61 illustrated targets, 39 binary profiles, 11 labs, 6 workflows, 15 questions, 35 glossary terms, published references, source-package integrity, and a static-browser boundary")
    print("PASS: Geology Field Guide navigation, 20-domain architecture, 6-system energy module, plate lab, investigations, and static-browser boundary")
    print("PASS: Archaeology reference navigation, 39 chapters, 22 regions, PDF integrity, critical-evidence method, reader, and static-browser boundary")
    print("PASS: History research atlas has 201 generations, 17 deep studies, 159 influence dossiers, 530-page PDF integrity, reader, and static-browser boundary")
    print("PASS: Science reference navigation, 28 disciplines, 4 inquiry investigations, PDF integrity, reader, and static-browser boundary")
    print("PASS: Space Science mission desk has 26 divisions, all 650 eight-page subjects, 5,294-page PDF integrity, orbit lab, reader, and landing feature")
    print("PASS: SOC Management recruiter path, four-role model, decision room, command dashboard, governance, reporting, and evidence boundary")
    print("PASS: persistent three-line hamburger opens complete navigation on desktop and mobile")
    print("PASS: Glass Meridian structure, 30-report model, and no-network boundary")
    print("PASS: Reconstructing the System links, truth boundary, package, and manuscript hash")
    print("PASS: intelligence fieldbook has 22 sectors, 88 priority questions, 30 source profiles, and 66 decision gates")
    print("PASS: core literacy lab has 22 examples, 66 questions, and 22 operational data requests")
    print("PASS: collection workbench has 3 requirements, 3 hypotheses, 12 evidence records, and 12 indicators")
    print("PASS: PSYOP division has doctrine gates, 6-direction influence analysis, 6-domain coercive-control analysis, 6 roles, and 12 indicators")
    print("PASS: strategy lab has 4 levels, 9 planning tests, 8 defensive patterns, and 4 interactive investigations")


if __name__ == "__main__":
    main()
