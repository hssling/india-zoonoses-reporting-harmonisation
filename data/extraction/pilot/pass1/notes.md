# Pass 1 notes (pilot: rabies, brucellosis, scrub_typhus)

## 1. Disease names without a synonym row

none

## 2. Registered governing sources not available as text, and the cells this made unlocated

- epidemic_diseases_act_1897 (human, rank 1): not supplied. Every human cell coded at rank 2 or weaker carries
  stronger_rank_unavailable=epidemic_diseases_act_1897 (manual 2.4 A (ii)). It also contributes to the unlocated
  human cells listed below.
- ihip_casedef_manual (human, rank 2): not supplied. Effects: scrub_typhus dimension 6 element epi_link unlocated
  (no epidemiological criterion in the 2024 P and L definitions, manual 2.4 A (i)), so scrub_typhus D6 =
  not_determinable. Together with the 1897 Act it makes brucellosis human dimensions 3, 4 and 8 (and the
  dimension-10 route) unlocated, so brucellosis D3, D4, D8 = not_determinable. Human cells coded at rank 3 or 4
  carry stronger_rank_unavailable=ihip_casedef_manual.
- pcicda_act_2009_gazette (animal, rank 1): not supplied. Treated as the same Act as pcicda_act_2009 (manual 2.2,
  "one source for every rule here"); quotes cite the PRS copy under the citation copy rule (R8). No animal cell was
  made unlocated by it.
- woah_tahc_ch1_3 and woah_aahc_ch1_3 (benchmarks): not supplied, so animal-side obligation applicability for
  dimension 10 is undetermined for all three diseases; D10 = not_determinable for rabies, brucellosis and
  scrub_typhus (human side skipped: none of the three is named in IHR Annex 2, who_ihr_2005_consolidated p47 OCR).
- tiwari_2025_priority_zoonoses: not supplied, universe column on_priority left empty.
- Benchmark lists other than IHR, CDC NNDSS and USDA NLRAD (WOAH, EU) not supplied: benchmark_flags left empty;
  zoonotic_ref, endemicity and host_stratum left empty (reference texts of manual 9.3-9.5 not supplied).
- No State instruments (register side state) were among the supplied folders: state_matrix.csv has the header only.

## 3. Cases where a manual rule did not settle a value or rating

- Brucellosis human dimensions 3, 4, 8 and 10 (route): manual 2.3 does not settle whether the generic IDSP reporting
  procedures of idsp_tot_manual_2020 (p51-53: weekly S/P/L forms, Medical Officer and Laboratory in charge
  submitting to the District Surveillance Unit, "Refer to 'P' form cases definitions available at IDSP website")
  apply to brucellosis. The ToT P and L lists name brucellosis only as an example of the State-specific slot (p41,
  ruling R12), while the current 2024 P and L sets name it. Coded unlocated, rating not_determinable.
- Scrub_typhus dimension 9: the scrub-typhus-specific passage idsp_tot_manual_2020 p105 ("Zoonotic Disease Outbreaks
  (CCHF, KFD, Scrub Typhus, Leptospirosis etc) ... Inter-sectoral coordination with Animal Husbandry department")
  sits under the p104 heading "Major control measures expected by teams to undertake"; "expected ... to undertake"
  is not among the wordings of either code in manual 6.9. By manual 2.4 B the specific passage displaces the generic
  p181 passage ("preferably on weekly basis"), and by 2.3 a provision whose wording fits no code is unlocated. Rated
  not_determinable (the rating would be partly_aligned under either code).
- Brucellosis dimension 9: the brucellosis-specific passage idsp_tot_manual_2020 p181 ("Veterinary lab may also test
  human sample for brucellosis in coordination with IDSP cell") was taken as a joint-response provision (manual
  6.9) and used under 2.4 B, coded discretionary. The generic p181 data-sharing passage gives the same code.
- Manual 6.3 has no reporter token for public officials who originate reports: pcicda_act_2009 s.4(2) (Village
  Officer to visit "for reporting any outbreak", p3) and s.30(a) (Municipal, Panchayat, Village Officers and
  officers of several State departments bound "to give immediate information to the Veterinary Officer", p10).
  Not coded as reporters. s.30(a) would also give `immediate`, the same code as s.23(2).
- pcicda_act_2009 s.4(1) "may report the same in writing" (p3) was not coded as platform paper_or_email: manual 6.8
  requires paper forms, registers or email to be named.
- pcicda_act_2009 s.39 (Central Government directions "for furnishing such returns and statistics on scheduled
  diseases", p12) was not coded as a dimension-10 national_route: it is a power, and the recipient is not named.
- Rabies human tier (manual 6.5): the 2024 P definition ("A suspect case dying within 10 days...") and L definition
  ("A suspected or probable case that is laboratory-confirmed") refer to a suspect or suspected case, but rank 2 has
  no suspected definition. Coded confirmed+probable. The S-form "Suspect Case" in napre_2021 p90 is at rank 3 and
  was not coded.
- Rabies human clinical (manual 7.2): "dying within 10 days of first clinical signs/symptoms" is neither sudden nor
  unexplained death, so it was mapped to other_sign. The score is 0.5 with or without it.
- Rabies human timeframe (manual 6.4): napre_2021 p86 lists a "Monthly reporting format for Health Facility" among
  the recording and reporting formats. It was not treated as the time limit for the first report of a single case,
  because the same table lists a separate human rabies case report form with no time limit. idsp_tot_manual_2020
  p80-81 describe IHIP as "near real time" and able to "Capture real-time or daily surveillance data"; this was
  treated as a platform feature, not a reporting time limit. Weekly was taken from the rank-4 IDSP weekly cycle
  (p51).
- Rabies human platform: ncdc_zdphi_manual_2025 p43 ("reporting ... rabies confirmed cases on IDSP") was not coded
  as other_named_system, because it does not say that "IDSP" here is an electronic system. Platform ihip was coded
  from napre_2021 p75.
- napre_2021 p82 (local body members "can immediately Report to A.H, Health Dept.") is permissive, not a duty, so it
  was not coded as a reporter or as a timeframe.
- ncdc_zdphi_manual_2025 p47 ("Systematic data sharing mechanism among the key stakeholders ... is also
  undertaken") does not name the other sector's authority, so it was not coded as a dimension-9 provision.
- Data link (manual 6.8): rabies planned_link was quoted from napre_2021 p81, which links NADRS/NADRES and IHIP
  directly. The lower page p45 describes a planned joint NAPRE portal, not a link between the two sides' existing
  platforms.
- Quote tie (manual 2.4 D): idsp_pform_casedef_2024 and idsp_lform_casedef_2024 have the same version_date (2024).
  Dimension 2 and dimension 5 rows quote the P-form entry. Tokens that this quote does not support are cited from
  the L form in the rationale.
- Scrub_typhus human reporter set: idsp_tot_manual_2020 p51-53 make the Medical Officer in charge (P form) and the
  Laboratory in charge (L form) sign and submit the reporting unit's form. These were coded as practitioner and
  laboratory, not institution. S-form health workers report syndromes, not scrub typhus, so they were not coded.
