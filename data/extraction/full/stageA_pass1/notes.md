# Stage A pass 1 — notes

Extractor: stageA_pass1. Date: 2026-12-06.

## Conventions used in every source

- `printed_name` is the item's text as printed. A name printed over several lines is joined with one space where the
  line break stands for a space. A line that breaks after "/" with no space is joined without a space (see
  jan_vishwas_act_2026).
- The item's full printed text is kept: the full stop that ends a Schedule item, words in brackets after the name
  (abbreviations, agents, serotypes, hosts), and printed note markers that the text layer attaches to the name
  (USDA † * ^; CDC footnote numbers, written as superscript digits, e.g. `Lyme disease⁸`). The markers refer to notes.
  They are not part of the disease names. Leading item numbers and the "–" / "•" bullets are not copied.
- A group heading is not written as a row. One exception: Directive 2003/99/EC Annex I part B point "4. Other zoonoses
  and zoonotic agents" is printed with no items under it, so it is written as a row (proposed as a slot).
- Brackets that name several separate diseases or agents of a group got one row for the group item and one row for
  each name in the brackets: IHR "Viral haemorrhagic fevers (Ebola, Lassa, Marburg)"; USDA Simbu serogroup (Akabane
  virus, Schmallenberg virus); USDA Megalocytivirus pagrus 1 (ISKNV, TRBIV†, RSIV†, which carry their own markers);
  the CDC footnote sub-lists (footnotes 1, 2, 3 and 6); EU Decision 2018/945 "Chlamydial infection, including
  Chlamydial lymphogranuloma (venereum) (LGV)" and "STEC/VTEC infection, including Haemolytic-uraemic syndrome (HUS)".
  Brackets that only list the agents of one disease were not split. Examples are Brucella spp., the MTBC members,
  Theileria spp., the Trypanosoma spp. and the mange mites.
- Names printed as examples of a slot got their own rows in the same list part as the slot (IDSP ToT
  "Brucellosis", "Chandipura virus disease" and "Undiagnosed haemorrhagic fevers"; IHR "dengue fever", "Rift Valley
  fever" and "meningococcal disease").
- `disease_id` is filled only when a `name_variant` in data/disease_synonyms.csv equals the printed name. Letter case,
  leading and trailing punctuation, repeated spaces and typographic quotes and dashes are ignored, as in
  src/zrh/stage_a.py `name_key`. Every other row has a `proposed_id` only.

## Residual check failures (the checker cannot print OK)

`python -I src/04a_check_stage_a.py data/extraction/full/stageA_pass1` reports 26 problems. Each is
"printed_name is not on page". I re-read each page as a rendered image of the registered PDF. In each case the name
is printed as written in the csv, but the page's text file does not hold it. I did not change any name to make it
pass:

- tiwari_2025_priority_zoonoses: all 10 rows. Every text file p001-p014 is empty, and there are no .ocr.txt files.
  The PDF (a "Microsoft Print to PDF" copy) has no text layer: the glyphs are vector paths. I rendered page 1 to an
  image and copied the 10 names from the Abstract (Results).
- pcicda_act_2009_gazette: 9 rows. The pages are image-only, and the OCR text misreads these names, so the csv holds
  the names as read from the page image:
  - p13: OCR "ofewes" for "of ewes", "Trypanosomaevansi" for "Trypanosoma evansi", "(. gallisepticum)" for "(M.
    gallisepticum)", and "mycoplasmasis (7. synoviae)" for "mycoplasmosis (M. synoviae)".
  - p14: OCR "ofcarp" for "of carp", "Bacteria!" for "Bacterial", "Marieilia" for "Marteilia", and "Mikrocyios" for
    "Mikrocytos".
  - p15: OCR "Aphanomycesastaci" for "Aphanomyces astaci".
- who_ihr_2005_consolidated: 3 rows on p47. Annex 2 is a flow-chart image (OCR only):
  - The OCR reads "Poliom yelitis" for "Poliomyelitis".
  - In "Human influenza caused by a new subtype" and "Severe acute respiratory syndrome (SARS)", the OCR mixes in
    lines from the middle box.
- cdc_nndss_nnc_2026: 3 rows. The text layer mixes table cells:
  - p2 "Viral hemorrhagic fevers²" (extremely urgent part)
  - p6 "Rabies, animal"
  - p6 "Salmonellosis (excluding S. Typhi infection and S. Paratyphi infection)"
- jan_vishwas_act_2026: 1 row on p140. The item is "Echinococcosis/hydatidosis/granulosis/multiloculosis.". The line
  breaks after "granulosis/" with no space, and the checker joins the break with a space.

## tiwari_2025_priority_zoonoses
- Pages read: p1 (Abstract, Results: "the following top 10 priority zoonotic diseases"). I also looked at Textbox 2
  (p6, the 40 diseases considered) and Table 4 (p10, normalized scores for the 40 diseases). Only the 10 national
  priority zoonoses were listed, as the task asks. Read from the rendered page image because the text files are
  empty (see above).
- Lists not found or read: none.
- Items not copied cleanly: none on the image. None of the names can be checked against the text, because the text
  files are empty.

## idsp_pform_casedef_2024
- Pages read: p1-p15 (34 items: 1-5 p1, 6-8 p2, 9-12 p3, 13-15 p4, 16-18 p5, 19-20 p6, 21-22 p7, 23-24 p8, 25-26 p9,
  27-28 p10, 29-30 p11, 31-32 p12, 33 p13, 34 p14; p15 = acknowledgement).
- Lists not found or read: none.
- Items not copied cleanly: none.

## idsp_lform_casedef_2024
- Pages read: p1-p17 (35 items on p1-p15; p16 = Annexure 1 influenza kits, not a disease list; p17 =
  acknowledgement).
- Lists not found or read: none.
- Items not copied cleanly: none.

## idsp_tot_manual_2020
- Pages read:
  - P-form list ("Diseases under Presumptive surveillance", items 1-24): p40 (1-6) and p41 (7-24).
  - L-form list ("Diseases under Lab surveillance", items 1-23): p40 (1-7) and p41 (8-23).
  - Zoonotic-disease group: p39, "Core conditions under IDSP", row "Zoonotic diseases": Scrub Typhus, Anthrax, Kyasanur
    Forest Disease, Crimean Congo Haemorrhagic Fever and Leptospirosis.
- Not read as lists: the other core-condition groups on p39. Also not read: the prose sentence on p180 ("Major public
  health zoonotic disease in India are Rabies, Brucellosis, ...") and the table-of-contents and p105 heading "Zoonotic
  Disease Outbreaks (CCHF, KFD, Scrub Typhus, Leptospirosis etc)". These are text, not the IDSP zoonotic-disease group.
- Items not copied cleanly: none.

## jan_vishwas_act_2026
- Pages read: p140-p144 (serial 65, item (O), the substituted Schedule, groups (a) to (m); 148 items).
- Lists not found or read: none.
- Items not copied cleanly: none. Typos are copied as printed: "Epizootice heamorrhagic", "Trypnosomiasis",
  "(Chrysomyabezziana)", "(Westem)", "lnfection" (lower-case L), "Streptococus", "multifilis", "Bomania" and
  "regringens". (a)11 "Leishmaniasis", (a)23 "Trypnosomiasis" and (b)12 "Mycoplasmosis" have no closing full stop.
- Theileriosis is printed twice: as (b)13 on p141, and as item 12 at the top of p142, after group (c) item 11 and
  before heading (d). It is written as two rows: "Schedule group (b)" p141 and "Schedule group (c)" p142.
- (m)3 is followed by the closing quotation mark and full stop of the amending text (”.); they were not copied.

## pcicda_act_2009_gazette
- Pages read: p12-p15 (the Schedule as enacted, groups (a) to (l); 115 items). These pages have OCR text only, so
  every name was checked against the rendered page image.
- Lists not found or read: none.
- Items not copied cleanly: the 9 OCR mismatches listed above. Typos are copied as printed: "disesase" and "bettle".
  The OCR also reads the item numbers and group letters wrongly in several places, e.g. "} 2.", "1." for 18,
  "(@)", "(¢)", "{/)". These were not copied.

## woah_tahc_ch1_3
- Pages read: p1-p5 (Articles 1.3.1-1.3.9; 90 items).
- Lists not found or read: none.
- Items not copied cleanly: none. "Mycoplasmamycoides" (p2) is copied as in the text layer.

## woah_aahc_ch1_3
- Pages read: p22-p23 (Chapter 1.3, Articles 1.3.1-1.3.4; 31 items). No other part of the file was read.
- Lists not found or read: none.
- Items not copied cleanly: none.

## who_ihr_2005_consolidated
- Pages read: p47 (Annex 2 decision instrument; image-only, OCR text plus rendered image; 16 rows). p48-p49 (examples
  for the decision instrument) name no further diseases.
- Lists not found or read: none.
- Items not copied cleanly: 3 OCR mismatches (above). "Viral haemorrhagic fevers" is written as the group item, with
  Ebola, Lassa and Marburg as separate rows. "Other diseases that are of special national or regional concern" is
  written as a slot, with its three "e.g." examples as separate rows.

## eu_reg_2018_1882
- Pages read: p4-p9 (Annex table, column "Name of listed disease"; 63 items). This is the 2018 text as published (OJ
  L 308); later amendments are not in this file.
- Lists not found or read: none.
- Items not copied cleanly: none.

## eu_dir_2003_99
- Pages read: p8 (Annex I, part A and part B points 1-4; 25 rows).
- Lists not found or read: none.
- Items not copied cleanly: none. Point B.4 "Other zoonoses and zoonotic agents" has no items printed under it, and is
  written as one row (see conventions).

## eu_dec_2018_945
- Pages read: p4-p5 (Annex I, "1. Diseases" and "2. Special health issues"; 61 rows). The two special health issues,
  "Nosocomial infections" and "Antimicrobial resistance", are written as rows of list part "Annex I 2. Special health
  issues".
- Lists not found or read: none.
- Items not copied cleanly: none.

## cdc_nndss_nnc_2026
- Pages read: p1-p7 (the conditions table in three parts by notification timeliness, and footnotes 1-8; 136 rows). A
  condition printed in more than one timeliness part has one row per part, e.g. Anthrax, Botulism, Brucellosis,
  Plague, Tularemia, Viral hemorrhagic fevers and "Rabies, animal".
- Not written as rows: the dash bullets that give reporting circumstances under a condition. Examples are "Source of
  infection not recognized", "Foodborne (except endemic to Alaska)", "Infant botulism (clusters or outbreaks)",
  "Infant, sporadic cases" and "Suspected intentional release". Bulleted sub-conditions that name a condition were
  written as rows: Staphylococcus aureus VISA / VRSA, and "Zika virus disease,congenital" / ",non-congenital". The
  parent rows "Oropouche" and "Syphilis" are kept, as printed in the Condition column.
- Items not copied cleanly: 3 text-layer mismatches (above). On p2 "SARS-associated coronavirus" and the footnote
  markers are as printed. "Zika virus disease,congenital" has no space after the comma, as printed.

## usda_nlrad_2026
- Pages read: p1-p6 (Notifiable Terrestrial p2-p3, Monitored Terrestrial p4, Notifiable Aquatic p5, Monitored
  Aquatic p6; 145 rows). p1 has definitions only. It names former and renamed entries ("Turkey rhinotracheitis",
  "LPAI", "HPAI", "Virulent Newcastle disease", "Avian chlamydiosis (psittacosis)", "Duck viral hepatitis") as
  changes from the previous year. These were not written as rows.
- On p4 the Monitored Terrestrial page is set in two columns. I assigned the items to the "Caprine and Ovine"
  heading (CAE ... Salmonellosis) and to the Equine and Porcine headings, and checked this against the rendered page. The "None at this
  time" lines were not written.
- Items not copied cleanly: none. Typos are copied as printed: "herpsesvirus", "burnetti" and "genotype1".
