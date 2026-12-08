# Notes (pass2, batch b10: listeriosis, lyme_disease, lymphogranuloma_venereum, malaria, marburg_virus_disease)

## Disease names without a synonym row
none

## Registered governing sources not available to me, and cells made unlocated
none (every registered governing human and animal source was among my folders; ihip_casedef_manual is registered as resolved, no separate manual). Cells made unlocated by rule 2.3 M1 (generic provision exists, disease is not an entry on the instrument's own list), not by unavailability:
- marburg_virus_disease, dimension 8 (human): idsp_tot_manual_2020 generic units/platforms, not transferred (p41 shows Marburg is not on its lists).
- marburg_virus_disease, dimension 9 (human): generic zoonotic-outbreak inter-sectoral text (idsp_tot_manual_2020 p105 names CCHF, KFD, scrub typhus, leptospirosis only) and the One Health programme documents; Marburg is not an entry on them.
- marburg_virus_disease, dimension 10 route (human): idsp_tot_manual_2020 generic route text, not transferred.

## Sources whose absence made universe cells not_classified
- lymphogranuloma_venereum host_stratum: no WOAH page, Manual chapter or peer-reviewed host review for LGV among my folders, so not_classified.
- No cell was left not_classified because of a missing benchmark text: all seven benchmark lists were read.

## Cases where a manual rule did not settle a value or rating
- 6.2 / 2.4 A: dimension 2 for Marburg and malaria is coded executive_instrument from the 2024 P-form entry (rank 2, "listing rests only on a case-definition set"); no passage states a reporting duty at rank 2. P-form chosen over the L-form entry for the quote (same version_date, 2.4 D does not break the tie between two sources).
- 6.3 / 2.4 D: malaria reporters are coded from NSP 2023-27 (most recent rank 3 source): "private sector" mapped to institution (recipient not stated) and "private practitioners" (advocacy sentence, no duty wording) to practitioner; the manual does not say whether an advocacy sentence is a duty.
- 6.3: Marburg: "should immediately report to the designated health care facility" coded owner_or_public with recipient own_sector_authority; a facility is not clearly an "authority, unit or portal".
- 6.4: malaria timeframe: the NSP states immediate notification (zero-indigenous areas), weekly aggregate reporting and monthly aggregate reporting; the shortest limit (immediate) was taken per 6.4.
- 6.10: the IHR Annex 2 box lists "Viral haemorrhagic fevers (Ebola, Lassa, Marburg)"; Marburg is treated as named in Annex 2 (flag ihr; obligation applies). The OCR text interleaves columns, so the quote is "Viral haemorrhagic fevers shall lead to utilization of (Ebola, Lassa, Marburg)".
- 9.1 benchmark flag eu_ah for listeriosis rests on the Annex II list printed in the registered text of Reg. (EU) 2016/429 (p174, "Listeriosis"); Reg. (EU) 2018/1882 recital 1 says Annex II was amended by Delegated Reg. (EU) 2018/1629 from 21 April 2021, whose text is not registered, so the flag follows the registered text only.
- 9.1 eu_zoo for lyme_disease not flagged: Directive 2003/99/EC Annex I B names "borreliosis and agents thereof", which the synonym table maps to the separate id borreliosis.
- 9.3: WOAH disease pages for lyme_disease, malaria and marburg_virus_disease are non-listed-wildlife stubs with a short statement; zoonotic status was read from the WOAH technical disease cards (woah_disease_cards__*), treated as the content of the disease page. The listeriosis page is an empty stub (DEV-11), so woah=no_page.
- 9.3: LGV is classed woah=no_page;taylor=yes because Taylor 2001 lists Chlamydia trachomatis as zoonotic; this makes LGV zoonotic by the primary rule, and in scope as a sporadic benchmark-only disease. Endemicity sporadic rests on case reports whose place of acquisition is not stated.
- 9.5: malaria and Marburg host_stratum coded wildlife_vector_only although the WOAH cards list domestic poultry (avian Plasmodium) and pigs (filoviruses, Reston) as hosts; neither is named as a maintenance host or source of human infection of the human-infecting agent. The rule text does not cover an agent maintained in humans (malaria, LGV).
- Dimension 9 for malaria (human): coded absent; zoonosis-programme documents (NOHP-PCZ, ZDPHI, SSSZ) were not treated as generic provisions for malaria because they do not treat malaria as a zoonosis. Marburg, treated as a zoonosis there, was coded unlocated (M1).
- Listeriosis, lyme_disease, lymphogranuloma_venereum are on no list on either side, so dimensions 1-9 are G1 not_applicable and no facts rows were written for them; dimension 10 is not_applicable because neither the WOAH list nor IHR Annex 2 names them. The ZDPHI manual has a listeriosis chapter (pp167-172) but it contains no reporting, definition or cross-sector provision.
