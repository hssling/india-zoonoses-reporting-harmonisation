# Notes: pass1, batch b10 (listeriosis, lyme_disease, lymphogranuloma_venereum, malaria, marburg_virus_disease)

## Disease names without a synonym row

none

## Registered governing sources not available as text, and the cells this made unlocated

- `ihip_casedef_manual` (human, rank 2) has no text folder. Its register note records it as RESOLVED: no separate
  manual exists and the current IHIP case definitions are the registered 2024 P- and L-form sets (ruling R68), which
  were read. It was therefore treated as available through `idsp_pform_casedef_2024` and `idsp_lform_casedef_2024`,
  and no cell was made unlocated by it. If the author rules otherwise, every human cell coded absent in this batch
  (dimension 1 for listeriosis, lyme_disease and lymphogranuloma_venereum; marburg dimensions 8-10 route; malaria and
  marburg dimension 9; malaria dimension 7 specimen) would become unlocated (manual 2.3).
- No registered NADRS / Bharat Pashudhan list or section-38 notification exists, so no animal source was missing.
  Every other governing source of both sides was among the text folders. The animal side is absent on every
  dimension for all five diseases: none of them is on the Schedule substituted by Act 8 of 2026 (jan_vishwas_act_2026
  pp140-144), and no animal governing source names any of them.

## Sources whose absence made universe cells not_classified

none (no cell is not_classified for a missing source). Two `host_stratum` cells are not_classified for a rule reason,
listed below.

## Cases where a manual rule did not settle a value or rating

- listeriosis `host_stratum` = not_classified: manual 9.5 takes the WOAH page or Terrestrial Manual chapter first,
  then a peer-reviewed review. The WOAH listeriosis page is an empty stub (DEV-11), no Terrestrial Manual chapter for
  listeriosis is among the text folders, and no record in the listeriosis PubMed capture names a domestic animal
  species as a maintenance host or as a source of human infection in a way that decides domestic versus both. The
  index lists a second WOAH page, "Listeriosis (L. monocytogenes) in wild animals", that is not captured.
- lymphogranuloma_venereum `host_stratum` = not_classified: no WOAH page or chapter exists (index), and no captured
  peer-reviewed review addresses an animal host. Its zoonotic status rests only on Taylor 2001 recording Chlamydia
  trachomatis as zoonotic (agent-level, 9.3 primary rule with woah=no_page).
- listeriosis `zoonotic_ref` woah=no_page: the captured page carries the heading "Links to Code and Manual" with the
  link labels "Terrestrial code" and "Terrestrial manual" but gives no description of the disease. DEV-11 treats a
  page without a description as no page; its wording also mentions "no chapter link", and whether these labels are
  chapter links cannot be told from the text. Coded no_page; if they are chapter links, woah may be `no`
  (makes no statement that humans are infected), which would change the zoonosis decision (Taylor fallback only
  applies with no_page).
- listeriosis `benchmark_flags` eu_ah: rests on Annex II (List of diseases) of Regulation (EU) 2016/429 as in the
  registered text (p174), which names Listeriosis; Implementing Regulation (EU) 2018/1882 does not name it. Manual 9.1
  reads eu_ah as "Reg. (EU) 2016/429 with Implementing Reg. (EU) 2018/1882"; it does not say whether a disease must be
  in both.
- lymphogranuloma_venereum `benchmark_flags` eu_hum: Decision (EU) 2018/945 Annex I names "Chlamydial infection,
  including Chlamydial lymphogranuloma (venereum) (LGV)" and gives LGV its own case definition (pp14-15); counted as
  naming LGV. marburg `benchmark_flags` us_nndss: Marburg virus is named in the CDC footnote listing the viral
  hemorrhagic fever diseases (p7); ihr: named in IHR Annex 2 "(Ebola, Lassa, Marburg)" (p47, OCR text only).
- Malaria dimension 7 `test`: "rapid diagnostic test" (L form p7) does not say antigen or antibody; mapped as printed
  to `other_test` (manual 7.1, 7.5).
- Malaria dimension 3: NSP 2023-27 p56 "Mandatory reporting of all cases by private sector" names no reporter class
  that maps to one token (institution or practitioner); reporters were coded from the operational manual 2016 p15.
- Marburg dimension 3: the CD Alert duty is a self-report by "any person" to "the designated health care facility";
  the recipient was coded own_sector_authority (a health-sector facility; no closer recipient code exists).
- Lyme disease: the SSSZ guidelines 2023 (rank 3) name Lyme Disease as entry 7 of their own list of 12 zoonoses
  (p12), so their generic sentinel-site provisions (reporting, platform, units, joint investigation, NPMU route) were
  applied (manual 2.3, M1). The ZDPHI manual 2025 has disease chapters but no list that its generic text serves, so no
  generic ZDPHI provision was carried to any disease. Ratings for listeriosis, lyme_disease and
  lymphogranuloma_venereum are G1 (listed on neither side) for dimensions 1-9; no international obligation applies to
  them (not WOAH-listed, not in IHR Annex 2), so dimension 10 is not_applicable.
- OCR-only quote: marburg dimension 10 `obligation` (who_ihr_2005_consolidated p47) matched only in OCR text
  (ok_ocr); the author confirms it against the page image.
