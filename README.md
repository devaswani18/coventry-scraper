# Coventry University Course Scraper

**Assignment:** Senbonzakura Consultancy – Round 2 Scraping Task  
**Source:** https://www.coventry.ac.uk (official pages only)

---

## What This Scraper Does

This scraper:
1. Visits 5 official Coventry University course pages
2. Extracts structured data for each course
3. Saves the results to `coventry_courses.json`

All data comes **only** from `coventry.ac.uk`. No third-party sources are used.

---

## Project Structure

```
coventry_scraper/
├── scraper.py           ← main scraper script
├── coventry_courses.json← output data (5 courses)
└── README.md            ← this file
```

---

## Setup Steps

### 1. Make sure Python 3.9+ is installed
```bash
python --version
```

### 2. Install dependencies
```bash
pip install requests beautifulsoup4
```

### 3. Run the scraper
```bash
python scraper.py
```

The script will print progress logs and save `coventry_courses.json` in the same folder.

---

## Dependencies

| Package        | Purpose                          |
|----------------|----------------------------------|
| `requests`     | Fetches web pages via HTTP       |
| `beautifulsoup4` | Parses HTML to extract text    |
| `re`, `json`, `time`, `logging` | Python standard library |

---

## How to Run

```bash
# Clone / copy this folder to your machine, then:
cd coventry_scraper
pip install requests beautifulsoup4
python scraper.py
```

Expected output:
```
10:00:01 [INFO] Starting Coventry University scraper …
10:00:01 [INFO] Fetched: https://www.coventry.ac.uk/course-structure/... [200]
10:00:01 [INFO]   ✓ Advanced Aerospace Engineering MSc
...
10:00:10 [INFO] Done! 5 courses saved to coventry_courses.json
```

---

## Output Format Explanation

The output is a **JSON array** of 5 objects. Each object maps to one course and follows the required schema.

| Field | Description |
|---|---|
| `program_course_name` | Full official course title (e.g. "Advanced Aerospace Engineering MSc") |
| `university_name` | Always "Coventry University" |
| `course_website_url` | The exact official course page URL |
| `campus` | Campus name (Coventry / London / Scarborough) |
| `country` | "United Kingdom" |
| `address` | Physical address of the main campus |
| `study_level` | "Postgraduate" or "Undergraduate" inferred from URL path |
| `course_duration` | Duration text scraped from the page |
| `all_intakes_available` | Available intake months (e.g. September, January) |
| `mandatory_documents_required` | Documents listed on the entry requirements section |
| `yearly_tuition_fee` | Tuition fee text or link to the fees page |
| `scholarship_availability` | Whether scholarships exist + link |
| `gre_gmat_mandatory_min_score` | GRE/GMAT requirement ("NA" if not required) |
| `indian_regional_institution_restrictions` | Any restrictions on Indian institutions ("NA" if none stated) |
| `class_12_boards_accepted` | Class 12 board info (relevant mainly for UG courses) |
| `gap_year_max_accepted` | Maximum gap year accepted ("NA" if not stated) |
| `min_duolingo` | Minimum Duolingo score ("NA" if not mentioned) |
| `english_waiver_class12` | English waiver condition info |
| `english_waiver_moi` | Medium of Instruction waiver info |
| `min_ielts` | Minimum IELTS overall score and component requirement |
| `kaplan_test_of_english` | Kaplan score requirement ("NA" if not mentioned) |
| `min_pte` | Minimum PTE score ("NA" if not stated on page) |
| `min_toefl` | Minimum TOEFL score ("NA" if not stated on page) |
| `ug_academic_min_gpa` | Undergraduate degree classification required |
| `twelfth_pass_min_cgpa` | 12th pass CGPA ("NA" for PG courses) |
| `mandatory_work_exp` | Whether work experience is mandatory |
| `max_backlogs` | Maximum backlogs allowed ("NA" if not stated) |

**Missing values:** Any field not found on the page is returned as `"NA"`.

---

## Design Decisions

- **Polite scraping:** 1.5 second delay between requests to avoid overloading the server.
- **Modular functions:** Each field has its own extractor function — easy to update.
- **No third-party sources:** All URLs begin with `https://www.coventry.ac.uk`.
- **Graceful error handling:** If a page fails to load, the record is still included with `"NA"` values.
- **Deduplication:** The scraper tracks seen URLs and skips duplicates.
