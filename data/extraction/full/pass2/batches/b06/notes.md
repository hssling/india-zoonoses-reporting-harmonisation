# Notes: pass2 batch b06 (ebola_virus_disease, echinococcosis, edwardsiella_tarda_infection, ehrlichiosis, enzootic_abortion_of_ewes)

## Disease names without a synonym row
none

## Registered governing sources not available to you, and the cells this made unlocated
none made a cell unlocated. ihip_casedef_manual has no text folder; the register note (R68) says no separate manual exists and the 2024 P and L sets are the current IHIP lists, so I treated the human lists as fully available.
No registered section-38 notification or NADRS list exists, so the animal side was read from the Act (as amended, India Code copy) alone for dimensions 1-4, 8-10.

## Sources whose absence made universe cells not_classified
host_stratum of edwardsiella_tarda_infection is not_classified: no WOAH page, manual chapter or peer-reviewed review among my folders settles it, and manual 9.5 does not say whether farmed fish count as a domestic animal species.
All other universe cells were coded.

## Cases where a manual rule did not settle a value or rating
- 2.3 M1 and 6.9 (dimension 9) for echinococcosis: idsp_tot_manual_2020 p180 names echinococcosis only in a prose sentence ("Major public health zoonotic disease in India are ...") that precedes the IDSP-Animal Husbandry integration mechanism (p180-181); it is not an entry on the ToT list (6.1). I applied M1 literally: not transferred, human side unlocated, dimension 9 not_determinable. If the sentence counts as a list naming the disease, the human side would be located (mostly discretionary) and the rating partly_aligned.
- 2.3 M1 for ebola_virus_disease: Ebola is an entry on the 2024 P and L lists but not on the ToT lists (pp40-41), and no rank 2 or 3 source has a unit/platform (dimension 8) or cross-sector (dimension 9) provision for it, so the ToT generic provisions are not transferred: human side unlocated, dimension 8 not_determinable (G3) and dimension 9 not_determinable (D9).
- 6.10 for ebola_virus_disease: the IHR Annex 2 box prints "Viral haemorrhagic fevers (Ebola, Lassa, Marburg)"; I treated Ebola as named in Annex 2 (obligation applies, quote from OCR p47). The route (international_route) rests on idsp_tot_manual_2020 p193, which links the Annex 2 decision instrument to notification of WHO through the NFP; the ToT figure on p194 (OCR) shows Ebola in the box but cannot be quoted verbatim. Rule 6.10 does not say whether a generic IHR passage reaches a disease only named in a figure; if it does not, the route is unlocated and dimension 10 would be not_determinable.
- 6.3 and 7 for ebola_virus_disease: ncdc_cd_alert_ebola_2022 p5 ("should immediately report to the designated health care facility") names a facility, not a surveillance authority; I coded the recipient own_sector_authority (nearest token). The 'should' wording was still taken as a reporting duty for dimensions 2-4 (rank 3).
- 6.4 for the three scheduled animal diseases: sections 4(1)/(3) of the Act state no time; section 23(2) says the Veterinarian "shall forthwith give a detailed report" after action taken, and section 30 says "immediate information"; I coded immediate from section 23(2) (lowest page of the kept passages).
- 2.4 A / 6.6-6.7 for echinococcosis (human): ncdc_zdphi_manual_2025 chapter 16 (pp137-141) gives clinical features and laboratory methods but no case definition and no tier labels; manual 2.4 A requires dimensions 5-7 provisions to be part of a case definition or laboratory criterion, so I treated the human side as absent for dimensions 5-7 (the ratings are not_aligned by G5 either way, because the animal side is absent).
- 9.3 for ebola_virus_disease: WOAH page says Ebola is not WOAH-listed, so the animal obligation is skipped; benchmark flags ihr, eu_ah (Reg 2018/1882 table) and us_nndss (CDC footnote listing Ebola under viral hemorrhagic fevers) rest on named mentions inside group entries.
- 9.4 for ebola_virus_disease: PMID 31671094 reports filovirus-reactive antibodies in Northeast India (serology, not a case), so I coded exotic.
