# National Standing Orders for Community Health Extension Workers — Section Two: Early Childhood

**Machine-readable transcription for retrieval-augmented generation (RAG)**

| Field | Value |
|---|---|
| Source document | *National Standing Orders for Community Health Extension Workers*, Section Two — Early Childhood |
| Source file | `CHEW-NATIONAL-STANDING-ORDERS-Section-1-7-Protrait-CHEW-048-135 (1).pdf` |
| Source medium | Scanned page images (no embedded text layer); read visually page by page |
| Printed pages covered | **048–135** (88 pages) |
| Chapters covered | **2.1 – 2.34** |
| Page-number convention | Every heading and every decision-table row cites the **printed page number** visible in the page header, not the PDF sequence number |
| PDF-to-printed offset | **printed page = PDF page + 47** (e.g. PDF page 66 = printed page 113) |
| Companion file | `Section2_Early_Childhood_KNOWLEDGE_BASE.json` — same content as entities and typed edges |

---

## How to use this document

This is a **verbatim-with-flags** transcription, not a cleaned-up rewrite. Each chapter is a self-contained unit in a fixed shape, so that a chunker can split on `##` (chapter) and `###` (section) headings and still retrieve complete, interpretable clinical logic:

```
## 2.N CONDITION
### 2.N.1 Overview
### 2.N.2 HISTORY          (the printed HISTORY box)
### 2.N.3 EXAMINATION / ACTIONS   (the printed box of the same name)
### 2.N.4 Decision table   (FINDING ON HISTORY | FINDINGS ON EXAMINATION | CLINICAL JUDGEMENT | ACTION | Page)
### 2.N.5 Health Education (when printed)
> Alignment anomalies in 2.N   (defect record — see below)
```

The printed document has no such numbering: it uses green boxes and unnumbered tables. The section numbering here (`.1`–`.5`) is an **editorial addition** supplied for retrieval stability; the page numbers are the source's own.

**Recommended chunking.** One chunk per chapter (2.N) is too coarse for the large chapters (2.5, 2.6, 2.20, 2.21) and one chunk per decision row loses the history/examination boxes that rows depend on. The structure is built to support the middle option: **chunk = one chapter's §.1–§.3 plus its §.4 decision table**, with the decision table itself additionally split per row for row-level retrieval. Each row carries its own page number, so a retrieved row can always be resolved back to the scan.

### Conventions in this transcription

- **Verbatim text** is reproduced as printed, including the source's own misspellings, broken numbering, missing punctuation and truncated sentences. Nothing is silently repaired; nothing is silently dropped.
- **`[sic]` and bracketed guesses** appear only where the scan is legible but the sense is not, and the guess is marked inline (e.g. "close" for *dose*).
- **`*(history cell blank)*`**, **`*(no severity label printed)*`** and **`*(truncated in source)*`** mark cells that are empty or cut off in the printed page.
- **`> Alignment anomalies in 2.N`** blocks are *editorial*, not source content. They record defects, contradictions, copy-paste contamination, broken internal pointers and OCR-level corruptions. They are placed inside the chapter so that a retrieval chunk carries its own warning, and they are typed as a separate entity class in the JSON file (`defect`). **A downstream system must be able to suppress them** — filter on the `> Alignment anomalies` / `> Note` blockquote pattern or on entity type `defect`.
- **Compound decision rows** (`Moderate to severe`, `Moderate/Severe`, `Severe-moderate-mild`) are reproduced exactly; there is no single severity scale across Section Two (see the register at the end).

### Relationship types used (and mirrored in the JSON)

| Edge | Meaning in this document |
|---|---|
| `finding_supports_judgement` | A history or examination finding that counts toward the printed judgement for that row |
| `finding_group(min_count=N)` | A conjunctive threshold: the row requires **N or more** of a listed set of signs ("two or more of the following signs"). Where a row lists alternatives joined by OR, the group is `min_count=1` |
| `judgement_triggers_action` | The judgement that opens the row's action list |
| `action_includes_drug` → `dose_rule` | Drug reached from an action, with its age/weight band and duration |
| `action_referral` | "REFER … to the appropriate health facility"; carries a *modality*: immediate / conditional ("if no improvement in N days") / conditional on non-removability |
| `cross_reference` | An explicit pointer in the source ("Treat as 3 above", "see dosage in section 2.2", "REFER to Malnutrition section", "refer to section on malaria treatment") |
| `contraindicated_with` / `de_prescribe` | An explicit instruction not to give something ("Do not give oral Analgesic, if burns above 10%", "Stop all medicines unless absolutely necessary") |
| `sibling_set` | Near-identical action cells across rows that differ only by a severity word |

---

## Two structural facts that govern retrieval

**1. Severity words are not monotonic.** "Severe" does not reliably imply immediate referral, and "Moderate"/"Mild" does not reliably imply clinic management. Concretely: 2.20 row I (Mastoiditis, first version) is Severe with no referral step at all; 2.8 rows V–VI are Moderate but both end in immediate referral; 2.10 row III is Severe SAM managed as an outpatient with a 3-day review; 2.9 row I is "Mild" but carries lifelong folic acid and daily proguanil. Any routing logic must read the **action cell**, not the severity word.

**2. The document contains a duplicated, revised chapter.** Chapter 2.20 exists twice: an **unnumbered draft** on printed pages 99–102 and a **numbered revision** on 103–108. The revision is identifiable because its row I gained the missing "REFER immediately" step. Four decision rows (IV, V, XIII, XIV) exist **only** in the draft and are reproduced here under `2.20 … first version`. Retrieval for "ear discharge more than 14 days" returns **three** rows with three different severities (see register item R‑3).

---

## Chapter index

| Chapter | Title | Printed page(s) |
|---|---|---|
| 2.0 | Early childhood (section introduction) | 49 |
| 2.1 | Child's first visit | 49–50 |
| 2.2 | Healthy child | 51–52 |
| 2.3 | Fever | 53–56 |
| 2.4 | Convulsion | 57–58 |
| 2.5 | Cough / difficult breathing | 59–61 |
| 2.6 | Diarrhoea | 63–66 |
| 2.7 | Vomiting | 67–68 |
| 2.8 | Pallor | 69–70 |
| 2.9 | Jaundice | 71 |
| 2.10 | Malnutrition | 72–73 |
| 2.11 | HIV/AIDS | 75–76 |
| 2.12 | Measles – type rash | 78–79 |
| 2.13 | Skin disorders | 80–82 |
| 2.14 | Oedema | 83–84 |
| 2.15 | Burns and scalds | 85 |
| 2.16 | Wounds, various bites, sprains and fractures | 88 (continues) |
| 2.17 | Disorders affecting the head | 94 (continues beyond) |
| 2.18 | Neck disorders | 96–97 |
| 2.19 | Eye disorders | 98 |
| 2.20 (draft) | Ear, nose and throat disorders | 99–102 |
| 2.20 (draft, continued) | Ear, nose and throat disorders — first version (continued) | — |
| 2.20 (numbered revision) | Ear, nose and throat disorder — second version | 103–108 |
| 2.21 | Oral health disorders | 109 (continues) |
| 2.22 | Chest/heart disorders | 112 |
| 2.23 | Abdominal disorders | 113–114 |
| 2.24 | Hernia | 115–116 |
| 2.25 | Sexual assault / rape | 117–118 |
| 2.26 | Anal disorders | 119–120 |
| 2.27 | Worm infestation | 121 |
| 2.28 | Urinary and genital disorders | 122 (continues) |
| 2.29 | Arms and legs disorders | 126 (continues) |
| 2.30 | Changes in alertness and behaviour | 128–129 |
| 2.31 | Poisoning | 130 (continues) |
| 2.32 | Emergency conditions | 132–133 |
| 2.33 | High risk groups (orphans and vulnerable children) | 134 |
| 2.34 | School health services | 135 |

---

## Text begins

---

# SECTION TWO — EARLY CHILDHOOD

**Source:** printed pages 48–135 (extract). Section title page (p.48) carries no clinical content.

---

## 2.0 EARLY CHILDHOOD (section introduction)

**Source:** printed page 49.

> The chapter numbering in this section runs 2.0 (section heading), then 2.1 through 2.34. Chapter 2.0 carries no body text of its own; its content begins at 2.1.

---

## 2.1 CHILD'S FIRST VISIT

**Source:** printed page 49–50.

### 2.1.1 Overview

The child's first visit is a very important one and should always include screening for health problems, growth monitoring and promotion, health education on nutrition, immunization and protection from illness and other conditions that are relevant to child and the family. Mothers should be encouraged to bring their children for visits while they are well monthly in the first 2 years of life, every 3 months thereafter until 5 years, and subsequent visits when necessary.

### 2.1.2 HISTORY (as printed)

1. **Birth:** Were pregnancy and birth normal? Where was the child delivered?
   Did the child cry immediately after birth? Was the child jaundiced (yellow) at any time?
2. **Developmental Milestone:** Is the child developing normally?
   - At about the age of 2 months — sees, responds to voice
   - At about the age of 4 months — holds head up
   - At about the age of 8 months — sits by self
   - At about the age of 12 months — walks alone
3. **Immunizations:** What immunization has the child had? Does the child have immunization card?
4. **Nutrition:** How have you been feeding the child?
   Exclusive breast milk if less than 6 months? Complementary feeding, supplementary feeding and breast milk after 6 months?
   What food is he/she eating now? If not exclusively breastfeeding, is mother using any family planning method?
5. **Social:** With whom does the child live? Does mother work outside the home? Who looks after the child when the mother is away? What is your source of water? What type of toilet do you use?
   Is your house screened against mosquitoes?
   Do you use Long Lasting Insecticide Net (LLIN)?
6. **Medical:** Has the child had illnesses in the past?
   E.g. Measles? Mumps? What treatment was given? Where? Any illness or chronic cough in the family?
7. Does the child have any problem now?

### 2.1.3 EXAMINATION / ACTIONS (as printed)

1. General appearance: Well-looking, ill-looking
2. Colour: normal, pale, yellow, blue
3. Skin: rashes, sores, bruises
4. Head: size, swelling, colour and texture of hair, fontanelle-depressed or bulging, sutures-normal or wide
5. Eyes: discharge(sticky), yellow, red and swollen eyelids
6. Nose: discharge—blood, mucus, blockage
7. Neck: glands, masses, stiffness
8. Mouth: ability to suck normally, bleeding gums, dental caries, pallor, sores, cracks, redness of the throat (tonsillitis), abnormality (cleft upper palate)
9. Spine: swelling or opening
10. Chest: breathing normally, respiratory rate (note if 60 per minute or more)
11. Abdomen: condition of umbilical cord, umbilical hernia, rigidity, tenderness, mass and distended
12. Arms and legs: normal movement, deformity, fingers and toes (for extra or joined webbed fingers)
13. Genitalia: abnormality (check vaginal/genital opening, size of clitoris, both testis in scrotal sac), swelling, congenital hernia.
14. Anus: Redness or prolapse, irritation and imperforation.
15. Temperature and pulse: check and record.
16. Weight: check and chart
17. Haemoglobin: estimate and record
18. Developmental Milestone
    - At about the age of 2 months — sees, responds to voice
    - At about the age of 4 months — holds head up
    - At about the age of 8 months — sits by self
    - At about the age of 12 months — walks alone

### 2.1.4 Decision table

| # | FINDING ON HISTORY | FINDINGS ON EXAMINATION | CLINICAL JUDGEMENT | ACTION | Page |
|---|---|---|---|---|---|
| i | No complaint (routine visit) | • No abnormality found on checking child health card for: – Immunization status – Growth monitoring – Hb (haemoglobin) | Well child | 1. Encourage exclusive breast-feeding if under 6 months. 2. Explain growth chart, commend mother and advise to report for regular growth monitoring. 3. REFER to the appropriate health facility for food demonstration at 5 months. Mothers should attend at least once. 4. Advise mother to introduce complementary feeding at 6 months and continue breastfeeding till 2 years. 5. Give Vitamin A if child has not received Vitamin A in the last 4 months: • 2–6 months: 50,000 units • 6–11 months: 100,000 units • 12 months–5 years: 200,000 units. 6. If not fully immunized for age, advise and immunize appropriately (see appendix). 7. Check haemoglobin every 4 months if child is less than 1 year and every 6 months thereafter. 8. Check mother's DT status and advise appropriately. 9. Advise mother on family planning methods. 10. Record findings and management in child's home-based record and give to mother. 11. Give appointment appropriate to child's age. | 50 |
| — | Any abnormal findings | *(no examination cell printed)* | *(no judgement cell printed)* | Refer to appropriate sub-section | 50 |

> **Structural note:** the second printed row ("Any abnormal findings") is a routing row: it carries history only and delegates to the relevant sub-section. In the relationship graph this should be modelled as a wildcard edge `any_abnormal_finding → refer_to_appropriate_subsection`, **not** as a clinical judgement.

### 2.1.5 Health Education

> Green heading is "Health Education", followed by "Encourage the mother on:" (2.2 prints the same lead-in with a semicolon instead of a colon). Verified against the page image; an earlier reading of "Enhance" was a misread and has been removed.

1. Exclusive breast feeding up to 6 months and breast feeding up to 2 years.
2. Immunization
3. Regular clinic attendance
4. Child spacing and good nutrition.
5. Personal and food hygiene
6. Use of long-lasting insecticidal Nets (LLINs)
7. Encourage mother to take home-based records with her anytime she brings child to the clinic or hospital.

---

## 2.2 HEALTHY CHILD

**Source:** printed page 51–52.

### 2.2.1 Overview

The healthy child visit is a very important one for the Community Health Practitioner and should always include screening for health problems, growth monitoring and promotion, health education about nutrition, birth registration, immunization and protection from illness and other conditions as relevant to the family. Mothers should be encouraged to take their children for visits while they are well—two years of life and 3-monthly thereafter until 5 years old. Mothers should equally be taught the importance of keeping clinic appointment(s).

### 2.2.2 HISTORY

*(No separate HISTORY box is printed for 2.2 — history is carried inside the decision table's first column.)*

### 2.2.3 EXAMINATION / ACTIONS

*(No separate EXAMINATION box is printed for 2.2 — examination is carried inside the decision table's second column.)*

### 2.2.4 Decision table

| # | FINDING ON HISTORY | FINDINGS ON EXAMINATION | CLINICAL JUDGEMENT | ACTION | Page |
|---|---|---|---|---|---|
| i | No complaint (routine visit) | • Check child health card for: a. Last clinic appointment and current treatment (if any) b. Immunization status c. Growth monitoring d. Hb (haemoglobin) | Well child | 1. Encourage exclusive breast feeding if under 6 months (feeding option if mother is HIV positive). 2. Interpret result of child's arm circumference/weight to mother and teach mother how to use arm circumference strip. 3. Advise mother to introduce complementary feeding at 6 months. 4. Refer for food demonstration at 5 months. 5. Give Vitamin A if child has not received Vitamin A in the last 4 months: a. 2–6 months 50,000 units b. 6–11 months: 100,000units c. 12 months–5 years: 200,000 units. 6. Advise to report for regular growth monitoring. 7. If not fully immunized for age, advise appropriately (see appendix). 8. Check mother's ID status and advise appropriately. 9. Advise mother on family planning methods. 10. Record findings and management in child's home-based record and give it to mother. 11. Give appointment appropriate to child's age. | 51 |

> **Note on 2.1 vs 2.2:** these two chapters are near-duplicates (both "well child routine visit", same 11-step action set, same Vitamin A banding). Differences: 2.1 says "Check mother's **DT** status"; 2.2 says "Check mother's **ID** status". 2.1 adds "REFFER to the appropriate health facility for food demonstration at 5 months"; 2.2 says "Refer for food demonstration at 5 months". 2.2 adds arm-circumference strip teaching. Retrieval for "well child visit" should return both.

### 2.2.5 Health Education

Encourage the mother on;

1. Exclusive breast-feeding up to 6 months (feeding option if mother is HIV-positive) and breastfeeding up to 2 years.
2. Regular and complete Immunization.
3. Regular clinic attendance.
4. Child spacing and good nutrition using local food to demonstrate.
5. Personal and food hygiene.
6. The use of Long-Lasting Insecticidal Nets (LLINs).
7. Importance of taking home-based records with her anytime she takes child to the clinic or hospital.

---

## 2.3 FEVER

**Source:** printed pages 53–56. Overview/history/examination and row I on p.53; rows II–III on p.54; rows IV–VII on p.55; Health Education on p.56.

### 2.3.1 Overview

Fever is elevation of body temperature above 37.5 °C. Fever is a sign of infection or loss of body fluid. Rapid rise of temperature may lead to fits especially in young children of 6 months to 5 years (febrile convulsion). Some common causes of fever are malaria, tuberculosis, respiratory tract infections, gastrointestinal and other bacterial and viral infections. All patients with a history of fever should be treated and encouraged to drink plenty of water, other fluids and fruits. High fever should be treated as an emergency.

### 2.3.2 HISTORY (as printed)

1. How long has the child had the fever?
2. Is there any convulsion?
3. Has the child ever had any convulsion
4. Is the child having a running nose? Cough? Or difficult breathing?
5. Is the child coughing up blood?
6. Is the child vomiting or having diarrhea?
7. Is the child having bloody diarrhea?
8. Is the child having skin rashes?
9. Is the child having any ear pains? Sore throat? Headache? Stiffness of the neck?
10. Is the child passing urine normally? Is it painful? Is it more or less frequent?
11. Is the child bleeding inside and outside the body? From the eyes, ears and nose?
12. Has any analgesic or other medication been given?

### 2.3.3 EXAMINATION / ACTIONS (as printed)

1. General appearance - ill looking or not.
2. Mouth - roof of mouth (formed completely)
3. Tongue - sore, fissured, smooth, dry, tied - check for band holding tongue, swelling.
4. Tooth - presence or absence of white patches.
5. Lips - Cleft
6. Temperature - check and record.
7. Ear: tenderness behind the ear, discharge, blood.
8. Throat: sores, pains, redness.
9. Neck stiffness, nodes.
10. Abdomen: tenderness, masses, bloated.
11. Temperature and pulse: check and record.

> **Note:** "Temperature" appears twice in the printed examination list (items 6 and 11) — a source duplication.

### 2.3.4 Decision table

| # | FINDING ON HISTORY | FINDINGS ON EXAMINATION | CLINICAL JUDGEMENT | ACTION | Page |
|---|---|---|---|---|---|
| I | Fever with any of the following danger signs:<br>a. Vomiting everything<br>b. Unable to drink, or suckle<br>c. Convulsion or history of convulsing<br>d. Stiff Neck | Temp. Above 37.5 °C with any of the following:<br>• Neck stiffness<br>• Change in alertness<br>• Convulsion<br>• Anaemia (lack of blood)<br>• Prostration<br>• Bulging fontanelle<br>• Moderate dehydration<br>• Lethargic (weak or no energy) | Very Severe condition — Suspect febrile illness | 1. Tepid sponge for children being referred with very severe febrile disease.<br>2. Give the first dose of intramuscular artesunate **OR** give the first dose of intramuscular Quinine.<br>3. Give the first dose of an appropriate antibiotic:<br>4. Susp. Amoxicillin 125mg/5ml<br>a. 2mths–11mths: 2.5ml 8hourly for 5 days<br>b. 12mth–5 years: 5ml 8hourly for 5days<br><br>For high fever (37.5°C or above):<br>Syrup 5. Paracetamol(120mg/5ml)<br>a. 2mths – 2yrs: 2.5ml 8hourly for 3days<br>b. 2–5 years: 5ml 8hourly for 3days<br><br>6. Give breast milk (30 - 50ml) to prevent low blood sugar<br>OR<br>7. sugar water if breast milk is not available. | 53 |
| II | Fever without any danger sign | Temp. above 38.5°C with no danger sign and stiff neck; Malaria test (mRDT) positive | Moderate condition — Suspect Uncomplicated Malaria | 1. Treat with Oral ACT Anti-malarial Artemether/Lumefantrine (AL 20mg/120mg):<br>Day 1: Give 1st dose, then 2nd dose 8 hours later, then Day 2: 12hourly for 2 days<br>Age:<br>2. 1 month - 3 years,<br>3. Weight: 5-14kg,<br>4. Dose: 1 tablet at 0 hour, 8 hours later, then 12hourly for 2 days<br><br>4-5 years, Weight: 15-24kg, Dose: 2 tablets at 0hour, 8 hours later, then 12hourly for 2 days<br><br>5. Give paracetamol for high fever:<br>a. 1 month - 3 years: Syr 2.5ml 8hourly for 3 days<br>b. 3-5 years: Syrup 5ml 8hourly for 3 days<br>6. Advise the mother to use LLINs for the child<br>7. Advise the mother when to return immediately.<br><br>8 Follow up in 2 days if fever persists every day for more than 7 days.<br>9. REFER to the appropriate health facility for assessment. | 54 |
| III | Fever. No other findings | Fever with no other findings | Mild Condition — Suspect Pyrexia of Unknown Origin (PUO) | 1. Give one dose of paracetamol for high fever (37.5°C or above)<br>2. Advise the mother to use LLINs for the child<br>3. Advise the mother when to return immediately.<br>4. Follow up in 2 days<br>5. If fever persists, ASSESS for other Conditions | 54 |
| IV | Fever, cough with runny nose/sore throat | Runny nose; Temp. above 37.5°C; Red throat; No fast breathing; Respiratory rate not more than: | Mild condition — Suspect Upper Respiratory Tract Infection (URTI) | 1. Tepid sponge<br>2. Give paracetamol (120mg/5ml):<br>a. 2 months - 2 years: 2.5mls 8hourly for 3 days<br>b. 2 - 5 years: 5mls 8hourly for 3 days<br>3. If the child cannot take orally or is vomiting everything, give paracetamol suppository<br>4. Give an appropriate antibiotic Suspension Amoxicillin 5ml (125mg) 8hourly for 5 days. | 55 |
| V | Fever and Measles rash | • Rash with any of the following:<br>- Inability to drink or breastfeed<br>- Lethargic<br>- Stridor (when calm)<br>- Severe malnutrition<br>- Chest in-drawing<br>- Clouding of the cornea<br>- Deep or extensive mouth ulcer<br>- Temp. 37.5°C or above | Severe condition — Suspect complicated measles | 1. Give Vitamin A treatment for Age 200,000iu<br>a. 2-6 months 1/2<br>b. 6-12 months 1<br>c. 12 months - 5 years 2<br><br>if 200,000iu<br>a. 2-6 months 1/4<br>b. 6-12 months 1/2<br>c. 12 months - 5 years 1<br><br>2. Give first dose of an appropriate antibiotic Susp. Amoxicillin 125mg/5ml<br>a. Dose: 2 months - 12 months: 2.5ml 8hourly for 5 days<br>b. 12 months-5 years: 5ml 8hourly for 5 days<br>3. If clouding of the cornea or pus draining from the eye, apply chloramphenicol eye ointment<br>4. REFER immediately to the appropriate health facility. | 55 |
| VI | Fever with facial swelling, sore throat and bleeding from nose, eyes, ears gums | • Temperature 37.5°C or above<br>• Headache<br>• Joint and muscle aches<br>• Sore throat<br>• Weakness<br>• Stomach pains<br>• Loss of appetite<br>• Vomiting or cough up blood<br>• Bloody | Severe Condition — Suspect Haemorrhagic Fever | 1. REFER immediately to the appropriate health facility<br>2. ENSURE UNIVERSAL PRECAUTIONS<br>3. No specific treatment for the disease is yet available. Efforts to help those who are infected include giving either salt sugar solution (sss)/ORS or intravenous fluids. | 55 |
| VII | Fever with chills; feeling like flu, headache, muscle aches | • Temp. 37.5 °C or above<br>• Dry cough<br>• Shortness of breath<br>• Chest pain when coughing or breathing<br>• Diarrhoea<br>• Sore throat. Runny nose | Severe Condition — Suspect Lower Respiratory Tract Infection (LRTI) | 1. Give Susp. Amoxicillin 125mg/5ml<br>a. 2 months - 12 months: 2.5ml 8hourly for 5 days<br>b. 12 months-5 years: 5ml 8hourly for 5 days<br>2. Review in 3 days, if NO IMPROVEMENT REFER. | 55 |

> **Alignment anomalies in 2.3 (critical):**
> - Row I is labelled "Very Severe condition" — a **fourth** severity tier unique in this section (elsewhere only Severe / Moderate / Mild). The section-level severity taxonomy must therefore include "very severe".
> - Row I's action numbering is scrambled: "3. Give the first dose of an appropriate antibiotic:" is followed by "4. Susp. Amoxicillin…" (the drug is numbered as if a separate action), then "Syrup 5. Paracetamol…", then 6 and 7. Items are as printed.
> - Row I's history red-flag list uses "Vomiting everything", "Unable to drink", "Convulsion", "Stiff neck", while the examination list uses the IMCI danger-sign set (neck stiffness, change in alertness, convulsion, anaemia, prostration, bulging fontanelle, moderate dehydration, lethargy). The two lists are **not the same set**, so the history→examination mapping is not one-to-one.
> - Row II's action list interleaves the AL dosing schedule with an item-numbered age/weight table ("2. 1 month - 3 years, 3. Weight: 5-14kg, 4. Dose: …") — the numbers are table column labels, not action steps.
> - Row IV's examination cell ends with an **unfinished clause** "Respiratory rate not more than:" — a truncation in the source; the corresponding fast-breathing thresholds are given in 2.5.1 (40/min for 12 months–5 years) and must be joined manually.
> - Row V's Vitamin A action duplicates the same instruction twice with different unit presentations ("Age 200,000iu / a. 2-6 months 1/2 …" then "if 200,000iu / a. 2-6 months 1/4 …"), which is internally contradictory for the 2–6 month and 6–12 month shares.
> - Row VI's examination cell ends with a bare "• Bloody" (truncated).
> - Row IV's amoxicillin is the **only antibiotic in 2.3 with no age bands** — "Suspension Amoxicillin 5ml (125mg) 8hourly for 5 days" is one flat dose for every child from 2 months to 5 years, whereas rows I and V band 2–12m/12m–5y at 2.5ml/5ml.

### 2.3.5 Health Education (printed page 56)

Advise mother/caregiver on:

1. Environmental sanitation and prevention of disease transmission (vector control, drainage)
2. Proper housing condition (ventilation, lighting)
3. Use of long-lasting insecticidal net (LLIN)/ material for malaria control
4. Safe disposal of animal and human bodies infected with Lassa virus, SARS virus and Ebola
5. Wearing protective clothing when around person with the disease
6. Personal and food hygiene
7. Encourage fluid intake
8. Nutrition counseling
9. Safe water and disease prevention
10. Importance of immunization in disease prevention and control
11. Importance of taking home-based records on child's next visit to the clinic or hospital

> **Note:** items 4 and 5 are **viral-haemorrhagic-fever precautions** (Lassa, SARS, Ebola) carried from the haemorrhagic-fever row VI and applied as general fever advice — a caregiver-level instruction to handle infected bodies that sits oddly in a childhood-fever chapter. This is the only Health Education list in Section Two that names specific epidemic viruses.

---

*(§2.3.5 Health Education is transcribed at the foot of `_frag_2.3.md`, printed page 56.)*

---

## 2.4 CONVULSION

**Source:** printed page 57 (continues to page 58).

### 2.4.1 Overview

Convulsion is a jerky movement of the arms and legs and twitching of muscles. It is very common in infants and children and can be caused by high fever from any cause, head injury, tumour or sometimes infections of the brain or spinal cord. Muscle twitching due to tetanus or lock jaw should not be mistaken for convulsion. Tetanus often begins with tightness of the mouth jaw and muscle twitching.

### 2.4.2 HISTORY (as printed)

1. Has the child had a fever? Any accident? Head injury?
2. Did the child take any medicine, or any substance accidentally?
3. Has the child had any previous convulsion? With or without fever?
4. Has the child been given any medication? If yes, what?
5. Does any other family member suffer from convulsions?

### 2.4.3 EXAMINATION / ACTIONS (as printed)

1. General appearance: convulsing, conscious, drowsy, unconscious, smelling of cow's urine
2. Nose: flaring of alae nasi
3. Chest: respiratory rate, lower chest in-drawing
4. Head: swelling, sign of injury, fontanelle for bulging
5. Eyes: pupils for size and reaction to light
6. Neck: stiffness
7. Ears: pus, bulging drums or perforation of drums
8. Temperature and pulse: check and record
9. Weight: check and record

> **Note:** "smelling of cow's urine" is as printed — an unusual clinical descriptor (possibly a translation artefact for an odour sign) that should be preserved verbatim for retrieval fidelity.

### 2.4.4 Decision table

| # | FINDING ON HISTORY | FINDINGS ON EXAMINATION | CLINICAL JUDGEMENT | ACTION | Page |
|---|---|---|---|---|---|
| i | Convulsion with fever | Temperature >38.7°C | Severe condition — Suspect Febrile Convulsion — Child convulsing now | 1. Lie the child on his or her side to avoid aspiration.<br>2. Do not insert anything in the mouth<br>3. Keep the airway clear.<br>4. Give the first dose of IM. Paraldehyde and REFER child urgently to the appropriate health facility<br>a. Age or Weight Paraldehyde Dose: 1 ml = 1 gram<br>i. 0–2 months (1.5–<4kg) 0.5 ml<br>ii. 2 months – 4 months (4–<6kg) 1.0 ml<br>iii. 4 months – 12 months (6–<10kg) 1.5 ml<br>iv. 12 months – 3 years (10–<14kg) 2.0 ml<br>v. 3 years – 5 years (14–<19kg) 2.5 ml<br>vi. After 10 minutes, if convulsion continues, repeat IM. Paraldehyde.<br>vii. If convulsion continues 10 minutes after the second paraldehyde, give a third dose. | 57 |

> **Structural note on 2.4 row i:** the printed judgement cell stacks four lines that read as nested clauses, not four separate judgements: "Severe condition / Suspect Febrile / Convulsion / Child convulsing now". In the relationship graph these should be modelled as **one** judgement node — `severe | suspect febrile convulsion | child currently convulsing` — with severity, suspected condition and current-state as separate attributes.
>
> Rows ii and iii of 2.4 continue on printed page 58 (see following fragment).

---

| ii | History of **one** convulsion more than 24 hours before coming to the clinic | • Not convulsing now<br>• Temperature >37.5 °C<br>• Any of the following: – Bulging fontanelle – Neck stiffness – Signs of head injury | Severe condition — Suspect Meningitis or head injury | 1. Tepid sponge.<br>2. Give first dose of paraldehyde:<br>3. Age or Weight Paraldehyde<br>Dose: 1 ml / 1 gram<br>i. 0–2 months (1.5–<4kg) 0.5 ml<br>ii. 2 months – 4 months (4–<6kg) 1.0 ml<br>iii. 4 months – 12 months (6–<10kg) 1.5 ml<br>iv. 12 months – 3 years (10–<14kg) 2.0 ml<br>v. 3 years – 5 years (14–<19kg) 2.5 ml<br>4. Explain findings to the mother.<br>5. REFER to the appropriate health facility. | 58 |
| iii | History of convulsion | • Not convulsing now<br>• Temperature < 37.5 °C<br>• **Conduct mRDT**, and if positive, treat for uncomplicated malaria. | Moderate condition — Suspect febrile illness | 1. Treat malaria with ACTs (refer to section on treatment with ACTs). Dispersible Artemether/Lumefantrine 20/120mg: 2tabs at 0hour, 8 hours later, then 12hourly for 2days<br>2. Review in 3 days.<br>3. Follow up.<br>Conduct RODT*, and if positive, treat for uncomplicated malaria. | 58 |

> **Alignment anomalies in 2.4:** row iii's examination cell mixes a clinical finding ("Temperature < 37.5 °C") with an **instruction** ("Conduct mRDT, and if positive, treat for uncomplicated malaria"), and the same instruction is repeated verbatim at the end of the action cell (as "RODT*", an apparent typo for RDT). The malarial ACT action sits under a judgement of "Suspect febrile illness" — i.e. treatment is gated on the mRDT result, not on the judgement label alone.

### 2.4.5 Health Education (as printed — headed "Health Education")

Explain to Caregiver:

1. Causes and prevention of convulsion.
2. Management of a person during a convulsion episode.
3. Management of fever, especially in children <5 years old.
4. Use of long-lasting Insecticidal Nets (LLINs).
5. Importance of taking home-based records on the child's next visit to the clinic or hospital.

---

## 2.5 COUGH / DIFFICULT BREATHING

**Source:** printed page 59–61.

### 2.5.1 Overview

Cough is usually a symptom of irritation or blockage of the air passages. It is forceful pushing of air out of the lungs. Difficult breathing is when the child is making extra effort to breathe, is breathing too fast or having noisy breathing. Difficult breathing can be seen by looking for chest in-drawing below the ribs and flaring of the nose as the child breathes in lower chest in-drawing and fast breathing indicate pneumonia.

Fast breathing means a respiratory rate of 60 and above per minute for an infant less than 2months of age, respiratory rate of 50 and above per minute for an infant aged 2 - 12months; and for, a respiratory rate of 40 and above per minute for a child 12 months - 5years.

The most common causes of difficult breathing are pneumonia, asthma, mucus plug, enlarged adenoids and aspiration of a foreign body or heart disease. Aspirin or kerosene poisoning can also cause fast breathing.

### 2.5.2 Age-specific respiratory-rate thresholds (extracted as rules)

| Age band | Fast-breathing threshold |
|---|---|
| < 2 months | ≥ 60 breaths/min |
| 2–12 months | ≥ 50 breaths/min |
| 12 months – 5 years | ≥ 40 breaths/min |

### 2.5.3 HISTORY (as printed)

1. How old is the child?
2. How long has the child had the cough or difficult breathing?
3. Is there wheezing? Are there previous episodes?
4. Has the child been vomiting?
5. Has the child convulsed?
6. Is there a fever? For how long?

### 2.5.4 EXAMINATION / ACTIONS (as printed)

1. General Appearance: alert or abnormally sleepy or difficult to wake, severe malnutrition, respiratory distress.
2. Nose: flaring of alae nasi
3. Chest:
   a. Respiratory rate (count for 1 full minute in a calm child)
   b. Subcostal retraction lower chest in-drawing
   c. Stridor
   d. Wheeze
4. Eyes: redness, discharge
5. Throat: soreness or redness
6. Feet: swollen
7. Temperature: check and record
8. Document oxygen saturation using a pulse oximeter if available

### 2.5.5 Decision table

| # | FINDING ON HISTORY | FINDINGS ON EXAMINATION | CLINICAL JUDGEMENT | ACTION | Page |
|---|---|---|---|---|---|
| I | Cough and/or difficulty breathing with one of the following:<br>a. Abnormally wakes<br>b. Inability to drink<br>c. Grunting when less than 2 months<br>Or above 2–12months | • Fast/Difficult breathing – Severe chest in-drawing condition<br>• Flaring of the nose<br>• Stridor (in a calm child)<br>• Lethargic Assessment of fast<br>– 60 calm breaths/min<br>– 50 calm breaths/min or more<br>• Document oxygen saturation using a pulse oximeter if available | Severe condition | 1. Give first dose of Susp. Amoxicillin 250mg<br>2. Oxygen Saturation is or less than 90%<br>3. REFER IMMEDIATELY to the appropriate health facility | 59 |
| II | Cough with fast breathing or difficult breathing | • Fast breathing<br>• Chest In-drawing | Moderate Condition | 1. Susp. Amoxicillin 125mg/5ml<br>a. 2–12 months - 2.5ml 8hourly for 5days<br>b. 12months–2 years- 5ml 8hourly for 5days<br>2. Soothe the throat and relieve the cough with a safe remedy<br>3. Review in 3 days<br>4. If no improvement, REFER to the appropriate health facility. | 60 |
| III | Cough with fast breathing or difficult breathing | • Fast breathing<br>• Chest In-drawing | Moderate Condition | 1. If less than 2hours suck nose, throat and airways with soft-tipped suction tube immediately<br>2. If respiratory distress improves give, Susp. Amoxicillin 125mg/5ml<br>a. 2–12 months- 2.5ml 8hourly for 5days<br>b. 12months–2 years- 5ml 8hourly for 5days<br>3. Soothe the throat and relieve the cough with a safe remedy<br>4. Review in 3 days<br>If no improvement, REFER to the appropriate health facility | 60 |
| IV | Cough with noisy Breathing | Wheezing sound | Severe condition — Suspect Asthma | 1. Give Salbutamol 3 times daily (for wheezing) (not stated in the IMCI)<br>Age:<br>-2mg tablet<br>-4mg tablet Syrup (2mg/5ml)<br>-12 months–5years 1 – 1h – 5<br>2. Give Amoxicillin 250mg dispersible tablet<br>a. 2 months up to 12months - 1 tab 2 times daily × 5days<br>b. 12 months up to 5 years - 2 tabs 2 times daily × 5 days<br>3. Review the next day<br>If no improvement, REFER to the appropriate health facility<br>5. For severe acute wheezing give inhaled salbutamol for wheezing with a spacer<br>a. Dose: Salbutamo l metered dose inhaler (100microgramme / puff) give 2 puffs b. Repeat up to 3 times every 15mins<br>**NOTES:**<br>i. Oral salbutamol is not recommended for treatment of severe acute wheeze<br>ii. No child under 5 years should be given inhaler without a spacer /nebulizer | 60 |
| V | Cough with difficult breathing with a whoop | • Peculiar cough with a whoop<br>• Blood-shot eyes | Moderate to severe — Suspect Whooping cough | 1. Give first dose of oral Amoxicillin 250mg<br>2. If chest in-drawing or fast breathing, REFER immediately<br>3. If no chest in-drawing or fast breathing, and temp. is >37.5°C<br>a. Give Paracetamol until fever subsides<br>1. ½ /1/4 tab or 125mg qds × 5 days for 2months - 3 years ii. 1/2 tabs or 250mg qds × 5 days for 3 years - 5 years<br>4. Review after 24 hours<br>If no improvement, REFER immediately to the appropriate health facility | 61 |
| VI | Cough with measles type rash (red eyes and runny nose) | *(no examination cell printed)* | *(no judgement cell printed)* | *(no action cell printed)* | 61 |
| VII | Cough with runny nose or red throat, fever (Temp. above 37.8 °C) | *(no examination cell printed)* | *(no judgement cell printed)* | 1. See sub-section on FEVER<br>2. See sub-section on THROAT disorders | 61 |
| VIII | Cough or cold | • No signs of pneumonia<br>• No fever<br>• No difficulty breathing<br>• No chest indrawing | Mild condition (No pneumonia) — Suspect common cough cold | 1. If coughing for more than 14days, refer immediately<br>2. If less than 14 days use safe remedy such as war tea and honey and breast feed if still breast feeding<br>3. Advise mother to return in one week | 61 |

> **Alignment anomalies in 2.5 (critical for the relationship model):**
> - Rows **II and III have identical history and examination cells and identical judgements** but different actions (II = amoxicillin only; III = suction first then amoxicillin). The distinguishing criterion is not printed. Either treat as one row with two action variants, or model the missing discriminator as an unresolved slot.
> - Row **IV's salbutamol dosing is not machine-readable as printed**: "‑12 months–5years 1 – 1h – 5" is a collapsed three-column (age / syrup / tablet) cell whose columns have merged.
> - Row **IV's action list skips item 4** (goes 3 → 5).
> - Row **VI is empty** — measles-type cough has no judgement and no action; it routes implicitly to the measles sub-section but no cross-reference is printed.
> - Row **VII is a pure routing row** (→ FEVER, → THROAT disorders) with no judgement.
> - Row **V** prints "1. ½ /1/4 tab or 125mg qds" where the slope stroke and the "1." are a collapsed age sub-list.
> - Row **I's** action 2 ("Oxygen Saturation is or less than 90%") is not an action — it is an un-actionable fragment, almost certainly a truncated instruction such as "Refer if oxygen saturation is 90% or less".

### 2.5.6 Home Care

1. Give extra fluids
2. Continue feeding/breast feeding
3. Clear the nose if it interferes with feeding
4. Do not expose child to cold or chills 5 Watch out for any of the danger-signs and if any, take the child to the health worker

### 2.5.7 Danger signs (2 months – 5years)

1. Fast breathing.
2. Difficult breathing or lower chest in drawing.
3. In-ability to suck/drink.
4. Child becomes more ill.

### 2.5.8 Health Education (printed page 62)

Five items, transcribed at the head of `_frag_2.5b-2.6.md` (not duplicated here).

> **Note:** page 62 carries **only** that five-item list — the rest of the page is blank, so 2.5 runs 59–62 with its Health Education isolated on a page of its own. Item 1 (overcrowding) is the only "overcrowding" instruction in Section Two.

---

### 2.5.8 Health Education (printed page 62)

Advise Mother and caregiver on:

1. Overcrowding and disease transmission control.
2. Prevention of air pollution (from firewood and kerosene smoke, and frying) and respiratory infection/ problems.
3. Role of adequate nutrition and fluid intake in prevention of infections and quick recovery
4. Use of Long Lasting Insecticidal Nets (LLINs).
5. Importance of taking home-based records on child's next visit to the clinic or hospital.

---

## 2.6 DIARRHOEA

**Source:** printed page 63 (continues to page 66).

### 2.6.1 Overview

Diarrhoea is the passage of three or more loose or watery stools in 24hours. Passing 5 to 8 soft or semi-liquid stools per day is normal in exclusively breast-feed infants. Children with diarrhea may quickly become dehydrated and diarrhea in children often leads to malnutrition. The main danger in diarrhea diseases is dehydration, and it kills children more easily than adults. Replacement of fluids is the most important treatment. Persistent diarrhea is one that lasts for two weeks or more. HIV/Aids is a major cause of persistent diarrhea.

### 2.6.2 HISTORY (as printed)

1. How long has the child had diarrhoea?
2. How many times does the child usually pass stool each day? How many now?
3. Has the child passed any stools while in the clinic? (if so, look at it)
4. Are the stools watery? Is there blood or mucus?
5. Is the child vomiting? How often?
6. Has the child been active?
7. Are there other complaints such as cough, fever, draining ear, abdominal pain?
8. What has the child been fed? What is the method of feeding?
9. Has any medication been given?
10. Is anyone else in the household having diarrhoea?
11. Does the child drink normally, eagerly or poorly?

### 2.6.3 EXAMINATION / ACTIONS (as printed)

**Steps for physical examination:** ✓ Inspection ✓ Percussion ✓ Palpation ✓ Auscultation

1. General appearance: alert, restless, irritable, thin, dehydrated, lethargic, unconscious
2. Head: anterior fontanelle depressed.
3. Eyes: normal, sunken, very sunken and dry.
4. Mouth and Tongue: moist, dry, very dry
5. Chest: respiratory rate
   Rapid breathing: 60 or more/minute age less than 2 months.
   50 or more/minute age 2-12 months
   40 or more/minute age 12 months – 5 years
6. Neck: nodes enlarged, throat inflamed
7. Ears: purulent discharge, tenderness behind ear
8. Abdomen: tenderness, distended
9. Skin: skin pinch goes back quickly, slowly or very slowly
10. Weight: weigh and chart
11. Temperature: check and record
12. Offer the child something to drink and note if the child drinks normally, eagerly or poorly (or is not able to drink)
13. SEE APPENDIX====for chart on assessment of dehydration

> **Cross-reference flag:** item 13 points to "APPENDIX====" — a placeholder, not a resolvable appendix number. The dehydration assessment chart is **not** present in this extract. The Lo-ORS volumes in rows III and IV below are the only dehydration-grading thresholds printed in Section Two.

### 2.6.4 Decision table

| # | FINDING ON HISTORY | FINDINGS ON EXAMINATION | CLINICAL JUDGEMENT | ACTION | Page |
|---|---|---|---|---|---|
| I | Recurrent bouts of frequent stool with or without weight loss | • Very low weight or growth faltering<br>• Enlarged lymph nodes<br>• Oral thrush<br>• Parotid (salivary gland swelling)<br>• Chronic ear discharges<br>• Mother HIV positive | Severe condition Suspect HIV/AIDS | 1. Give Vitamin A<br>- <6months - 50,000IU<br>- 6–11months 100,000IU<br>- 12months - 5 years - 200,000IU<br>2. REFER immediately to the appropriate health facility<br>Prepare and give mother Lo-ORS/Zinc to give the child slowly on the way. | 63 |
| II | Frequent watery stool with weakness, with or without vomiting. | • Two or more of the following signs:<br>- Lethargic or unconscious<br>- Sunken eyes<br>- Drinks poorly or unable to drink<br>Skin pinch goes back very slowly. | Severe condition Suspect dehydration | 1. If child has no other severe classification give low osmolarity ORS with dispersible zinc sulphate tablets for severe dehydration (see Plan C)<br>2. If child has another severe classification, REFER immediately<br>3. Advise mother to give frequent sips of low osmolarity ORS with dispersible zinc sulphate tablets<br>Advise mother to continue breast-feeding. | 64 |
| III | Frequent stooling for 14 days or more | • Two or more of the following:<br>- Restless or Irritable<br>- Sunken eyes<br>- Child is thirsty and drinks eagerly<br>- Skin pinch goes back slowly<br>- Mouth/tongue dry<br>- Dehydration present<br>- Child passes 3 or more watery or loose stools a day | Severe condition — Suspect Some Dehydration | See Plan B. Treat SOME dehydration with Lo-ORS/ Zinc.<br><br>Lo-ORS<br>Age — Dosage<br><2years 50–100ml (1/4 to ¼ cup) after each loose stool<br>>2years 100–200ml (1/2 to 1 cup) after each loose stool<br><br>Zinc<br><6months 10mg once a day x 10days<br>>6months 20mg once a day x 10days<br><br>2. If child has another severe classification, REFER immediately<br>3. Advise mother to give frequent sips of low osmolarity ORS with dispersible zinc sulphate tablets<br><br>Lo-ORS Age — Dosage<br><2years 50-100ml (1/4 to ½ cup) after each loose stool<br>>2years 100-200ml (1/2 to 1 cup) after each loose stool<br><br>Zinc<br><6months 10mg once a day x 10days<br>>6months 20mg once a day x 10days | 64 |
| IV | Frequent stooling of less than 14 days | • No dehydration<br>• Well, alert.<br>• Eyes normal.<br>• Tears present.<br>• Mouth/Tongue Moist.<br>• Child drinks normally.<br>• Skin pinch goes back quickly<br>OR<br>Child passes 3 or more watery or loose stools a day | Mild condition No dehydration | 1. Give low osmolarity ORS, dispersible zinc sulphate tablets and fluid to treat diarrhoea at home.<br>a) Follow Plan A.<br>2. Review in 2 days<br>3. REFER if diarrhea persists | 64 |

> **Alignment anomalies in 2.6 (critical):**
> - **Row III's judgement/action pair is internally inconsistent**: the judgement is "**Severe condition** — Suspect **Some** Dehydration", but the action is "See **Plan B**" (Plan B = some dehydration, Plan C = severe). Row II's judgement is also "Severe condition — Suspect dehydration" yet its action is Plan **C**. The severity tier therefore cannot be inferred reliably from the label; the **Plan letter** is the operative severity marker.
> - Row III duplicates its entire Lo-ORS/Zinc dosing block twice within one action cell.
> - Row III prints a contradictory volume band for <2 years: "50–100ml (1/4 to ¼ cup)" in the first block and "50-100ml (1/4 to ½ cup)" in the second.
> - Row I's Vitamin A block has a dangling hyphen on its own line after "100,000IU" (formatting artefact).
> - Rows II–IV use a "two or more of the following signs" conjunctive rule — this is a **threshold rule**, not a single finding; the graph must model `finding_group(min_count=2)` rather than separate edges.

---

| V | Frequent stooling of more than 14 days with or without vomiting, | Dehydration present | Severe condition — Suspect Persistent Diarrhoea | 1. Give low Osmolarity ORS and dispersible zinc sulphate tablets and Vitamin A<br>2. Follow Plan A.<br>3. If child has another severe classification,<br>4. REFER immediately | 65 |
| VI | Frequent stooling of more than 14 days with or without vomiting | • No dehydration | Persistent Diarrhoea *(no severity label printed)* | 1. Give low Osmolarity ORS and dispersible zinc sulphate tablets and Vitamin A. Advise mother on feeding child who has persistent diarrhea<br>2. Review in 5 days<br>If no improvement, REFER to the appropriate health facility | 65 |
| VII | Diarrhea with fever, abdominal pain, cough/cold, fast breathing, ear pain /sore throat | • Temperature above 37.5 °C<br>• Conduct ROT, and if positive, treat for uncomplicated malaria<br>• Fast breathing<br>• Ear Discharge<br>• Sore throat mRDT positive | Moderate Condition | 1. Treat Diarrhoea as in Plan A<br>2. Treat for malaria<br>3. Refer to appropriate section on additional problem(s)<br>4. Review in 2 days | 65 |
| VIII | Diarrhea with vomiting | • Profuse watery diarrhoea (rice water stool)<br>• Weakness<br>• Dehydration | Severe condition suspect Cholera | 1. ORS, 7 litres in 4 hours.<br>2. Give Ciprofloxacin 15mg/kg/ dose-2 times a day for 3 days<br>3. Supervise disposal of stool and vomitus<br>4. Notify appropriate Authority.<br>Review Daily | 65 |
| IX | Frequent stool with visible blood. | Blood in stool with or without mucus | Severe condition suspect dysentery | 1. REFER to the appropriate health facility if:<br>a. Child is less than 12 months<br>b. Was dehydrated on the first visit<br>c. Has had measles within the last 3 months<br>1. Give Ciprofloxacin 15mg/kg/ dose-2 times a day for 3 days<br><br>Age — 500mg — 250mg Tab<br>2months–6months — ½ tablet — ½<br>6months–5years — *(blank)* — *(blank)*<br><br>2. Give Lo-ORS and zinc tablets.<br>3. Review in 3 days.<br>If no improvement, REFER immediately to the appropriate health facility. | 66 |
| X | Diarrhea with severe weight loss | • Weight below lower line on growth chart<br>• Weakness<br>• Dehydration<br>• Pallor<br>• Check MUAC < 11.5cm (RED)<br>With good appetite or No appetite | Severe condition — Suspect severe malnutrition | Give Vitamin A<br>a) 2–6 months - 50,000IU<br>b) 6–11 months - 100,000 IU<br>c) 12 months - 5 years - 200,000IU<br>2. Give Lo-ORS and zinc<br>3. Give Ready-Use Therapeutic Food (RUTF) if the child has appetite<br>4. If no appetite refer to Stabilization Care if available<br>If no Outpatient Therapeutic Programme or Stabilization Care counsel mother on adequate nutritious foods (locally available food). | 66 |

> **Alignment anomalies in 2.6 (continued):**
> - Row VIII's ORS prescription ("7 litres in 4 hours") is a **whole-body volume** with no age or weight qualifier — unlike every other dose in the section, which is age-banded. Flag as a dosing rule lacking a population denominator.
> - Row IX's antibiotic table prints "2months–6months / ½ tablet / ½" then a **blank** "6months–5years" row — the dose for the main target age band is missing from the source.
> - Row IX also runs two separate numbered lists both starting at "1." inside one action cell.
> - Row IX's judgement is "dysentery" but the action is a *conditional* referral gate (three named criteria) rather than an unconditional refer — this is the only conditional-gate action in Section Two.
> - Row VI carries no severity word at all, and row VII (moderate) contains the instruction "Refer to appropriate section on additional problem(s)" — a multi-target routing edge.
> - Row VII prints both "Conduct ROT" and "mRDT positive", duplicating the same test with different abbreviations (ROT is presumably a typo for RDT).

### 2.6.5 Danger Signs

There are signs which a mother should watch for and if present, to return to the health worker IMMEDIATELY.

1. Many watery stools.
2. Vomiting everything.
3. Child becomes more ill.
4. Breast feeding or drinking poorly.
5. Develops fever.
6. Blood in the stool (if not previously present).

### 2.6.6 Health Education

Advise mother/caregiver on:

1. Personal Hygiene.
2. Environmental sanitation.
3. Exclusive breastfeeding
4. Complementary feeding if above six months.
5. Use of Long-Lasting Insecticide Nets.
6. Remind mother to take home-based records with her anytime she takes baby to the clinic or hospital.
7. Importance of taking home-based records on child's next visit to the clinic or hospital.

> **Note:** items 6 and 7 of 2.6's health education are duplicates in meaning.

---

## 2.7 VOMITING

**Source:** printed page 67 (continues to page 68).

### 2.7.1 Overview

Vomiting is the throwing up of the content of the stomach. Babies under six months often bring up little of their food immediately after being fed. This is normal. The common causes of vomiting are gastro-enteritis, meningitis, ear infection, liver disease and abdominal problems.

### 2.7.2 HISTORY (as printed)

1. How long has the child been vomiting? How often?
2. Is it associated with eating?
3. Is it projectile? Does it contain blood or greenish fluid?
4. Is there diarrhoea?
5. If no diarrhea, when was the last stool? (obstruction)
6. Is the child urinating normally?
7. Does the child have any other signs of illness? Fever, cough, pain in the head, abdominal pain?
8. Has the child been recently dewormed?

### 2.7.3 EXAMINATION / ACTIONS (as printed)

1. General appearance: ill, thin, jaundiced
2. Head: fontanelle depressed or bulging
3. Eyes: normal, sunken, very sunken and dry
4. Neck: stiffness, enlarged and tender nodes
5. Abdomen
   a. Distension
   b. Tenderness
   c. board-like stiffness
   d. visible intestinal movement
6. Throat: redness, purulent discharge and inflamed tonsils
7. Ears: red drums, purulent discharge, tenderness behind the ear
8. Weight: weigh and chart
9. Temperature, Pulse, Respiration and Blood Pressure: check and record

### 2.7.4 Decision table

| # | FINDING ON HISTORY | FINDINGS ON EXAMINATION | CLINICAL JUDGEMENT | ACTION | Page |
|---|---|---|---|---|---|
| I | Vomiting with any of the following:<br>a. Blood (brownish vomitus)<br>b. Neck stiffness<br>c. Weakness<br>d. Forceful vomiting | • Neck stiffness<br>• Abdominal rigidity or tenderness<br>• Sign of severe dehydration<br>• Lethargic | Severe condition — Suspect Meningitis | 1. Give Benzyl penicillin double dose stat<br>a. 2 months to 11 months (300mg stat)<br>b. 12 months to 5 years (600mg stat)<br>2. REFER immediately to the appropriate health facility.<br>3. If referral is difficult, repeat 6 hourly till you get to hospital. | 67 |
| II | Vomiting, frequent watery stools | • Mild dehydration | Mild condition | 1. Follow plan A for diarrhea treatment | 67 |
| III | Vomiting with or without diarrhoea but with fever | • Dehydration<br>• Temperature 37.50C | Mild condition | 1. Follow Plan A for diarrhea and treat fever appropriately | 67 |
| IV | Vomiting for more than 12 hours with no stool or fluids passed | • Baby under 3 months of age<br>• Baby under 2.2kg<br>• Severe dehydration<br>• Severe abdominal pain<br>• Abdominal distension | Severe Condition — Suspect Intestinal Obstruction | 1. REFER immediately to the appropriate health facility | 67 |
| V | Vomiting for less than 12 hours with normal stool | • Some dehydration<br>• Reduced thirst<br>• Reduced activity | Mild Condition — Suspect Gastritis | 1. Demonstrate to mother how to make and give Lo-ORS<br>2. Continue feeding<br>3. Teach mother the causes of vomiting<br>4. Review next day<br>5. If better, advise mother to continue feeding<br>6. If not better, REFER to the appropriate health facility | 67 |

> **Alignment anomalies in 2.7:**
> - Row I's judgement is **Meningitis** but its history red flags (brownish vomitus, forceful vomiting) and examination findings (abdominal rigidity, severe dehydration) are a **mixed set spanning surgical and meningeal presentations** — the row is not internally coherent as a single meningitis rule.
> - Row III judges "Mild condition" for a vomiting+fever presentation; the fever action is delegated ("treat fever appropriately") rather than specified — a routing edge to 2.3 FEVER.
> - Row IV's examination cell mixes an age criterion ("Baby under 3 months of age") and a weight criterion ("Baby under 2.2kg") into what should be a findings column.
> - Rows II, III and V all map to "Plan A" (home management) implying no dehydration, yet row II and V list dehydration signs in the examination column. Note for the graph: dehydration severity, not the judgement word, drives the Plan.

| VI | Occasional vomiting after feeding, no other complaint | • Child under 6 months<br>• Well baby | Mild condition *(no named condition)* | Advise mother to keep baby upright for 10–15mins after feeding. | 68 |

> **Note on row VI:** the only row in 2.7 with **no named condition** and a **behavioural action only** (positioning, no drug, no review, no referral). It is also the only row whose examination cell contains an *age* rather than a sign ("Child under 6 months"), and its action cell has **no numbered list** — the only cell of its kind in the chapter. It is the physiological-regurgitation row, i.e. the "normal" branch promised by the chapter's overview ("Babies under six months often bring up little of their food immediately after being fed. This is normal."), but it is placed **last**, after the referral row IV, rather than first.

### 2.7.5 Health Education (printed page 68)

Advise mother/caregiver on:

1. Causes of vomiting
2. Personal, food and environmental hygiene
3. Adequate fluid intake and prevention of dehydration (excessive loss of body fluids)
4. Frequent feeding with small amounts of food
5. Use of Long-Lasting Insecticidal Nets (LLINs)
6. Importance of taking home-based records on child's next visit to the clinic

> **Note:** item 1 ("Causes of vomiting") is also action 3 of row V — the health-education list repeats a treatment step. Items 2, 5 and 6 are the boilerplate carried by almost every chapter in Section Two; items 3 and 4 are the only vomiting-specific advice, and neither mentions the upright positioning that row VI makes the entire treatment.

---

*(2.7 row VI and §2.7.5 Health Education are transcribed at the foot of `_frag_2.6b-2.7.md`, printed page 68.)*

---

## 2.8 PALLOR

**Source:** printed page 69 (continues to page 70).

### 2.8.1 Overview

Pallor is a major sign of anaemia. Anaemia is reduced number of red blood cells or reduced amount of haemoglobin in each red cell (below 10 grams). A child can develop anaemia as a result of not eating adequate nutritious foods, malaria, malnutrition, parasites (hook worm or whipworm), infections and sickle cell disease. Anaemia can lead to death.

### 2.8.2 HISTORY (as printed)

1. Is there bleeding from any source?
   a) Nose, gums
   b) Coughing or vomiting;
   c) In the stool or urine;
   d) Black stools, injury;
2. Does the child have a fever? For how long?
3. Has the child had painful swelling of the fingers, toes, the back of hands and feet? Or bone pains?
4. Does the child have a good appetite? What food does he eat? Does the child reject some foods?
5. Does the child crawl, play on the ground or go barefoot?
6. Does the child have abdominal pain?
7. Has the child been swimming or washing in the stream?
8. Does anybody in the family have similar problems?
9. Has any medication been given?
10. Is the mother using camphor?

### 2.8.3 EXAMINATION / ACTIONS (as printed)

1. General appearance: tall and thin, malnourished
2. Chest: respiratory rate, lower chest indrawing
3. Heart: rate, murmur
4. Head: bossing of the skull
5. Eyes: jaundice or conjunctival pallor
6. Abdomen: enlarged spleen, distension
7. Limbs:
   • Swollen and tender joints, feet and/or digits, or back of hands and feet
   • Nails for pallor
8. Haemoglobin: estimate and record
9. Temperature: check and record
10. Urine: colour, blood, protein

### 2.8.4 Decision table

| # | FINDING ON HISTORY | FINDINGS ON EXAMINATION | CLINICAL JUDGEMENT | ACTION | Page |
|---|---|---|---|---|---|
| i | Paleness of the body with or without tiredness | • Severe palmar pallor<br>• Hb below 7gm/dl | Severe condition — Suspect Severe Anaemia | 1. REFER immediately to the appropriate health facility. | 69 |
| ii | Paleness of the body | • Some palmar pallor<br>• Hb between 7gm/dl and 10gm/dl<br>• mRDT positive or negative | Moderate condition — Suspect Anaemia | 6. Tepid sponge<br>7. Give first dose of paraldehyde:<br>8. Age or Weight Paraldehyde Dose: 1 ml = 1 gram<br>i. 0–2 months (1.5–<4kg) 0.5 ml<br>ii. 2 months – 4 months (4–<6kg) 1.0 ml<br>iii. 4 months – 12 months (6–<10kg) 1.5 ml<br>iv. 12 months – 3 years (10–<14kg) 2.0 ml<br>v. 3 years – 5 years (14–<19kg) 2.5 ml<br>9. Explain findings to the mother.<br>10. REFER to the appropriate health facility. | 69 |
| iii | Paleness of the body | • No sign of palmar pallor or Hb normal | Mild condition — No Anaemia | 1. If child is less than 2 years old, assess child's feeding and counsel the mother on feeding. | 69 |
| IV | Paleness of the body | • Hb 5–10gm with enlarged spleen<br>• mRDT positive or negative | Severe condition — Suspect Anaemia with Splenomegaly | 1. Give AGT if mRDT positive, treat for uncomplicated malaria (see dosage in section 2.2)<br>2. Give Syr Folic Acid 5ml daily for 2weeks<br>3. Give Pyrantel Pamoate 1–2 tablets stat<br>4. Nutritional counselling<br>5. Review in two weeks | 70 |
| V | Anaemia with history of bone pains | • Hb <10gm<br>Swollen hands and finger. | Moderate condition — Suspect Sickle Cell Disease | 1. Conduct mRDT<br>2. If positive, treat for uncomplicated malaria<br>3. Give Ibuprofen syrup first dose (5mg/kg body weight per dose)<br>4. REFER immediately to the appropriate health facility | 70 |
| VI | Anaemia with fever | • Hb <10gm<br>• Temp >37.0°C | Moderate Condition — Suspect Malaria | 1. Treat as 4 above<br>REFER to appropriate section on fever | 70 |
| VII | Sickle Cell Crisis with Bone pains and Abdominal pains | • Jaundice<br>• Swollen hands and feet | Severe Condition — Suspect Sickle Cell in Crisis | 1. Encourage fluids intake<br>2. Paracetamol injection 300mg/2ml stat<br>a. 2months - 2 year 0.5ml(75mg)<br>b. 2years - 5years 1ml (150mg)<br>c. REFER immediately | 70 |

> **Alignment anomalies in 2.8 (critical):**
> - **Row ii's action cell is a copy-paste error from chapter 2.4**: it opens at item "**6.** Tepid sponge / 7. Give first dose of paraldehyde / 8. Age or Weight Paraldehyde Dose…". Paraldehyde is a **convulsant-stopping anticonvulsant**, not an anaemia treatment, and the numbering begins at 6 because it was lifted from 2.4 row ii (which ends at item 5). This is the most consequential defect found in Section Two and must be flagged in the knowledge base, not silently repaired.
> - Row IV action 1 prints "**AGT**" — a typographical corruption of **ACT** (artemisinin-based combination therapy), confirmed by the parallel "treat for uncomplicated malaria" phrasing elsewhere in the section.
> - Row IV prints "see dosage in **section 2.2**", but 2.2 is HEALTHY CHILD. The ACT dosing table referenced is in fact printed in **2.3 (FEVER) row II** and **2.32 row III**. This is a broken internal cross-reference.
> - Rows V and VI both judge "Moderate condition" but **both end in immediate referral** — the severity word and the action are inconsistent (moderate actions in this section are normally clinic-managed).
> - Row VI's action says "Treat as 4 above" — the referent "4" is ambiguous (row IV? action step 4 of the previous row?). Model as an unresolved pointer.
> - Row VI uses "Temp >37.0°C" whereas the section-wide fever threshold is **37.5 °C** (2.3.1). Row V uses "Hb <10gm" while row ii uses "Hb between 7gm/dl and 10gm/dl" — units gm vs gm/dl are used interchangeably.

### 2.8.5 Health Education

Advise mother/caregiver on:

1. Personal, food and environment hygiene
2. Nutritional counselling.
3. Immunization
4. Use of Long Lasting Insecticide Nets (LLINs).
5. Regular growth monitoring.
6. Importance of taking home-based records on child's next visit to the clinic or hospital.

---

## 2.9 JAUNDICE

**Source:** printed page 71.

### 2.9.1 Overview

Jaundice is the yellow discoloration of eyes (conjunctiva) and skin due to increase bile pigment in the body. Jaundice is as a result of the buildup of bilirubin - a reddish pigment resulting from haem metabolism in the body. It may or may not be as a result of liver problem. The buildup of this yellow pigment may be due to abnormalities in the formation, transportation, metabolism and excretion. At times the level may not be clinically recognizable until it is high. Jaundice occurs in liver problem, sickle cell disease, haemolysis, amoebiasis and tumour of the pancreas.

### 2.9.2 HISTORY (as printed)

1. Is the infant unwell? (sepsis & GIT obstruction can cause jaundice)
2. Is there yellow discolouration of eyes and skin
3. When did you notice the yellowish discolouration of the eyes? At what age?
4. Is there dehydration or poor weight gain? (both exacerbate jaundice)
5. Is there family history of haemolytic disease (ABO/G6PD, spherocytosis, sickle cell)
6. Is there dark urine or pale stools (suggest biliary obstruction)
7. What medication have you given (e.g. herbs)?
8. Birth trauma such as cephalhaematoma, significant bruising (breakdown of haem)

### 2.9.3 EXAMINATION / ACTIONS (as printed)

1. General appearance: conscious, drowsy, unconscious,
2. Chest: respiratory rate, lower chest indrawing
3. Head: swelling, sign of injury, fontanelle for bulging
4. Eyes: yellowish
5. Ears: pus, bulging drums or perforation of drums
6. Hands, palms and nail beds for pallor and yellowish discolouration
7. Temperature and pulse: check and record
8. Weight: check and record

### 2.9.4 Decision table

| # | FINDING ON HISTORY | FINDINGS ON EXAMINATION | CLINICAL JUDGEMENT | ACTION | Page |
|---|---|---|---|---|---|
| I | Nil. Yellow eye with or without swelling of hands and feet complaints (routine visit) | • Yellow eyes | Mild condition — Suspect Sickle Cell Anaemia | 1. Refer for diagnosis<br>2. Routinely follow up and give:<br>a. Syrup Folic acid 5ml daily for life<br>b. Tablet Proguanil 100mg daily | 71 |
| II | Yellow eyes with or without bone pains, abdominal pains | • Yellow eyes<br>• Bone pain<br>• Abdominal pain | Severe Condition — Suspect Sickle Cell Disease in Crisis | 1. Encourage oral fluid intake<br>2. Paracetamol injection 300mg/2ml<br>a) 2 months - 2 years 0.5ml (75mg)<br>b) 2 years – 5 yr 1ml (150mg)<br>REFER immediately to the appropriate health facility. | 71 |

> **Alignment anomalies in 2.9:**
> - Row I's history cell opens with the literal string "**I. Nil.**" — a corruption in which a list marker and the word "Nil" have been merged into the history text. Read as "Nil (no complaint)".
> - Row I is judged "**Mild** condition — Suspect Sickle Cell Anaemia" yet its actions include "Refer for diagnosis" and **lifelong** folic acid plus daily proguanil. A "mild" label carrying lifelong chemoprophylaxis is internally inconsistent; the severity word should not be used to gate urgency here.
> - Row II's action list ends with an **unnumbered** "REFER immediately to the appropriate health facility" after items 1 and 2 — the referral is not numbered as a step.
> - Section-wide note: sickle cell disease is judged in **three different chapters** with three different severity labels — 2.8 row V (Moderate / Sickle Cell Disease), 2.8 row VII (Severe / Sickle Cell in Crisis), 2.9 row I (Mild / Sickle Cell Anaemia), 2.9 row II (Severe / Sickle Cell Disease in Crisis), 2.29 row i (Severe / Polio Paralysis **or** Sickle cell disorder), 2.29 row iii (Severe / sickle cell disease in crises). Retrieval must route across all of these.

### 2.9.5 Health Education

Advise mother/caregiver on:

1. Personal, food and environmental hygiene.
2. Nutritional counseling.
3. Regular and complete Immunization.
4. Regular growth monitoring.
5. Genetic counselling.
6. Use of Long Lasting Insecticide Nets (LLINs).
7. Importance of taking home-based records on child's next visit to the clinic or hospital.

---

## 2.10 MALNUTRITION

**Source:** printed page 72 (continues to page 73).

### 2.10.1 Overview

Malnutrition is a state resulting from a deficiency or excess of one or more essential nutrients. Acute malnutrition is caused by a decrease in food consumption and/or illness resulting in bilateral pitting oedema or sudden weight loss. It is characterized by the presence of bilateral pitting oedema or wasting (low Mid Upper Arm Circumference or low Weight For Height). Acute malnutrition comprises of both severe acute malnutrition (SAM) and moderate acute malnutrition (MAM). All children under 5 years of age attending clinic should be examined and have their weight charted on the growth chart. Failure to gain weight should alert the health worker to take action.

### 2.10.2 HISTORY

> **Printed instruction:** "While taking history fill the **OTP (Out Patient Therapeutic Programme) card** accordingly. (See **Annex** for OTP Card)". The Annex is **not** included in this extract.

1. What is the problem? For how long?
2. What is the child's weight at birth?
3. Is the child still breastfeeding?
4. How is the food intake in the last few days? What kind of food has the child been eating?
5. Does the child have good appetite?
6. Does the child has diarrhoea?
7. How many times does the child pass stool in a day?
8. Is the child vomiting?
9. Is the child coughing?
10. Does the child pass adequate urine?
11. Does the child have oedema? (not necessary)
12. Is the child immunized?
13. Has the child been dewormed?

### 2.10.3 EXAMINATION / ACTIONS (as printed)

1. General appearance: ill looking, weak, wasted, stunted growth, looking puffy
2. Nutritional conditions as Kwashiorkor and Marasmus
3. Head: colour, texture of hair, bossing of the forehead
4. Face: moon-shaped, oedema
5. Eyes: sunken, discharge, conjunctiva discolouration
6. Mouth: sores and candida
7. Neck: enlarged lymph nodes,
8. Axilla: enlarged lymph nodes
9. Chest: chest indrawing
10. Skin: scabies, rashes, loss of skin turgor
11. Limbs: oedema of the legs
12. Temperature, pulse and respiration: check and record
13. Weight and height: check and record
14. Mid Upper Arm Circumference (MUAC): measure and record
15. Appetite test: check and record

### 2.10.4 Decision table

| # | FINDING ON HISTORY | FINDINGS ON EXAMINATION | CLINICAL JUDGEMENT | ACTION | Page |
|---|---|---|---|---|---|
| I | Swollen leg, hand and face with severe weight loss, not breastfeeding | Child <6months bilateral pitting oedema with any one of the following medical complication:<br>- Intractable vomiting<br>- Hypothermia<br>- High fever >39°C<br>- Chest-indrawing<br>- Anaemia<br>- Severe dehydration<br>- Failed appetite test of eating 1/3 RUTF-Ready to Use Therapeutic Food- (Plumpy Nuts). | Severe condition — Suspect Complicated Severe Acute Malnutrition (SAM) | 1. Give Vit A and treat the child to prevent low blood sugar using 10% sugar water while waiting for transfer to stabilization centre<br>2. 10% sugar water – preparation of sugar water (10% dilution)<br><br>| Quantity | Ratio | Teaspoon |<br>|---|---|---|<br>| Sugar | | of Sugar |<br>| Water | | |<br>| 100ml | 10g | 2 level teaspoons (2 sugar cubes) |<br>| 200ml | 20g | 4 level teaspoons (4 sugar cubes) |<br><br>3. REFER to Stabilization Centre<br>Advise mother to keep child warm on the way to hospital. | 72 |
| II | Swollen leg, hand and face with severe weight loss. | with Mid Upper Arm Circumference MUAC <11.5cm or 115mm (RED) or WFH < 3zscores, Bilateral pitting oedemas+++, Failed appetite to eat < 1 h RUTF with any one of the following medical complications:<br>- Intractable vomiting,<br>- Hypothermia-G1°C<br>- High fever>39 °C<br>- Chest-indrawing<br>- Anaemia<br>- Severe dehydration<br>- OR<br>- No weight gain after 4 visits (1month) to OTP | Severe condition: — Suspect Severe Acute Malnutrition (SAM) | 1. Give Vit A and treat the child to prevent low blood sugar while waiting for transfer to stabilization care preparation of sugar water [10% dilution) | 73 |
| III | Child is thin, low Weight for Height (WFH), old man's look | MUAC < 11.5cm<br>No medical complication<br>No weakness<br>Good appetite, Conduct mRDT, and if positive, treat for uncomplicated malaria. | Severe condition — Severe Acute Malnutrition (SAM) | 1. Treat malaria with ACTs (refer to section on treatment with ACTs) Dispersible Artemether/Lumefantrine 20/120mg: 2tabs at 0hour, 8 hours later, then 12hourly for 2days<br>2. Review in 3 days.<br>3. Follow up.<br>4. Give routine medicines to all children admitted to OTP except for malaria treatment; | 73 |

> **Alignment anomalies in 2.10 (critical):**
> - Rows **I and II cover the same clinical scenario at different ages** (I = child <6 months; II = MUAC/WFH criteria with complications). They are split by an age criterion that sits *inside* the examination cell. The graph must carry `age_band` as a discriminator on both rows, otherwise retrieval will return conflicting actions for the same presentation.
> - Row II is the only SAM row that admits the **outpatient** pathway (OTP, "no weight gain after 4 visits to OTP"), yet its judgement and action are identical to the impatient-referral rows. Row III is the genuinely outpatient row (no complications, good appetite) but is judged "**Severe** condition" — correct for SAM but confusing against the "Severe = refer" pattern elsewhere.
> - Row II prints "Hypothermia-**G1°C**" — a typographical corruption (almost certainly "<35 °C" or "−G1" from a dropped figure).
> - Row I's sugar-water table has **two header rows merged**: "Quantity | Ratio | Teaspoon" immediately followed by "Sugar | of Sugar / Water" — the column labels are interleaved with a data row. As printed, the table has 4 rows of which only the last two (100ml/10g and 200ml/20g) are meaningful; the first two rows are header fragments.
> - Only row I carries the correct sugar-water table; row II refers back to it ("preparation of sugar water [10% dilution)") with a stray square bracket.
> - Row III's examination cell embeds an **instruction** ("Conduct mRDT, and if positive, treat for uncomplicated malaria") inside the findings column.
> - **Vitamin A dose is not printed** in any 2.10 row ("Give Vit A") although 2.1/2.3/2.6 all print it. Model as a cross-chapter dose inherited from the Vitamin A rule in 2.1 row i / 2.3 row V.

### 2.10.5 Correction on the use of RUTF (as printed)

1. RUTF is designated for very thin or swollen children only and should not be shared.
2. Sick children may have reduced appetite, so offer small, regular meals of RUTF throughout the day, aiming for around eight meals if possible.
3. For breastfeeding children, continue breastfeeding and offer breast milk before each RUTF feed.
4. RUTF is the primary food for sick and malnourished children during their time in OTP. Always prioritize RUTF over other family foods.
5. Ensure children have access to plenty of clean water or breast milk while consuming RUTF, as they may need more fluids than usual.
6. Wash the child's hands and face with soap and running water before feeding, and keep food packets clean and well stored.
7. Caregivers should also wash their hands with soap and running water before feeding the child.
8. Keep sick children covered and warm to prevent them from getting cold quickly.
9. For children with diarrhea, continue feeding them and provide extra food and water to prevent dehydration.
10. Return to the health facility if the child's condition worsens or if not eating sufficiently.

> **Note:** 2.10 prints no Health Education block on this page — the RUTF correction list stands in its place. A separate 7-item Health Education block is printed on page 74 and is captured in the following fragment as §2.10.6.

---

### 2.10.6 Health Education (printed page 74)

Advise mothers/caregivers on:

1. Educate mothers/caregivers on personal, food, and environmental hygiene practices.
2. Provide guidance on ensuring adequate nutrition for children.
3. Stress the importance of timely immunizations for children.
4. Emphasize the need for periodic deworming to prevent parasitic infections.
5. Encourage the use of Long Lasting Insecticidal Nets (LLINs) to prevent malaria.
6. Advocate for regular monitoring of child growth and development.
7. Highlight the significance of maintaining home-based records for tracking the child's health status and upcoming clinic or hospital visits.

---

## 2.11 HIV/AIDS

**Source:** printed page 75 (continues to page 76).

### 2.11.1 Overview

HIV/AIDS is caused by a virus that can be transmitted from infected mothers to their babies during pregnancy, delivery, or breastfeeding. It's crucial for HIV-positive mothers to receive guidance on the best feeding practices to ensure their babies' survival without HIV transmission. Antiretrovirals can be administered to reduce the risk of virus transmission. Babies born to HIV-positive mothers are termed HIV-exposed babies, and a definitive HIV diagnosis can only be made after proper testing and confirmation.

### 2.11.2 HISTORY (as printed)

1. How old is your baby?
2. What immunizations has the child taken?
3. Are you breastfeeding your baby? If yes, how many times do you breastfeed? If no, why not?
4. What are you feeding your baby with?
5. Have you introduced complementary/supplementary diet? If yes, when?
6. How many times do you feed your baby per day?
7. How do you feed your baby?
8. Has the child been sick recently?
9. Are you on ARV!
10. Do you give your child ARV!

> **Note:** history items 9 and 10 end in an exclamation mark as printed ("ARV!") — read as "ARV?".

### 2.11.3 EXAMINATION / ACTIONS (as printed)

1. General appearance: ill looking, weak, wasted, stunted growth,
2. Collect blood sample for initial DNA PCR at 4-6 weeks of age (or earliest opportunity thereafter) and 6 weeks after complete cessation of breastfeeding.
3. Monitor growth as per child-welfare clinic Growth monitoring using growth chart.
4. Weight and Height: check and record
5. Mid Upper Arm Circumference (MUAC): measure and record
6. Physical examination - Head: colour, texture of hair
7. Eyes: sunken, discharge, conjunctiva discolouration
8. Mouth: sores and candida
9. Neck: enlarged lymph nodes
10. Axilla: enlarged lymph nodes
11. Chest: chest indrawing.
12. Skin: scabies, rashes, loss of skin turgor
13. Limbs: thin or oedema of the legs
14. Temperature, Pulse and Respiration: check and record

> **Note:** item 2 is an **action** (sample collection) printed inside the EXAMINATION box — the box title is "EXAMINATION/ACTIONS" so this is legitimate, but in the graph it must be typed as an action, not a finding.

### 2.11.4 Decision table

| # | FINDING ON HISTORY | FINDINGS ON EXAMINATION | CLINICAL JUDGEMENT | ACTION | Page |
|---|---|---|---|---|---|
| I | Baby born to HIV- infected mother | HIV-infected woman | HIV exposed baby *(no severity label printed)* | 1. Give baby Nevirapine daily for first six weeks only and stop<br>2. Continue baby on cotrimoxazole prophylaxis until baby's status is determined through PCR.<br>3. Provide information on Early Infant Diagnosis (EID) for HIV exposed baby<br>4. Collect blood sample [Dry Blood Spot (DBS)] at six weeks and send to higher level for DNA PCR. If positive REFER<br>5. Advise on routine immunization<br>6. Encourage exclusive breastfeeding for the first 6 months of life thereafter, introduce adequate complementary foods and continue breastfeeding until 12 months with mother being on ARV<br>7. Maintain or refill ARV for breastfeeding HIV positive mothers | 75 |
| II | Baby born to HIV- infected mother | • HIV-infected woman<br>• detected for the first time in labour | HIV exposed Foetus *(no severity label printed)* | 1. Irritate and continue ARV for the mother<br>2. For the baby treat as in table 1 | 76 |
| III | Baby born to HIV- infected mother with TB co-infection | Baby born, to mother with HIV-TB co-infection | Severe Condition — HIV-TB co-infection | 1. REFER to the appropriate health facility<br>2. Baby: Continue INH prophylaxis for the first six months of life<br>3. Mother: Continue DOT (Director Observation Therapy) | 76 |
| IV | I. Baby born to HIV- infected mother with malnutrition **OR**<br>II. HIV infected infants with Malnutrition | • Age <or> 6months and above with Mid Upper Arm Circumference MUAC <11.5cm or 115mm(RED) or WFH<‑3 z-scores<br>• Bilateral pitting oedema +++<br>• Failed appetite not able to eat 1 h 92g RUTF with any one of the following<br>- Medical complication<br>- Intractable vomiting<br>- Hypothermia <35.0C<br>- High fever >39°C<br>- Chest in-drawing<br>- Anaemia<br>- Severe dehydration<br>- OR<br>- No weight gain after 4 visit (1 month) to OTP | Severe condition Suspect Severe Acute Malnutrition (SAM) | 1. REFER to Malnutrition section<br>2. REEFER to HIV section<br>3. Give nutritional Counselling | 76 |

> **Alignment anomalies in 2.11 (critical):**
> - **Rows I and II carry no severity label at all** — the "CLINICAL JUDGEMENT" cell holds only "HIV exposed baby" / "HIV exposed Foetus". This is one of only two chapters where the severity word is omitted entirely (the other is 2.6 row VI).
> - **Row IV's row-number and its history content collide**: the history cell contains an internal sub-list numbered "I." and "II." (two alternative entry criteria), so the printed row label "IV" is followed immediately by "I." — extremely prone to mis-transcription as two rows.
> - Row II action 1 prints "**Irritate** and continue ARV for the mother" — a corruption of "**Initiate**".
> - Row II action 2 prints "treat as in **table 1**" — an unresolvable forward pointer; no table 1 exists in this extract.
> - Row III prints "DOT (**Director** Observation Therapy)" — should be "Directly Observed Therapy".
> - Row IV action prints "**REEFER** to HIV section" (typo for REFER) — and note that the chapter *is* the HIV section, so the pointer is self-referential.
> - Row IV's history cell prints "Age <or> 6months and above" — an unresolved inequality marker.
> - Row IV's RUTF criterion "not able to eat 1 h 92g RUTF" is garbled — compare 2.10 row II's cleaner "Failed appetite to eat < 1 h RUTF".
> - **Clinical inconsistency:** row I instructs exclusive breastfeeding to 6 months then continued breastfeeding to 12 months, while the examination box instructs DNA PCR "6 weeks after complete cessation of breastfeeding". Both are printed; they are not mutually exclusive but imply different follow-up timelines.

### 2.11.5 Infant Feeding in the Context of HIV (as printed)

Malnutrition is a common condition in HIV infected children and a major contributor to mortality in this population. HIV infection can result in nutritional deficiencies, growth failure and development delay. Malnutrition itself in decreased immunity and greater susceptibility to infections. Thus accelerating disease progression. Malnutrition makes HIV infection worse and HIV infection worsens malnutrition.

> **Note:** the sentence "Malnutrition itself **in** decreased immunity" is as printed (probably "results in"). 2.11's Health Education block is printed on page 77 and is captured in the following fragment as §2.11.6.

---

### 2.11.6 Health Education (printed page 77)

Advise mother/caregiver on:

1. Factors known to increase the risk of mother-to-child transmission and prevention.
2. The continuous use of ART (Nevirapine to babies)
3. Adequate nutrition.
4. Immunization.
5. Periodical deworming.
6. Regular growth monitoring.
7. Use of Long-Lasting Insecticidal Nets (LLINs).
8. Personal, food and environmental hygiene.
9. The importance of attending ante-natal care (ANC) in order to provide appropriate care for the mother and foetus.
10. Importance of taking home-based records on child's next visit to the clinic or hospital.

> **Correction to the preceding fragment:** `_frag_2.10b-2.11.md` states "No separate Health Education block is printed for 2.11." That is wrong — the block above is printed on page 77, immediately after 2.11.5. It is §2.11.6.

---

## 2.12 MEASLES – TYPE RASH

**Source:** printed page 78 (continues to page 79).

### 2.12.1 Overview

Measles is an acute viral infection characterized by the appearance of rashes in small groups consisting of macules (flat spots) and papules (raised spots). It typically begins with high fever, cough, nasal congestion, redness of the eyes, and inflammation of the mucous membranes of the mouth. Later stages may include mouth sores, followed by the appearance of rashes across the entire body after approximately the fourth day of illness onset.

In addition to the characteristic rash, children with measles may also experience other serious complications such as pneumonia, diarrhea, or malnutrition, either concurrently or shortly after the onset of the disease. Measles can be particularly severe in poorly nourished children and may lead to various complications, underscoring the importance of timely intervention and appropriate medical care.

### 2.12.2 HISTORY (as printed)

1. How long has the child been ill?
2. Does the child have a fever?
3. Does the child have cough? Is it a barking cough?
4. Is there runny nose?
5. What food is the child taking? Is the child refusing to feed?
6. Is there diarrhoea/ Vomiting? (If so, may be force-feeding)
7. Has any medicine or treatment been given?
8. Are there any other children in the family under 2 years who have not been immunized for measles?
9. Are there children in the neighbourhood with the same complaint?

### 2.12.3 EXAMINATION / ACTIONS (as printed)

1. General appearance: alert, abnormally sleepy, or difficult to wake, unconscious, ill-looking, or thin
2. Skin rash, peeling, infected spots, haemorrhagic rashes
3. Chest: a) respiratory rate, lower chest indrawing b) wheeze, stridor
4. Eyes: red, purulent discharge, or sensitive to light (eyes closed), cloudy
5. Ears: bulging, discharging pus or fluid, perforation of eardrum, redness
6. Nose: runny, discharge
7. Mouth: a) sores, Koplik's spots, thrush
   b) throat-inflamed tonsils, purulent exudates
8. Hydration status: bulging or depressed fontanelle, sunken eyes, dry mouth and skin
9. Weight: weigh and chart
10. Temperature, and Pulse: check and record

### 2.12.4 Decision table

| # | FINDING ON HISTORY | FINDINGS ON EXAMINATION | CLINICAL JUDGEMENT | ACTION | Page |
|---|---|---|---|---|---|
| I | Measles rash with fever and cough | • Rash with **any** of the following:<br>- Inability to drink or suckle at breast<br>- Lethargic<br>- Stridor (when child is calm)<br>- Severe malnutrition<br>- Chest-in-drawing<br>- Clouding of the cornea<br>- Deep or extensive mouth ulcer<br>- Temp 37.5°C or above<br>- Pus drawing from eyes | Severe condition — Suspected severe measles / Complicated measles | 1. Give Vitamin A treatment<br><br>| Age | 200,000IU | 100,000IU |<br>|---|---|---|<br>| 2months–6months | 1/4 | ½ |<br>| 6–12 months | 1/2 | 1 |<br>| 12 months – 5years | 1 | — |<br><br>2. Give first dose of an appropriate antibiotic (Suspension Amoxicillin 125mg/5ml) dose<br>a. 2 months – 12 months, 2.5ml 8-hourly for 5 days<br>b. 12 months – 5 years, 5ml 8-hourly for 5 days<br>3. If clouding of the cornea or pus drawing from the eye, apply chloramphenicol eye ointment<br>4. REFER immediately to the appropriate health facility. | 78 |
| II (printed "I.") | Measles type rash with fever | • Cough<br>• Measles type rash<br>• Red eyes without ulcer<br>• So fast breathing | Moderate condition — Suspect Measles | 1. Give Susp. Amoxicillin (125mg/5ml) for 5 days<br>a. 2 months up to 12 months – 2.5ml 8hourly for 5 days<br>b. 12 months up to 5 years – 5ml 8-hourly for 5 days<br>2. Clean eye with cooled boiled cotton wool<br>3. If cornea is cloudy or pus from eyes, apply chloramphenicol ointment 8-hourly for 5 days<br>4. Give Vitamin A <6months 6–11months 12 months – 5 years<br>50,000IU 100,000IU 200,000IU<br>5. Give Paracetamol 125mg/5ml<br>a. 2months – 2years 2.5ml 8hourly for 3 days<br>b. 2–5years 5ml 8hourly for 3 days<br>6. Apply Gentian Violet to mouth ulcers<br>7. Review in 2 days<br>8. If no improvement, REFER to the appropriate health facility | 79 |
| III | Measles rash, with fever | • Measles with no complication | Moderate condition — Suspect measles | 1. Give Vitamin A treatment:<br><br>| aAge | 200,000IU | 100,000IU |<br>|---|---|---|<br>| 50,000IU | (continued) | |<br>| 2–6 months | 1/4 | 1/2 |<br>| 6–12 months | 1/2 | 1 |<br>| 12months–5years | 1/2 | 1 |<br>| Multivitamin Syrup | | 4 | | 79 |

> **Alignment anomalies in 2.12 (critical):**
> - **Row numbering is broken**: the table prints "I.", then "I." again (the moderate row), then "III." — there is no row II. The second row is renumbered here as II for internal consistency; the printed label must be retained in any citation.
> - **Row I's Vitamin A table cannot be read literally.** The header row "Age | 200,000IU | 100,000IU" is followed by "2months–6months 1/4 ½" — i.e. the *youngest* band gets the *smaller* column values, but the column headers are ordered largest-first. Row II's linear restatement is the more trustworthy version: <6 months 50,000IU; 6–11 months 100,000IU; 12 months–5 years 200,000IU. Row III's table is further corrupted (header printed "aAge", a stray "50,000IU" row, and "Multivitamin Syrup ... 4" mixed into the age bands).
> - **Row III gives age band "12months–5years" a value of 1/2 in the 200,000IU column and 1 in the 100,000IU column** — directly contradicting rows I and II where that band = 200,000IU ×1. Treat the 12 months–5 years ×1 of 200,000IU as authoritative (it matches 2.1, 2.3, 2.6 and 2.10).
> - **Row II and row III have the same judgement** ("Moderate condition — Suspect measles") but different action sets: row II adds amoxicillin, eye care, paracetamol, gentian violet and a 2-day review. The only printed discriminator is row II's examination cell ("Cough, red eyes, fast breathing") vs row III's ("no complication"). "Fast breathing" in row II sits uneasily with the "no complication"/moderate classification.
> - Row I's severity cell prints **two** judgement strings stacked ambiguously ("Severe condition" and "Suspected severe measles / Complicated measles" separated by a line break) — read as one judgement with a synonym, not two rows.
> - Row I's examination criterion list is a **OR-group** ("rash with any of the following") — model as `finding_group(min_count=1)`, unlike 2.6's `min_count=2` groups.
> - Row I includes "Temp 37.5°C or above" as a *complication* criterion; this makes nearly every febrile measles case "severe" and conflicts with row II/III where fever is the entry point to the moderate tiers.
> - The history cell of rows I and II both begin "Measles rash with fever" — the history column carries no discriminating information across all three rows; discrimination is entirely in the examination column.

### 2.12.5 Health Education

Advise mother/caregiver on:

1. Immunization for measles prevention and control
2. Personal hygiene
3. Adequate nutrition
4. Importance of taking home-based card on child's next visit to the clinic or hospital.

> **Note:** 2.12's Health Education list is only 4 items — the shortest in Section Two so far and a strict subset of the generic 6-to-7 item lists elsewhere.

---

## 2.13 SKIN DISORDERS

**Source:** printed page 80 (continues to page 82).

### 2.13.1 Overview

Skin disease is the presence of itchy or non-itchy raised lesion on the body. It may be due to poor hygiene, allergy, malnutrition, poor housing condition as well as the environment. Some rashes can easily spread to other members of the family therefore, early referral and correct treatment is important for the welfare of the whole family. Some skin diseases affect the external skin (ringworm) or affect the skin internally (pyoderma). Others affect many parts of the body systems and are generally more important (measles, leprosy, diabetes, HIV/AIDS, jaundice). Others are scabies, eczema, tinea vesicular, vitiligo, athletes foot, urticaria! and contact dermatitis.

> **Note:** "urticaria!" is printed with an exclamation mark (a recurring OCR artefact in this document).

### 2.13.2 HISTORY (as printed)

1. How long has the rash been there?
2. Does it itch? Is the child scratching?
3. Are there any other symptoms? Fever, cough, headaches, difficult breathing, sore throat?
4. Has the child eaten any unusual foods?
5. Does anyone else in the family have a similar rash or skin problem?
6. How often do you bathe the child?
7. Where and with whom does the child sleep?
8. What medicine (including injections or home treatment) has the child been given lately?
9. Has the child been passing excessive urine?
10. Has the child been having excessive thirst?

### 2.13.3 EXAMINATION / ACTIONS (as printed)

1. General appearance: thin, malnourished, distressed/uncomfortable
2. Skin:
   a) location, distribution and size of lesions
   b) colour of rash or lesions
   c) lesions or rash: flat (macules), raised, pus or fluid-filled, weeping, crusted, ulcerated, scratch marks or d) combination of a) to c)
3. Ears: red or discharging
4. Eyes: redness, discolouration of eyelids (dark - due to repeated scratching)
5. Mouth: redness, discolouration of eyelids (dark-due to repeated scratching)
6. Chest respiratory rate: wheeze
7. Temperature: check and record
8. Urine: sugar, colour

> **Note:** item 5's text is a **verbatim duplicate of item 4** — "discolouration of eyelids (dark - due to repeated scratching)" is printed under "Mouth". The intended mouth finding (e.g. oral thrush / Koplik spots) is missing.
> **Note:** items 9 and 10 of the HISTORY (excessive urine / excessive thirst) plus examination item 8 (urine sugar) form a **diabetes screen** embedded in the skin chapter — a findings-to-condition edge that does not otherwise exist in Section Two.

### 2.13.4 Decision table

| # | FINDING ON HISTORY | FINDINGS ON EXAMINATION | CLINICAL JUDGEMENT | ACTION | Page |
|---|---|---|---|---|---|
| i | Itchy skin with rash | Small raised red spots or postular rash between fingers, wrist, buttocks, and ankles | Moderate condition — Suspect Scabies | 1. Advise bathing daily with Tetmosol soap<br>2. Apply Benzyl Benzoate lotion for 3 nights to all parts except face and scalp<br>3. Examine all members of family and TREAT EVERYONE whether any rash is found or not<br>4. Advise on the following:<br>a. Boil clothes and beddings<br>b. Dry in the sun<br>c. Iron if possible<br>d. If pyoderma, treats boil in findings 2<br>5. REFER if open sores<br>6. Repeat treatment if no improvement after one week | 80 |
| ii | Boils | • Boils or infected rash | Moderate condition — Suspect Boils | 1. Give Susp. Co-trimoxazole<br>a) 2–12months 2.5ml (120mg) 12hourly for 5 days<br>b) 1–5years 5ml (240mg) 12hourly for 5 days<br>2. Incise and drain any abscess which is fluctuant (ripe)<br>3. Daily cleaning and dry dressing at clinic<br>4. Review in 5 days<br>5. If no improvement, REFER immediately to the appropriate health facility. | 80 |
| III | White patch with itching | • Skin with well-defined edge<br>• Reddish, with some scaling<br>• Head is slightly itchy<br>• Batches of scaling and hair loss | Mild condition — Suspect Ringworm | 1. Examine rest of family for similar problem<br>2. Apply Benzoic acid and salicylic acid (Whitfields ointment) on affected part for a minimum of 6 weeks<br>3. Give Susp. Griseofulvin and take a necessary 10mg/kg/day for 6 weeks<br>4. If no improvement after 6 weeks, REFER. | 81 |
| IV | Pustular rash | • Crusted lesions<br>• Infected insect bites | Moderate condition — Suspect Pyoderma | *(action cell blank)* | 81 |
| v | Scalp scratching with marks | Scratches or marks on scalp | Mild condition — Suspect head lice | 1. Examine rest of the family for similar problems<br>2. Apply Ioroxane lotion to scalp close to roots of hair<br>3. Wash and comb hair with fine-tooth comb after 24hours<br>4. Repeat treatment in 1 week<br>Note: If infestation is severe, a hair cut may be required for effective treatment | 81 |
| VI | Itchy skin with red papules which from small blisters | Crusty rash appears after little or no fever mainly on trunk | Moderate condition — Suspect Chicken Pox | 1. Syr Paracetamol For 3 days<br>a) 2months - 3years 2.5ml 8hourly for 3days<br>b) 3–5years – 5ml 8hourly for 3days<br>2. Calamine lotion<br>3. Gentian Violet if lesions are infected<br>4. Encourage fluids<br>5. If fever present, conduct mRDT<br>6. If positive, treat as appropriate in section on FEVER. | 81 |
| VII | Itchy skin with red lesions | • Lesions, weals or patches which come and go very quickly | Moderate condition — Suspect Hives | 1. Ask if child has had it before<br>2. Ask what medicines have been or are being given<br>3. Stop all medicines unless absolutely necessary<br>4. Ask if the child ate any unusual food in the past 24 hours<br>5. Give syrup promethazine 12.5mg stat<br>6. Review in 2days and if no improvement, REFER | 82 |
| VIII | Itchy skin with rash | • Fine rash all over the body | Mild condition — Suspect Heat rash | *(action cell blank)* | 82 |

> **Alignment anomalies in 2.13 (critical):**
> - **Rows IV (Pyoderma) and VIII (Heat rash) have entirely blank ACTION cells.** Two conditions are judged and named but have no treatment in this chapter. Retrieval must not silently substitute a neighbouring row's actions.
> - Row i's action 4d prints "If pyoderma, **treats** boil in findings 2" — a cross-reference to row ii expressed as a phrase, not a row label. Model as `cross_reference → 2.13 row ii`.
> - Row i's action 4 is a numbered lettered sub-list, then the parent list resumes at 5 — consistent numbering, but row ii's sub-list uses both "a)" and "b)" while row i uses "a." "b." "c." "d." — no semantic difference.
> - Row ii prints "postular" and row i prints "postular rash" for **pustular** (a consistent OCR corruption of *pustular* in this document).
> - Row III's action 3 is ungrammatical as printed: "Give Susp. Griseofulvin and take a necessary 10mg/kg/day for 6 weeks" — dose is clear, the phrase "take a necessary" is not.
> - Row v's drug is printed "**Ioroxane** lotion" — almost certainly *loroxane* (benzyl benzoate/loroxane-type pediculocide). Retain as printed, flag as uncertain drug name.
> - Row VI's history cell prints "red papules which **from** small blisters" — should be "form". Row VI's chickenpox judgement conflicts with the section-wide measles/viral-exanthem pattern in 2.12; no cross-reference between 2.12 and 2.13 is printed.
> - Row VII action 3 "Stop all medicines unless absolutely necessary" is the only **de-prescribing** instruction in Section Two.
> - Rows i–VIII carry **no severity escalation to "Severe"** anywhere: the maximum is Moderate, and the referral gates are conditional ("REFER if open sores", "if no improvement, REFER"). This chapter has no immediate-referral row at all — exceptional within Section Two.
> - Row III judges "**Mild** condition — Suspect Ringworm" yet prescribes 6 weeks of oral griseofulvin — a systemic antifungal course. As with 2.9 row I, the severity word understates the action.
> - The chapter mixes **Roman numerals in two cases** (i/ii/III/IV/v/VI/VII/VIII) — upper and lower case are used inconsistently for the same series.

### 2.13.5 Health Education

Advise mother/caregiver on:

1. Personal hygiene (Discourage sharing of underwear and clothes).
2. Importance of washing and ironing of clothes (emphasis on not spreading clothes on grass and other inappropriate places).
3. Adequate nutrition role of water in skin infection (Protection and treatment of water sources e.g. ponds with insecticide - Abate).
4. Avoid overcrowding and transmission of skin infections.
5. Importance of taking home-based records on child's next visit to the clinic or hospital.

> **Note:** item 3 is garbled as printed — it concatenates "Adequate nutrition" and "role of water in skin infection", which are two unrelated topics joined by a missing conjunction.

---

## 2.14 OEDEMA

**Source:** printed page 83 (continues to page 84).

### 2.14.1 Overview

Oedema is the abnormal collection of fluid in the tissues resulting in swelling of the affected part of the body. It could be generalized or localized, such as one foot or finger. Generalized oedema is most noticeable on the parts of the body which are lowest at that time, e.g. legs when standing. Causes include congestive heart failure, severe anaemia, kidney disease, liver disease, and kwashiorkor. Oedema may also result from a reaction to toxins, drugs, and insect stings. Ascites, which is fluid in the abdominal cavity, may accompany oedema.

> **Note on scope boundary:** 2.14 (OEDEMA) and 2.10 (MALNUTRITION) both claim kwashiorkor/oedematous malnutrition. 2.14 rows carry **no** MUAC, WFH, appetite-test or RUTF step. A child with bilateral pitting oedema meets 2.10 row I/II (SAM, refer to Stabilization Centre) *and* could match 2.14 row III or IV. The source prints no rule to pick between them. Model as competing routes, not as a resolved hierarchy.

### 2.14.2 HISTORY (as printed)

1. How long has the child had the swelling?
2. Has the child ever had this swelling before?
3. Has the child been well otherwise?
4. Was the child bitten by an insect?
5. Has any medication been given (for example penicillin, ATS)?
6. Is there itching?
7. Is there cough?
8. Is there blood in stool or urine?
9. Any urinary frequency or pain in micturition?
10. Does the child eat well? What foods?

### 2.14.3 EXAMINATION / ACTIONS (as printed)

1. General appearance: pale, lethargic, puffy, distressed
2. Chest: a) Respiratory rate, difficulty
   b) Crepitation's or decreased breath sounds
3. Heart: murmur, rate
4. Head: a) Hair-colour texture
   b) Face-oedema, particularly around eyes
5. Eyes: pallor, jaundice
6. Abdomen: swelling, tenderness, enlarged liver and spleen
7. Limbs: swelling, pitting of oedema, thinness
8. Urine: colour, cloudiness, protein, volume, (bilharzia ova in the laboratory)
9. Weight and chart
10. Temperature: check and record
11. Haemoglobin: estimate and record
12. BP (if possible): check and record

### 2.14.4 Decision table

| # | FINDING ON HISTORY | FINDINGS ON EXAMINATION | CLINICAL JUDGEMENT | ACTION | Page |
|---|---|---|---|---|---|
| i | Swelling of both feet and hands, and/or yellowness of eyes | Jaundice, wheezing, stridor or fast breathing | Severe condition — Suspect sickle cell disease | 1. Encourage oral fluid intake<br>2. REFER to the appropriate health facility. | 83 |
| ii | Swelling of limbs and/or face with itching, with or without allergic reaction to toxins drugs, stings or some food | • Swollen legs, urticaria rash<br>• Itching | Moderate condition — Suspect allergy or Kidney problem | 1. If no respiratory distress, promethazine 0.25ml IM stat 6.5mg<br>2. If respiratory distress, give Adrenaline test dose 0.01ml then promethazine<br>a) 0-5months 6-11months<br>1-2years 3-5years<br>b) 0.01ml 0.15ml<br>0.15ml 0.15ml<br>3. Calamine lotion.<br>4. Observe for 4-6 hours<br>5. If condition improves, discharge and review daily<br>6. If no improvement after 3 days, REFER to the appropriate health facility. | 83 |
| III | Swelling of feet, arms and/or face | • Swollen feet (pitting) and/or face<br>• Protein in urine | Moderate condition — Suspect Kidney disease | 1. Give Cotrimoxazole (for 5days)<br>a. 2-12mths-2.5ml 12hourly for 5day<br>b. 1-5yrs- 5ml 12hourly for 5days<br>2. Encourage fluid intake<br>3. Review in 5 days<br>If no improvement, REFER appropriately | 83 |
| IV | Swelling of legs and/or face | • Pallor, swollen legs and face<br>• Fast heart beat<br>• Breathlessness | Severe condition — Suspect Kidney or heart problem | 1. Cotrimoxazole<br>a. 2–12 months ½ tab (240mg) bd for 5 days<br>b. 1–5 years 1 tab (480) bd for 5 days<br>**OR**<br>2. Amoxicillin DT's 250mg<br>a. 2 months up to 12 months–1 tab bd for 5 days<br>b. 12 months –5 years–2 tabs 2 bd for 5 years<br>3. Wash with appropriate medicated soap twice daily especially crusted lesions<br>4. Use Gentian Violet on open sores<br>5. If fever is present, treat as section on FEVER<br>6. Review in 5 days. If no improvement, refer appropriately | 84 |

> **Alignment anomalies in 2.14 (critical):**
> - **Row IV is a copy-paste contamination.** Items 3 ("Wash with appropriate medicated soap… crusted lesions") and 4 ("Use Gentian Violet on open sores") belong to the **skin** chapter (cf. 2.13 row VI item 3 / row ii), not to oedema. Row IV is also judged "Severe" yet ends in a 5-day review rather than an immediate REFER as the other Severe rows do.
> - **Row IV item 2b prints "2 tabs 2 bd for 5 years"** — the duration is nonsense ("5 years"); every parallel regimen in the section is 5 days. Model the duration as 5 days and flag.
> - Row IV offers Cotrimoxazole **OR** Amoxicillin as *alternatives* — the only printed `OR` between two antibiotics in Section Two. Rows III and IV both give cotrimoxazole for "Kidney disease"; III (moderate) and IV (severe) differ only by pallor/fast heart/breathlessness.
> - **Row ii's adrenaline dose table is destroyed.** As printed the sub-list "a) 0-5months 6-11months / 1-2years 3-5years" and "b) 0.01ml 0.15ml / 0.15ml 0.15ml" is a **four-column table flattened into two lines with the column boundaries lost**. It cannot be reliably reconstructed: four age bands map to only two printed dose values. Compare 2.32 row VI, which prints a coherent adrenaline rule (1:1000, 0.01mg/kg IM lateral thigh). **Do not infer the missing values.**
> - Row ii prints "promethazine 0.25ml IM stat **6.5mg**" — a volume and a milligram figure in the same cell with no stated concentration, so they cannot be checked against each other (0.25ml of a 25mg/ml solution would be 6.25mg, so "6.5mg" is likely a transposition of 6.25mg).
> - Row ii's action 2 says "give **Adrenaline test dose**" for respiratory distress — "test dose" is dangerous phrasing for a therapeutic dose in anaphylaxis/angio-oedema.
> - **Rows have no age field** but rows ii and III/IV all give age-banded paediatric doses, and rows i/IV have no dose at all — the age band must come from the patient, not the row.
> - Row i judges "Severe — Suspect sickle cell disease" on oedema + jaundice; this is a **fourth** severity assignment for sickle cell disease in Section Two (see 2.8, 2.9, 2.29).

### 2.14.5 Health Education

Advise mother / caregiver on:

1. Management of oedema (postural, application of crape bandage)
2. Nutritional counselling
3. Importance of taking home-based records on child's next visit to the clinic or hospital

> **Note:** "crape bandage" is printed for *crepe* bandage. The Health Education list is only 3 items.

---

## 2.15 BURNS AND SCALDS

**Source:** printed page 85.

### 2.15.1 Overview

Burns and scalds are injuries to the skin in which there is coagulative necrosis of the tissue. A burn is caused by dry heat, for example, by an iron heat, fire, chemicals, and electricity. A scald is caused by something wet, such as hot water, hot oil or steam. Burns and scalds can range from being a minor injury to a life-threatening emergency. The chart below tells approximately what the proportion of a child's total body surface is:

**Rule of nines for burns (William, 2023) — percentage of body surface:**

| S/N | Body part | Percentage of Body Surface |
|---|---|---|
| 1 | Head and neck | 9% |
| 2 | Chest | 9% |
| 3 | Abdomen | 9% |
| 4 | Upper back | 9% |
| 5 | Lower back | 9% |
| 6 | Right arm | 9% |
| 7 | Left arm | 9% |
| 8 | Genital area | 1% |
| 9 | Left leg | 18% |
| 10 | Right leg | 18% |
| | **Total** | **100%** |

> **Note:** the table sums to exactly 100% (7×9 + 1 + 2×18). Note also that this is the **adult** rule of nines; no paediatric (Lund–Browder or modified) chart is printed anywhere in Section Two, even though this chapter treats children under 5.

### 2.15.2 HISTORY (as printed)

1. How did the child get burn? And with what?
2. When and where did it happen?
3. Has any medication been given or applied since then?
4. Has the child been urinating since the burn?
5. Has the child been immunized against tetanus? How many times?

### 2.15.3 EXAMINATION / ACTIONS (as printed)

1. General appearance: restless, distressed, dehydrated, unconscious
2. Skin:
   a) Size and area of burns, blisters, leathery skin with no sensitivity to pinprick
   b) Signs of infections: pus, redness, warmth
3. Temperature: check and record
4. Pulse: check rate and volume and record
5. Chest: respiratory rate, respiratory distress, wheezing, stridor
6. Check for possible signs of dehydration

### 2.15.4 Decision table

| # | FINDING ON HISTORY | FINDINGS ON EXAMINATION | CLINICAL JUDGEMENT | ACTION | Page |
|---|---|---|---|---|---|
| I | Burns | Yellow eyes Burns of 9% or more with any of the following involved:<br>- Face<br>- Hands<br>- Groin or joints<br>- Lethargic<br>- Without sensation or hoarse voice<br>- Has not passed urine since burn and sign of shock (weak, thready pulse and cold extremities)<br>- Low B.P (if Paediatric sphygmomanometer available) | Severe condition | 1. Give Paracetamol 75mg IM stat<br>2. Give TT 0.5ml, if not recently immunized<br>3. REFER immediately<br>4. If REFERRAL is difficult and child is in shock,<br>a) Give Ringers Lactate I.V 1/3 the total amount of 8 hourly the Darrow's half strength with 2.5% dextrose<br>b) Syrup Ascorbic acid (Vitamin C) 100mg/5ml<br>&nbsp;&nbsp;i. 2mths - 2yrs: 2.5ml 8hourly for 2weeks<br>&nbsp;&nbsp;ii. 2-5 years: 5ml 8hourly for 2weeks<br>c) Apply Vaseline gauze.<br><br>NOTE: Do not give oral Analgesic, if burns above 10% | 85 |

> **Alignment anomalies in 2.15 (critical):**
> - **Row I is the only severe row.** It covers "9% or more with any of the following involved". Rows II–V (printed pages 86–87) are the moderate/home-management tiers and are captured in the following fragment.
> - The **percentage threshold is printed twice with two different values**: the examination cell says "Burns of **9%** or more", the closing note says "if burns **above 10%**". Model the rule with both values and flag the conflict.
> - "**Yellow eyes**" appears as the first examination criterion of a burn row — a copy-paste artefact from 2.9/2.14 (jaundice chapters). It is clinically irrelevant to burns.
> - Row I's action 4a is ungrammatical and ambiguous as printed: "Give Ringers Lactate I.V **1/3 the total amount of 8 hourly the Darrow's half strength with 2.5% dextrose**" — it appears to merge two fluids (Ringer's lactate and Darrow's half-strength with 2.5% dextrose) and an hourly-rate fraction. The total fluid volume is not printed (no weight-based formula, no Parkland formula). **Do not reconstruct.**
> - The judgement cell has **no condition name** — only "Severe condition". All other chapters name the suspected condition. The chapter topic (burns) supplies it.
> - Row I's action 1 "Paracetamol 75mg IM stat" is a **single fixed dose with no age band**, unlike every other paracetamol rule in Section Two (2.8, 2.12, 2.13, 2.32), all of which are age-banded.
> - The NOTE contradicts action 1 slightly: paracetamol is given whatever the burn size, but oral analgesia is prohibited above 10%.
> - "TT 0.5ml" = tetanus toxoid; the dose is printed without stating whether it is a booster or a full course, although the history asks "how many times".

### 2.15.5 Health Education

**Printed on page 87**, after the final decision row (§2.15.5). Captured in the following fragment.

---

> **Correction to the preceding fragment:** `_frag_2.14-2.15.md` states that "Only ONE decision row exists for the whole of 2.15" and that no Health Education block is printed. Both claims are wrong — the 2.15 table continues on printed pages 86–87 with rows II–V, and a 6-item Health Education block is printed on page 87. Those are captured below.

### 2.15.4 Decision table (continued – printed page 86)

| # | FINDING ON HISTORY | FINDINGS ON EXAMINATION | CLINICAL JUDGEMENT | ACTION | Page |
|---|---|---|---|---|---|
| II | Burns | Less than 9% with:<br>- Blisters,<br>- Not lethargic<br>- No involvement of face, hands, groin or joints | Moderate condition | 1. Vaseline gauze dressing<br>2. Syr Phenobarbitone 15mg/5ml<br>a) 2–5 months: 2.5ml 12hourly for 3days<br>b) 6 months – 5 years: 5ml 12hourly for 3days<br>3. Give Syr Paracetamol:<br>a) 2mths – 2yrs: 2.5ml 8hourly for 3days<br>b) 2–5 years: 5ml 8hourly for 3days<br>4. IM Procaine Penicillin for 5 days<br>a) 0–5 months: 75,000IU<br>b) 6–11 months: 150,000IU<br>c) 1–5 years: 300,000IU<br>5. T.T 0.5ml stat: immunized in last 18 months<br>6. Rehydrate with salt sugar solution (if dehydrated)<br>7. Review daily until well<br>8. Syrup Ascorbic acid (Vitamin C) 100mg/5ml<br>a. 2mths – 2yrs: 2.5ml 8hourly for 2weeks<br>b. 2–5 years: 5ml 8hourly for 2weeks | 86 |
| III | Burns | Less than 9%. No blisters, not lethargic; No involvement of face, hands, groin or joints | Moderate condition | 1. Vaseline gauze dressing or topical wounds dressing with Zinc oxide-based cream<br>2. Syr. Phenobarbitone 15mg/5ml<br>a) 2–5 months: 2.5ml 12hourly for 3days<br>b) 6 months – 5 years: 5ml 12hourly for 3days<br>3. Give Syrup Paracetamol (120mg/5ml)<br>a. 2mths – 2yrs: 2.5ml 8hourly for 3days<br>b. 2–5 years: 5ml 8hourly for 3days<br>4. T.T. 0.5ml, if not immunized in the last 18 months; Review daily until well<br>5. Ascorbic acid 500mg 8hourly, 1 month – 2 years 100mg 3–5 years<br>6. Do not apply lotions or ointment<br>7. Do not break blisters or remove any loose skin<br>8. Remove the cause of the burn | 86 |
| IV | Burns with severe pains, (superficial or deep), burns from fire, flame, hot metal, sun, high tension, lighting and friction | Redness and swelling of the area of blisters, sign of shock | Moderate to severe | Treat as 3above | 86 |
| V | Scald from boiling water, steam, oil, hot tea and hot liquids | Redness and swelling of the area of blisters, sign of shock | Moderate to severe | Treat as 3above | 87 |

> **Alignment anomalies in 2.15 (continued – critical):**
> - **Rows IV and V are the most dangerous defect in 2.15.** Burns "with severe pains… from fire, flame, hot metal, sun, high tension, lightning and friction" and scalds with "**sign of shock**" are judged "Moderate to severe" but their action is "**Treat as 3 above**" — i.e. Vaseline gauze, zinc-oxide cream, phenobarbitone, paracetamol, a tetanus shot and "review daily until well". Row I defines "sign of shock" as a criterion for "Severe condition — REFER immediately". So the same physical finding (shock) routes to REFER in row I and to home dressing in rows IV/V. Model rows IV/V's action as an **unresolved pointer to 2.15 row III** *and* record the conflict with row I.
> - "Treat as 3 above" uses an **Arabic numeral** to point at a **Roman-numbered** row (III) — the same defect class as 2.8 row VI's "Treat as 4 above".
> - Row II's tabulation of procaine penicillin has **two different dose scales stacked in one cell**: a volume scale (0.25ml / 0.5ml / 1ml by age) and an IU scale (75,000 / 150,000 / 300,000IU by age), with the age labels printed above the volumes and the IUs printed below, so the pairing of age→IU is only recoverable by position. Rows II's IM Procaine Penicillin is also the only antibiotic in 2.15.
> - Row II item 5 prints "T.T 0.5ml stat: immunized in last 18 months" — the colon reverses the meaning (it should read "if immunized in the last 18 months" → dose *not* needed, or "if **not** immunized"). Compare row III item 4, which prints the cleaner "T.T. 0.5ml, if not immunized in the last 18 months". Row II's wording as printed would give toxoid to the already-immunized and withhold it from the unimmunized.
> - Row II uses Syr Paracetamol **without a strength** ("Give Syr Paracetamol:" with no mg/5ml), whereas row III specifies 120mg/5ml. Row I specifies 120mg/5ml for the IV route.
> - Row III item 5's ascorbic acid dose is scrambled: "Ascorbic acid **500mg** 8hourly, 1 month – 2 years **100mg** 3–5 years" — two doses and two age bands interleaved without conjunction, and inconsistent with rows I/II which use 100mg/5ml syrup at 2.5ml/5ml.
> - **Phenobarbitone 15mg/5ml 12-hourly for 3 days** appears only in 2.15 rows II/III. It is a sedative/anticonvulsant, and no other chapter uses it for analgesia. Record the drug edge but flag that sedation of a burnt child is a clinical-judgement matter.
> - Discriminator between the two "less than 9%" moderate rows is **blisters** (row II "with blisters" vs row III "no blisters"). Row III's criteria list therefore contradicts row II's only by that single word — a one-word decision boundary.
> - Row IV's history cell prints "**lighting**" for *lightning*, and "hot metal" as one word in the render.
> - Rows IV/V carry **no page-86 continuation marker** — row V is the only part of 2.15 printed on page 87.

### 2.15.5 Health Education (printed page 87)

Advise mother / caregiver on:

1. Personal hygiene.
2. Management of burns.
3. Nutritional counseling.
4. Compliance with treatment.
5. Prevention of home accidents.
6. Importance of taking home-based records on child's next visit to the clinic or hospital.

---

## 2.16 WOUNDS, VARIOUS BITES, SPRAINS AND FRACTURES

**Source:** printed page 88 (WOUNDS subsection; chapter continues beyond this page).

### 2.16.1 WOUNDS

### 2.16.1.1 Overview

A wound is any break in the continuity of the skin or mucous membrane. There may also be injury to the underlying tissues such as tendons, large blood vessels, or bones. Infection or tetanus can easily set in when the skin is broken.

### 2.16.1.2 HISTORY (as printed)

1. How did it happen?
2. When did it happen?
3. Has it bled much?
4. Has anything been put on or in the wound?
5. Can the child move the area? Has the child been immunized with triple antigen or tetanus toxoid? When?

> **Note:** history "items" 5 is two questions merged, and item 6 (the tetanus question) is un-numbered — a numbering drop in the printed list.

### 2.16.1.3 EXAMINATION / ACTIONS (as printed)

1. General appearance: pain
2. Signs of shock cold, clammy pale, fast breathing, rapid pulse rate
3. Wound: size, bleeding, dirt, or foreign body, pus, swelling, redness
4. Temperature: check and record

### 2.16.1.4 Decision table

| # | FINDING ON HISTORY | FINDINGS ON EXAMINATION | CLINICAL JUDGEMENT | ACTION | Page |
|---|---|---|---|---|---|
| i | Injury | • Swelling<br>• Tenderness over area of injury<br>• Unable to move the limb<br>• In pains | Severe condition Suspect blunt injury | 1. Immobilize limb (splint)<br>2. Give Paracetamol (if conscious): Syrup Paracetamol (120mg/5ml)<br>a. 2mths – 2yrs: 2.5ml 8hourly for 3days<br>b. 2–5 years: 5ml 8hourly for 3days<br>3. REFER immediately to the appropriate health facility. | 88 |
| II | Wounds on the Chest and Back from Sharp Knife and Gun shot or any other object, pains in Chest | • Laceration<br>• Bleeding<br>• No torn tendons<br>• Unable to move the limb<br>• Wound more than 4cm<br>• No fracture<br>• Check HB | Moderate condition | 1. Clean with available antiseptic lotion<br>2. Stop bleeding by pressure<br>3. Give T.T. 0.5ml wound is less than 24hours<br>4. IM Procaine Penicillin for 5 days<br>a) 0–5months &nbsp; b) 6–11month &nbsp; c) 1–5years<br>0.25ml &nbsp; 0.5ml &nbsp; 1ml<br>75,000IU &nbsp; 150,000IU &nbsp; 300,000IU<br>5. Give Syrup Paracetamol (125mg/5ml)<br>a. 2mths – 2yrs: 2.5ml 8hourly for 3days<br>b. 2–5 years: 5ml 8hourly for 3days<br>6. Review the next day then at 1 week to remove sutures<br>7. Ask to return in 6 weeks for 2nd dose of T.T.<br>8. If no improvement, REFER to the appropriate health facility | 88 |
| III | Wounds on the Chest and Back from Sharp Knife and Gun shot or any other object, pains in Chest | • Dyspnea, cyanosis of the mouth, naidded, and skin<br>• Cough bright red frothy blood if lungs is injured<br>• Blood stained fluid from the wound | Severe condition Suspect Internal Hemorrhage | 1. Clean with available antiseptic lotion<br>2. Stop bleeding by pressure<br>3. Gently cover the wound with a sterile pad<br>4. Give Td 0.5ml<br>5. Manage for shock<br>6. REFER immediately to the appropriate health facility | 88 |

> **Alignment anomalies in 2.16.1 (critical):**
> - **Rows II and III have identical history cells** ("Wounds on the Chest and Back from Sharp Knife and Gun shot… pains in Chest"). They are distinguished only by examination findings (no internal injury vs. haemorrhage signs). Rows II carries "Wound more than 4cm" and "Unable to move the limb" as *findings*, and row III repeats "pains in Chest" in the history — retrieval must not merge them.
> - Row II's judgement is "**Moderate condition**" for a chest/back wound with "bleeding" and "unable to move the limb", yet row i judges "Severe" for a blunt injury with the same "unable to move the limb". Same finding, two severity tiers.
> - Row II includes an **action inside the findings column** ("Check HB") — this is an action, not a finding.
> - "Give T.T. 0.5ml **wound is less than 24hours**" (row II) is ungrammatical — a missing "if the". Row III gives "Td 0.5ml" instead of TT, and list item 7 in row II schedules a second TT at 6 weeks, so the vaccine type is inconsistent across the three rows (TT vs Td vs "triple antigen" in history).
> - Row II's paracetamol strength is 125mg/5ml here, 120mg/5ml in row i and in 2.15 — the same syrup appears at two strengths across the section.
> - "naidded" (row III) is a corruption — probably "nailed" or "mottled". Not resolvable.
> - Row III's action 5 "Manage for shock" is an **unexpanded instruction** with no protocol attached anywhere in 2.16.1.

---

### 2.16.1.4 Decision table (continued – printed page 89)

| # | FINDING ON HISTORY | FINDINGS ON EXAMINATION | CLINICAL JUDGEMENT | ACTION | Page |
|---|---|---|---|---|---|
| IV | Abdominal Wounds External or Internal Bleeding, Abdominal Pains, Vomiting | • Bleeding from the Wounds,<br>• Part of intestine may be visible or protruding from the wound,<br>• Signs of shock | Severe Condition.<br>Suspect Rupture of Internal Organs | 1. Clean with available antiseptic lotion<br>2. Stop bleeding by pressure<br>3. Gently cover the wound with a sterile pad<br>4. Give T.T. 0.5ml<br>5. Manage for shock<br>6. REFER immediately to the appropriate health facility | 89 |
| V | Bleeding from circumcision | • Bleeding with or without palor or shock | Moderate condition | 1. Put pressure on side for 10 minutes<br>2. Show mother how to maintain pressure 1–2hours<br>3. If bleeding does not stop, manage the shock<br>4. Then REFER to the appropriate health facility | 89 |
| VI | Wounds with sign of shock | • More than 4cm<br>• Child is lethargic and not alert<br>Torn tendon (unable to move limb) or fracture | Severe condition<br>Suspect bleeding | 1. Apply pressure<br>2. Give TT 0.5mls immediately<br>3. Manage shock and<br>4. REFER immediately to the appropriate health facility | 89 |

> **Alignment anomalies in 2.16.1 (continued):**
> - **Rows IV, III and VI are near-duplicates.** III = chest/back wound with internal haemorrhage; IV = abdominal wound with rupture; VI = any wound with shock — all three have the same four-to-six-step action list (clean, pressure, sterile pad, TT/Td, manage shock, REFER). There is no printed rule for which of the three applies when findings overlap.
> - Row V "Bleeding from circumcision" is judged **Moderate** although its criteria include "or shock"; the same finding in rows I, III, IV and VI is Severe. Note also that row V is **repeated verbatim as 2.16.2 row V** (printed page 91) — same history, same examination, same judgement, but with a **blank action cell** there.
> - Row V's action 1 "Put pressure on **side** for 10 minutes" is garbled (probably "on the **site**"). Action 3 "manage the shock" is again unexpanded.
> - Row VI's judgement names only "Suspect **bleeding**" — a symptom, not a condition, and it repeats the shock finding already used as a criterion.
> - Row VI's criteria list "More than 4cm" **in the examination column** — a wound-size measurement promoted to a finding, and the same "4cm" boundary as row II.

### 2.16.1.5 Health Education (printed page 89)

Advise mother / caregiver on:

1. Protection from wounds
2. Personal hygiene
3. Importance of compliance with treatment
4. Nutritional Counselling
5. Environmental Sanitation
6. Importance of taking home-based records on child's next visit to the clinic or hospital

---

### 2.16.2 VARIOUS BITES (printed pages 90–91)

### 2.16.2.1 Overview

Bites may be from human, animal (dogs and snakes) and insects (mosquitoes) or stings (scorpions, bees etc). Children are prone to bites both in the home and outside the home particularly when they go out of school.

### 2.16.2.2 HISTORY (as printed)

1. How did it happen?
2. When did it happen?
3. Has it bled much?
4. Has anything been put on or in the bite?
5. Can the child move the area?
6. Has the child been immunized with triple antigen or tetanus toxoid? When?

> **Note:** this HISTORY list is a **verbatim duplicate of 2.16.1's** with "wound" swapped for "bite". It is printed separately in the source and is captured separately here so the chunk stays self-contained.

### 2.16.2.3 EXAMINATION / ACTIONS (as printed)

1. General appearance: signs of shock
   a) pale, cold or clammy
   b) Increased sweating
   c) Increased respiration and pulse rate
   d) patient agitated or restless
2. Bite:
   a) Size and site
   b) Bleeding
   c) swelling, redness or warmth around bite
3. Temperature, Pulse and Respiration: check and record
4. Haemoglobin: check and record

### 2.16.2.4 Decision table

| # | FINDING ON HISTORY | FINDINGS ON EXAMINATION | CLINICAL JUDGEMENT | ACTION | Page |
|---|---|---|---|---|---|
| I | Dog bite | • Evidence of bite<br>• Anxious<br>• Tenderness at the site of bite with or without bleeding | Severe condition:<br>Suspect rabies | 1. Wash wound with copious clean soapy water changes in the dog's condition<br>2. Give anti rabies injection (if dog found or not)<br>3. Stop anti-rabies injection after 10 days if dog is alive<br>4. AMXDOSAGE<br>5. Give tetanus toxoid 0.5ml<br>6. REFER immediately to the appropriate health facility | 90 |
| II | Snake bite. | • Wound at the site of bite<br>• Tenderness at the site of bite with or without bleeding | Severe condition<br>Suspect Venom Poisoning | 1. Keep client calm and clean the area thoroughly with copious soapy clean water<br>2. Give anti-snake venom (read and follow marker's instruction)<br>3. Give promethazine 6.5 mg stat<br>4. Refer immediately to the appropriate health facility | 90 |
| III | Scorpion sting | •Evidence of sting<br>•(Painful, Swelling,<br>•itching and may be red) | Moderate condition | Administer Plain Lignocaine Sec stat at the site.<br>Administer Adrenaline Subcutaneous stat:<br>a) 0.05ml for 1–5 months<br>b) 0.1ml for 6–11 months<br>c) 0.15ml for 1–5 years if suspecting anaphylactic reactions.<br>Provide Syr Paracetamol 125mg/5ml:<br>a) 2 months-2 year - 2.5ml 8hourly for 3days<br>b) 2-5 years - 5ml 8hourly for 3days<br>Administer syrup Ascorbic acid (Vitamin C) 100mg/5ml:<br>a) 1 month - 2 years-2.5ml 8hourly for 3days<br>b) 100mg 3 - 5 years 5ml 8 hourly for 3days<br>Review within 24 hours.<br>If no improvement, REFER immediately to the appropriate health facility | 91 |
| IV | Human bite | • Wound at the site of the bite<br>• Anxious<br>• With or without bleeding | Moderate Condition | 1. Clean wound well<br>2. AMXDOSAGE<br>3. Dress wound daily<br>4. Review after 3 days<br>5. If no improvement, REFER to the appropriate health facility | 91 |
| V | Bleeding from circumcision | • Bleeding with or without palor or shock | Moderate Condition | *(action cell blank)* | 91 |

> **Alignment anomalies in 2.16.2 (critical):**
> - **"AMXDOSAGE" is printed as an action step** in rows I and IV (dog bite and human bite) — a placeholder token where an amoxicillin dose should be. It appears twice and is the single clearest sign that this chapter was assembled from a template. **There is no amoxicillin dose anywhere in 2.16 for bites.**
> - Row I action 1 loses its verb: "Wash wound with copious clean soapy water **changes in the dog's condition**" — a fragment from a different instruction ("observe for changes in the dog's condition") has been pasted mid-sentence.
> - Row I's rabies schedule is stated only as "stop anti-rabies injection after 10 days if dog is alive" — no day-0/3/7/14 schedule, no mention of immunoglobulin, and "if dog found **or not**" makes the indication unconditional.
> - Row III (scorpion sting) is "**Moderate** condition" but prescribes **plain lignocaine infiltration, subcutaneous adrenaline, paracetamol and ascorbic acid** and carries its own anaphylaxis warning — the adrenaline doses here (0.05 / 0.1 / 0.15ml) are far smaller than 2.14 row ii's promethazine/adrenaline block and than 2.32 row VI's 0.01mg/kg. Three different adrenaline rules exist in Section Two.
> - Row III's ascorbic acid line is again scrambled ("b) **100mg** 3–5 years 5ml 8 hourly") — the same defect as 2.15 row III item 5.
> - Row II's anti-snake venom relies on "read and follow **marker's** instruction" (= manufacturer's) — an instruction to defer to the package insert, not a dose.
> - Row II's promethazine "6.5 mg stat" vs 2.14 row ii's "0.25ml IM… 6.5mg" — the same nominal dose written once as mass and once as volume; still no concentration stated.
> - **Row V is a verbatim duplicate of 2.16.1 row V** but with the **action cell completely blank**. Cross-chapter duplicate with a lost action — model as a `duplicate_of` edge to 2.16.1 row V, not as an independent rule.
> - **Rows I and II (dog bite, snake bite) are identical in structure** (Severe / wash with soapy water / specific antivenom / refer) but only the dog-bite row schedules tetanus toxoid, while the snake-bite row instead gives promethazine.
> - No row for **bee/wasp sting, mosquito bite or insect bite** is printed even though the overview names insects and bees explicitly.

### 2.16.2.5 Health Education (printed page 91)

Advise Mother/caregiver on:

1. Protection from bites/stings.
2. Personal hygiene.
3. Importance of compliance with treatment.
4. Adequate Nutrition.
5. Environmental Sanitation.
6. Importance of taking home-based records on child's next visit to the clinic or hospital.

---

### 2.16.3 SPRAINS, STRAINS AND FRACTURES (printed pages 92–93)

### 2.16.3.1 Overview

A sprain is an injury to a joint causing pain and stiffness depending on the degree of injury to the ligaments. The signs are rapid swellings, warmth and stiffness, and sometimes discoloration and limitation of function. A sprain is an injury to a muscle or tendon caused by overstretching or tearing. The signs and symptoms include pain, swelling, muscle spasms and unlimited ability to move the affected muscle. A fracture is a sudden break in the continuity of a bone causing deformity, pain, tenderness and loss of power or movement.

> **Note:** the overview's **second sentence re-defines "sprain" as what the chapter elsewhere calls a strain** — the printed text gives "sprain" twice and never defines a strain. Retain as printed; the row-level judgements (row I "Sprain", row II "Strain") are the reliable discriminators.

### 2.16.3.2 HISTORY (as printed)

1. How did the injury occur? When?
2. Was there any bleeding?
3. Where is the pain? How bad is it?
4. Can the child move/use limb? Is there limitation to movement?
5. Which movement causes greatest pain?

### 2.16.3.3 EXAMINATION / ACTIONS (as printed)

1. General appearance:
   a) Signs of shock-increased sweating, pallor, restlessness
   b) Degrees of pain
2. Limb or Joint
   a) Tenderness or swelling
   b) Warmth or redness
   c) Crepitus (crackling)
   d) Open wound
3. Temperature, Pulse and Respiration: check and record

### 2.16.3.4 Decision table

| # | FINDING ON HISTORY | FINDINGS ON EXAMINATION | CLINICAL JUDGEMENT | ACTION | Page |
|---|---|---|---|---|---|
| I | Severe pains around the joints following an injury | • Tenderness of joint and swelling<br>• Loss of function of the affected part<br>• Anxious<br>• In obvious pain<br>With or without bleeding | Moderate Condition<br>Suspect Sprain | 1. Apply Cold compress to reduce swelling and pain<br>2. Apply Ung. Methyl salicylate to the affected area PRN<br>3. Apply Crape bandage to the affected area<br>4. Give Paracetamol<br>a) 1 month – 2years – 1/4 tab (125mg) qds × 3/7<br>b) 2–5years – 1/2 tab (250mg) qds × 3/7<br>5. REVIEW IN 2 DAYS<br>6. If no improvement, REFER to the appropriate health facility | 92 |
| II | Sudden sharp pains in muscle | • Stiffness, cramps, swellings as result of violent tearing of muscles after fall or accident | Moderate Condition<br>Suspect Strain | 1. Apply cold compress<br>2. Apply Ung. Methyl salicylate to the affected area PRN<br>3. Rest the affected limb<br>4. Give Paracetamol stat<br>a) 1 month–2years – 1/4 tab (125mg) qds × 3/7<br>b) 2–5years - 1/2 tab (250mg) qds × 3/7<br>5. REVIEW IN 3 DAYS<br>6. If no improvement, REFER to the appropriate health facility | 92 |
| I (printed "i.") | Severe pains following injury, inability to move the affected part | Crackling or crepitus with loss of function<br>No open wound | Severe condition<br>Suspect Simple fracture | 1. Give Paracetamol stat<br>a) 1 month–2years 1/4 tab (125mg) qds × 3/7<br>b) 2–5years 1/2 tab (250mg) qds × 3/7<br>2. Apply splint to affected limb<br>3. Observe for signs of shock<br>4. REFER immediately to the appropriate health facility | 92 |
| IV | Open wound with inability to move the affected part | • Exposed bone<br>• Bleeding<br>• Pains | Severe condition<br>Suspect compound fracture | 1. Clean the wound with normal saline<br>2. Observe for sign of shock<br>3. Give Td 0.5ml IM immediately<br>4. AMX DOSAGE<br>5. Give paracetamol stat<br>a. 1 month – 2 years – 1/2 tab (125mg) 6 hourly for 3 days<br>b. 2–5 years – ½ tab (250mg) 6 hourly for 3 days<br>6. Immobilize, cover wound.<br>REFER immediately to the appropriate health facility | 93 |

> **Alignment anomalies in 2.16.3 (critical):**
> - **Row labels restart**: the table prints I, II, then **"i."** again for the simple fracture row, then IV. The third row is renumbered III here for readability; the printed label must be preserved in citations (the same defect as 2.12 and 2.13).
> - **The fracture rows' paracetamol doses are internally inconsistent with the sprain/strain rows.** Rows I/II give 1/4 tab (125mg) for 1 month–2 years; row III gives the same 1/4 tab; row IV gives **1/2 tab (125mg)** for the same age band — and row IV's 2–5 years dose is identical to its 1 month–2 years dose (½ tab 125mg vs ½ tab 250mg — the strength changes but the fraction does not).
> - Rows I and II print dosing frequency "**qds**" with duration "**× 3/7**" (three days, UK notation) while rows III and IV use "qds × 3/7" and "6 hourly for 3 days" — two notations for the same regimen. "stat" appears in row II item 4 **and** "qds × 3/7" in the same instruction ("Give Paracetamol stat… qds × 3/7") — contradictory.
> - **"AMX DOSAGE" appears again** (row IV item 4) — the same placeholder token as 2.16.2's "AMXDOSAGE". No amoxicillin dose is printed for compound fracture.
> - Row IV's judgement names "compound fracture" and its examination lists "Exposed bone", yet row IV's history cell says only "Open wound with inability to move the affected part" — no fracture criterion.
> - Row I's history cell ends with "With or without bleeding" printed *outside* the bullet list — as printed in rows 2.16.2 I–V and here, this phrase is a stray line belonging to the examination criteria.
> - "Crape bandage" again (for *crepe*) — the same corruption as 2.14.5.
> - The dosage "tab (125mg)" for a **sprain in a 1-month-old** is a judgement matter the source does not address; record as printed.

### 2.16.3.5 Health Education (printed page 93)

Advise Mother/caregiver on:

1. Protection from bites/stings.
2. Prevention of home accidents.
3. Personal hygiene.
4. Importance of compliance with treatment.
5. Environmental Sanitation.
6. Care of wounds and sores.
7. Nutrition and effect on healing.
8. Importance of taking home-based records on child's next visit to the clinic or hospital.

> **Note:** item 1 ("Protection from bites/stings") is a **verbatim carry-over from 2.16.2's Health Education** and is irrelevant to sprains/fractures — the third instance in 2.16 of content pasted from a neighbouring subsection.

---

## 2.17 DISORDERS AFFECTING THE HEAD

**Source:** printed page 94 (continues beyond this page).

### 2.17.1 Overview

The head contain the brain (with the organs for the sense of hearing, seeing, smelling and tasting). The bones of the head are very strong but sometimes a serious head injury may be caused by a fall or a blow to the head. Some signs of head injury is bleeding from the nose, mouth or ears, severe headache or unconsciousness. There also may be vomiting or the client may be confused. Any delay in referring a client with a head injury for proper medical attention may result in permanent injury or death.

> **Note:** the overview says "client" twice rather than "child" — this chapter reads as adapted from an adult/general standing orders text. The grammatical errors ("The head **contain**", "Some signs… **is**") are as printed.

### 2.17.2 HISTORY (as printed)

1. What is the problem?
2. Has he fallen or hit his head? When?
3. If he had an injury, has he been drowsy?
4. Has he vomited? How many times?
5. Does he have a headache?
6. Has he convulsed?
7. Is he playing and behaving normally for his age as he usually does?

### 2.17.3 EXAMINATION / ACTIONS (as printed)

1. General appearance and behaviour: dull, abnormally sleepy, or difficult to wake restless, delirious or unconscious
2. Head:
   a) Circumference, shape
   b) External injuries, sores, or rashes
   c) Swellings or depressions
3. Neck: stiffness
4. Eyes: haemorrhage, pupils size (equal or unequal), reaction to light, vision, jaundice
5. Gait: steady or unsteady
6. Temperature, Pulse and Respiration: check and record
7. Haemoglobin: check and record

### 2.17.4 Decision table

| # | FINDING ON HISTORY | FINDINGS ON EXAMINATION | CLINICAL JUDGEMENT | ACTION | Page |
|---|---|---|---|---|---|
| i | History of trauma to head, abnormally sleepy or difficult to wake, vomiting | • Pupil abnormal in size or Not reacting to light. Fracture.<br>• Bleeding from ear or nose<br>• Black Eye, | Severe condition<br>Suspect Fracture of base of the skull | 1. Maintain a clear airway.<br>2. Lie patient on the side and REFER immediately to the appropriate health facility, in that position | 94 |
| II | Trauma to Head from blow, fall or vehicular accident. Nausea and Vomiting. Loss of Memory | • Partial loss of consciousness<br>• Shallow breathing, Face may be pale, cold clammy skin.<br>• Rapid and weak pulse. | Severe Condition Suspect Concussion | 1. Maintain a clear airway.<br>2. Lie patient on the side<br>REFER immediately to the appropriate health facility, in that position | 94 |
| III | Trauma to Head, pressure from bone in a depressed fracture, from fall or vehicular | • Noisy breathing, slow and bounding pulse, Different size of pupils,<br>• Weakness or paralysis of one side of body,<br>• Poor response from patient | Severe Condition Suspect Compression | 1. Maintain a clear airway.<br>2. Lie patient on the side<br>3. REFER immediately to the appropriate health facility, in that position | 94 |
| IV | Headache with any of the following:<br>a) Vomiting<br>b) Fever<br>c) Neck stiffness | • Temperature 37.5°C or above<br>• With or without positive mRDT | Severe condition<br>Suspect Cerebral Malaria/ Meningitis | 1. If mRDT is positive, treat for uncomplicated malaria with ACT (refer to section on malaria treatment)<br>2. Give mRDT is negative, give Benzyl penicillin stat<br><br>| 0–3 months | 4 months – 2 years | 3–5 years |<br>|---|---|---|---|<br>| ½ ml | 1ml | 2ml |<br>| 50,000u | 100,000u | 200,000u |<br><br>3. REFER immediately to the appropriate health facility | 94 |

> **Alignment anomalies in 2.17 (critical):**
> - **Row IV's action 2 is ungrammatical and reverses its own logic**: "Give mRDT is negative, give Benzyl penicillin stat" — should read "**If** mRDT is negative". As printed it is ambiguous whether penicillin is given when the test is negative (the clinically intended reading) or is given alongside a positive result.
> - Row IV's penicillin table has **two dose scales stacked** exactly as in 2.15 row II: a volume row (½ ml / 1ml / 2ml) above a units row (50,000u / 100,000u / 200,000u), with the age bands only in the header. The pairing is recoverable by column but not by row.
> - **Row IV is a meningitis/cerebral-malaria row inside an injury chapter**, and its judgement offers two alternatives ("Cerebral Malaria/ Meningitis") with no discriminator printed — the mRDT result is the only stated branch. Note also that 2.4 row ii and 2.7 row I treat meningitis with **paraldehyde** and **benzyl penicillin 300mg/600mg**, whereas row IV here uses penicillin **50,000–200,000 units**. Three different penicillin regimes for the same suspected condition across Section Two (2.4, 2.7, 2.17).
> - **Rows i–III are clinically overlapping**: skull-base fracture, concussion and compression all present as head trauma with altered consciousness, and all three actions are functionally identical ("maintain airway, lie on side, REFER"). The discriminator is entirely in the examination "pupil/pulse" findings. Retrieval over "head injury" will return three near-identical actions — acceptable, but the graph should mark them as a `sibling_set`.
> - Row II's "**Partial** loss of consciousness" with a judgement of concussion conflicts with row III's compression (also reduced consciousness); no Glasgow-type grading is printed anywhere.
> - Row i prints "**Black Eye**" with a stray comma as an examination criterion for base-of-skull fracture — a lay term, and the only place in 2.17 where it appears.
> - Row IV's history cell uses a **lettered sub-list (a, b, c)** inside a Roman-numbered row; row III's history cell is a comma-spliced sentence with no list markers.
> - The action wording "**Lie patient on the side**" uses "patient", not "child", confirming the adult-text adaptation.
> - "in that position" (rows i–III) is a **modifier on the referral instruction**, not a separate step — action 2 and the REFER are one instruction.

---

### 2.17.4 Decision table (continued – printed page 95)

| # | FINDING ON HISTORY | FINDINGS ON EXAMINATION | CLINICAL JUDGEMENT | ACTION | Page |
|---|---|---|---|---|---|
| V | Bulging forehead | Bossing of forehead (swelling) | Severe Condition<br>Suspect Sickle Cell Disease | 1. REFER to the appropriate health facility for sickling test<br>2. Folic acid 1 daily × 2weeks<br>3. Conduct mRDT, if positive treat for uncomplicated malaria with ACT (refer to section on malaria treatment)<br>4. If Hb is <10mg/dl, REFER<br>5. Review in 2weeks | 95 |
| VI | Injury to head with a small external swelling | • Wound or swelling<br>• Normal behaviour<br>• No vomiting<br>• No drowsiness | Moderate condition | 1. Paracetamol stat<br>a. 2months – 2years 1/4 tab (125mg)/5mls 6hourly tds<br>b. 2years – 5years 1/2 tab (250mg)/10mls 6 hourly tds<br>2. If open wound,<br>a) Clean with saline water and dress wound b) Give T.T 0.5ml IM stat immediately<br>3. AMX-DOSAGE<br>4. If no open wound, apply cold compress on swelling<br>5. Review after 24hours<br>6. Advise mother to return with the child if condition becomes worse i.e drowsy, start vomiting showing any strange behaviour and/<br>REFER immediately | 95 |
| VII | Head larger or smaller than normal age | Head appears larger or smaller than normal age | Severe Condition | 1. If above or below normal limits, REFER<br>2. Normal Head Circumference:<br>a) 1 month (33 - 37cm average)<br>b) 6months (41- 46cm)<br>c) 12months (45 - 50cm) | 95 |

> **Alignment anomalies in 2.17 (continued – critical):**
> - **"AMX-DOSAGE" for the third time in the extract** (row VI item 3; cf. 2.16.2 "AMXDOSAGE", 2.16.3 "AMX DOSAGE"). A placeholder where an amoxicillin dose belongs, appearing in every wound/trauma subsection.
> - Row VI's paracetamol is expressed as a **tablet with a volume ("1/4 tab (125mg)/5mls")** — a solid and a liquid dose fused into one figure. The dosing frequency is likewise doubled: "6hourly tds" (six-hourly *and* three-times-daily) in both age bands.
> - Row VI's judgement has **no named condition** (only "Moderate condition"), like 2.15 row I.
> - Row VI's criteria set "Wound or swelling" makes an open wound moderate, while 2.16.1 row II judged a laceration moderate and 2.16.1 row VI a wound with >4cm severe — no printed rule reconciles them.
> - **Row VII's row has a self-referential history** ("Head larger or smaller than normal age" vs "Head appears larger or smaller than normal age") — history and examination are the same sentence.
> - Row VII has **no named condition**, is judged "Severe", and its action 2 is not a treatment at all but a **reference table of normal head circumference** for ages 1, 6 and 12 months. No condition (hydrocephalus, microcephaly) is named anywhere.
> - **Row V assigns sickle cell disease a FIFTH severity tier**: Severe (here) vs Mild/D Moderate in 2.9 row I, Moderate in 2.8 row V, Severe in 2.8 row VII, 2.9 row II, 2.14 row i, and 2.29. Its "Folic acid **1** daily × 2weeks" omits a unit (2.9 row I prints "Syrup Folic acid 5ml daily for life").
> - Row V prints "If Hb is <**10mg/dl**" — Hb is measured in g/dl; the section prints gm, gm/dl, mg/dl with the same threshold of 10.
> - Row V action 1 (REFER for sickling test) and action 4 (REFER if Hb <10) are **two referral gates in one row**, while action 5 says "Review in 2weeks" — the row simultaneously refers and follows up.

### 2.17.5 Health Education (printed page 95)

Advise Mother/caregiver on:

1. Proper care of child.
2. Prevention of head injuries.
3. Prevention of home and road accidents.
4. Importance of protection (use of car seat belt helmet etc.).]
5. Importance of taking home-based records on child's next visit to the clinic or hospital

> **Note:** item 4 ends with a stray bracket "]". The list is 5 items and includes no nutritional/hygiene counselling, unlike nearly every other chapter.

---

## 2.18 NECK DISORDERS

**Source:** printed page 96 (continues to page 97).

### 2.18.1 Overview

Neck problems include the presences of enlarged nodes and lumps around the neck. There could also be pain or stiffness of the neck. These are usually caused by infection of the ears, the mouth or on the scalp, tuberculosis, leukemia (cancer of the blood), meningitis, other childhood malignancies. There may also be an injury to the neck following a fall.

### 2.18.2 HISTORY (as printed)

1. What is the problem?
2. How long has the child had the problem?
3. Is there weight loss or loss of appetite?
4. Is there fever or sore throat?
5. Is there excessive sweating at night?
6. Is there headache? Earache?
7. Is there pain or vomiting?
8. Is the child restless or hyperactive?
9. Has the child convulsed?

### 2.18.3 EXAMINATION / ACTIONS (as printed)

1. General appearance: pale, thin, or wasted
2. Head: sores or abscess
3. Mouth:
   a). condition of teeth
   b). sores
   c). tonsils
4. Ears: discharge, red or bulging or perforated ear drum
5. Neck: stiffness, nodes, lumps, glands
6. Chest: stridor
7. Temperature, Pulse and Respiration: check and record

### 2.18.4 Decision table

| # | FINDING ON HISTORY | FINDINGS ON EXAMINATION | CLINICAL JUDGEMENT | ACTION | Page |
|---|---|---|---|---|---|
| I | Stiffness of neck with a fall and no fever | • Stiff neck with pain<br>• Normal temperature<br>• Abnormal head posture on lying down | Severe condition | 1. Restrict movement of head and neck<br>2. If in extreme pain, give paracetamol<br>a) 2months–2years: 2.5ml stat<br>2–5years 5ml stat<br>REFER immediately to the appropriate health facility | 96 |
| II | Neck pain with Fever, with vomiting, no neck injury | Stiff neck, Temp. 37.5oC or above, vomiting | Severe condition<br>Suspect Meningitis | 1. If Kernig's sign positive,<br>a. Give Benzyl penicillin injection<br>0 – 3 month &nbsp;&nbsp; 4 month – 2 years &nbsp;&nbsp; 3 – 5 years<br>1/2ml &nbsp;&nbsp; 1ml &nbsp;&nbsp; 2ml<br>50,00<br>IU &nbsp;&nbsp; 100,000IU &nbsp;&nbsp; 200,000IU<br>2. REFER immediately to the appropriate health facility. | 96 |
| III | Neck pain without Fever | Lump and Nodes present<br>No tenderness<br>Deformities<br>Swelling and Masses | Moderate condition | 1. Give tab paracetamol<br>a) >2months – 2years 1/4 tab or 125mg qds × 3 days<br>b) >2years – 5years 1/2 tab or 250mg qds × 3 days<br>2. REFER immediately to the appropriate health facility | 96 |
| IV | Neck pain with Fever | • Tender lumps or nodes<br>• Temp 37. 5DC or above | Moderate condition | 1. Conduct mRDT for malaria, if positive treat for uncomplicated malaria with ACT (refer to section on malaria treatment)<br>2. Review in 2days<br>3. If no improvement, REFER | 96 |
| V | Swelling of both sides of neck (cheeks) | • Enlarged salivary gland behind the jaw under the chin.<br>• Testes may or may not be involved (swollen and/or painful) | Mild condition<br>Suspect mumps | 1. Give Syr 120mg/5ml Paracetamol<br>a) 2month-2years :2.5ml 8hourly for 3days<br>b) 2-5years: 5ml 8hourly for 3days<br>2. Encourage fluids, Saline mouth wash,<br>Explain finding to mother. If male, advise rest and continuous observation of testes<br>3. Review in 3 days<br>4. If no improvement REFER to the appropriate | 97 |

> **Alignment anomalies in 2.18 (critical):**
> - **Row III is judged "Moderate condition" but refers immediately** with no treatment trial — the same severity/action contradiction as 2.8 rows V/VI. There is no named condition in row III's judgement cell at all.
> - Row III's paracetamol is expressed twice per age band ("1/4 tab **or** 125mg") — tablet and milligram as alternatives for one dose.
> - Row II's penicillin table is broken in the units row: "**50,00 / IU**" — the 0-3 months dose is printed as 50,00 IU split over two lines (should be 50,000IU to keep the ½–1–2ml / 50k–100k–200k doubling pattern of 2.15 row II and 2.17 row IV). **Three chapters print the same benzyl penicillin table, each with a different corruption.**
> - Row II's treatment is **conditional on a positive Kernig's sign** (an examination sign not listed in 2.18.3's examination box), yet referral is unconditional. A child with neck stiffness + fever + vomiting but negative Kernig's gets no antibiotic before referral.
> - Row IV prints "Temp **37. 5DC** or above" — a corrupted "37.5°C" with an internal space and a "D" for "°". Row II prints it correctly as "37.5oC".
> - **Rows II and IV are the same presentation split by temperature/meningism**: neck pain + fever → Severe (meningitis) in row II, Moderate (malaria screen) in row IV. The only printed discriminators are vomiting/stiff neck (II) vs tender nodes (IV).
> - Row I has **no named condition** and its action 2 doses paracetamol only "if in extreme pain"; the dose list covers 2 months–5 years with no under-2-month band.
> - Row V action 2 mixes three instructions in one numbered step (fluids, mouth wash, explain to mother) and then adds the male-specific testicular observation — the **only testis-related instruction** in Section Two.
> - Row V's "Syr 120mg/5ml Paracetamol" omits the word "Paracetamol" before the strength (it reads "Give Syr 120mg/5ml Paracetamol" — acceptable, but the earlier rows print "Syr Paracetamol (120mg/5ml)").
> - Row V's action 4 truncates: "REFER to the **appropriate**" — the word "health facility" is missing.

### 2.18.5 Health Education (printed page 97)

Advise Mother/caregiver on:

1. Prevention of neck injuries.
2. Complications of mumps in males.
3. Oral hygiene.
4. Importance of taking home-based records on child's next visit to the clinic or hospital.

---

## 2.19 EYE DISORDERS

**Source:** printed page 98 (single page).

### 2.19.1 Overview

Eye disorders are disease conditions affecting the child's eye and are commonly caused by bacteria or viruses, injury or foreign body or lack of enough vitamin A in foods. If these conditions are not prevented or treated early, they may cause blindness. It is therefore important to prevent or eye infections.

> **Note:** the final clause is ungrammatical as printed ("to prevent or eye infections" — probably "prevent or treat eye infections").

### 2.19.2 HISTORY (as printed)

1. What is the matter with the child's eye?
2. Do you think the child sees?
3. How long has the child had the problem?
4. Has the child had it before?
5. Did the problem come suddenly or gradually?
6. Is there a lot of pain in the eye?
7. Does the child rub the eye frequently?
8. Did anything enter the eye?
9. Has any medication been applied to the eye? If so, what?
10. Does anyone else in the family have this problem?
11. Is the child receiving treatment for any other disease?
12. Does the child take palm oil, carrots, fresh mangoes, pawpaw, and tomatoes?

### 2.19.3 EXAMINATION / ACTIONS (as printed)

1. General appearance: in pains, ill
2. Skin: rashes, scratch marks
3. Eyes: a) Redness. b) Tearing
   c) Swelling around the eyes d) Pus or other discharge
   e) Pupils: Reaction to light, white pupils f) Protruding eye balls
   g) Squint
   h) White foamy substance at corner of eyes/cloudy or white cornea
   i) Vision: check if child can follow a bright object, or reach out to receive an object from you without assistance
4. Nose: discharge
5. Temperature, Pulse and Respiration: Measure and record

### 2.19.4 Decision table

| # | FINDING ON HISTORY | FINDINGS ON EXAMINATION | CLINICAL JUDGEMENT | ACTION | Page |
|---|---|---|---|---|---|
| I | Injury to eyeball with sharp object | Injured white part of eye (s) | Severe condition Suspect Trauma to eye | 1. Apply Chloramphenicol eye drops<br>2. Apply eye pad.<br>3. REFER immediately to the appropriate health facility. | 98 |
| II | Injury to eyeball as a result of burns, hot water or chemicals | Painful watery eyes (chemical burns to the eye) | Severe condition<br>Suspect conjunctivitis/ keratitis | 1. Irrigate the eyes immediately with clean water<br>2. Apply chloramphenicol eye ointment<br>3. Refer immediately to the appropriate health facility | 98 |

> **Alignment anomalies in 2.19 (critical — chapter-level):**
> - **The chapter has only TWO decision rows, and both are eye *injuries*.** The overview promises bacterial/viral infection, foreign body and **vitamin A deficiency**, and the history (item 8 "did anything enter the eye", item 12 dietary vitamin A) and examination box (white foamy spots = Bitot's spots, cloudy cornea) are built to detect them — but **no row for conjunctivitis, foreign body, vitamin A deficiency/xerophthalmia, squint, or cataract** is printed. Those presentations have no action in this chapter.
> - Row II's judgement pairs "**conjunctivitis/keratitis**" with a *history of chemical burn*; conjunctivitis is not caused by a chemical burn. The judgement is a mis-assignment; the correct reading of this row is "chemical burn of the eye".
> - Row I applies **chloramphenicol eye drops** and row II **chloramphenicol eye ointment** for the same class of injury — drop vs ointment is not explained.
> - Both rows are Severe and both end in immediate REFER; there is no mild/moderate eye row at all.
> - Cross-chapter note: 2.12 (measles) instructs chloramphenicol ointment for corneal clouding or pus from the eyes — the only *other* eye treatment in Section Two, and it lives in the measles chapter rather than here. See §2.12 row I action 3 and row II action 3.

### 2.19.5 Health Education (printed page 98)

Advise Mother/caregiver on:

1. Personal, food, and environmental hygiene are essential to prevent infections and maintain overall health.
2. Eye injuries can be prevented by taking precautions such as wearing protective eyewear during activities that pose a risk.
3. Adequate nutrition, especially foods rich in Vitamin A, is important for maintaining eye health.
4. Regular eye check-ups are recommended to detect any issues early and prevent further complications.
5. It is crucial to keep home-based records of the child's health and upcoming clinic or hospital visits.

> **Note:** 2.19's Health Education is written in **full sentences** rather than the terse imperative style used by every other chapter in Section Two — a stylistic discontinuity indicating a different drafting source.

---

## 2.20 EAR, NOSE AND THROAT DISORDERS

**Source:** printed page 99 (continues to page 100).

> **⚠ Duplicate chapter.** Page 99 begins a chapter with three green sub-headings — "**Ear Problem**", "**Nose Disorders**", "**Throat Disorders**" — but **no chapter number or chapter title is printed** on the page. A **second, numbered copy of the same chapter** ("**2.20. EAR, NOSE AND THROAT DISORDER**") begins on printed page 103 with rewritten overview, a 10-item history (vs 12 here) and a reordered examination box. The material on pages 99–102 is the unnumbered, longer-draft version; it is retained in full because its decision rows (IV, V, XIII, XIV on page 101) **do not appear** in the numbered version. See `_frag_2.20b.md`.

### 2.20.1 Overview (as printed, under three sub-headings)

**Ear Problem**
Middle ear infections are common causes of ear problems, presenting with symptoms like ear pain, redness, or dullness of the eardrum, sometimes leading to perforation and pus drainage.
Examination of the bone behind the ear is important, as tenderness may indicate mastoiditis, a serious complication.
Deafness can be a major complication, which can be tested by observing the child's response to sounds

**Nose Disorders**
The nose serves for breathing and the sense of smell. Diseases or injuries in the throat or sinuses can affect the nose, causing watery discharge, mucous, blood, or pus.
Nose injuries can also affect the throat, and the presence of discharge from only one side of the nose may indicate a foreign object.

**Throat Disorders**
A red throat may indicate infection, often accompanied by nasal congestion and middle ear infections in young children.
Enlarged tonsils during childhood are normal, but treatment is necessary only if they cause difficulty in breathing or inflammation.

### 2.20.2 HISTORY (as printed — one combined list for all three sub-areas)

1. What is wrong with the child?
2. Does the child have hearing problems?
3. Is there any discharge form the ear?
4. Has the child had any ear surgery?
5. Is there any family history of deafness?
6. Does the child have runny nose?
7. Is there any bleeding from the nose? If yes, for how long?
8. Has the child had it before?
9. Is the child able to swallow food or fluids?
10. Has the child received any injection or medication recently? If yes, what is the name? Ototoxic drug (antibiotics (e.g. gentamicin), diuretics, cytotoxic).
11. Has the child been exposed to loud noises recently? Exposure to noise (e.g. pneumatic drill or shooting)?
12. What treatment have you given to the child for this condition?

> **Note:** item 10 is a **drug-history screen for ototoxicity** — the only such screen in Section Two — and it is buried inside a general ENT list rather than attached to any decision row.

### 2.20.3 EXAMINATION / ACTIONS (as printed — three separate blocks)

**Ear**
1. Head: tenderness over bone behind the ear (mastoid)
2. Ear: a) Condition of canal. b) Pus or blood, perforate drum c) Foreign body d) Red or bulging drum
3. Test for hearing: clap
4. Neck: stiffness

**Nose**
1. General appearance: well, ill-looking, pale
2. Nose: watery discharge, mucus, blood, pus, any visible swelling deformity, or foreign body
3. Throat: pus or redness

**Throat**
1. General appearance: distressed, pale
2. Head: tenderness over bone behind the ear (mastoid)
3. Throat: pus or redness, enlargement of tonsils
4. Throat: General appearance: distressed, pale
5. Neck: nodes, swellings
6. Ear: discharge, redness or bulging drum
7. Temperature, Pulse and respiration: check and record

> **Note:** the **Throat** block duplicates its own item 1 as item 4 and imports "Head: tenderness over bone behind the ear (mastoid)" from the Ear block as item 2 — the three examination blocks were assembled by copy-paste and overlap.

### 2.20.4 Decision table

| # | FINDING ON HISTORY | FINDINGS ON EXAMINATION | CLINICAL JUDGEMENT | ACTION | Page |
|---|---|---|---|---|---|
| I | Ear pain with history of foreign body with bleeding or neck stiffness | Progressive inflammatory swelling over the Mastoid region Tender, swelling | Severe condition Suspect Mastoiditis | 1. Give Susp. Amoxicillin 125mg/5ml<br>a) 2months – 12months 2.5ml 8hourly for 5days<br>b) 12months – 5years : 5ml 8hourly for 5days | 100 |
| II | Ear pain with Discharge | • Pus is seen draining from the ear and discharge is reported for less than 14 days<br>• Tenderness behind the ear/on touching the ear | Severe Condition<br>Suspect Acute Ear Infection | 1. Give Susp. Amoxicillin 125mg/5ml<br>a) 2months – 12months 2.5ml 8hourly for 5days<br>b) 12months – 5years : 5ml 8hourly for 5days<br>2. Give first dose of Paracetamol 120mg/5ml<br>a. 2months – 3years: 2.5ml 8hourly for 3days<br>b) 3–5years: 5ml 8hourly for 3days<br>REFER urgently to appropriate facility, if no improvement | 100 |
| III | Ear pain with discharge for more than 14 days with or without fever | • Pus is seen draining from the ear and discharge is reported for 14 days or more.<br>Ear pain; Temp > 37.5oC | Severe condition<br>Suspect Chronic ear infection | 1. Susp. Amoxicillin 125mg/5ml<br>a. 2mths-12mths: 2.5ml 8hourly for 5days<br>b. 12mth-5 yrs: 5ml 8hourly for 5days<br>2. Syrup Paracetamol( (120mg/5ml)<br>a. 2mths - 2yrs: 2.5ml 8hourly for 3days<br>b. 2-5 years: 5ml 8hourly for 3days<br>3. Conduct mRDT and if positive, treat for uncomplicated malaria with ACT (refer to section on Malaria)<br>4. Teach mother to wick ear at least 3 times daily until the ear is dry and discourage plugging the ear or using ear drops<br>5. Review in 3 days<br>6. If no improvement, REFER to the appropriate health facility | 100 |

> **Alignment anomalies in 2.20 (critical):**
> - **Row I has NO referral step.** The other two rows and every other "Severe condition" row in Section Two end in REFER, but mastoiditis — described in the chapter's own overview as "a serious complication" — is judged Severe and given two oral-antibiotic age bands and nothing else. **This is a probable omission in the source; confirm with the human regulator.**
> - **Nothing in 2.20 treats the nose or the throat**, despite the chapter title and the three examination blocks. All three rows are ear rows. Epistaxis, nasal foreign body, tonsillitis and pharyngitis have history items (7, 8, 9) and examination findings but **no action** anywhere in the chapter. Compare 2.5 row VII, which routes throat complaints to "THROAT" — a section that, in this extract, does not exist.
> - **Rows II and III are split purely by duration**: discharge <14 days (acute) vs ≥14 days (chronic). Both are "Severe condition", both give the same amoxicillin regimen for 5 days, and both give 8-hourly paracetamol for 3 days. The chronic row adds an mRDT and ear-wicking teaching. A 5-day antibiotic course for a ≥14-day chronic discharge is not distinguished from the acute course.
> - Row II's paracetamol age band is "2months – **3years**" while row III's is "2mths – **2yrs**" — the same drug with different band boundaries in adjacent rows.
> - Row II's referral is **conditional** ("REFER urgently… if no improvement") even though the row is classed Severe; rows I–III of 2.20 are the only Severe rows in the extract where referral is not immediate.
> - Row III prints "Syrup Paracetamol( (120mg/5ml)" — an unclosed double bracket.
> - Row III's action 4 ("**wick** ear… discourage plugging the ear or using ear drops") contradicts 2.19 rows I–II, which apply chloramphenicol drops/ointment to an injured eye — different organ, but note the chapter's general prohibition on ear drops has no counterpart for eyes.
> - Row I's examination cell repeats "Tender, swelling" without bullet formatting, unlike rows II/III.

### 2.20.5 Health Education

> **Not printed on page 100** (which ends at row III). No Health Education block appears for this chapter in the supplied pages 99–100; if one exists it falls on page 101, which begins the next numbered chapter.

---

## 2.20 EAR, NOSE AND THROAT DISORDERS — first version (continued)

> **Correction to the preceding fragment:** the chapter opening on page 99 is **not** a chapter that lacks a number because of a printing gap — a **second, numbered copy of the same chapter** begins on page 103 as "**2.20. EAR, NOSE AND THROAT DISORDER**". The pages 99–102 material is an unnumbered earlier draft of the same chapter bearing a different (longer) decision table. Both versions are recorded; neither supersedes the other in the source.

> **Note on row numbering:** the page-100 table ends at row **III**; the page-101 continuation begins at row **IV**, then **V**, then jumps to **XIII**, then **XIV**. Rows **VI–XII do not exist** anywhere in the extract. Either a page is missing from the supplied set, or the draft's rows were renumbered when the chapter was rewritten as 2.20 on page 103. **Confirm with the human regulator.**

### 2.20.4 Decision table (first version, continued – printed page 101)

| # | FINDING ON HISTORY | FINDINGS ON EXAMINATION | CLINICAL JUDGEMENT | ACTION | Page |
|---|---|---|---|---|---|
| IV | Swollen Wound in ear | • Boil seen<br>• Tenderness<br>Temp > 37.50C | Moderate condition<br>Suspect Boil | 1. Susp. Amoxicillin 125mg/5ml<br>a. 2mths–12mths: 2.5ml 8hourly for 5days<br>b. 12mth–5 yrs: 5ml 8hourly for 5days<br>2. Syrup Paracetamol (120mg/5ml)<br>a. 2mths – 2yrs: 2.5ml 8hourly for 3days<br>b. 2–5 years: 5ml 8hourly for 3days<br>3. Review in 3 days<br>4. If no improvement REFER to the appropriate health facility | 101 |
| V | Difficulty in Swallowing | • Grey and dirty membrane on tonsil<br>Temp > 37.5°C | Severe condition<br>Suspect diphtheria | 1. GIVE IM Paracetamol (300mg/2ml)<br>a. 2months – 2 years 0.5ml (75mg)<br>b. 2 years – 5 years 1ml (150mg)<br>2. REFER immediately to the appropriate health facility | 101 |
| XIII | Boil in the nose with or without fever | • Boil can be seen<br>• Temp less than or greater than 37.50C | Mild Condition<br>Suspect Boil | 1. Susp. Amoxicillin 125mg/5ml<br>a. 2mths–12mths: 2.5ml 8hourly for 5days<br>b. 12mth–5 yrs: 5ml 8hourly for 5days<br>2. Syrup Paracetamol (120mg/5ml)<br>a. 2mths – 2yrs: 2.5ml 8hourly for 3days<br>b. 2–5 years: 5ml 8hourly for 3days<br>3. Give Syrup Ascorbic acid (Vitamin C) 100mg/5ml<br>a. 2mths – 2yrs: 2.5ml 8hourly for 2weeks<br>b. 2–5 years: 5ml 8hourly for 2weeks<br>4. Warm Compress<br>5. Review in 3 days<br>d) If no improvement, REFER | 101 |
| XIV | Ear pain with discharge for more than 14 days with or without fever | • Pus is seen draining from the ear<br>• Dull ear drum<br>• Warm to touch (Temp=37.5°C) | Mild condition | REFER immediately to the appropriate health facility | 101 |

> **Alignment anomalies in 2.20, first version (critical):**
> - **Row XIV is a severity inversion.** Its history is *verbatim* row III's ("Ear pain with discharge for more than 14 days with or without fever"), row III calls it "Severe condition — Suspect Chronic ear infection", row XIV calls the same presentation "**Mild condition**" — and then refers immediately, with no treatment. The same patient presentation therefore receives (a) a 5-day amoxicillin course, or (b) immediate referral with nothing, depending on which row is retrieved.
> - **Row V (diphtheria) has no diphtheria treatment.** A "grey and dirty membrane on tonsil" with fever is judged Severe/Suspect diphtheria, and the sole action is IM paracetamol followed by referral — no diphtheria antitoxin, no erythromycin/penicillin, no notification, no contact tracing instruction. This is the most clinically significant gap in 2.20.
> - Row V's paracetamol is the **injectable** formulation (300mg/2ml) in a chapter that otherwise uses syrup — and no oral option is offered, though a child able to swallow is the stated presentation.
> - **Rows IV and XIII are the same condition (boil) judged differently** — "Moderate" for an ear boil, "Mild" for a nose boil — with the identical amoxicillin + paracetamol regimen. Row XIII adds ascorbic acid and warm compress.
> - Row XIII's examination criterion "Temp less than or greater than 37.50C" is a **tautology** — it admits any temperature. As printed, every nasal boil qualifies.
> - Row XIII's action list ends "d) If no improvement, REFER" — a **stray lettered marker** ("d") on an Arabic-numbered item, inherited from a sub-list.
> - Row XIV's judgement has **no condition named** and its action is a single referral with no bridging treatment.
> - Every row in this version uses the "8hourly for Ndays" notation; none uses "tds".
> - "37.50C" is printed without the degree symbol in rows IV and XIII (with "°" in row V) — the same corruption as 2.18 row IV's "37. 5DC".

### 2.20.5 Health Education (first version – printed page 102)

Advise Mother/caregiver on:

1. Management of throat problems (gargle and discouragement of uvulecotomy)
2. Prevention of exposure to air pollutants (fumes, dust, and pollen)
3. Personal hygiene
4. Discourage home removal of foreign body
5. Adequate nutrition
6. General childcare
7. Importance of taking home-based records on child's next visit to the clinic or hospital.

> **Note:** "**uvulecotomy**" is printed for *uvulectomy* — this item is the only reference in Section Two to traditional uvulectomy, and it appears as health education only (no decision row anywhere addresses its complications).

---

## 2.20 EAR, NOSE AND THROAT DISORDER — second version (printed page 103 onward)

**Source:** printed page 103. Same chapter, **numbered this time**, with shorter overview text and a restructured combined HISTORY/EXAMINATION box.

### 2.20.1 Overview (second version, as printed)

**Ear Problem**
Ear problems are diseases affecting the ear and are commonly caused by middle ear infection; usually with pain in the ear, dullness or redness of the ear drum sometimes with perforation and drainage of pus or fluid. It is important to examine the bone behind the ear, because if this is tender to touch, it may mean that the child has mastoiditis. This is a danger sign. The other major complication is deafness which can be tested by clapping your hands behind the child to see if he will turn and look.

**Nose Disorders**
The nose is the organ for breathing and for the sense of smell. Disease or injury in the throat or sinuses can affect the nose. This could bring about watery discharge, mucous blood or pus from the nose. Also, injury to the nose can affect the throat. The health worker should think of a foreign object if there is discharge from only one side of the nose.

**Throat Disorders**
A red throat may be caused by infection. It may be combined with nasal congestion and middle ear infection especially in young children. The tonsils normally enlarge during childhood, but unless they show sign of difficult breathing or inflammation, no treatment is needed.

### 2.20.2 HISTORY (second version, as printed)

1. What is wrong with the child?
2. Does the child have hearing problems?
3. Is there any discharge from the ear?
4. Has the child had any ear surgery?/?
5. Is there any bleeding from the nose? If yes, for how long?
6. Has the child had it before?
7. Is the child able to swallow food or fluids?
8. Has the child received any injection or 9 medication recently? If yes, what is the name? Ototoxic drugs (antibiotics (e.g. gentamicin), diuretics, cytotoxic).
9. Has the child been exposed to loud noises recently? Exposure to noise (e.g. pneumatic drill or shooting)
10. What treatment have you given to the child for this condition?

> **Differences from the first version's history:** the first version has 12 items (including "Is there any family history of deafness?"), the second has 10. Item 8 in the second version prints "any injection or **9** medication" — the item number "9" has been pasted into the sentence body, and item 10 prints "1\ What treatment" with a stray marker where "10" should be.

### 2.20.3 EXAMINATION / ACTIONS (second version, as printed)

**Nose**
1. General appearance: well, ill-looking, pale
2. Nose: watery discharge, mucus, blood, pus, any visible swelling, deformity, or foreign body.
3. Throat: pus or redness

**Ear**
1. Head: tenderness over bone behind the ear (mastoid)
2. Ear: a) Condition of canal. b) Pus or blood, perforated drum c) Foreign body d) Red or bulging drum.
3. Test for hearing: clap
4. Neck: stiffness

**Throat**
1. General appearance: distressed, pale
2. Head: tenderness over bone behind the ear (mastoid)
3. Throat: pus or redness, enlargement of tonsils
4. Throat: General appearance: distressed, pale
5. Neck: nodes, swellings
6. Ear: discharge, redness or bulging drum
7. Temperature, Pulse and Respiration: check and record.

**Ordering note:** the second version prints the blocks **Nose → Ear → Throat**; the first version prints **Ear → Nose → Throat**. The Throat block still duplicates its own item 1 as item 4 in both versions.

### 2.20.4 Decision table (second version)

> **Not on page 103.** The second version's page 103 ends at the HISTORY/EXAMINATION box. Its decision table and Health Education are printed on the pages that follow and are captured in the next fragment.

---

### 2.20.4 Decision table (second version – printed pages 104–106)

| # | FINDING ON HISTORY | FINDINGS ON EXAMINATION | CLINICAL JUDGEMENT | ACTION | Page |
|---|---|---|---|---|---|
| I | Ear pain with history of foreign body with bleeding or neck stiffness | • Progressive inflammatory swelling over the Mastoid region<br>• Tender, swelling behind the ear.<br>May or may not be fluctuant | Severe condition Suspect Mastoiditis | 1. Susp. Amoxicillin 125mg/5ml<br>a. 2mths–12mths: 2.5ml 8hourly for 5 days<br>b. 12mth–5 yrs: 5ml 8hourly for 5days<br>2. Syrup Paracetamol (120mg/5ml)<br>a. 2mths – 2yrs: 2.5ml 8hourly for 3days<br>b. 2–5 years: 5ml 8hourly for 3days<br>**REFER immediately to the appropriate health facility** | 104 |
| II | Ear pain with Discharge | • Pus is seen draining from the ear and discharge is reported for less than 14 days<br>• Tenderness behind the ear/on touching the ear | Severe condition<br>Suspect Acute Ear Infection | 1. Susp. Amoxicillin 125mg/5ml<br>a. 2mths–12mths: 2.5ml 8hourly for 5 days<br>b. 12mth–5 yrs: 5ml 8hourly for 5days<br>2. Syrup Paracetamol (120mg/5ml)<br>a. 2mths – 2yrs: 2.5ml 8hourly for 3days<br>b. 2–5 years: 5ml 8hourly for 3days<br>REFER urgently to the appropriate health facility if no improvement | 104 |
| III | Ear pain with discharge for more than 14 days with or without fever | • Pus is seen draining from the ear and discharge is reported for 14 days or more.<br>Ear pain; Temp > 37.50C | Severe condition<br>Suspect Chronic ear infection | 1. Susp. Amoxicillin 125mg/5ml<br>a. 2mths–12mths: 2.5ml 8hourly for 5 days<br>b. 12mth–5 yrs: 5ml 8hourly for 5days<br>2. Syrup Paracetamol (120mg/5ml)<br>a. 2mths – 2yrs: 2.5ml 8hourly for 3days<br>b. 2–5 years: 5ml 8hourly for 3days<br>3. Conduct mRDT and if positive, treat for uncomplicated malaria with ACT (refer to section on Malaria)<br>4. Teach mother to wick ear at least 3 times daily until the ear is dry and discourage… *(sentence truncated in source)* | 104 |
| IV | Swollen Wound in ear | • Boil seen<br>• Tenderness<br>• Temp > 37.50C | Moderate condition<br>Suspect Boil | 1. Susp. Amoxicillin 125mg/5ml<br>a. 2mths–12mths: 2.5ml 8hourly for 5days<br>b. 12mth–5 yrs: 5ml 8hourly for 5days<br>2. Syrup Paracetamol (120mg/5ml)<br>a. 2mths – 2yrs: 2.5ml 8hourly for 3days<br>b. 2–5 years: 5ml 8hourly for 3days<br>3. Review in 3 days<br>4. If no improvement REFER to the appropriate health facility | 105 |
| V | Difficulty in Swallowing | • Grey and dirty membrane on tonsil<br>Temp. > 37.50C | Severe condition<br>Suspect diphtheria | 1. Give I/M Paracetamol (300mg/2ml)<br>a. 2months – 2 years 0.5ml (75mg)<br>b. 2 years – 5 years 1ml (150mg)<br>REFER immediately to the appropriate health facility | 105 |
| VI | Pain in the throat, Inability to swallow | • Enlarged red tonsils with pussy exudate with or without tender lymph nodes in the neck | Moderate condition Suspect tonsillitis | 1. Wash mouth with Salt water<br>2. Give I/M Amoxicillin stat<br>a. 2months – 12months 125mg<br>b. 12months – 5years 250mg<br>3. Give I/M Paracetamol (300mg/2ml)<br>a. 2months – 2 years 0.5ml (75mg)<br>b. 2years – 5 yr 1ml (150mg)<br>4. REFER immediately to the appropriate health facility | 105 |
| VII | Pain in the throat, Fever, Inability to swallow or refuse to feed | • Sore throat with or without redness<br>• Tonsils not inflamed and no pus<br>Temp. > 37.50C | Mild condition Suspect Pharyngitis | 1. Give I/M Amoxicillin stat<br>a. 2months – 12months 125mg<br>b. 12months – 5years 250mg<br>c. Continue with Susp. Amoxicillin 125mg/5ml<br>a. 2mths–12mths: 2.5ml 8hourly for 5 days<br>b. 12mth–5 yrs: 5ml 8hourly for 5days<br>2. Give I/M Paracetamol (300mg/2ml)<br>a. 2months – 2 years 0.5ml (75mg)<br>b. 2years – 5 yr 1ml (150mg)<br>3. Continue with Syr. Paracetamol 120mg/5ml<br>a. 2mths – 2yrs: 2.5ml 8hourly for 3days<br>b. 2–5 years: 5ml 8hourly for 3days<br>4. Syr. Ascorbic acid (100mg/5ml) 5ml 8hrly for 7 days<br>Encourage fluid intake<br>7. Review in 3 days. If no improvement, REFER to the appropriate health facility | 105 |
| VIII | Pain on either side of the nose with headache with or without fever | • Pus from nose<br>• tenderness<br>• Smelly, purulent discharge<br>Temp. > 37.5°C | Moderate condition<br>Suspect acute sinusitis | 1. Susp. Amoxicillin 125mg/5ml<br>a. 2mths–12mths: 2.5ml 8hourly for 5 days<br>b. 12mth–5 yrs: 5ml 8hourly for 5days<br><br>1. Syr. Paracetamol 120mg/5ml<br>a. 2mths – 2yrs: 2.5ml 8hourly for 3days<br>b. 2–5 years: 5ml 8hourly for 3days<br>2. Syr. Chlorpheniramine (2mg/5ml) 2.5ml at night for 3 days<br>3. *(blank)*<br>4. Ascorbic acid (Vitamin C) tab 50mg daily in divided doses × 7 days<br>5. Review in 3 days.<br>If no improvement, REFER to the appropriate health facility | 106 |
| IX | Bleeding from Nose | • Blood from the nose<br>• Anxious | Moderate condition Suspect Epistaxis | 1. Teach mother to pinch side of the nose for 15 minutes<br>2. Apply Cold Compress to nose for 30 minutes<br>3. Re-examine<br>4. If no improvement, REFER to the appropriate health facility.<br>If condition has happened before, REFER immediately to the appropriate health facility | 106 |
| X | Foreign object or Polyp in the nose | Foreign object seen with or without nasal discharge | Moderate condition | 1. Try to remove foreign body with blunt forceps<br>If not removable, or if it's a polyp, REFER immediately to the appropriate health facility | 106 |
| XI | Stuffy nose, with or without Fever, Sneezing with or without watery eyes | • Watery eye<br>• Catarrh<br>Temp. > 37.5°C | Moderate condition<br>Suspect Common cold or allergy | 1. Syr. Promethazine 0.15ml stat then… *(truncated in source)*<br>2. Syr. Chlorpheniramine (2mg/5ml) 2.5ml at night for 3 days<br>3. Give Syrup Ascorbic acid (Vitamin C) 100mg/5ml<br>a. 2mths – 2yrs: 2.5ml 8hourly for 2weeks<br>b. 2–5 years: 5ml 8hourly for 2weeks<br>4. Review in 3 days<br>If no improvement, REFER to the appropriate health facility | 106 |

> **Alignment anomalies in 2.20, second version (critical):**
> - **The second version repairs the missing referral in row I.** Row I (mastoiditis) now ends "REFER immediately to the appropriate health facility" — the first version's row I had no referral step at all. This is the clearest evidence that page 103 onwards is a **corrected revision** of pages 99–102, not a duplicate.
> - row III's action 4 is **truncated mid-sentence** ("…until the ear is dry and discourage") — the source's own text stops there, losing the rest of the instruction (which the first version completed as "discourage plugging the ear or using ear drops") and losing the "Review in 3 days / REFER if no improvement" steps that the first version had.
> - **Diphtheria (row V) still has no antitoxin or antibiotic** in the second version — the defect carried over unchanged.
> - **Rows VI (tonsillitis) and VII (pharyngitis) both use a loading dose of IM amoxicillin followed by oral continuation**, but only row VII prints the continuation (item 1c) — row VI sends the child away after a single IM dose plus referral. Neither row's IM dose is expressed in mg/kg.
> - Row VII's numbering is broken: item 1 contains a nested lettered list that re-uses "a." and "b.", the sub-list ends with "c." as if it were a sibling of a/b, then item 2 restarts; item 4 (ascorbic acid) is followed directly by "7. Review" — **items 5 and 6 are missing**.
> - Row VIII's numbering restarts at "1." for the paracetamol (after item 1 amoxicillin), then runs 2, **3 blank**, 4, 5. The ascorbic acid dose here is a **50mg tablet**, whereas rows VII and XI give a 100mg/5ml syrup — three different vitamin C regimens in one chapter, plus a fourth in 2.15/2.16.2.
> - Row VIII's examination cell prints "•Pus from nose •tenderness **i.**Smelly, purulent discharge" — a stray Roman "i." inside a bulleted list.
> - **Row IX (epistaxis) sets a conditional referral on history**: "If condition has happened before, REFER immediately" — the only recurrence-based referral gate in the section besides 2.6 row IX.
> - Row X's judgement has **no named condition**; the action is a procedure (remove with blunt forceps) with an immediate escalation if not removable or if polyp.
> - Row XI's promethazine is given as "0.15ml stat then…" — **no units, no interval, truncated**. Compare 2.14 row ii ("0.25ml IM stat 6.5mg") and 2.16.2 row II ("promethazine 6.5 mg stat"). Three different promethazine assertions across Section Two.
> - **Rows IV–XI of the second version have no severity escalation beyond Moderate except rows I–III and V.** Rows VI, VII, VIII, IX, X and XI are all Moderate or Mild, so most ENT work in the revised chapter is clinic-managed.
> - Row II retains the conditional "REFER urgently… if no improvement" while row III has lost its referral entirely (truncation) — the acute/chronic pair diverges.

---

### 2.20.4 Decision table (second version, continued – printed pages 107–108)

| # | FINDING ON HISTORY | FINDINGS ON EXAMINATION | CLINICAL JUDGEMENT | ACTION | Page |
|---|---|---|---|---|---|
| XII | Stuffy nose or catarrh with or without fever. Sneezing with or without watery eyes, Lack of appetite, Difficulty in breathing | • Running nose and watery eyes<br>Temp. > 37.50C | Mild condition<br>Suspect Upper Respiratory Tract Infection | 1. Syrup Paracetamol (120mg/5ml)<br>a. 2mths – 2yrs: 2.5ml 8hourly for 3days<br>b. 2–5 years: 5ml 8hourly for 3days<br>2. Give Syrup Ascorbic acid (Vitamin C) 100mg/5ml<br>a. 2mths – 2yrs: 2.5ml 8hourly for 2weeks<br>b. 2–5 years: 5ml 8hourly for 2weeks<br>3. Conduct mRDT test. If positive refer to section on malaria treatment. Continue feeding/breastfeeding<br>4. Clear the nose if it interferes with breathing<br>5. Encourage extra fluids<br>a. Keep the child warm<br>6. Watch-out for danger signs (fast or difficult breathing, inability to suck or drink, or child becomes more ill) | 107 |
| XIII | Boil in the nose with or without fever | • Boil can be seen<br>• Temp less than or greater than 37.50C | Mild Condition<br>Suspect Boil | 1. Susp. Amoxicillin 125mg/5ml<br>a. 2mths–12mths: 2.5ml 8hourly for 5 days<br>b. 12mth–5 yrs: 5ml 8hourly for 5days<br>2. Syrup Paracetamol (120mg/5ml)<br>a. 2mths – 2yrs: 2.5ml 8hourly for 3days<br>b. 2–5 years: 5ml 8hourly for 3day<br>3. Give Syrup Ascorbic acid (Vitamin C) 100mg/5ml<br>a. 2mths – 2yrs: 2.5ml 8hourly for 2weeks<br>b. 2–5 years: 5ml 8hourly for 2weeks<br>4. Warm Compress<br>5. Review in 3 days.<br>If no improvement, REFER to the appropriate health facility | 107 |
| XIV | Nasal discharge with or without fever | Running discharge from nose with or without fever | Mild Condition<br>Suspect Acute Sinusitis | 1. Syrup Paracetamol (120mg/5ml)<br>a. 2mths – 2yrs: 2.5ml 8hourly for 3days<br>b. 2–5 years: 5ml 8hourly for 3days<br>2. Give Syrup Ascorbic acid (Vitamin C) 100mg/5ml<br>a. 2mths – 2yrs: 2.5ml 8hourly for 2weeks<br>b. 2–5 years: 5ml 8hourly for 2weeks<br>3. Warm Compress<br>4. Review in 3 days.<br>5. If no improvement, REFER to the appropriate health facility | 107 |
| XVI | Ear pain with discharge for more than 14 days with or without fever | • Pus is seen draining from the ear.<br>• Dull ear drum<br>• Warm to touch (Temp > 37.50C) | Moderate Condition | 1. REFER immediately to the appropriate health facility | 108 |

> **Alignment anomalies in 2.20, second version (continued – critical):**
> - **Row XV does not exist.** The second version runs … XIII, XIV, then **XVI** on the next page. Its row count (I–XIV + XVI = 15 rows) implies one row is missing between the sinusitis row and the final ear row.
> - **THE CHRONIC EAR DISCHARGE PRESENTATION IS JUDGED THREE DIFFERENT WAYS IN THE SAME DOCUMENT:**
>   - first version row III (p.100 / p.104): "**Severe** condition — Suspect Chronic ear infection", treated with 5 days amoxicillin + paracetamol + mRDT + ear wicking;
>   - first version row XIV (p.101): "**Mild** condition", action = REFER immediately (no treatment);
>   - second version row XVI (p.108): "**Moderate** Condition", action = REFER immediately (no treatment).
>   The second version prints **both** row III and row XVI, so the *same chapter* contains the same history cell twice with different severities and contradictory actions. Retrieval for "ear discharge >14 days" will return all three.
> - **Rows VIII and XIV are both "acute sinusitis" at different severities.** VIII (pus, tenderness, smelly purulent discharge, headache) is "Moderate" and gets amoxicillin + paracetamol + chlorpheniramine + ascorbic acid; XIV (nasal discharge) is "Mild" and gets no antibiotic at all.
> - Row XII's action list breaks its own numbering: item 5 contains a nested "a. Keep the child warm" that should be a sibling of 5, and item 6 is a **watch-out-for-danger-signs** instruction that belongs conceptually with 2.5.7's danger signs rather than with treatment.
> - Row XII's history cell includes "**Difficulty in breathing**" yet the judgement is "Mild condition — Suspect URTI". Compare 2.5, where fast/difficult breathing is the entry criterion for pneumonia and referral.
> - Row XII's judgement (URTI) is a **fifth** severity-free respiratory destination alongside 2.5's pneumonia classifications — no cross-reference between 2.5 and 2.20 XII is printed.
> - Row XIII item 2b prints "for **3day**" (singular) — the same cell in the first version printed "3days".
> - Row XVI's action is a **bare referral with no bridging treatment**, in a chapter whose row III gives the chronic case a full 5-day course.

### 2.20.5 Health Education (second version – printed page 108)

Advise Mother/caregiver on:

1. Management of throat problems (gargle and discouragement of uvulectomy)
2. Prevention of exposure to air pollutants (fumes, dust, and pollen).
3. Personal hygiene.
4. Discourage home removal of foreign body.
5. Adequate nutrition.
6. General childcare.
7. Importance of taking home-based records on child's next visit to the clinic or hospital.

> **Note:** identical to the first version's list except that "uvulecotomy" is here correctly spelled "**uvulectomy**" — confirming the earlier page as a typo rather than a different instruction.

---

## 2.21 ORAL HEALTH DISORDERS

**Source:** printed page 109 (continues beyond this page).

### 2.21.1 Overview

Oral health is a state of being free from chronic mouth and facial pain, oral and throat cancer, oral sores, birth defects such as cleft lip and palate, periodontal (gum) disease tooth decay and tooth loss, and other diseases and disorders that affect the oral cavity.

The most common complaint is pain which may or may not be accompanied with swelling inside the mouth or on the face. The condition of the mouth is also a reflection of the client's general health, so it should be inspected as part of physical examination. Early recognition of oral problems with prompt attention or referral will reduce morbidity and mortality arising from otherwise simple disease condition.

### 2.21.2 HISTORY (as printed)

1. What is the problem?
2. Where is the problem?
3. Is there pain from tongue, palate, mucus membrane, teeth or gum?
4. How long has it been noticed or present?
5. Are you able to eat your regular diet?
6. Does the pain increase with hot or cold drink or food?
7. Does the pain start on its own?
8. Does it keep you awake at night?
9. Is there swelling anywhere?
10. Is there any bleeding from gum or other part of the mouth?
11. Is there any bleeding from gum or other part of the mouth?
12. What do you use for cleaning your teeth?
13. How do you clean your teeth?
14. Do you notice any sore in the mouth?

> **Note:** items **10 and 11 are exact duplicates**, so the printed list of 14 contains only 13 distinct questions. The history uses "**you**" throughout — the only chapter that addresses the child directly as "you" (all others use "the child" or "your baby").

### 2.21.3 EXAMINATION / ACTIONS (as printed)

1. General appearance: ill looking, facial swelling, malnourished.
2. Temperature: Check and record.
3. Mouth:
   a) Gum: sore, swelling, discharging sinus, bleeding, white patches.
   b) Tongue: sore, coated, redness, fissures, smoothness, dryness.
   c) Lips: crack
   d) Chest: lining *(as printed under "Mouth")*
4. Teeth: caries, discolouration, tenderness, mobility, missing, plaque.

> **Note:** examination item 3 lists "d) **Chest**: lining" — a chest finding has been pasted into the mouth sub-list. The intended item is almost certainly "cheek lining" or "buccal mucosa".

### 2.21.4 Decision table

| # | FINDING ON HISTORY | FINDINGS ON EXAMINATION | CLINICAL JUDGEMENT | ACTION | Page |
|---|---|---|---|---|---|
| I | Severe pain that keeps patient awake<br>a) Aggravated by chewing<br>b) With or without headache | Hole in tooth/teeth | Moderate to severe condition<br>Suspect Irreversible pulpitis | 1. Syrup Paracetamol (125mg/5ml)<br>a. 2mths – 2yrs: 2.5ml 8hourly for 3days<br>b. 2–5 years: 5ml 8hourly for 3days<br>2. Syr Metronidazole 100mg/5ml<br>a. 2mths–12mths: 2.5ml 8hourly for 5 days<br>b. 12mth–5 yrs: 5ml 8hourly for 5days<br>3. Susp. Amoxicillin 125mg/5ml<br>a. 2mths–12mths: 2.5ml 8hourly for 5 days<br>b. 12mth–5 yrs: 5ml 8hourly for 5days<br>4. Review in 3 days. If no improvement, REFER immediately to the appropriate health facility | 109 |

> **Alignment anomalies in 2.21 (so far):**
> - Row I's duration is **"for 3days" for paracetamol but 5 days for metronidazole and amoxicillin**, while the review is at 3 days — the course outlasts the review.
> - The judgement "Moderate to **severe**" is one of only three places in Section Two that use a compound non-standard label (cf. 2.33/2.34's "Severe-moderate-mild" style).
> - Row I's history cell addresses the "**patient**", the examination cell the "tooth" — the chapter swings between adult and child voice.

---

### 2.21.4 Decision table (continued – printed pages 110–111)

| # | FINDING ON HISTORY | FINDINGS ON EXAMINATION | CLINICAL JUDGEMENT | ACTION | Page |
|---|---|---|---|---|---|
| II | Sharp, short pain triggered by chewing hot/cold drinks. Stops as soon as stimulus is removed | Hole on the offending tooth/ teeth | Mild condition<br>Suspect reversible pulpitis | 1. Syrup Paracetamol (125mg/5ml)<br>a. 2mths – 2yrs: 2.5ml 8hourly for 3days<br>b. 2–5 years: 5ml 8hourly for 3days<br>2. Syr Metronidazole 100mg/5ml<br>a. 2mths–12mths: 2.5ml 8hourly for 5 days<br>b. 12mth–5 yrs: 5ml 8hourly for 5days<br>3. Susp. Amoxicillin 125mg/5ml<br>a. 2mths–12mths: 2.5ml 8hourly for 5 days<br>b. 12mth–5 yrs: 5ml 8hourly for 5days<br>4. Review in 3 days. If no improvement. REFER immediately to the appropriate health facility | 110 |
| III | Gum soreness and bleeding, fever, foul breath | • Ulcers along gingival margins, increased salivation<br>• Temperature greater than 37.5°C<br>• mRDT negative | Severe condition<br>Suspect Acute Ulcerative Gingivitis (AUG) | 1. Syrup Paracetamol (125mg/5ml)<br>a. 2mths – 2yrs: 2.5ml 8hourly for 3days<br>b. 2–5 years: 5ml 8hourly for 3days<br>2. Syr Metronidazole 100mg/5ml<br>a. 2mths–12mths: 2.5ml 8hourly for 5 days<br>b. 12mth–5 yrs: 5ml 8hourly for 5days<br>3. Susp. Amoxicillin 125mg/5ml<br>a. 2mths–12mths: 2.5ml 8hourly for 5 days<br>b. 12mth–5 yrs: 5ml 8hourly for 5 days<br>4. Hydrogen Peroxide Solution 1 to 5 parts of water for mouth wash 8 times daily for 5 days<br>5. Review in 3 days, if no improvement, REFER to the appropriate facility | 110 |
| IV | Gum soreness fever, foul breath | • Mouth ulcers with vesicles on the tongue, mucous membrane<br>• Inflamed gingivae<br>mRDT negative | Severe condition<br>Suspect Viral gingivitis | 1. Syrup Paracetamol (125mg/5ml)<br>a. 2mths – 2yrs: 2.5ml 8hourly for 3days<br>b. 2–5 years: 5ml 8hourly for 3days<br>2. Syr Metronidazole 100mg/5ml<br>a. 2mths–12mths: 2.5ml 8hourly for 5 days<br>b. 12mth–5 yrs: 5ml 8hourly for 5days<br>3. Susp. Amoxicillin 125mg/5ml<br>a. 2mths–12mths: 2.5ml 8hourly for 5 days<br>b. 12mth–5 yrs: 5ml 8hourly for 5days<br>4. Review in 3 days, if no improvement, REFER to the appropriate health facility | 110 |
| V | White patches in mouth, skin rash, soreness of the gum, not gaining weight | • White patches on tongue, oral mucosa that easily rubs off<br>• Oral ulcers<br>• Underweight Failure to thrive | Severe condition<br>Suspect malnutrition and/ or HIV/AIDS | 1. REFER immediately to the appropriate health facility. | 111 |
| *(unnumbered)* | *(history cell blank)* | Hard or soft swelling anywhere in the mouth or jaws | Severe condition<br>Suspect Oral Tumour | 1. REFER immediately to the appropriate health facility. | 111 |

> **Alignment anomalies in 2.21 (continued – critical):**
> - **Row II (reversible pulpitis, "Mild") receives the identical triple antibiotic regimen as rows I, III and IV** — paracetamol + metronidazole + amoxicillin. Rows I–IV all print the same three drugs in the same doses; the only difference between "Irreversible pulpitis", "Reversible pulpitis", "Acute ulcerative gingivitis" and "Viral gingivitis" is the severity word and row III's hydrogen-peroxide mouthwash.
> - **Row IV is a *viral* gingivitis treated with two antibiotics** (metronidazole and amoxicillin) — an antibiotic regimen for a stated viral condition.
> - Rows III and IV have **near-identical history cells** ("Gum soreness/soresness [sic] fever, foul breath") and identical negative-mRDT examination findings. The discriminator is "vesicles on tongue/mucous membrane" (IV) vs "ulcers along gingival margins" (III).
> - Row III prints "Temperature greater than 37.5 **"C**" — a stray space and a quote character used instead of the degree symbol (as "37.5"C" in the render).
> - **Row V is numbered V but the oral-tumour row beneath it has no number and no history cell** — a two-cell row with only examination, judgement and action. In a table, it is visually part of row V yet it is a separate condition.
> - Row V names **two** suspected conditions ("malnutrition and/or HIV/AIDS") joined by "and/ or" with a line break mid-phrase — the only row in Section Two that offers a malnutrition route and an HIV route with no discriminator. Compare 2.11 row IV, which routes *from* HIV *to* malnutrition.
> - No row for **dental caries without pain, cleft lip/palate, oral cancer screening or teething** is printed, although the overview names cleft lip and palate and oral cancer explicitly.

### 2.21.5 Health Education (printed page 111)

Advise Mother/caregiver on:

1. Brushing twice daily, in the morning and last thing before going to bed at night.
2. Use of fluoride-containing toothpaste.
3. Changing toothbrush as soon as the bristles begin to flare/scatter.
4. Visiting the dentist at least twice a year for routine cleaning (scaling and polishing).
5. Avoiding the intake of sugary foods (refined sugar) in-between meals. Eat mouth cleansing fruits instead.
6. Adequate nutrition.
7. Cultivating the habit of rinsing your mouth with water after meals.
8. Discouraging harmful traditional practices such as uvulectomy.
9. Importance of taking home-based records during visit to the clinic/hospital.

> **Note:** the only Health Education list in Section Two written entirely in continuous-prose sentences (no imperative fragments), and the only one that addresses the caregiver as "your mouth" — the same voice slippage as 2.21.2.

---

## 2.22 CHEST/HEART DISORDERS

**Source:** printed page 112 (single page — the whole chapter, including its decision table and Health Education, is on this one page).

### 2.22.1 Overview

A very rapid, slow or irregular heart rate is always a serious health sign. Changes in pulse and respiratory rate are often important signs of heart disease. Blueness of the lips or fingers, clubbing of the fingers and toes with difficult breathing are signs that the heart is not able to do its work well or easily. Congestive heart failure occurs when the heart becomes too weak to pump all the blood around and some of the fluid goes back into the lungs and often into the abdomen and legs. Any history of shortness of breath should make the health worker think of a heart disease.

### 2.22.2 HISTORY (as printed)

1. What is the problem? For how long?
2. Is there cough?
3. Is there difficulty with feeding due to shortness of breath?
4. Is there shortness of breath at night?
5. Is there chest pain?
6. Is there restlessness? (sign of lack of oxygen)
7. Does the child tire easily or tend to squat much of the time?
8. Have the lips or fingernails ever looked blue?
9. Does the child participate in sports? Is the child able to run around with his/her age mates without difficulty?
10. Any other problem?

### 2.22.3 EXAMINATION / ACTIONS (as printed)

1. General appearance: ill-looking, weak, thin, pale
2. Eyes: swollen or puffy
3. Nose: flaring
4. Mouth: blueness of lips
5. Toes/fingers: thickness of toes/fingers, blueness of the fingers
6. Chest: respiratory rate, lower chest in-drawing, grunting
7. Heart: rate and rhythm, murmur
8. Assess child's heart rate:
   Normal Heart rate
   0–1 year - 120/min
   1–2 years - 110/min
   2–4 years - 100/min
   4–8 years - 90/min
9. Limbs: a). fingers blueness, pallor. Clubbing
10. Temperature: check and record
11. Haemoglobin: estimate and record
12. Weight: check and record

> **Note:** this is the **only normal-value reference table in Section Two** besides 2.17 row VII's head-circumference values. It extends to 8 years although Section Two covers under-fives.

### 2.22.4 Decision table

| # | FINDING ON HISTORY | FINDINGS ON EXAMINATION | CLINICAL JUDGEMENT | ACTION | Page |
|---|---|---|---|---|---|
| i | **Chest problem with:**<br>a. Shortness of breath. Easily tired squats frequently<br>b. Blue lips or finger nails<br>c. Frequent coughing<br>d. Poor weight gain<br>e. Pain in the chest<br>**ii.** Easily tired squats weakness<br>**iii.** Easily tired with or without fever or infection | • Coughing<br>• Swelling of limbs<br>• Fast heart rate<br>• More comfortable sitting up<br>• Blueness of lips and finger nails<br>• Fatigue Heart murmur<br>• Slow or fast heart rate, cough, blueness, low Hb<br>• Increased heart<br>• Temp 37.5°Cor above | Severe condition<br>Suspect congenital heart problem.<br><br>*Moderate Clinical judgement for i. and iii should be separated, also insert tables (three rows) in i to iii action be included too see page 105 of 2015* | REFER immediately in a comfortable position to the appropriate health facility. | 112 |

> **Alignment anomalies in 2.22 (the most severe structural defect in Section Two):**
> - **THE PUBLISHED TEXT CONTAINS A LIVE EDITORIAL NOTE INSIDE THE CLINICAL JUDGEMENT COLUMN.** The cell reads: "*Moderate Clinical judgement for i. and iii should be separated, also insert tables (three rows) in i to iii action be included too see page 105 of 2015*". This is an instruction from the author (or reviewer) to the typesetter, printed as if it were a clinical judgement. It refers to "page 105 of 2015" — i.e. the **2015 edition** of the Standing Orders, a different document that is not in this extract. **This must not be ingested as a judgement.** It is recorded here verbatim so that the regulator can supply the missing 2015 page-105 content.
> - **The table has exactly ONE row, and that row internally contains sub-items i, ii and iii.** The history cell runs a–e under "i.", then "ii." and "iii." as if they were separate rows, and the examination cell concatenates findings for all three. Everything after the first bullet in the examination cell has **lost its bullet formatting** ("Fatigue Heart murmur" is two findings fused by a missing bullet).
> - The whole chapter — four distinct presentations (congenital heart disease, heart failure, respiratory infection, anaemia-related breathlessness) — collapses to **one action: REFER immediately**. There are no moderate or mild heart rows, no digoxin, no diuretic, no oxygen, no feeding advice before transfer.
> - The examination cell's **"Temp 37.5°Cor above"** sits inside a heart-disease judgement — fever is a criterion for neither congenital heart disease nor heart failure, and no row exists for rheumatic fever or endocarditis anywhere in Section Two.
> - "Increased heart" (examination) is truncated — probably "increased heart rate".
> - "squats frequently"/"squats weakness" — the second is ungrammatical (probably "squatting and weakness"). Squatting is a **cyanotic-spell** sign and belongs to a tetralogy-type presentation, not to heart failure.
> - The judgement offers **no alternative condition** for a child whose only finding is "Temp 37.5°C or above" plus cough — there is no pneumonia route from 2.22 back to 2.5, although 2.5 manages exactly that presentation with age-specific respiratory rates.

### 2.22.5 Health Education (printed page 112)

Advise Mother/caregiver on:

1. Personal hygiene.
2. Proper care of person with chest/heart problem (keep warm and allow for adequate rest).
3. Adequate nutrition.
4. Importance of taking home-based records on child's next visit to the clinic or hospital.

---

## 2.23 ABDOMINAL DISORDERS

**Source:** printed page 113 (continues to page 114).

### 2.23.1 Overview

The common causes of abdominal pain are gastro-enteritis, malaria, appendicitis, rupture of the intestine, typhoid, sickle cell crisis and obstruction, e.g. strangulated inguinal and umbilical hernias. Constipation, worm infestations may also cause abdominal pain. Abdominal pain may lead to hardness or rigidity of the abdominal wall.

> **Note:** the overview names appendicitis, typhoid, intestinal rupture and strangulated hernia as causes, but **no decision row exists for appendicitis, typhoid or hernia** in this chapter. Constipation, splenic injury and dysentery are the only rows.

### 2.23.2 HISTORY (as printed)

1. What is the problem? For how long?
2. Is there pain? If yes, is it continuous or intermittent?
3. Does the pain make the child restless at night?
4. What was the child fed on in the past 24 hours?
5. Is there vomiting? Any blood in the vomitus?
6. Is there diarrhoea?
7. Is there constipation?
8. Has the child passed worms in the stool?
9. Are stools black or is there bright red blood in stools?
10. Any pain on micturition?
11. Any fever?
12. Has any medication been given to the child?

### 2.23.3 EXAMINATION / ACTIONS (as printed)

1. General appearance: ill looking, crying(pain), thin, pale
2. Chest: respiratory rate, lower chest indrawing
3. Abdomen:
   a). swelling (distension), uniform or irregular
   b). visible peristalsis, bowel sound
   c). rigidity, tenderness, any palpable mass
4. Temperature and pulse: check and record
5. Haemoglobin: estimate and record
   Genotype: check and record.

> **Note:** "Genotype" is printed as an unnumbered item below item 5 (a fifth-and-a-half examination step). It is the only genotype request in Section Two outside 2.9's jaundice row.

### 2.23.4 Decision table

| # | FINDING ON HISTORY | FINDINGS ON EXAMINATION | CLINICAL JUDGEMENT | ACTION | Page |
|---|---|---|---|---|---|
| i | Abdominal Pain; Not passing stool | • Child ill looking, crying and in pain<br>• abdominal rigidity, | Severe condition<br>Suspect Constipation | 1. REFER immediately to the appropriate health facility | 113 |
| II | Abdominal pain with swelling on left side of abdomen (spleen) with or without history of injury | Ill looking, pale, enlarged tender mass with painful swelling on the left upper part of the abdomen | Severe condition<br>Suspect injury to spleen | 1. REFER immediately to the appropriate health facility | 113 |
| III | Abdominal pain with Constipation; | • Well child; swelling of abdomen increased bowel sounds | Moderate condition | 1. Review child's diet and fluids;<br>2. Advise fruits and vegetables<br>3. Give liquid paraffin 5 – 10mls daily for 2 days;<br>If no improvement in 2 days, REFER | 113 |
| iv | Abdominal pain with rigidity, vomiting but no diarrhea | • Child in pain and very abnormal increased bowel Sound | Severe Condition<br>Suspect injury to spleen | 1. REFER immediately to the appropriate health facility | 113 |
| V | Abdominal pain with bloody stools; Strains on passing stool | • Pale looking; blood in stools or Tenesmus(painful) | Moderate/Severe condition<br>Suspect: Dysentery, Amoebiasis | 1. If Dysentery give Syr. Metronidazole 100mg/5ml<br>1month-12months: 2.5ml 8hourly for 5 days, 3-5yrs: 5ml 8hourly for 5 days.<br>**OR**<br>Ciprofloxacin 15mg/kg/close-12hourly for 3 days<br>if no improvement after 5 days;<br>order stool test<br>2. if laboratory confirmation of amoebiasis, continue for 7days<br>Syr. Metronidazole: 100mg/5ml<br>a. 2months-1 yrs.: 2.5ml 8hourly for 7days<br>b. 2-5yrs.: 5ml 8hourly for 7days<br>3. Review in 3 days.if no improvement, REFER immediately to the appropriate health facility | 114 |

> **Alignment anomalies in 2.23 (critical):**
> - **Row iv's judgement is a copy-paste from row II.** Its history is "abdominal pain with **rigidity, vomiting but no diarrhoea**" and its examination is "**increased bowel sound**" — neither mentions the spleen — yet the judgement reads "Suspect **injury to spleen**". Row II's spleen judgement is legitimate (left-upper-quadrant mass). Row iv's is a mis-assignment that would send a child with a rigid silent-ish abdomen (a surgical emergency, likely peritonitis/obstruction) down a splenic-injury route. **Both rows' action is REFER, so the harm is limited to the label, but any knowledge graph must not propagate "rigidity + vomiting → splenic injury".**
> - **Rows i and III share the same presentation** ("abdominal pain", "not passing stool" vs "abdominal pain with constipation") but row i is **Severe → REFER** and row III is **Moderate → liquid paraffin + diet advice**. The discriminator is the examination: "ill looking, crying, rigidity" (i) vs "well child" (III). This is one of the few well-formed binary splits in Section Two.
> - Row I judges "Severe condition — **Suspect Constipation**" — constipation is named as the condition in the severe tier, which contradicts row III where constipation is moderate.
> - Row V is the **only row in Section Two with a "Moderate/Severe" compound label** (bar 2.21 row I's "Moderate to severe" and 2.33/2.34) and the only row offering an explicit `OR` between **metronidazole** and **ciprofloxacin** for the same indication.
> - Row V prints "Ciprofloxacin 15mg/kg/**close**-12hourly" — "close" is a corruption of **dose**; the volume weighting is missing (mg/kg without a tablet strength).
> - Row V's metronidazole appears **three times** in one cell (5-day dysentery course, 7-day amoebiasis course, and the "if laboratory confirmation" bridge) with two different age bands ("1month-12months" vs "2months-1 yrs").
> - Row V's action 1 uses two different list conventions in one item (Roman "1." then lettered "a."/"b." then a second Roman "1." for ciprofloxacin) — the ciprofloxacin alternative is numbered as if it were a new step.
> - **The chapter has no cross-reference to 2.6 (DIARRHOEA) despite rows i–V being diarrhoea-adjacent.** 2.6 row IX (dysentery) uses **ciprofloxacin 15mg/kg BD ×3d** with a conditional referral gate — the same drug and dose as row V here, but a different treatment plan (2.6 adds Lo-ORS and zinc; 2.23 gives metronidazole first).
> - Row ii's examination includes "**enlarged tender mass**… painful swelling on the left upper part of the abdomen" — but the history cell already asserts "(spleen)" in parentheses, i.e. the diagnosis is pre-stated in the history column.
> - Numbering switches between upper and lower case across rows (i, II, III, iv, V).

### 2.23.5 Health Education (printed page 114)

Advise Mother/caregiver on:

1. Food and personal hygiene.
2. Adequate nutrition.
3. Genetic counseling
4. Importance of taking home-based record's on children next to the clinic or hospital.

> **Note:** "**Genetic counseling**" is carried over from 2.9 (jaundice/sickle cell) and is not relevant to constipation, splenic injury or dysentery — the fourth instance in the extract of a health-education item pasted from a neighbouring chapter. Item 4 is ungrammatical as printed ("on children next to the clinic").

---

## 2.24 HERNIA

**Source:** printed page 115 (continues to page 116).

### 2.24.1 Overview

Hernia is when there is a protrusion of an organ or tissue through a gap or weakness of the body cavity in which it normally lies. Hernias can be found in the umbilicus, groin, or scrotum.

### 2.24.2 HISTORY (as printed)

1. What is the problem? For how long?
2. Is there vomiting? How many times?
3. Is there constipation? When was the last stool?
4. Is there any abdominal pain?
5. Has the child had the problem before?
6. Has any medication been given? If yes what?

### 2.24.3 EXAMINATION / ACTIONS (as printed)

1. General appearance: pallor, weakness, distress
2. Respiration: difficult or rapid
3. Abdomen: a) enlarged, distended b) masses, enlarged spleen
   c) visible intestinal movement
   d) presence of hernia, tenderness
4. Groin: presence of scrotal hernia
5. Hydration status: fontanels, eyes, mouth, tongue, skin
6. Hemoglobin: estimate and record
7. Temperature, pulse and respiratory rate: check and record

### 2.24.4 Decision table

| # | FINDING ON HISTORY | FINDINGS ON EXAMINATION | CLINICAL JUDGEMENT | ACTION | Page |
|---|---|---|---|---|---|
| i | Protrusion from the anus. Not reducible | • Child in distress,<br>• Not dehydrated<br>• Rectal prolapsed not reducible with or without diarrhoea | Severe condition<br>Suspect prolapsed of rectum | 1. Apply warm saline, compress (sitz bath),<br>2. REFER immediately to the appropriate health facility | 115 |
| ii | Protrusion from the anus, reducible | • Child in distress,<br>• Anal prolapsed<br>• reducible with or without diarrhoea | Moderate condition<br>Suspect reducible prolapsed of rectum | 1. Push prolapsed portion back and strap buttocks together<br>2. Teach mother how to strap the buttocks<br>3. If having diarrhea,<br>Give Syr. Cotrimoxazole (240mg/5ml)<br>a. 2-12mths- 2.5ml 12hourly for 5day<br>b. 1-5yrs- 5ml 12hourly for 5days<br>1. if anaemic<br>a. Give Syrup Folic Acid 5ml daily for 2weeks<br>b. Ferrous sulphate 200mg (60mg elemental iron) 8hourly for 2 weeks<br>c. Lo-ORS Solution<br>2. Nutrition counselling<br>3. Review in 3 days.<br>If no improvement REFER to the appropriate health facility | 115 |
| iii | Redness of anus with or without pain | • Anus red with sore<br>• Child uncomfortable | Moderate condition<br>Suspect anal fissure | 1. Clean with soap and water<br>2. Dry thoroughly<br>3. Apply zinc oxide topically<br>4. Give paracetamol tablet or Paracetamol suppository if oral medication is not possible<br>Syrup Paracetamol(120mg/5ml)<br>a. 2mths – 2yrs: 2.5ml 8hourly for 3days<br>b. 2–5 years: 5ml 8hourly for 3days<br>5. Review in 3 days.<br>If no improvement, REFER to the appropriate health facility | 115 |

> **Alignment anomalies in 2.24 (chapter-level, critical):**
> - **NO ROW IN THE CHAPTER DESCRIBES A HERNIA.** Despite the title "HERNIA" and an overview that defines hernia and names its sites (umbilicus, groin, scrotum), **all three rows are anal conditions** — rectal prolapse (i, ii) and anal fissure (iii). The examination box does ask about "presence of hernia" (item 3d) and "scrotal hernia" (item 4), but there is no decision row for any hernia at any site, reducible or strangulated. The chapter as printed **cannot manage the condition it is named after**. (2.23's overview also lists "strangulated inguinal and umbilical hernias" as a cause of abdominal pain with no row either.)
> - Row ii's action numbering **restarts inside the cell**: "3. If having diarrhea… / 1. if anaemic… / 2. Nutrition counselling / 3. Review in 3 days" — i.e. the cell contains a numbered list whose item 3 opens a second numbered list that also ends at 3. Two parallel lists, no visual separator.
> - Row iii gives **paracetamol by three routes in one item** ("tablet or suppository if oral medication is not possible / Syrup") with the syrup's age bands printed *after* the tablet/suppository instruction — the tablet dose is never specified, and the suppository dose is not specified either.
> - Row ii's cotrimoxazole is given **for diarrhoea** (240mg/5ml, 2-12mths 2.5ml 12-hourly ×5d) — a second antibiotic regimen for diarrhoea that does not exist in 2.6, which uses zinc + Lo-ORS and reserves antibiotics for cholera/dysentery.
> - "Ferrous sulphate 200mg (60mg elemental iron)" is printed here; 2.26 prints "60mg elemental iron" without the 200mg tablet — the same drug in two notations (see `_frag_2.26-2.28.md`).
> - Row iii's examination "Anus red with **sore**" is ungrammatical (probably "sore" = an ulcer/sore).
> - Row i's "warm saline, compress (sitz bath)" has a stray comma before "compress".

### 2.24.5 Health Education (printed page 116)

Advise Mother/Caregiver on:

1. Personal, food and environmental hygiene
2. Protection of genital area
3. Early detection and treatment of infection
4. Discouragement of sharing of sponge, towel, underwear and clothing
5. Adequate nutrition
6. Bowel training
7. Importance of taking home-based records on child's next visit to the clinic or hospital

> **Note:** item 2 ("Protection of genital area") and item 6 ("Bowel training") are the only items in any Section Two Health Education list that answer the anal conditions actually printed in 2.24; **no item mentions hernia** — consistent with the chapter having no hernia row. Item 4 (no sharing of sponge/towel/underwear) is the first appearance of a personal-article transmission instruction in Section Two.

---

## 2.25 SEXUAL ASSAULT / RAPE

**Source:** printed page 117–118.

> **Safeguarding note for retrieval systems:** this section concerns child sexual abuse. Content must be retrieved only in the clinical/protective-service context of the Standing Orders.

### 2.25.1 Overview

Sexual assault is rape or any sexual contact that results from coercion, including seduction of a child through offers of affection or bribe; it is also including being touched, grabbed, kissed or shown genitals. On the other hand, rape is oral, anal or vaginal penetration that involves threats or force against a person who is unwilling (i.e. non-consenting) or incapacitated (because of cognitive or physical disability or intoxication). Such penetration whether wanted or not is statutory rape if victims are younger than the age of consent. This may result in pregnancy (if female), transmission of STIs (e.g. HIV, Syphilis, depression, physical injuries, recurrent dreams and nightmares and other emotional problems). Victims of sexual assault/rape should be advised to report the incident to police if not against their wish.

### 2.25.2 HISTORY (as printed)

1. Was the baby sexually assaulted (raped)? If yes, where? How? Who did it?
2. How many times? How long did it last? When?
3. Was the baby threatened or forced?
4. Was the child made to drink anything (alcohol or medicine) prior to the assault?
5. Was the baby wearing clothes when the incident occurred?
6. Was the child physically harmed?
7. Was there any penetration of the anus, vagina or mouth? If yes, with penis, finger or object?
8. Was there ejaculation? Where?
9. Any bleeding? Where?
10. Did you bath, change clothes or clean up the child afterwards
11. Has the child been sexually assaulted before?
12. Did you report to anyone else about this? Who?
13. Have you given any treatment? When? Where?
14. Any witness? Any other problem?

### 2.25.3 EXAMINATION / ACTIONS (as printed)

1. General appearance: restless, physically exhausted, conscious, depressed, afraid, crying.
2. Check temperature, pulse, respiration, blood pressure and record.
3. Mouth: injuries
4. Skin: injuries
5. Genitals: bleeding, injuries
6. Anus: injuries
7. VDRL: test and record.
8. Hepatitis B: test and record.
9. HS and record.

### 2.25.4 Decision table

| # | FINDING ON HISTORY | FINDINGS ON EXAMINATION | CLINICAL JUDGEMENT | ACTION | Page |
|---|---|---|---|---|---|
| I | Rape with vaginal or anal bleeding and lacerations | Signs of penetration with bleeding, lacerations and injuries to other parts of the body. | Severe condition | 1. Counsel and reassure mother. 2. Advise mother/caregiver to report the incident to police or appropriate NGO. 3. **REFER to the appropriate health facility for further investigations.** | 117 |
| II | Rape without vaginal or anal bleeding and lacerations | Signs of penetration without vaginal or anal bleeding and lacerations. | Moderate condition | 1. Counsel and reassure mother. 2. Advise mother/caregiver to report the incident to police or appropriate NGO. 3. Give the child Hepatitis B vaccination (if not already immunized). 4. Conduct HIV test. If positive, **REFER to appropriate Standing Order**. 5. If negative, commence emergency post exposure prophylaxis within 72 hrs. of rape (if trained). 6. Give: a) IM Ceftriaxone stat. b) Azithromycin orally. c) Tab Metronidazole orally. | 117 |
| III | Sexual Assault | No signs of penetration of vagina, anus and mouth. No injury to other parts of the body. | Mild condition | 1. Counsel and reassure mother. 2. Advise mother/caregiver to report the incident to police or appropriate NGO. Ensure child protection | 118 |

### 2.25.5 Health Education — Advise Mother/Caregiver on:

1. Childcare and protection.
2. Appropriate dressing.

---

## 2.26 ANAL DISORDERS

**Source:** printed page 119–120.

### 2.26.1 Overview

The anus is the terminal end of the alimentary canal. Common problem affecting the anus include fissures, Redness and prolapse. An anal fissure is painful if near or at margin of anus. In rectal prolapsed; the rectum turns inside out and protrudes out of the anus as a pink mass. It is common in young children who are poorly nourished, have worms and diarrhoea frequently.

### 2.26.2 HISTORY (as printed)

1. What is the problem? How long have you had the problem?
2. Is there diarrhoea? How many times?
3. Is there constipation? When was the last stool?
4. Is there bright blood in stool?
5. Is there any abdominal pain?
6. Has the child had the problem before? Has any medication been given?

### 2.26.3 EXAMINATION / ACTIONS (as printed)

1. General appearance: pale weak, in distress
2. Hydration status: fontanels, eyes, mouth, tongue, skin
3. Anus: prolapsed, redness, fissure
4. Haemoglobin: estimate and record
5. Temperature: check and record
6. Weight: check and record

### 2.26.4 Decision table

| # | FINDING ON HISTORY | FINDINGS ON EXAMINATION | CLINICAL JUDGEMENT | ACTION | Page |
|---|---|---|---|---|---|
| I | Protrusion from the anus, not reducible | Child in distress; Not dehydrated; Rectal prolapse not reducible with or without diarrhoea | Severe condition — Suspect Prolapse of rectum | 1. Apply warm saline compress (sitz bath). 2. **REFER to the appropriate health facility.** | 119 |
| II | Protrusion from the anus, reducible | Child in distress; Anal prolapse reducible with or without diarrhoea | Moderate condition — Suspect Reducible Prolapse of rectum | 1. Push prolapsed portion back and strap buttocks together. 2. Teach mother how to strap the buttocks. 3. If having diarrhoea, give Syr. Cotrimoxazole: a. 2–12mths 2.5ml 12-hourly for 5 days; b. 1–5yrs 5ml 12-hourly for 5 days. 4. If anaemic: a. Give Syr. Folic Acid 5ml daily for 2 weeks; b. Ferrous sulphate (60mg elemental iron) 8-hourly for 2 weeks; c. Lo-ORS Solution. 5. Nutrition counselling. 6. Review in 3 days. If no improvement, REFER to the appropriate health facility. | 119 |
| III | Redness of anus with or without pain | Anus red with sore; Child uncomfortable | Moderate condition — Suspect anal fissure | 1. Clean with soap and water. 2. Dry thoroughly. 3. Apply Zinc Oxide topically. 4. Give Paracetamol tablet or suppository if oral medication is not possible: Syr. Paracetamol (125mg/5ml) — a. 2mths–2yrs 2.5ml 8-hourly for 3 days; b. 2–5 years 5ml 8-hourly for 3 days. 5. Dietary advice. 6. Review in 3 days. If no improvement, REFER to the appropriate health facility. | 119 |

> **Duplicate content warning for retrieval:** chapter 2.26 (Anal Disorders) reproduces chapter 2.24 (Hernia) rows I–iii almost verbatim, with minor differences (2.24 cites Paracetamol 120mg/5ml and Ferrous sulphate 200mg; 2.26 cites 125mg/5ml and 60mg elemental iron). Retrieval for "rectal prolapse" or "anal fissure" should return both 2.24 and 2.26, flagged as duplicates.

### 2.26.5 Health Education — Advise Mother/Caregiver on:

1. Personal, food and environmental hygiene.
2. Protection of genital area.
3. Early detection and treatment of infection.
4. Discouragement of sharing of sponge, towel, underwear, and clothing.
5. Adequate nutrition.
6. Bowel training.
7. Importance of taking home-based records on child's next visit to the clinic or hospital.

---

## 2.27 WORM INFESTATION

**Source:** printed page 121.

### 2.27.1 Overview

Worm infection is the presence of large amount of worm in the gut which causes discomfort to the patient. Most children have worms and Ascaris (round worm) is the commonest. Heavy round worm infestation produces abdominal pain, vomiting constipation and sometimes obstruction of the intestine. Hookworm infestation is more common in rural areas where heavy infestation causes blood in stool, anaemia, and malnutrition. Severe (whip worm) infestation causes bloody diarrhoea, abdominal pain, and anaemia and prolapsed of the rectum. Thread worms also live in the intestine and cause itching around the anus. Tapeworm is a flat ribbon-like worm that can also be found in the intestine.

### 2.27.2 HISTORY (as printed)

1. What is the problem? When did it start?
2. Has any worms been passed? If yes, describe
3. Is there diarrhea? Blood in stool?
4. Is there vomiting? Is the child coughing? Any wheezing?
5. Is there abdominal pain and rectal prolapsed?
6. Is there any other problem?
7. Has any medication been given? If yes, what?

### 2.27.3 EXAMINATION / ACTIONS (as printed)

1. General appearance: thin, pale
2. Eyes: pallor
3. Chest: wheezing, rhonchus
4. Abdomen: tenderness, distension, visible peristalsis
5. Anus: redness, prolapsed rectum
6. Temperature and pulse: check and record
7. Haemoglobin: estimate and record
8. Weight: weight and chart
9. Stool: examination for ova of worm (if laboratory available)

### 2.27.4 Decision table

| # | FINDING ON HISTORY | FINDINGS ON EXAMINATION | CLINICAL JUDGEMENT | ACTION | Page |
|---|---|---|---|---|---|
| I | Passing worms | Passing worms vomiting with abdominal tenderness | Severe Condition | 1. **REFER to the appropriate health facility.** | 121 |
| II | Passing worms | Passing round worms with mild abdominal pain. May be underweight. No other problems | Moderate condition — Suspect Ascariasis | 1. Susp. Pyrantel pamoate stat: a. 6–11mths 2.5ml stat; b. 1–2yrs 5ml stat; c. 3–5yrs 5ml stat. 2. Review in one week | 121 |
| III | Passing worms with paleness | Passing worms. With distended but not tender abdomen: or Hb less than 10gm no diarrhoea. | Moderate condition — Suspect hookworm infestation | 1. Susp. Pyrantel pamoate stat: a. 6–11mths 2.5ml stat; b. 1–2yrs 5ml stat; c. 3–5yrs 5ml stat. 2. Give Syrup folic acid 5ml daily for 2weeks | 121 |
| IV | Loss of weight paleness | Presence of worm in the stool from laboratory result | Moderate condition — Suspect tapeworm infestation | 1. Niclosamide 200 mg/kg body weight single dose followed by chastic purgative 2hr later | 121 |

### 2.27.5 Health Education — Advise Mother/Caregiver on:

1. Personal, food hygiene and environmental sanitation
2. Adequate nutrition
3. Regular Deworming
4. Protection of genital area
5. Importance of taking home-based records on child's visitation the clinic or hospital.

---

## 2.28 URINARY AND GENITAL DISORDERS

**Source:** printed page 122 (continues).

### 2.28.1 Overview

A urinary tract infection, commonly known as UTI is one of the most common urinary problems and is an infection that occurs in the urinary tract. This infection is most often caused by microbes such as fungi, bacteria, and virus and involves the kidneys, ureters, urethra, or bladder. This condition can be very painful, and the consequences can get critical if the infection spreads to the kidneys. Children may present with abnormalities of the genitalia such as undescended testes, imperforate hymen, hydrocele, hypospadias, and hermaphrodite. Children may also present with painful micturition with or without discharge. Redness or itching of the genitalia may occur in genital infections. Patients may complain of discharge, pain and burning sensation on passing urine and blood in urine may occur as a result of schistosomiasis infection. Other causes of urinary problems are kidney disease and diabetes which can cause frequent micturition.

### 2.28.2 HISTORY (as printed)

1. What is the problem?
2. How long has it existed?
3. Is there pain on passing urine? Or does the child scream or rub his/her legs together before passing urine? If yes, for how long?
4. When last did He urine?
5. What does the urine look like? Odour?
6. Has the child been bed wetting after a period of full bladder training?
7. Does ants cloud around urine passed by the child?
8. Is the child excessively thirsty?

### 2.28.3 EXAMINATION / ACTIONS (as printed)

1. General appearance: puffy, pale, ill-looking
2. Eye: pallor, peri orital oedema
3. Mouth: dryness parched lips
4. Abdomen: tenderness, or masses, oedema
5. Flanks cap both flank with hand for tenderness
6. Skin: dryness, wrinkle
7. Limbs/pants and feet for oedema, clubbing
8. External genitalis: abnormalities, redness, swelling or pus. In males, look at foreskin to see if too tight or will not retract.
9. Temperature pulse and respiration: check and record
10. Urine: cloudiness, colour, odour, protein, blood sugar, and micros

### 2.28.4 Decision table

| # | FINDING ON HISTORY | FINDINGS ON EXAMINATION | CLINICAL JUDGEMENT | ACTION | Page |
|---|---|---|---|---|---|
| I | No urine for more than 12 hours | Looks ill; Puffy; Restless; Anxious; Leg crossing; Heel sitting | Severe condition — Suspect acute renal failure | 1. Insert catheter. 2. Refer immediately to the appropriate health facility. | 122 |
| II | Excessive urination with history of ants crowding round urine. Excessive thirst | Dry mouth; Wrinkled skin; Parched lips; Sugar in Urine; Lethargic; Loosing urine by accident | Severe condition — Suspect juvenile diabetes | 1. Screening for UTI should be done immediately. 2. Refer immediately to the appropriate health facility. | 122 |
| III | Dark yellow urine with yellow eyes with or without hotness of body | Dark yellow urine; Yellow eyes with or without fever | Severe condition — Suspect malaria | 1. Test for Genotype 2. Syrup Folic Acid 5ml daily for 2 weeks 3. Conduct mRDT if positive treat uncomplicated malaria with ACT (Refer to section on malaria treatment) 4. Encourage fluid and fruits intake 5. Review in 3 days 6. If no improvement, REFER to the appropriate health facility | 122 |

---

| IV | Blood in last stream of Urine with or without pain, fever or discharge | Blood in Urine, Schistosoma ova may be detected in urine | Severe condition — Suspect Urinary Schistosomiasis | 1. If painful Micturition: 2. Give Susp. Cotrimoxazole (240mg/5ml): a. 2–12mths 2.5ml 12hourly for 5day; b. 1–5yrs 5ml 12hourly for 5days. 3. Encourage fluid intake. 4. Review in 3 day, if no improvement, check for Bilharzia ova. If positive, give Metriphonate: a. 100mg (1tab) every 2 weeks for 6weeks; 3–5yrs b. If negative and no improvement, REFER to the appropriate health facility for further investigations. | 123 |
| V | Redness or swelling of genitalia with or without painful micturition, itching | Redness and swelling of genitalia, scratch marks; Bruises | Moderate to severe condition | 1. Assess for history of rape or sexual abuse. 2. Wash the area with soap and water. 3. Syrup Paracetamol (125mg/5ml): a. 2mths–2yrs 2.5ml 8hourly for 3days; b. 2–5 years 5ml 8hourly for 3days. 4. Apply zinc oxide and Mycostatin cream or paste to area. 5. Encourage fluids. 6. If male, retract foreskin. 7. Give Susp. Cotrimoxazole (240mg/5ml): a. 2–12mths 2.5ml 12hourly for 5day; b. 1–5yrs 5ml 12hourly for 5days. 8. Review in 3 days. If no improvement REFER to the appropriate health facility. Treatment of constipation with stool softeners is effective in preventing recurrent UTI in children without Urinary tract abnormalities. | 123 |
| VI | Painful urination; No discharge | Painful urination; No discharge | Moderate condition — Suspect Urinary Tract Infection [UTI] | 1. Syrup Paracetamol (125mg/5ml): a. 2mths–2yrs 2.5ml 8hourly for 3days; b. 2–5 years 5ml 8hourly for 3days. 2. Give Susp. Cotrimoxazole (240mg/5ml): a. 2–12mths 2.5ml 12hourly for 5day; b. 1–5yrs 5ml 12hourly for 5days. 3. Encourage fluid and fruits intake. 4. Review in 3 days. If no improvement REFER to the appropriate health facility. | 123 |
| VII | Pain in the flank, fever | Tenderness on tapping flank; Muscle spasm; Temp 37.50C or above | Moderate condition — Suspect kidney infection (pyelonephritis) | 1. **REFER** to the appropriate health facility. | 124 |
| VIII | Painful urination with or without frequent, cloudy urine or fever | Temp = 27.50C; protein in urine, painful micturition | Moderate condition | 1. Encourage fluids. 2. Syrup Paracetamol (120mg/5ml): a. 2mths–2yrs 2.5ml 8hourly for 3days; b. 2–5 years 5ml 8hourly for 3days. 3. Give Susp. Cotrimoxazole (240mg/5ml): a. 2–12mths 2.5ml 12hourly for 5day; b. 1–5yrs 5ml 12hourly for 5days. 4. Review in 2 days; if no improvement, REFER to the appropriate health facility. | 124 |
| IX | Dark yellow Urine no other complain | Dark Urine; No other findings | Moderate condition — Suspect dehydration | 1. Encourage adequate fluid intake. 2. Review in 2 days. 3. Rule out severe Malaria by mRDT test. | 124 |
| X | Painful, urination with or without frequent, cloudy urine or fever | Temp > 37.50C; Protein in Urine; painful Micturition | Moderate condition — Suspects glomerulonephritis | 1. Encourage fluids. 2. Give Paracetamol tablet or suppository; Syrup Paracetamol (120mg/5ml): a. 2mths–2yrs 2.5ml 8hourly for 3days; b. 2–5 years 5ml 8hourly for 3days. 3. Give Syr. Cotrimoxazole (240mg/5ml): a. 2–12mths 2.5ml 12hourly for 5days; b. 1–5yrs 5ml 12hourly for 5days. 4. Review in 2 days. 5. If no improvement REFER to the appropriate health facility. | 124 |
| XI | Urethral and/or Vaginal discharge with painful micturition | Urethral/vaginal discharge | Moderate condition — Suspect Urethratis | 1. Risk assessment to know if child has been raped or abused. 2. Syrup Paracetamol (125mg/5ml): a. 2mths–2yrs 2.5ml 8hourly for 3days; b. 2–5 years 5ml 8hourly for 3days. 3. Syr. Ciprofloxacin 125mg 12hourly for 5days. 4. See syndromic management. 5. Syr. Doxycycline 25mg 12hourly for 7 days. 6. Review in 3 days. If no improvement, REFER to the appropriate health facility. | 124 |
| XII | Difficulty in passing urine | Penis blocked by tight foreskin not easily retracted; bladder full | Moderate Condition — Suspect phimosis constriction produce | 1. Circumcise immediately, following standard procedure (see appendices for procedure) | 125 |
| XIII | Abnormal Genitalia | Undescended testis; Imperforate hymen; Hermaphrodite; Large clitoris; Hydrocoele; Abnormal (penial opening(s) | Mild or Moderate condition — Suspect congenital malformation | 1. Explain findings to mother and re-assure her. 2. REFER to the appropriate health facility. | 125 |

> **Source anomalies:** row VIII prints "Temp = 27.50C" (physiologically implausible; likely 37.5 °C); row IV's Metriphonate instruction is ambiguous (100 mg/kg vs per tablet, and "3–5yrs" sits outside the dose statement); row XIII mixes a "Mild or Moderate" dual judgement with a single action; row XII instructs immediate circumcision with a procedure reference to "appendices" not present in this extract.

### 2.28.5 Health Education — Advise Mother/Caregiver on:

1. Personal hygiene.
2. Drug compliance.
3. Proper parental care and supervision of the child.
4. Adequate fluid intake.
5. Importance of taking home-based records on child's visitation the clinic or hospital.

---

## 2.29 ARMS AND LEGS DISORDERS

**Source:** printed page 126 (continues).

### 2.29.1 Overview

Deformities of the arms and legs, if not corrected early could lead to permanent disabilities. The deformities or swellings may be due to bruises, Fractures or a dislocation. It is important to test for normal movement of the parts whenever there is a history of injury, swelling or deformity. Swelling of a joint may be due to a sprain of the tenders surrounding the joint. Sickle cell disease may also be a cause of pain in the arms, legs and the hip bone. Tuberculosis can occur in the joints. Polio can seriously affect one or both legs of arms first causing weakness then wasting, or paralysis. Diabetes Mellitus may cause tingling sensation and numbness of the fingers and toes. Foot ulcer that fails to heal and black discoloration of toes and feet (Gangrene).

### 2.29.2 HISTORY (as printed)

1. What is the problem? When did it begin?
2. Was there an accident or injury?
3. If an injury, has the child been able to use the part since the injury?
4. Is there any pain or tingling or numbness? Is it recurrent?
5. Is there fever?
6. Is the child a stickler?
7. Is the child passing excessive urine?
8. Is the child having excessive thirst?

### 2.29.3 EXAMINATION / ACTIONS (as printed)

1. General appearance: ill looking, wasted or deformed
2. Limb: a. Deformity; b. Swelling c. Bleeding d. Fracture; e. Tenderness f. Warmth; g. Loss of function h. wasting
3. Eyes: jaundice
4. Temperature: check and record.
5. Haemoglobin: estimate and record.
6. Urine: sugar and colour

### 2.29.4 Decision table

| # | FINDING ON HISTORY | FINDINGS ON EXAMINATION | CLINICAL JUDGEMENT | ACTION | Page |
|---|---|---|---|---|---|
| i | Inability to move arm and/or leg, | Unable to move and feet | Severe condition — Suspect Polio Paralysis or Sickle cell disorder | 1. Refer immediately to the appropriate health facility and follow up. 2. If polio notify the appropriate PHC authority | 126 |
| ii | History of fall from a height, pain, swelling broken bone | Pain and tenderness; Swelling; Lower limb hanging; Inability to move limb | Severe condition | 1. Immobilize the limb. 2. Syrup Paracetamol (125mg/5ml): a. 2mths–2yrs 2.5ml 8hourly for 3days; b. 2–5 years 5ml 8hourly for 3days. 3. Review in 3 days. If no improvement, refer immediately to appropriate health facility | 126 |
| iii | History of sickle cell disease, severe joint and abdominal pain, swelling on digits, especially of fingers, toes, back of hands and feet | Intense pain; Swollen fingers, toes, back of hands and feet; HB below 10 gms; Temp > 37.5°C | Severe condition — Suspect sickle cell disease in crises | REFER immediately in a comfortable position to the appropriate health facility | 126 |
| iv | Swelling of joints | Tenderness of the affected joint; Swelling of the joint. | Moderate condition — Suspect juvenile Arthritis | 1. Immobilize the limb give Syrup Paracetamol (125mg/5ml): a. 2mths–2yrs 2.5ml 8hourly for 3days; b. 2–5 years 5ml 8hourly for 3days. 2. Susp Ampicillin + cloxacillin 250mg/5ml: a. 2–12mths 2.5ml 6hourly for 5days; b. 1–5years 5ml 6 hourly for 5days. 3. Review in 3 days, if no improvement. REFER to the appropriate health facility for investigations. | 127 |
| V | Deformity of leg with difficult in Walking | Club foot, leg walking with difficulty | Moderate condition — Suspect birth defect | 1. **REFER** to the appropriate health facility for assessment | 127 |

### 2.29.5 Health Education — Advise Mother/Caregiver on:

1. Prevention of accidents
2. Genetic counseling
3. Adequate nutrition (Calcium rich food)
4. Importance of taking home-based records on child's visitation the clinic or hospital

---

## 2.30 CHANGES IN ALERTNESS AND BEHAVIOUR

**Source:** printed page 128–129.

### 2.30.1 Overview

Changes in alertness and behavior mean that the client does not act normal. He may be drowsy or unconscious or give a history of fainting. Big changes such as unconsciousness or delirium are easy to identify. Small changes such as drowsiness and decreased alertness are not easily noticed. If the client is not alert or is drowsy, it may not be noticed easily if this happens, the client may not receive treatment and could come back later in more serious condition. Therefore, careful observation of client is important.

### 2.30.2 HISTORY (as printed)

1. How long has the child been like this?
2. Did anything happen to the child? Any injury?
3. Did the child have a fit or convulsion, or is the child clumsy?
4. Has any medication been given?
5. Has the child been ill otherwise?
6. Has the child had fever, diarrhoea, vomiting or ear pain?
7. Has the child been drinking more recently???
8. Has the child been urinating more frequently?
9. Was there any difficulty with the pregnancy or delivery?
10. Was the child jaundiced at birth or shortly after?
11. Has the child been frothing in the mouth or passing urine when he faints?

### 2.30.3 EXAMINATION / ACTIONS (as printed)

1. General appearance: (especially for alertness and irritability), sign of trauma.
2. Chest: respiratory rate, lower chest in-drawing.
3. Neck: stiffness
4. Head: fontanelle for bulging, signs of injury.
5. Ears: pus, redness or perforation of the drum.
6. Limbs: arms and legs for abnormal movements.
7. Temperature: check and record
8. Haemoglobin: estimate and record.
9. Urine: test for protein, sugar, acetone.

### 2.30.4 Decision table

| # | FINDING ON HISTORY | FINDINGS ON EXAMINATION | CLINICAL JUDGEMENT | ACTION | Page |
|---|---|---|---|---|---|
| I | Unconscious or difficult to wake, Irritable, abnormal movements of arms and Legs | Irritable; No stiffness; Uncontrollable | Severe condition — Suspect Head Injury | 1. REFER immediately to the appropriate health facility. | 128 |
| II | Unconscious with: a) fever b) difficult to arouse c) confusion d) more irritable than normal e) abnormal movements of arms and legs | *(carried from row I single examination cell)* | Severe condition — Suspect severe malaria | 2. Conduct mRDT, if POSITIVE, give pre-referral treatment for severe malaria | 128 |
| III | *(continuation of the unconscious/febrile complex)* | *(as above)* | Severe condition — Suspect epilepsy | 3. Refer immediately to the appropriate health facility | 128 |
| IV | *(continuation of the unconscious/febrile complex)* | *(as above)* | Severe condition | 4. REFER immediately to the appropriate health facility | 128 |
| V | Child faints suddenly but is arousable | Child disoriented; Weak child; Acetone in urine | Severe condition — Suspect Hypoglycemia | 1. Give child sugar or glucose at once and let him rest for 30mins. 2. If no improvement, REFER to the appropriate health facility. 3. If improved, advise on proper feeding. 4. Review next day. | 128 |
| VI | Fainted (fit) once or twice with or without fever or frothing from mouth or family history of epilepsy | Conscious; Normal temperature; No fits | *(clinical judgement cell not printed for this row)* | 1. Explain condition to mother. 2. Phenobarbitone (15mg/5ml): 0–5mths 1ml 12hourly for 7days; 6mths–5yrs 2.5ml 12hourly for 7days. 3. Review in 7 days. 4. Assess medication, if improved, resupply. 5. If no improvement, REFER. | 129 |

> **Structural ambiguity for regulators:** in the page-128 table the "FINDING ON HISTORY" column lists four stacked history complexes (I–IV) while the judgement column pairs five distinct labels (Head Injury, severe malaria, epilepsy, "Severe condition", plus juvenile-style blanks) and the action column is one numbered list 1–5 spanning all rows. The row-to-judgement-to-action alignment across I–IV is therefore not one-to-one on the printed page. Row VI (page 129) has history, examination and action but **no** printed clinical judgement.

### 2.30.5 Health Education — Advise Mother/Caregiver on:

1. Prevention of injuries
2. Compliance with prescribed drug regimen
3. Avoidance of self-medication
4. Healthy home environment
5. Proper parental care and emotional support
6. Need for therapy as appropriate
7. Importance of taking home-based records on child's next visit to the clinic or hospital

---

## 2.31 POISONING

**Source:** printed page 130 (continues).

### 2.31.1 Overview

A poison is a toxic substance which enters the body through swallowing, breathing, absorption through the skin or mucous membrane or infection. Poison may be accidental, suicidal or homicidal. An overdose of a medicinal drug may act as poison e.g. overdose of aspirin. It is common for children under 5 years of age to accidentally ingest medicine not prescribed for them or over dosage of prescribed drugs; alcohol (gin), kerosene, petrol or corrosive substance e.g. acid, lead or bleach.

### 2.31.2 HISTORY (as printed)

1. What is the problem?
2. What was the substance taken? How much of it? When was the poison taken?
3. Has any medication been given (modern or traditional)?
4. Has the child vomited? Is there blood in the vomitus?

### 2.31.3 EXAMINATION / ACTIONS (as printed)

1. Try to examine poison container
2. General appearance: consciousness, alertness, pallor, Cyanosis
3. Eye: size and reaction of pupils to light
4. Chest: respiration rate, difficulty, lower chest in drawing, deep and sighing
5. Abdomen: tenderness, rigidity
6. Mouth: burn, bleeding, dribbling, colour of membrane
7. Pulse: check rate, volume, and record
8. Temperature: check and record

### 2.31.4 Decision table

| # | FINDING ON HISTORY | FINDINGS ON EXAMINATION | CLINICAL JUDGEMENT | ACTION | Page |
|---|---|---|---|---|---|
| i | Ingestion of any of the following, gin, medicine, not prescribed. | Irritable, Restless, No Mouth burns or swelling; May or may not be warm to touch | Moderate condition — Suspect poisoning | 1. Identify the poison. 2. do not induce vomiting. 3. give milk drink or Mist magnesium trisilicate 5–10mls 8hourly for 3 days. 4. give activated charcoal. 5. review after four hours. 6. if no improvement, REFER to the appropriate health facility. | 130 |
| ii | Ingestion of poison with history of convulsion. | Irritable, restless, may or may not be convulsing | Moderate condition / Moderate to severe condition — Suspect substance poisoning | 1. IM Paraldehyde 1–3ml stat. 2. Gastric lavage/washout. 3. Tab. Phenobarbitone 15mg 12hourly for 3 days. 4. Give activated charcoal. 5. Review in 3days, if no improvement, REFER appropriately. | 130 |
| iii | Ingestion of petrol or kerosine or corrosive substance e.g. alkali, caustic soda and acid | No mouth burns and swelling; Irritable, swelling and mouth burns | Moderate condition / Moderate to severe condition — Suspect substance poisoning | 1. Do NOT induce vomiting. 2. Give enema saponis. 3. Give Amoxicillin 250mg stat. 4. Refer immediately to the appropriate health facility. | 130 |
| iv | Aspirin poison with or without fever or other signs | Temp. normal or above 37.50c; Irritable; Thirsty; Restless | *(judgement cell not printed for this row)* | 1. Do not induce vomiting. 2. Give milk, drink or mist magnesium Trisilicate. 3. Give plenty of fluids. 4. Give activated charcoal. 5. Review daily until better. | 130 |

> **Alignment ambiguity:** rows ii and iii share merged judgement cells carrying two alternative severity labels ("Moderate condition" and "Moderate to severe condition"); row iii's examination column contains both the petrol/kerosene finding ("No mouth burns and swelling") and the corrosive finding ("swelling and mouth burns") without separating which history maps to which; row iv has no printed clinical judgement.

---

| v | Ingestion of petrol or kerosine or corrosive substance e.g. acid, herbicides, insecticides, rodenticides etc | Irritable; Swelling and mouth Burns | Severe condition — Suspect lead / corrosive poisoning | 1. Do not induce vomiting. 2. Give enema e.g. soap. 3. Give IM Cloxacillin for 5 days: 0–5mths 0.25ml daily for 5 days; 6–11mths 0.5ml daily for 5 days; 1–5yrs 1ml daily for 5 days. 4. Mist magnesium Trisilicate 5mls 8hourly for 5days. 5. Give activated charcoal. 6. Review in 4 hours. If no improvement, REFER to the appropriate health facility. | 131 |

> **Duplicate-row note:** row iii (p.130) and row v (p.131) both cover petrol/kerosene/corrosive ingestion but differ sharply — row iii is "Moderate / Moderate to severe" with enema saponis + Amoxicillin 250mg stat and immediate referral; row v is "Severe" with IM Cloxacillin for 5 days + magnesium trisilicate + activated charcoal + 4-hour review. Retrieval for corrosive ingestion will surface both.

### 2.31.5 Health Education — Advise Mother/Caregiver on:

1. Prevention of home accidents especially by ingestion
2. Proper storage and labeling of drugs, various liquids and solvents
3. Importance of taking home-based records on child's next visitation to the clinic or hospital.

---

## 2.32 EMERGENCY CONDITIONS

**Source:** printed page 132–133.

### 2.32.1 Overview

Children 2 months to 5 years can be life threatening and should be treated promptly to save life. There should be no hesitation in asking for or making referral where necessary. Severe acute fever, diarrhea, malnutrition, child poisoning, conjunctivitis, epilepsy, choking and some of the common anaphylaxis are emergency situations and should be treated as soon as possible to save the life of the child.

### 2.32.2 HISTORY (as printed)

1. What is the problem with child?
2. Is there fever, vomiting, diarrhoea or abdominal pain?
3. Is there history of convulsion or unconsciousness?
4. Is there history of poisoning?
5. Is the child having difficulty in breathing or choking?
6. Is there family history of asthma?
7. Is the child allergic to known substances or food?
8. Is there decrease in urine output?

### 2.32.3 EXAMINATION / ACTIONS (as printed)

1. General appearance: ill looking, alert, unconscious, convulsing, dehydrated.
2. Temperature: check and record
3. Eye: Sunken
4. Mouth and lips: Dryness
5. Chest:
   (a) Respiratory rate: check and record
   (b) Wheezing, crepitation
6. Skin: dryness, dehydration

### 2.32.4 Decision table

| # | FINDING ON HISTORY | FINDINGS ON EXAMINATION | CLINICAL JUDGEMENT | ACTION | Page |
|---|---|---|---|---|---|
| I | Acute fever with temperature above 38.5 °C and child convulsing | High temperature above 38.5 °C and convulsing | Severe condition — Suspect Acute Haemorrhagic fever | 1. Tepid sponge. 2. Give paracetamol suppository. 3. REFER immediately to the appropriate health facility. | 132 |
| II | Acute diarrhea with severe dehydration / loose stools, unable to pass urine | Severe dehydration with symptoms as drowsiness, confusion, passing little urine | Severe condition — Acute diarrhea | 1. Give Lo-ORS. 2. REFER immediately to the appropriate health facility. | 132 |
| III | Fatal child poisoning from medicines, iron pills, cleaning products, pesticides | *(no examination findings printed)* | Severe Condition — Suspect Child poisoning | 1. REFER immediately to the appropriate health facility. | 132 |
| iv | Paediatric conjunctivitis with inflammation, redness, and discharge. | Child with inflamed eyes, redness, and discharge | Severe condition — Suspect conjunctivitis | 1. Give I dose of appropriate antibiotics. 2. REFER immediately to the appropriate health facility. | 132 |
| v | Severe seizure in children | Unconscious and convulsing | Severe condition — Suspect epilepsy | 1. REFER immediately to the appropriate health facility. | 132 |
| vi | Anaphylactic reaction to food, medications, allergens | • cutaneous manifestations: urticaria, pruritus, angioedema and flushing • cardiovascular: dizziness, hypotension and syncope • GI: Nausea, vomiting, diarrhea, abdominal pain | Severe condition — Suspect Anaphylaxis | 1. Give injectable epinephrine 1:1000, 0.01mg kgs, 0.01mg/kg into the lateral thigh, may repeat every 5–10 mins if symptom persist to all children with signs and symptoms suspicious of anaphylaxis before arrival to hospital. 2. REFER immediately to the appropriate health facility. | 132 |
| VII | Choking with breathlessness | • Bluish skin color • Difficulty breathing - ribs and chest pull inward • Loss of consciousness if blockage is not cleared. Inability to cry or make much sound • Weak, ineffective coughing • Soft or high-pitched sounds • While inhaling | Severe condition — Suspect choking | 1. If your child is not coughing forcefully or does not have a strong cry, follow these steps: 2. Lay the infant face down, along your forearm. Use your thigh or lap for support. Hold the infant's chest in your hand and jaw with your fingers. Point the infant's head downward, lower than the body. 3. Give up to 5 quick, forceful blows between the infant's shoulder blades. Use the palm of your free hand. 4. If the object does not come out of the airway after 5 blows. 5. Turn the infant face-up. Use your thigh or lap for support. Support the head. 6. Place 2 fingers on the middle of his breastbone just below the nipples. 7. Give up to 5 quick thrusts down, compressing the chest 1/3 to 1/2 the depth of the chest. 8. Continue 5 back blows followed by 5 chest thrusts until the object is dislodged or tired infant loses alertness (becomes unconscious). | 133 |
| VIII | Acute asthma attack with wheezing, cough, breathlessness | Worsening asthma condition | Severe condition — Suspect Acute asthma | 1. Give 6 puffs of blue reliever inhaler via a Spacer. 2. If no improvement within 20 minutes repeat 6 puffs. 3. If still no improvement within 20 minutes of 6 puffs, refer immediately to appropriate health facility. | 133 |

> **Alignment notes:** row III has no examination findings printed (history-only judgement). Row VI's epinephrine dosing cell is internally garbled — "1:1000, 0.01mg kgs, 0.01mg/kg" gives the same figure twice in two notations. Row VII's action list is a numbered list where items 4 and 6 are not steps but conditional/positional clauses; numbering is as printed.

### 2.32.5 Health Education — Advise Mother/Caregiver on:

1. Compliance with prescribed drug regimen.
2. Avoidance of self-medication.
3. Healthy home environment.
4. Proper parental care and emotional support.
5. Importance of taking home-based records on child's next visit to the clinic or hospital.

---

## 2.33 HIGH RISK GROUPS (ORPHANS AND VULNERABLE CHILDREN)

**Source:** printed page 134.

### 2.33.1 Overview

An orphan is a child (0–17 years) who has lost one or both parents. A vulnerable child is one who, due to circumstances of birth or immediate environment, is prone to abuse or deprivation of basic needs, care, and protection, and thus is disadvantaged relative to his or her peers (FMWA&SD, 2008). A vulnerable child may lack access to education, health, and other social support, have a chronically ill parent, live in a household with terminally or chronically ill parent(s) or caregiver(s), live outside of family care (with extended family, in an institution, or on the street), or be infected with HIV. Additionally, a vulnerable child includes those in need of alternative family care, those who are sexually abused or neglected, children in hard-to-reach areas, children with mental disabilities, children affected by armed conflict, and children in need of legal protection. Most current interventions focus on Orphans and Vulnerable children (OVC) aged 6–17 years, often excluding children under five years old. In Nigeria, various organizations are involved in OVC work, including international NGOs (mainly USG and Global Fund implementing partners), local NGOs, faith-based organizations (FBOs), and community-based organizations (CBOs). Some of the main international NGOs involved in OVC work include the Columbia University International Center for AIDS Care and Treatment Programs (CU-ICAP), Catholic Relief Services (CRS), Center for Development and Population Activities (CEDPA), and Winrock International AIM.

### 2.33.2 HISTORY (as printed)

1. How old is the child? Who is the child living with?
2. Is the child sick or well?
3. If sick, what kind of illness?
4. If well, who is taking care of the child?
5. Is the mother or father alive both or one?
6. Is the mother both parents HIV/AIDS before death
7. Has the child been sexually abused, and you are sick as result of that?

### 2.33.3 EXAMINATION / ACTIONS (as printed)

1. General appearance: well-nourished, ill, tired, clean, thin, congenital abnormality
2. Immunization status: if card available, check status
3. Weight and Height: weigh, measure and record
4. Head: lice, ringworm
5. Eyes: discharge, pallor, jaundice, cataract, test of vision
6. Ears: redness, discharge, test of hearing
7. Mouth: odour, caries, missing teeth
8. Temperature: check and record

### 2.33.4 Decision table

| # | FINDING ON HISTORY | FINDINGS ON EXAMINATION | CLINICAL JUDGEMENT | ACTION | Page |
|---|---|---|---|---|---|
| i | Baby born to HIV- Infected mother and orphaned | Baby on or not on ARV | Severe/moderate/ mild — Suspect HIV | 1. REFER to the section on HIV/AIDS and treat. 2. REFER to Local and Int'l NGO's on OVC | 134 |
| II | Children 2 months to 5 years with any of the disease conditions | *(no examination findings printed)* | Severe moderate /mild — Suspect any disease condition | 1. Refer to appropriate section and treat | 134 |
| iii | Well OVC | • No abnormality | *(no clinical judgement printed for this row)* | 1. REFER to OVC NGO's for Psychosocial care. | 134 |

> **Alignment notes:** row ii is a catch-all that delegates to other chapters ("Refer to appropriate section and treat") — a genuine routing edge into every other condition chapter. Row iii has no printed judgement. Row i carries a three-way severity band ("Severe/moderate/mild") with no criteria distinguishing them.

### 2.33.5 Health Education

1. Healthy home environment.
2. Proper parental care and emotional support.
3. Counsel on need for therapy as appropriate.

---

## 2.34 SCHOOL HEALTH SERVICES

**Source:** printed page 135.

### 2.34.1 Overview

The school health services are essential in maintaining and improving the health status of members of the school community and should be available to everyone for as long as they are in the school community. School health services afford the opportunity for personal health care, screening of school food vendor, environmental health care, community mobilization, advocacy. Personal health care includes health screening for all new comers, regular health inspection and treatment for minor ailments.

### 2.34.2 HISTORY (as printed)

1. Is there any problem?
2. Which immunizations have you had?
3. What type of food do you eat? (ask about main meals and snacks)
4. How many brothers and sisters do you have?
5. Whom do you live with? (Parents, grandparents, spouse other specify)?
6. How many times do you eat in a day? Where do you get your food?
7. What type of work does your father do? Mother? You? Spouse?
8. What is your source of water?
9. What type of toilet facility do you have in your house or hostel?
10. Have you had any serious illness in the past?

### 2.34.3 EXAMINATION / ACTIONS (as printed)

1. General appearance: well-nourished, ill, tired, clean, thin, congenital abnormality
2. Immunization status: if card available, check status
3. Weight and Height: weigh, measure and record
4. Head: lice, ringworm
5. Eyes: discharge, pallor, jaundice, cataract
6. Nose: discharge, blockage, abnormality
7. Ears: redness, discharge, test of hearing
8. Mouth: odour, caries, missing teeth
9. Gum: healthy, bleeding
10. Throat: redness, inflammation
11. Chest: respiratory rate, wheezes, stridor, lower chest in drawing
12. Heart: rate, rhythm, murmur
13. Abdomen: sores, tenderness, rigidity, masses, palpable spleen and liver.
14. Skin: dryness, sores, rashes, multiple soars or wounds (think child abuse)
15. Limbs: deformity, paralysis, oedema
16. Pulse: Blood pressure: check and record
17. Urine: sugar, protein
18. Haemoglobin estimate and record
19. Temperature: check and record

### 2.34.4 Decision table

| # | FINDING ON HISTORY | FINDINGS ON EXAMINATION | CLINICAL JUDGEMENT | ACTION | Page |
|---|---|---|---|---|---|
| I | No complaints | • No abnormality | Well school child | 1. Ensure weekly regular health inspection | 135 |
| II | Any abnormal finding | *(no examination findings printed)* | Severe moderate/mild | 1. Refer to appropriate section and treat | 135 |
| III | If school food vendor is engaged | *(no examination findings printed)* | Severe moderate/mild condition | 1. Check for the following at least every six months: a. Chest X-ray; b. Sputum for AFB or Blood for widal; c. Stool for Ova; e. Treat as appropriate | 135 |

> **Alignment notes:** rows II and III both carry a flat three-way severity judgement with no examination column and no criteria. Row III's action lettering skips "d" (a, b, c, e as printed).

### 2.34.5 Health Education

*(No Health Education block is printed for 2.34 — this is the final page of the extract.)*

---

**END OF EXTRACT — printed page 135 is the last page supplied (Section Two ends here).**

## Appendix A — Decision register for the human regulator

The user's brief for this transcription was that relationships must be captured correctly and that anything confusing must be put to a human regulator rather than resolved silently. This appendix is that list. Every item is a place where **the printed source cannot be made internally consistent by transcription** — the page says what it says, and the question is what the knowledge base should *assert*.

Each item carries: what is printed, where, what this transcription currently does, and the specific ruling needed. Nothing here has been repaired. The default column states the conservative handling applied in this file and in the JSON companion, so that the knowledge base is usable before your rulings arrive.

---

### A.1 Structural defects

**R‑1 — Chapter 2.20 exists twice.** An unnumbered draft occupies printed pages 99–102 (three green sub-headings, no chapter number: "Ear Problem", "Nose Disorders", "Throat Disorders"); a numbered revision "2.20. EAR, NOSE AND THROAT DISORDER" occupies 103–108. The revision is evidenced by a repair: draft row I (mastoiditis) has **no referral step**, revision row I ends "REFER immediately". But the draft holds four rows the revision does not (IV, V, XIII, XIV).
*Default applied:* both versions are transcribed in full and clearly labelled; the draft is not discarded. *Ruling needed:* should retrieval treat the revision as superseding, with the draft-only rows retained as orphans — or should the two be merged into one row set?

**R‑2 — Chapter 2.24 "HERNIA" contains no hernia row.** All three rows (printed p.115) are rectal prolapse (i, ii) and anal fissure (iii). The examination box asks for hernia (items 3d, 4) and the overview defines hernia at umbilicus, groin and scrotum, but no decision row exists at any site, reducible or strangulated. 2.23's overview also names strangulated inguinal and umbilical hernia as a cause of abdominal pain with no row there either.
*Default applied:* transcribed as printed; no hernia management is asserted anywhere. *Ruling needed:* is the hernia row missing from this edition, and if so do you want it supplied from the 2015 edition referenced in R‑4?

**R‑3 — The same presentation is judged three different ways.** Ear discharge for more than 14 days: draft row III (p.100/104) = **Severe**, treated with 5 days amoxicillin + paracetamol + mRDT + ear wicking; draft row XIV (p.101) = **Mild**, REFER immediately, no treatment; revision row XVI (p.108) = **Moderate**, REFER immediately, no treatment. The revision prints both III and XVI.
*Default applied:* all three rows survive; the JSON carries a `conflict_group` edge linking them. *Ruling needed:* which severity governs?

**R‑4 — A typesetter's note is printed as clinical content.** Chapter 2.22 (p.112), CLINICAL JUDGEMENT cell: "*Moderate Clinical judgement for i. and iii should be separated, also insert tables (three rows) in i to iii action be included too see page 105 of 2015*". This is an author's instruction to the editor, printed inside the judgement column, referring to **page 105 of the 2015 edition**, which is not in this extract.
*Default applied:* preserved verbatim, typed as `defect`, explicitly excluded from any clinical judgement. *Ruling needed:* can you supply the 2015 page 105 content and the three missing action tables for 2.22?

**R‑5 — Row-numbering is broken in six chapters.** 2.12 prints I, "I.", III (no row II). 2.13 switches between i/ii/III/v/VI/VII/VIII. 2.16.3 prints I, II, "i.", IV. 2.20 revision jumps I–XIV then **XVI** (no XV) and its row VIII restarts numbering inside the action cell. 2.21 has an unnumbered oral-tumour row with a blank history cell beneath row V. 2.23 switches i/II/III/iv/V.
*Default applied:* row labels reproduced exactly, with the gaps noted inline. *Ruling needed:* none required for retrieval — recorded so that row IDs are never assumed contiguous.

---

### A.2 Content the source promises but does not deliver

**R‑6 — Chapter 2.19 "EYE DISORDERS" has only two rows, both injuries** (trauma, chemical burn). The overview promises bacterial/viral infection, foreign body and vitamin A deficiency; the history asks about foreign body (item 8) and vitamin A foods (item 12); the examination lists Bitot's spots and cloudy cornea. No row exists for conjunctivitis, foreign body, xerophthalmia, squint or cataract.

**R‑7 — Chapter 2.20 manages ears only.** Despite the title and three examination blocks, no row treats nose or throat in the draft; the revision adds tonsillitis, pharyngitis, sinusitis, epistaxis, nasal foreign body and URTI, but **diphtheria (revision row V) has no antitoxin and no antibiotic** — only IM paracetamol and REFER, in both versions.

**R‑8 — Chapters with blank action cells.** 2.13 row IV (pyoderma) and row VIII (heat rash) have entirely empty ACTION cells; 2.16.2 row V ("Bleeding from circumcision") is a verbatim duplicate of 2.16.1 row V with a blank action cell.
*Default applied:* blank cells marked `*(blank in source)*`. *Ruling needed:* should these fall back to the neighbouring sibling row's regimen (as printed for pyoderma in 2.15 row IV, which offers the same gentian-violet/antibiotic pattern), or remain unmanaged?

**R‑9 — Two chapters offer normal-value tables and nothing else.** 2.17 row VII (head circumference: 1m 33–37cm, 6m 41–46cm, 12m 45–50cm) and 2.22 examination item 8 (heart rate: 0–1y 120, 1–2y 110, 2–4y 100, 4–8y 90) have no named condition. 2.22's table runs to 8 years although Section Two covers under-fives.

---

### A.3 Rules that contradict each other across chapters

**R‑10 — Vitamin A appears in four incompatible forms.** A linear restatement (<6m 50,000 / 6–11m 100,000 / 12m–5y 200,000 IU) in 2.12 row II; an unreadable two-column table in 2.12 row I whose youngest band receives the smaller value; a corrupted table in 2.12 row III ("aAge", stray 50,000 IU row); and **no dose at all** in 2.10 rows I–III and 2.11 ("Give Vit A").
*Default applied:* the linear restatement is treated as authoritative and the others flagged. *Ruling needed:* confirm the single canonical Vitamin A rule and its age bands.

**R‑11 — Promethazine is asserted three ways:** 2.14 row ii "0.25ml IM stat 6.5mg"; 2.16.2 row II "6.5 mg stat"; 2.20 revision row XI "0.15ml stat then…" (truncated, no interval).

**R‑12 — Adrenaline is asserted three ways:** 2.14 row ii (destroyed four-column table flattened into two lines); 2.16.2 row III (subcutaneous 0.05 / 0.1 / 0.15ml by age); 2.32 (emergency chapter). None agree on route.

**R‑13 — Benzyl penicillin appears in three separate stacked tables, each corrupted differently:** 2.15 (volume/IU scales stacked), 2.17 row VII (½/1/2ml against 50,000/100,000/200,000u), 2.18 row II ("50,00 / IU" — broken units cell).

**R‑14 — Ascorbic acid has four regimens:** 100mg/5ml syrup (2.20 rows VII, XI, XII, XIII, XIV), a 50mg tablet (2.20 row VIII), and separate entries in 2.15 and 2.16.2.

**R‑15 — Paracetamol age bands drift row to row.** 2.20 draft row II bands 2m–**3y** at 2.5ml while the adjacent row III bands 2m–**2y**; 2.16.3 row IV gives ½ tab (125mg) for 1 month–2 years where rows I–III give ¼ tab.

**R‑16 — Amoxicillin for bites does not exist.** 2.16.2 rows I (dog bite) and IV (human bite) print "**AMXDOSAGE**" as an action step. The same placeholder appears as "AMX DOSAGE" in 2.16.3 and "AMX-DOSAGE" in 2.17 row VI — four chapters, no dose anywhere.
*Default applied:* typed as `drug_dose_unresolved` with the placeholder preserved verbatim. *Ruling needed:* supply the dose, or confirm these conditions are referral-only.

**R‑17 — Fever threshold drifts:** 37.5 °C is the section norm (2.3.1) but 2.8 row VI uses **>37.0 °C**, 2.18 row IV prints "Temp 37. 5DC", and 2.20 draft row XIII prints the tautology "Temp less than or greater than 37.50C".

**R‑18 — Antibiotics for non-bacterial conditions.** 2.21 row IV is *viral* gingivitis treated with metronidazole **and** amoxicillin; 2.21 rows I–IV all print the same triple regimen regardless of severity; 2.24 row ii gives cotrimoxazole for diarrhoea, a plan absent from 2.6.

**R‑19 — Copy-paste contamination between chapters.**
- 2.8 row ii (anaemia) carries 2.4's paraldehyde anticonvulsant regimen, numbering starting at "6."
- 2.13 row IV and 2.14 row IV both carry "wash with appropriate medicated soap… crusted lesions" text from each other; 2.14 row IV adds "2 tabs 2 bd for **5 years**" (a duration that reads as a mis-typed quantity).
- 2.16.2 row V duplicates 2.16.1 row V wholesale.
- 2.16.3's Health Education includes "Protection from bites/stings" carried from 2.16.2.
- 2.23's Health Education includes "Genetic counseling" carried from 2.9.
- 2.23 row iv's judgement "Suspect injury to spleen" is copied from row ii although its findings are rigidity + increased bowel sound — a surgical abdomen routed to a splenic-injury label.
- 2.21 examination item 3d reads "Chest: lining"; 2.13 examination item 5 is a verbatim duplicate of item 4; 2.21 history items 10 and 11 are exact duplicates.

**R‑20 — Logic reversals.** 2.17 row IV: "Give mRDT **is negative**, give Benzyl penicillin stat" (inverted). 2.15: "T.T 0.5ml stat: immunized in last 18 months" (the immunised case gets the toxoid). 2.14 row IV prints "Cotrimoxazole **OR** Amoxicillin" without a discriminator.
*Default applied:* preserved as printed and flagged; the knowledge base never infers the corrected logic.

---

### A.4 Broken internal pointers

Recorded because a RAG system will otherwise follow them into nothing:

| Pointer as printed | Chapter | Problem |
|---|---|---|
| "see dosage in **section 2.2**" | 2.8 row IV | 2.2 is the well-child chapter; ACT dosing is in 2.3 row II / 2.32 row III |
| "Treat as **3 above**" | 2.15 rows IV, V | rows IV/V are "Moderate to severe" with a shock sign yet route to the <9% regimen |
| "**table 1**" | 2.11 row II | no table 1 exists in the extract |
| "**APPENDIX====**" | 2.6 examination item 13 | appendix not in the extract |
| "**page 105 of 2015**" | 2.22 judgement cell | different edition (see R‑4) |
| "REFER to **Malnutrition section**" / "**REEFER** to HIV section" | 2.11 row IV | the latter is self-referential: the row is in the HIV chapter |
| "refer to **section on Malaria treatment**" | 2.6, 2.20, 2.32 | no chapter numbered "malaria" in Section Two — the malaria content is 2.32 |
| "**Treat as 4 above**" | 2.8 row VI | ambiguous: row IV, or action step 4? |

---

### A.5 Text-level corruptions carried in the transcript

Preserved as printed, with the probable reading given once: AGT→ACT, ROT→RDT, Irritate→Initiate, Director→Directly, REEFER→REFER, uvulecotomy→uvulectomy, crape→crepe, naidded→?, postular→pustular, Ioroxane→loroxane, Whitfields→Whitfield's, "close"→dose, "37. 5DC"→37.5 °C, "Hypothermia-G1°C"→<35 °C, "1 h 92g RUTF"→?, "Age <or> 6months"→?

---

### A.6 Rulings requested before the graph is treated as final

Five rulings were put to the human regulator. **Three are settled** (R‑1, R‑2, R‑16), **two remain open** (R‑3, R‑10), and R‑4's missing material was not supplied. The rulings are advisory annotations on top of the transcript and do not alter any transcribed source text.

| Item | Ruling given | Effect on the knowledge base |
|---|---|---|
| **R‑1** — two 2.20 versions | *Revision governs, draft archived* | The numbered revision (pp. 103–108) is authoritative for retrieval. The unnumbered draft (pp. 99–102) is retained as an archived chapter object; its four draft-only rows (IV, V, XIII, XIV) are labelled superseded and must not be used for clinical routing. |
| **R‑3** — severity of ear discharge >14 days | *No preference given* | All three judgements remain live and linked as conflict group CG‑1: Severe with amoxicillin (draft row III), Mild with immediate referral (draft row XIV), Moderate with immediate referral (revision row XVI). Retrieval must surface the conflict rather than pick one. This remains an open ruling. |
| **R‑2** — 2.24 hernia chapter has no hernia row | *Leave empty, flagged* | Transcribed exactly as printed. The chapter keeps its high-severity defect record stating that this edition contains no hernia management content. Retrieval should answer "the source does not state this", never interpolate. |
| **R‑10** — canonical Vitamin A rule | *No ruling given* | The 2.12 row II linear restatement remains the default authority, with the three rival forms (2.12 rows I and III, and the dose-less "Give Vit A" in 2.10 and 2.11) flagged. Open. |
| **R‑16** — amoxicillin dose for bites | *Mark unresolved* | All four `AMXDOSAGE` rows keep `kind: "placeholder"` and `dose_unresolved: true`. Retrieval reports that the source prints no quantity and routes to referral. No dose is invented. |
| **R‑4** — the 2015 page-105 material | *Not supplied* | Left as a dangling pointer, flagged `resolved: false`. |

Two items remain open and are the only ones that still block treating the graph as a validated protocol: **R‑3** (above) and **R‑10** (four incompatible Vitamin A forms across 2.10, 2.12 and 2.20). Everything else is either settled or purely documentary.

Until R‑3 and R‑10 are answered, this file and its JSON companion are internally consistent as *transcriptions* (they say what the pages say) but should not be treated as a validated clinical protocol.

---

## Appendix B — Provenance summary

| Item | Value |
|---|---|
| Printed pages transcribed | 048–135 (88 pages) |
| Chapters | 2.0 (section introduction) through 2.34 |
| Chapter headings in body | 37 (35 numbered chapters, with 2.20 appearing three times) |
| Defect records (`> Alignment anomalies` and equivalent blockquotes) | 42 |
| Register items | 20 (R‑1 … R‑20) |
| Reading method | Visual, page-image by page-image; no OCR layer in the source |
