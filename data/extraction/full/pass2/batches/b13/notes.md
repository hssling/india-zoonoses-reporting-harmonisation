## Disease names without a synonym row

none

## Registered governing sources not available to me, and the cells this made unlocated

none. Every governing source of both sides that is registered was among my text folders. `ihip_casedef_manual` and a NADRS / Bharat Pashudhan list or manual are not in the register, so they could not be read and are not counted as unavailable sources. No section-38 notification is registered.

## Universe cells made `not_classified` by a missing source

none. All seven benchmark texts and the WOAH, WAHIS, PubMed and Tiwari sources were among my folders.

## Cases where a manual rule did not settle a value or rating

- Plague, human dimensions 3 and 4: plague is not an entry on the ToT 2020 P or L list (p41), so the ToT generic reporters and weekly cycle are not carried over (2.3 M1). No rank 2 or 3 source states a reporter or a time limit for plague. The human side is unlocated and the rating is `not_determinable` (G3).
- Q fever, Rift Valley fever and porcine cysticercosis are on no human list. I treated the human side as absent (not unlocated) for dimensions 1-9, so G4 and G5 apply. Manual 2.3 M1 speaks of unlocated for a disease that is on another instrument's list; it does not say what to do for a disease on no human list at all.
- Rift Valley fever and IHR Annex 2: the disease is named only after "e.g." in the "other diseases of special national or regional concern" box. I treated it as named, so the human obligation applies and human route is `does_not`. Manual 6.1 says an "e.g." name is not a listing on a national list; 6.10 does not say the same for IHR Annex 2.
- Rift Valley fever and the CDC list: the virus is named only inside the viral haemorrhagic fever condition. I counted it as listed (`us_nndss`).
- Human rabies dimension 4: napre_2021 p86 (rank 3) gives a "Monthly reporting format for Health Facility" and no time limit for a first report. I coded `longer_than_weekly` from this cycle (6.4 allows a reporting cycle). The ToT manual (rank 4) has a weekly cycle but the stronger rank decides (2.4 A).
- Human rabies dimension 8: the NAPRE portal "would be linked" with IDSP/IHIP and the NAPRE text only plans a link to NADRS/NADRES (napre_2021 pp81, 87-88), so `data_link` is `planned_link` and `platform` is `ihip` only because the passage names IDSP/IHIP as the existing portal. 6.8 does not say whether a platform named in a future-tense sentence counts.
- Photophobia (rabies, P form) fits no sign class of 7.2 and is mapped to `other_sign`. Hypersalivation and abnormal vocalisation (animal rabies, napre p91) are also `other_sign`. "Sensory changes referred to the site of a bite", spasms of swallowing muscles, delirium and anxiety are mapped to `neurological`; 7.2 lists no class for them by name.
- Plague clinical signs: "blood stained sputum" and "chest pain" and "toxic changes" were mapped as printed: cough with sputum to `respiratory`, chest pain and toxic changes to `other_sign`; prostration and severe malaise to `constitutional`.
- Plague dimension 7 was coded from the L form only (confirming criteria, 6.7). The P-form tests (microscopy, F1 antigen, single serology) classify the probable tier and were not added.
- Plague dimension 9: ncdc_nohp_pcz_operational_guidelines p38 (regional coordinators "to establish coordination ... for sharing of information and data on zoonotic disease") has no shall/should wording; I coded `discretionary` (6.9 does not say how to code an infinitive of assigned role). Plague is a targeted disease on the same instrument's p63 list. Dimension 8 and 10 for plague use ncdc_technical_guidance_zoonotic_disease (pp35, 37, 66), whose own list (Box 5, p35) has plague as an entry.
- Animal dimension 4 (immediate): s.23(2) of the 2009 Act ("shall forthwith give a detailed report ... to the Veterinary Officer") is the only time word in the Act for a report; it is the Veterinarian's report after action under s.23(1), not a first report of an owner. I used it because s.4 states no time limit.
- Animal dimension 8: only s.4(2) of the Act (Village Officer visits for "reporting any outbreak") gives a unit at rank 1; the Act names no platform, so there is no animal `platform` row. The NAPRE animal formats (rank 3) were not used because the stronger rank has a unit.
- Plague endemicity coded `exotic` because no report of locally acquired cases in 2016-2026 was found in my folders; ncdc_sssz_operational_guidelines_2023 p8 mentions three outbreaks in ten years without dates.
- Q fever and porcine cysticercosis host stratum: Q fever coded `domestic` although the WOAH page says ticks also spread it.
- Human "Cysticercosis" (id `cysticercosis`) is a different id from `porcine_cysticercosis` and was not used for the human side.
- Dimension 3 recipients: the animal practitioner row quotes the start of s.4(3), which does not contain the recipient words; the recipient is cited in the rationale from indiacode p7.
