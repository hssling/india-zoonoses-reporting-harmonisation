# Notes, pass 1, batch b15

## Disease names without a synonym row
- "Trypanosomiasis" (spelled this way) in `ncdc_zdphi_manual_2025` (chapter 30, pp. 229-233), `ncdc_technical_guidance_zoonotic_disease` p102, `ncdc_sssz_operational_guidelines_2023` p043, `ncdc_nohp_pcz_operational_guidelines` (examples only) and `tiwari_2025_priority_zoonoses`. The synonym table maps only the Schedule spelling "Trypnosomiasis" (to `trypanosomosis`). No rows were written for surra from these passages. The ZDPHI chapter names "surra" only in describing the animal disease (p230) and an animal serology test (p232). It gives no human case definition, no reporting duty and no laboratory confirmation criterion for surra.
- "atypical human trypanosomiasis (a-HT)" (ZDPHI p230): no synonym row.

## Registered governing sources not available to me, and the cells this left unlocated
- `ihip_casedef_manual` (human, rank 2) has no text folder. Its register entry says it is resolved: the 2024 P- and L-form sets are the current IHIP lists (ruling R68). I therefore read human dimension 1 from `idsp_pform_casedef_2024` and `idsp_lform_casedef_2024`, and none of the five diseases is an entry there. No cell was made unlocated because this source was missing.
- Every other governing source of either side was among my folders.

## Sources whose absence made universe cells not_classified
- `host_stratum` is `not_classified` for `staphylococcus_aureus_infection`, `staphylococcus_aureus_visa`, `staphylococcus_aureus_vrsa` and `strangles`. Manual 9.5 takes the WOAH chapter or disease page first, then a peer-reviewed review. None of these four has a WOAH page or Terrestrial Manual chapter. My folders hold no peer-reviewed review that answers the 9.5 question.
  - For S. aureus, the PubMed captures contain only original studies (PMIDs 37923998, 30092364, 38784598). They report livestock and rodents as "reservoirs".
  - The one review (PMID 39257636) only reports S. aureus in bovine mastitis.
  - For strangles, the two Indian reports (PMIDs 40655359, 42860975) are original studies.

## Cases where a manual rule did not settle a value or rating cleanly
1. **surra `zoonotic_ref`, WOAH leg (manual 9.3).** The rule gives `woah=yes` if a chapter "states that the disease or its agent is zoonotic or infects humans". It gives `woah=no` if the chapter "states that it is not zoonotic". `woah_terrestrial_manual__surra` p3 says both: "Surra is not known as a zoonotic disease, however, some rare human cases have been described, notably in India". I coded `woah=yes` because the agent is stated to infect humans. Under `woah=no`, the Taylor leg is `no` (T. evansi is absent from Taylor 2001), so surra would be non-zoonotic and out of scope (`not_zoonotic`). This needs author review.
2. **surra dimension 4, animal side (manual 2.3 M1, 2.4 A, 6.4).**
   - At rank 1, Act 27 of 2009 as amended, s.4, places the reporting duty but states no time limit.
   - At rank 3, the only time limit is the generic LHDCP provision "Disease outbreaks will be reported by State at real time" (`dahd_lhdcp_operational_guidelines_2025` p38). Surra is not an entry on the LHDCP lists: Annexure-16, p91, and the disease lists on p21.
   - Under M1 that provision is not carried over, so the animal side is unlocated, not `none`. The rating is `not_determinable` (G3). If the animal side were coded `none` instead, the rating would be `not_aligned` (G4, because the human side is absent).
3. **Human side of surra, dimensions 2-9 (manual 2.3, M1).** No human governing instrument lists surra as an entry. Generic human procedures (IDSP reporters and cycles, zoonosis-coordination passages in NCDC guidelines) therefore apply to no list on which surra is named. I coded the human side `absent`, not `unlocated`: every human governing source was available, and surra has no human reporting regime to which a procedure could attach. I read M1's "never absent" as covering a disease that is listed on the side, such as brucellosis in the pilot. If M1 is meant to apply to diseases listed on no list of the side, then human dimensions 3, 4, 8 and 9 for surra would be unlocated and `not_determinable`.
4. **surra dimension 9, human side (manual 6.9).** 6.9 counts provisions on alerts "of zoonoses". The NCDC zoonosis guidelines contain general inter-sectoral coordination text. Under M1, I did not apply it to surra, because surra is not an entry on those instruments' lists (see item 3).
5. **Amended and unamended wording of s.4 (manual 2.2, DEV-9).**
   - s.4(1) and s.4(3) were amended by serial 65, so they are quoted from `indiacode_pcicda_2009_as_on_2026_07_01` p7.
   - s.4(2), which serial 65 did not touch (the source of the animal unit token `outbreak`), is cited in the rationale from `pcicda_act_2009` p3.
   - The reporter words of s.4(1) ("Every owner, any other person, non-governmental organisation or local authority, in-charge of any animal") sit inside India Code amendment markers. The quote therefore starts at "which he or it has reason to believe".
6. **surra endemicity (manual 9.4), "latest six-monthly report available at the cut-off".** The WAHIS export has 2026 semester rows only for HPAI. I took Jul-Dec 2025, the last semester with a full disease list, as the latest six-monthly report. Surra is present there and in four earlier semesters of the preceding five years (2023-2025), so it is endemic. If a 2026 semester counted as the latest report, surra (not reported there) would be `sporadic`.
7. **Staphylococcus aureus benchmark flags.** Decision (EU) 2018/945 names S. aureus only in a recital footnote on antimicrobial resistance (p2) and in special-health-issue definitions. It is not an Annex I disease entry, so I did not add `eu_hum`. The CDC list prints VISA and VRSA as sub-entries of "Staphylococcus aureus infection", so `us_nndss` was given to all three ids.
8. **VISA endemicity.** I counted only reports of VISA (vancomycin-intermediate) isolates from patients. I did not count reports of hVISA (heteroresistant) only, or a nasal-carriage-only report (PMID 40529469).
