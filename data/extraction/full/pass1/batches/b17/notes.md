# Pass 1, batch b17 - notes

Diseases: trypanosomosis, tuberculosis, tuberculosis_other_than_m_bovis, tularemia, venezuelan_equine_encephalomyelitis.

## Disease names without a synonym row (manual 8.1)

- "Trypanosomiasis" (spelt correctly; the synonym table maps only the Schedule's misprint "Trypnosomiasis" to
  trypanosomosis). Printed in human-side governing sources: `ncdc_zdphi_manual_2025` chapter 30, pp229-233 (pdf), and
  p13, p55; `ncdc_sssz_operational_guidelines_2023` p43 (KPI list of tests); `ncdc_nohp_pcz_operational_guidelines`
  pp19, 21, 22; `ncdc_technical_guidance_zoonotic_disease` p102 (awareness list); `idsp_tot_manual_2020` p180 (list of
  major zoonoses). No rows written. The ZDPHI chapter is mostly about T. evansi (surra) and T. lewisi and gives no
  reporting duty and no case definition; its section 4 (laboratory diagnosis, p231-232) is the only passage that
  might count as a laboratory criterion. If the name is mapped to trypanosomosis, the human side of dimension 7
  (and 5-6) should be re-read; the human status was coded absent here because no passage names the disease under a
  mapped name.
- "Zoonotic tuberculosis" / "zTB" (`ncdc_zdphi_manual_2025` chapter 31, pp234-238). Manual 8.3 ties zoonotic
  tuberculosis to `bovine_tuberculosis`, which is not in this batch; no row written.
- "TB" (abbreviation used throughout `ntep_revised_technical_operational_guidelines` beside "Tuberculosis"). Read as
  the same printed disease as "Tuberculosis" (synonym row for `tuberculosis`); flagged for the controller.

## Registered governing sources not available, and the cells this made unlocated

- `ihip_casedef_manual` (human, rank 2) has no text folder. Its register note says it is resolved: no separate
  manual exists and the current IHIP case definitions are the 2024 P and L sets (R68), which are available. It was
  therefore not treated as an unavailable source; no cell was made unlocated for it.
- Every other governing source of either side (manual 2.2) was among the folders. No cell is unlocated.

## Sources whose absence made universe cells not_classified

none (every needed reference folder was available; no cell is not_classified).

## Cases where a manual rule did not settle a value or rating cleanly (recorded, decided as below)

1. Animal side, Act 27 of 2009 as amended (indiacode citation copy): the quotes of s.4(1), s.4(3) (p7) and s.30 (p13)
   contain the India Code footnote markers "1[", "2[" and "]" because they are verbatim text; no bracket was added.
2. Animal dimension 4: s.4 states no time limit; s.30(a) binds Village Officers, registered practitioners,
   Veterinarians and Veterinary Officers "to give immediate information" on the prevalence of a scheduled disease.
   Coded `immediate` as the shortest limit that applies to a reporter (6.4). s.30 reports the "prevalence ... in the
   area", which is close to, but not worded as, a single-case duty.
3. Animal dimension 8: s.4(1) says the Village Officer "may report the same in writing" to the Veterinarian. "In
   writing" was not coded `paper_or_email` (6.8 requires paper forms, registers or email to be named), so the animal
   side has no platform row. s.39 (directions for "statistics on scheduled diseases") is a power to issue
   directions, not a reporting rule, and was not coded as `aggregate_count`.
4. Animal dimension 10: s.4(3) routes the Veterinarian's report to the "Central Government" (`national_route`). The
   preamble's reference to OIE obligations is a general statement, not a reporting route (6.10).
5. Tuberculosis and tuberculosis_other_than_m_bovis are listed on neither side (G1). For tuberculosis, the human
   side is located in `ntep_revised_technical_operational_guidelines` (rank 3; no stronger rank names it; OCR pages,
   `ok_ocr`), so its facts are written (manual 13.1) though dimensions 1-9 are `not_applicable` (G1). The WOAH list
   entry "Infection with Mycobacterium tuberculosis complex", the Schedule entry "Mycobacterium tuberculosis complex."
   and the WAHIS MTBC rows map to `bovine_tuberculosis` (synonym table), so no animal obligation or listing was coded
   for tuberculosis or tuberculosis_other_than_m_bovis; IHR Annex 2 names neither: dimension 10 `not_applicable`.
6. Tuberculosis human dimension 4: "The notification is to be done on the same day of diagnosis" coded `24h`
   (within one day), not `immediate`.
7. Tuberculosis human dimension 3 recipients: p9 "to local authorities" (`local_body`) is said of "all healthcare
   providers" and was applied to practitioners and institutions, not laboratories; p116 "notified to public health
   system" (`own_sector_authority`) to all three. Cited in the rationale.
8. Tuberculosis human dimension 6: "haemoptysis" mapped to `haemorrhagic` (first class whose description, bleeding,
   fits); "any abnormality in chest radiograph" to `other_sign`.
9. Universe endemicity for tuberculosis_other_than_m_bovis: the WAHIS MTBC rows were treated as a status of
   `bovine_tuberculosis` (synonym table), so the animal leg was decided by peer-reviewed reports (9.4). If the WAHIS
   MTBC status is held to apply, the animal leg is sporadic (Bovine tuberculosis Present Jul-Dec-2017; latest Absent)
   and the human leg would decide between endemic and sporadic.
10. Universe endemicity for trypanosomosis: WAHIS reported "Trypanosomosis (tsetse-transmitted)" Present (limited to
    zones) every semester 2016-2021 and the renamed entry Absent from Jan-Jun-2023 to Jul-Dec-2025, so the animal
    leg is sporadic by rule 9.4 (WAHIS alone decides this leg).
11. Host stratum (9.5) was coded from the WOAH texts only (no Indian review among the folders); `both` for all five.
