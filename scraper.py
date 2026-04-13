import re
import json
import time
import logging
import requests
from bs4 import BeautifulSoup

UNIVERSITY_NAME = "Coventry University"
COUNTRY         = "United Kingdom"
ADDRESS         = "Priory Street, Coventry, CV1 5FB, United Kingdom"
CAMPUS          = "Coventry"

COURSE_URLS = [
    "https://www.coventry.ac.uk/course-structure/pg/ees/advanced-aerospace-engineering-msc/",
    "https://www.coventry.ac.uk/course-structure/pg/eec/advanced-mechanical-engineering-msc/",
    "https://www.coventry.ac.uk/course-structure/pg/ees/advanced-software-engineering-msc/",
    "https://www.coventry.ac.uk/course-structure/pg/cbl/accounting-and-financial-management-msc/",
    "https://www.coventry.ac.uk/course-structure/pg/eec/automotive-engineering-msc/",
]

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-GB,en;q=0.9",
}

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger(__name__)


def fetch_page(url):
    try:
        resp = requests.get(url, headers=HEADERS, timeout=20)
        resp.raise_for_status()
        log.info("Fetched: %s  [%s]", url, resp.status_code)
        return BeautifulSoup(resp.text, "html.parser")
    except requests.RequestException as e:
        log.warning("Failed to fetch %s: %s", url, e)
        return None


def clean(text):
    if not text:
        return "NA"
    result = re.sub(r"\s+", " ", text).strip()
    return result if result else "NA"


def find_text_near_label(soup, *labels):
    full_text = soup.get_text(separator="\n", strip=True)
    lines = [l.strip() for l in full_text.split("\n") if l.strip()]
    for i, line in enumerate(lines):
        for label in labels:
            if label.lower() in line.lower():
                snippet = " | ".join(lines[i : i + 3])
                return clean(snippet)
    return "NA"


def extract_section_text(soup, heading_text):
    for tag in soup.find_all(["h2", "h3", "h4"]):
        if heading_text.lower() in tag.get_text().lower():
            parts = []
            for sibling in tag.find_next_siblings():
                if sibling.name in ("h2", "h3", "h4"):
                    break
                text = sibling.get_text(separator=" ", strip=True)
                if text:
                    parts.append(text)
            return clean(" ".join(parts)) if parts else "NA"
    return "NA"


def extract_course_name(soup):
    h1 = soup.find("h1")
    return clean(h1.get_text()) if h1 else "NA"


def extract_study_level(url):
    if "/pg/" in url:
        return "Postgraduate"
    if "/ug/" in url:
        return "Undergraduate"
    return "NA"


def extract_duration(soup):
    return find_text_near_label(soup, "Duration", "Course length", "Full-time", "Part-time")


def extract_tuition_fee(soup):
    return find_text_near_label(soup, "Tuition fee", "Tuition Fee", "fees", "per year")


def extract_ielts(soup):
    return find_text_near_label(soup, "IELTS", "ielts")


def extract_pte(soup):
    return find_text_near_label(soup, "PTE", "Pearson")


def extract_toefl(soup):
    return find_text_near_label(soup, "TOEFL", "toefl")


def extract_scholarships(soup):
    return find_text_near_label(soup, "scholarship", "bursary", "funding")


def extract_entry_requirements(soup):
    section = extract_section_text(soup, "Entry requirements")
    if section == "NA":
        section = find_text_near_label(soup, "entry requirement", "minimum requirement", "honours degree")
    return section


def extract_work_exp(soup):
    return find_text_near_label(soup, "work experience", "professional experience", "industry experience")


def extract_intakes(soup):
    return find_text_near_label(soup, "September", "January", "intake", "start date", "entry")


def extract_gre_gmat(soup):
    return find_text_near_label(soup, "GRE", "GMAT")


def extract_documents(soup):
    return find_text_near_label(
        soup,
        "document", "transcript", "personal statement",
        "reference", "passport", "CV", "portfolio"
    )


def extract_backlogs(soup):
    return find_text_near_label(soup, "backlog", "arrear", "fail")


def extract_ug_gpa(soup):
    return find_text_near_label(soup, "2:1", "2:2", "GPA", "honours degree", "undergraduate degree")


def extract_12th_cgpa(soup):
    return find_text_near_label(soup, "12th", "class 12", "twelfth", "secondary school", "A-level")


def extract_english_waiver(soup):
    return find_text_near_label(soup, "waiver", "exempt", "English language requirements")


def extract_duolingo(soup):
    return find_text_near_label(soup, "Duolingo")


def extract_kaplan(soup):
    return find_text_near_label(soup, "Kaplan")


def parse_course(url):
    log.info("Parsing course: %s", url)
    soup = fetch_page(url)

    if soup is None:
        return _empty_record(url)

    record = {
        "program_course_name":                     extract_course_name(soup),
        "university_name":                         UNIVERSITY_NAME,
        "course_website_url":                      url,
        "campus":                                  CAMPUS,
        "country":                                 COUNTRY,
        "address":                                 ADDRESS,
        "study_level":                             extract_study_level(url),
        "course_duration":                         extract_duration(soup),
        "all_intakes_available":                   extract_intakes(soup),
        "mandatory_documents_required":            extract_documents(soup),
        "yearly_tuition_fee":                      extract_tuition_fee(soup),
        "scholarship_availability":                extract_scholarships(soup),
        "gre_gmat_mandatory_min_score":            extract_gre_gmat(soup),
        "indian_regional_institution_restrictions": "NA",
        "class_12_boards_accepted":                extract_12th_cgpa(soup),
        "gap_year_max_accepted":                   find_text_near_label(soup, "gap year"),
        "min_duolingo":                            extract_duolingo(soup),
        "english_waiver_class12":                  extract_english_waiver(soup),
        "english_waiver_moi":                      extract_english_waiver(soup),
        "min_ielts":                               extract_ielts(soup),
        "kaplan_test_of_english":                  extract_kaplan(soup),
        "min_pte":                                 extract_pte(soup),
        "min_toefl":                               extract_toefl(soup),
        "ug_academic_min_gpa":                     extract_ug_gpa(soup),
        "twelfth_pass_min_cgpa":                   extract_12th_cgpa(soup),
        "mandatory_work_exp":                      extract_work_exp(soup),
        "max_backlogs":                            extract_backlogs(soup),
    }
    return record


def _empty_record(url):
    return {k: "NA" for k in [
        "program_course_name", "university_name", "course_website_url",
        "campus", "country", "address", "study_level", "course_duration",
        "all_intakes_available", "mandatory_documents_required",
        "yearly_tuition_fee", "scholarship_availability",
        "gre_gmat_mandatory_min_score", "indian_regional_institution_restrictions",
        "class_12_boards_accepted", "gap_year_max_accepted",
        "min_duolingo", "english_waiver_class12", "english_waiver_moi",
        "min_ielts", "kaplan_test_of_english", "min_pte", "min_toefl",
        "ug_academic_min_gpa", "twelfth_pass_min_cgpa",
        "mandatory_work_exp", "max_backlogs",
    ]} | {"course_website_url": url}


def main():
    log.info("Starting Coventry University scraper...")
    results = []
    seen_urls = set()

    for url in COURSE_URLS:
        if url in seen_urls:
            log.warning("Duplicate URL skipped: %s", url)
            continue
        seen_urls.add(url)

        record = parse_course(url)
        results.append(record)
        log.info("  Done: %s", record.get("program_course_name", url))

        time.sleep(1.5)

        if len(results) >= 5:
            break

    output_path = "coventry_courses.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    log.info("Saved %d courses to %s", len(results), output_path)
    return results


if __name__ == "__main__":
    main()
