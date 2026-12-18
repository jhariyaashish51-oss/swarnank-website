# Prompt: Swarnank Test Pack JSON banane ke liye
(Ye poora text copy karke kisi bhi Claude chat me paste karein, saath me apne sawal / PDF / notes attach karein. Neeche [ ] wali jagah bharein.)

---

You are preparing an import file for the Swarnank Career Institute website (swarnank.com). The admin will upload it in **Admin → Import Test Pack**. If the file breaks any rule below, the import fails. Follow every rule exactly.

## My request
- Target series: [neeche ki table se series ka naam likhein]
- Kis hisse me (stage): [table ke "Stage" column se, ya "none"]
- Test ka type: [mock / sectional / topic / previous_year / current_affairs / daily_quiz]
- Kya banana hai: [jaise "Maths ke 5 topic tests, 25 sawal har test, Hindi + English"]
- Source: [attached PDF / notes / "naye original sawal banao"]

## Output: exactly ONE JSON file
File name: `<series-short-name>-<what>.json` (e.g. `ssc-cgl-maths-topic.json`). Encoding: UTF-8. Plain JSON only: no comments, no trailing commas, no markdown fences inside the file.

```json
{
  "format": "swarnank-test-pack-1",
  "series": {
    "course_id": "<UUID from the table below>",
    "title": "<exact series title from the table below>"
  },
  "papers": [
    {
      "title": "<unique test name>",
      "paper_type": "topic",
      "subject": "Mathematics",
      "stage": null,
      "duration_minutes": 30,
      "marks_per_question": 1,
      "negative_marks": 0,
      "questions": [
        {
          "q": 1,
          "text": "English question text",
          "options": ["Option A", "Option B", "Option C", "Option D"],
          "answer": "C",
          "text_hi": "हिंदी प्रश्न",
          "options_hi": ["विकल्प A", "विकल्प B", "विकल्प C", "विकल्प D"],
          "explanation": "English solution (optional)",
          "explanation_hi": "हिंदी हल / व्याख्या",
          "subject": "Mathematics"
        }
      ],
      "answer_key": [ { "q": 1, "answer": "C", "subject": "Mathematics" } ]
    }
  ]
}
```

## Hard rules (break one and the import fails)
1. `"format"` must be exactly `"swarnank-test-pack-1"`.
2. `series.course_id` and `series.title` must be copied **exactly** from the table below. Do not invent a new series. Only if I say "nayi series", leave out `course_id`, give a new `title` and add a `description`; the series is then created **hidden**.
3. Each paper needs **1 to 300 questions**.
4. Each question needs:
   - `text` (English) **or** `text_hi` (Hindi). For a Hindi-only question, put the Hindi in `text` too.
   - `options`: an array of **2 to 6** strings, normally **exactly 4**. No empty string. Do not put "A)" or "(a)" in front of the option text.
   - `answer`: **one capital letter** `"A"`–`"D"` (up to `"F"` only if there are 5–6 options). Never a number, never the option text.
5. If `text_hi` is given, `options_hi` must have **the same number of options in the same order** as `options`. The correct answer must be the same letter in both languages.
6. `q` numbers start at 1 and go up by 1, with no gaps.
7. `answer_key` must have one entry per question, same `q` and same `answer` as the question. If you are not sure, leave out `answer_key` completely and the website builds it.
8. `paper_type` must be one of: `mock`, `sectional`, `topic`, `previous_year`, `daily_quiz`, `current_affairs`, `speed`, `other`.
9. `stage`: use **only** a stage name listed for that series in the table, copied exactly, or `null`. Never make up a new stage. It would create a new tab on the website.
10. **Paper titles must be unique** inside the series and must not match an existing test, because the import **skips** a title that already exists. Start every title with a clear prefix such as `"SSC CGL · Maths Topic Test 01 · Percentage"`.
11. `duration_minutes` is a whole number from 1 to 600. `marks_per_question` is above 0. `negative_marks` is a positive number or 0 (e.g. `0.25`), **not** negative.
12. For `mock` papers: set the top-level `"subject": null` and give each **question** its section in `"subject"` (e.g. "Mathematics", "Reasoning", "General Awareness") so the result page can show section-wise analysis. For other papers, the top-level `subject` is the subject or unit name, and it forms the subject chips/side list on the site. Keep the same spelling every time.
13. No coaching names, logos, phone numbers, URLs or "Page x of y" footers inside questions or solutions. Clean PDF artefacts: doubled matras (ाा → ा, ोो → ो), broken words (कु ल → कुल), and line-break hyphens.
14. Do not copy previous-year papers word for word unless `paper_type` is `previous_year` and I said so. Facts in current affairs must be checked.

## Before giving me the file, run this check (Python) and fix every problem it prints
```python
import json, sys
p = json.load(open(sys.argv[1], encoding="utf-8"))
err = []
assert p.get("format") == "swarnank-test-pack-1", "format"
s = p.get("series", {})
if not (s.get("course_id") or s.get("title")): err.append("series missing")
TYPES = {"mock","sectional","topic","previous_year","daily_quiz","current_affairs","speed","other"}
titles = set()
for i, pa in enumerate(p["papers"], 1):
    t = (pa.get("title") or "").strip(); tag = f"paper {i} '{t}'"
    if len(t) < 2: err.append(f"{tag}: title")
    if t.lower() in titles: err.append(f"{tag}: duplicate title")
    titles.add(t.lower())
    if pa.get("paper_type") not in TYPES: err.append(f"{tag}: paper_type")
    qs = pa.get("questions") or []
    if not 1 <= len(qs) <= 300: err.append(f"{tag}: {len(qs)} questions")
    if not 1 <= int(pa.get("duration_minutes", 0)) <= 600: err.append(f"{tag}: duration")
    if float(pa.get("negative_marks", 0)) < 0: err.append(f"{tag}: negative_marks < 0")
    for n, q in enumerate(qs, 1):
        o = q.get("options") or []
        L = "ABCDEF"[:len(o)]
        if q.get("q") != n: err.append(f"{tag} Q{n}: q number {q.get('q')}")
        if not (str(q.get("text") or "").strip() or str(q.get("text_hi") or "").strip()): err.append(f"{tag} Q{n}: no text")
        if not 2 <= len(o) <= 6 or any(not str(x).strip() for x in o): err.append(f"{tag} Q{n}: options")
        if str(q.get("answer")) not in L or len(str(q.get("answer"))) != 1: err.append(f"{tag} Q{n}: answer {q.get('answer')}")
        if q.get("options_hi") is not None and len(q["options_hi"]) != len(o): err.append(f"{tag} Q{n}: options_hi count")
    ak = pa.get("answer_key")
    if ak is not None and (len(ak) != len(qs) or any(a["answer"] != q["answer"] for a, q in zip(ak, qs))):
        err.append(f"{tag}: answer_key does not match questions")
print("\n".join(err) or f"OK: {len(p['papers'])} papers, {sum(len(x['questions']) for x in p['papers'])} questions")
```
Also check by hand: is the correct answer really correct? Is the answer key balanced (A–D roughly equal)? Do the Hindi and English versions match?

Finally, tell me: the number of papers, the number of questions, the stage and type used, and anything a teacher should verify.

## Series table (copy course_id and title exactly)

| Series title | course_id | Stage names allowed |
|---|---|---|
| Current Affairs 2026 — Free Test Series | 69bb3bc2-c67d-48a2-8708-7d596a3b9b24 | null (shown free in every series) |
| Madhya Pradesh Panchayat Sachiv (पंचायत सचिव) | 0ae7c7c1-25bd-4a9e-bb4a-4f28a26311ee | null |
| MP High Court — District Court Assistant Grade III (AG-3)/Stenographer Preliminary Examination | 65ef27bd-0f63-46af-848e-a13da9956744 | null |
| MP POLICE CONSTABLE TEST SERIES 2026 | 25fbcc29-2d16-4e71-b28a-d6ddce5247a5 | null |
| MPESB ADDET (Animal Husbandry & Dairy Diploma) Test Series 2027 | 3f866483-72e6-42a0-9c11-a5daacf84f60 | null |
| MPESB Excise Constable Test Series 2027 | 892f9be6-fd3f-47a9-8c85-30b21877dd9e | null |
| MPESB Group-2 Sub Group-4 (Patwari, Asst Gr-3 etc.) Test Series 2027 | 8a0938a0-dceb-4d91-bac3-ce77f05feada | null |
| MPESB Group-3 Sub Engineer — Civil Test Series 2027 | 98c6c9d2-15ee-40f1-acb6-db2460c71748 | Civil (Full Paper) · Part A (General) · Topic Practice |
| MPESB Group-3 Sub Engineer — Electrical Test Series 2027 | d06d4bf4-ecef-459c-9f1c-5a75f1eeed1f | Electrical (Full Paper) · Part A (General) · Topic Practice |
| MPESB Group-3 Sub Engineer — Mechanical Test Series 2027 | f92d7124-8d07-48a4-ae78-9f3dbf54f28b | Mechanical (Full Paper) · Part A (General) · Topic Practice |
| MPESB Group-4 (Asst Gr-3, Steno etc.) Test Series 2027 | 4e41aee1-f783-4770-b655-20551734ab0a | null |
| MPESB ITI Training Officer — COPA Test Series 2027 | 57cc2d19-f298-4c7c-9d0b-eb24d9ddd63f | COPA · Part A (General) · Topic Practice |
| MPESB ITI Training Officer — Diesel Mechanic Test Series 2027 | 7cdd84b7-cb68-444e-83ac-f50265638cf1 | Diesel Mechanic · Part A (General) · Topic Practice |
| MPESB ITI Training Officer — Electrician Test Series 2027 | 5e8834f3-1eda-4718-9ca4-263239381e0f | Electrician · Part A (General) · Topic Practice |
| MPESB ITI Training Officer — Fitter Test Series 2027 | d4a40385-ecec-46a7-88a3-42613ea2df50 | Fitter · Part A (General) · Topic Practice |
| MPESB JGEE (Joint General Eligibility Exam) Test Series 2027 | 5f482877-8e60-4486-8e3d-d2a1f0e0603c | null |
| MPESB Madhyamik Shikshak Varg 2  — Mathematics Test Series 2027 | 8dc15b02-df1a-405d-948c-bafe06301e77 | Maths (Full Paper) · Part A (General) · Topic Practice |
| MPESB Madhyamik Shikshak Varg 2 — Hindi Test Series 2027 | 2d08837c-4864-45a2-b045-5ec86530d0cf | Hindi (Full Paper) · Part A (General) · Topic Practice |
| MPESB Madhyamik Shikshak Varg 2 — Sanskrit Test Series 2027 | 8a333ae5-2078-443d-b994-7a5a0fc1f059 | Sanskrit (Full Paper) · Part A (General) · Topic Practice |
| MPESB Madhyamik Shikshak Varg 2 — Social Science Test Series 2027 | b2060242-156f-4534-947e-d169c8faa36a | Social Science (Full Paper) · Part A (General) · Topic Practice |
| MPESB Madhyamik Shikshak Varg 2— Science Test Series 2027 | fc80f408-4a76-4dc9-a951-da5b668103c8 | Science (Full Paper) · Part A (General) · Topic Practice |
| MPESB Madhyamik ShikshakVarg 2 — English Test Series 2027 | 6cd9ee33-ee86-4d7b-b3c0-5debd30ef19f | English (Full Paper) · Part A (General) · Topic Practice |
| MPESB Nursing Officer Test Series 2027 | 24fda3de-2a82-468a-93c8-6342ec087dd4 | Full Paper (A + B) · Part A (General) · Topic Practice |
| MPESB PNST (Pre-Nursing Selection Test) Test Series 2027 | a653b2a8-175d-4c43-853d-2af235655d32 | null |
| MPESB Police Constable (GD) Test Series 2027 | 081cb8c4-4a75-4f7a-b334-cc6bbb92b9ff | null |
| MPESB Primary Teacher Varg 3 Test Series 2027 | fe85103a-c0df-4cdd-a8e2-ba73264ee84b | null |
| MPESB Van Rakshak / Jail Prahari Test Series 2027 | 7ca02227-b286-4038-9d73-c3a1d6a3fc35 | null |
| MPPSC 2027 Prelims Test Series (प्रिलिम्स टेस्ट सीरीज़) Medium: हिंदी & English | 5f9407b7-2f4d-4784-b9ad-fc9777fd01c9 | Prelims, or null |
| MPSI Mains Test Series 2026-27 | 5c833f22-b69f-45b9-ae9b-9a52f4a760ed | Paper I · Paper II |
| RRB ALP (Assistant Loco Pilot) CBT-1 Test Series 2026 | aca3a9b0-d38f-4c02-ac95-b1385051c4da | CBT-1 |
| RRB Group D (Level-1) Test Series 2026 | 6d47b8c9-d17e-4dae-bff8-370c2b2963c7 | null |
| RRB NTPC (Graduate Level) | a91d0476-8d8d-4b63-a471-3466556b5c52 | CBT-1 · CBT-2 |
| RRB NTPC (Undergraduate Level) 10+2 | f600da64-42ba-45ad-86bc-d2d35679f24b | CBT-1 |
| SSC CGL Test Series 2026 | 96d82921-c5fa-4c15-80b0-b991d4210898 | null |
| SSC CHSL Test Series 2026 | da240037-3b53-492f-8228-60c8029ba9bf | Tier-I |
| SSC CPO (SI) Test Series 2026 | f4be28da-f09e-4b57-84d3-c9122ec16f2f | null |
| SSC Current Affairs 2026 Test Series | 5ef43ada-a68a-4caf-9c66-5d3aac18e20e | null |
| SSC GD Constable Test Series 2026 | 03ebc4ad-82e1-49a9-bdfe-f49dd0bf977f | null |
| SSC JE Test Series 2026 (Reasoning + GA) | b62665f7-64f7-4477-9213-e9bc2b2745cf | null |
| SSC MTS & Havaldar Test Series 2026 | 8e9010a2-f3b5-4509-bb1b-51e980ab76ea | Session I · Session II, or null |
| SSC Selection Post Test Series 2026 | 8828c6b7-3aee-4bad-9413-8d28df76e728 | null |
| SSC Stenographer Grade C & D Test Series 2026 | 3058b00c-cd0c-4323-b311-839498198079 | null |

Website notes (no action needed, just for planning):
- Topic and sectional tests are grouped by their `subject` (side list on computer, cards on mobile). The first test of each subject is free automatically.
- Tests show in the order they are imported (first in the file = first on the site).
- Bilingual tests show an E / हि language switch. Explanations show after the student submits.
