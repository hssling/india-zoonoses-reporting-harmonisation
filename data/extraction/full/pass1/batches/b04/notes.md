# Notes: pass1, batch b04

Diseases: chlamydia_trachomatis_infection, congenital_toxoplasmosis, congenital_zika_virus_disease, covid_19,
crimean_congo_haemorrhagic_fever.

## Disease names without a synonym row

- "COVID-19", "Covid19", "COVID 19" and "SARS-CoV-2" appear in Indian sources, including the ToT manual, the
  zdphi manual (chapter 13) and the 2024 L-form annexure. The only synonym row for covid_19 is "SARS-CoV-2^"
  (usda_nlrad_2026). None of these Indian mentions is a list entry in the sense of 6.1 (the 2024 P/L sets and the
  substituted Schedule have no COVID-19 entry), so no rows were written from them.
- "Microcephaly" in the Zika guidelines (idsp_zika_guidelines_2016, ncdc_cd_alert_zika_2016) has no synonym row
  and is not a name of congenital_zika_virus_disease. No rows were written.
- "Congenital toxoplasmosis" appears in the zdphi toxoplasmosis chapter only as narrative, not on any list. No
  rows were written.

## Registered governing sources not available

- ihip_casedef_manual (human, rank 2) has no text folder. Its register row reads "RESOLVED: no separate manual to
  obtain. The current IHIP case definitions are the registered 2024 P and L form sets" (ruling R68; manual 6.1 and
  9.1). The 2024 sets were therefore read as the current IDSP-IHIP lists. Human dimension 1 was coded absent, not
  unlocated, for the four diseases these lists do not name. No cell was made unlocated by this source.

## Universe cells left not_classified, and the cause

- chlamydia_trachomatis_infection host_stratum is not_classified. There is no WOAH disease page or Terrestrial
  Manual chapter (index and contents list only avian and ovine chlamydiosis). No peer-reviewed review among my
  folders (the PubMed India capture) states the agent's animal hosts. Manual 9.5 needs one of these sources.

## Cases where a manual rule did not settle a value or rating (judgement recorded)

- CCHF dimension 7, specimen (manual 7.4): the L form p12 says only "in a clinical specimen" and "two specimens".
  These name no specimen type, so no specimen class (other_specimen included) was coded, and the element counts
  as none. The rating is G4 (animal side absent) either way.
- CCHF dimension 3, human institution (6.3): technical guidance p66 says "In IHIP, the health facility user can
  flag an event through event alert form". "Can" states a capability, not a duty to originate a report, so it was
  not coded as an institution reporter.
- CCHF dimension 3, human owner_or_public: the CD alert p11 tells CCHF contacts that "he/she should immediately
  report to nearest health facility". This was coded as a duty on a member of the public, with the recipient
  "nearest health facility" read as own_sector_authority. The same passage gives dimension 4 `immediate`.
- CCHF dimension 3 and dimension 8, animal (Act s.4, India Code text p7): the reporter clause of s.4(1) ("Every
  owner ... in-charge of any animal,") sits inside amendment brackets. The row therefore quotes the duty and
  recipient clause, and the reporter clause is cited in the rationale. Under s.4(1) the Village Officer only
  forwards a report, so he is not a reporter. His visit duty in s.4(2) ("for reporting any outbreak") was used
  only for the animal `outbreak` unit. "Report the same in writing" was not coded as paper_or_email: it names no
  paper form, register or email (6.8).
- CCHF dimension 8, human platform: SSSZ p25 "digital platform/database of IDSP/IHIP" was coded `ihip` only. It
  was not also coded `other_named_system`, because "IDSP/IHIP" is read as one named system, the IDSP module of
  IHIP (6.8 M8).
- CCHF dimension 8, data_link: NOHP-PCZ p39 ("proposed integration of NADRS and IDSP system ... could not be
  formalized as yet") and technical guidance p51 ("Efforts are ongoing for data integration") describe plans, not
  an existing exchange, so the code is `planned_link`. Neither source has a verified version_date. The NOHP-PCZ
  passage was quoted because it names both sides' systems. Rule 2.4 D cannot rank two undated sources by date.
- Rule 2.4 C/D with undated sources: ncdc_nohp_pcz_operational_guidelines and
  ncdc_technical_guidance_zoonotic_disease have version_date "not verified". For quote choice they were treated
  as older than the dated 2023 and 2025 sources.
- CCHF dimension 10, human route: technical guidance p37 (IHR notification conditional on the event) and p67
  ("Notifiable zoonotic diseases and events can be reported ... to WHO") were not coded `international_route`.
  The class "notifiable zoonotic diseases" is not the instrument's own list (Box 5), and p37 does not link
  reporting of this disease or of its list to notification (6.10, M1). The human side is skipped in any case,
  because CCHF is not named in IHR Annex 2.
- CCHF dimension 9, human: the CD alert p9 ("Tick control ... can be undertaken in consultation with Animal
  husbandry department") was coded as a discretionary joint response involving the other sector. It is the only
  passage that names the disease (2.4 B).
- CCHF dimension 2, human: the Epidemic Diseases Act 1897 and its 2020 amendment are enabling-only (6.2, R24 (i)).
  The listing rests on the 2024 P/L sets, so the code is executive_instrument.
- Universe zoonotic_ref, covid_19: Taylor 2001 was consulted and does not record SARS-CoV-2, so taylor=no.
  WOAH decides the case (woah=yes).
- Universe host_stratum, covid_19 = both. The WOAH page names farmed American minks as a potential source of
  human infection, and wildlife (white-tailed deer) as maintaining transmission. The page is not specific to
  India (9.5 asks about India), so this is a judgement.
- Universe endemicity, congenital_zika_virus_disease = sporadic. PMID 37362378 (2023) reports fetal sequelae of a
  first-trimester maternal infection, set against Indian outbreaks, but its abstract does not name the place of
  the case. PMID 38961858 (2024 review) states an "increase in CZS cases in India". These are two calendar years,
  so the code is sporadic, not endemic.
- Universe endemicity, congenital_toxoplasmosis = sporadic, on PMID 41087466 (2025) only. PMID 33612756 (2020)
  reports a neonate with IgM at birth, but its abstract does not name India.
- Universe zoonotic_ref, congenital_toxoplasmosis: the captured WOAH page "Toxoplasmosis (T. gondii)" has no
  description and no chapter link. It counts as no page (DEV-11). The index also lists "Toxoplasmosis (in wild
  animals)", which was not captured and was not read.
- Universe endemicity, crimean_congo_haemorrhagic_fever: in the human leg, report years were counted by the
  publication year of the report (2016, 2019, 2020, 2021, 2023). The years in which the cases occurred (2019,
  2023, and earlier years) also include at least 2019 and 2023. The animal leg (WAHIS) is sporadic.
