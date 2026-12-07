# Notes: stage B universe, pass1, batch b10

## Disease names without a synonym row

none

## Registered governing sources not available to me, and the cells this left unlocated

none. This stage codes only the universe table. Every list source the universe columns need was among my folders:
the 2024 P and L sets, the substituted Schedule (jan_vishwas_act_2026 pp. 140-144), tiwari_2025_priority_zoonoses
and all seven benchmark lists. `ihip_casedef_manual` has no text folder, but the register records it as resolved:
there is no separate manual, and the 2024 P and L sets are the current lists. No section-38 notification is
registered.

## Sources whose absence made universe cells `not_classified`

- dog_bite, dysentery: `endemicity`. No `pubmed_india_2016_2026__<id>` capture exists for these ids, and no other
  reference source of 9.4 among my folders reports cases under these names. The IDSP outbreak archive capture is
  only a week index with no disease content.
- dengue, diphtheria, deformed_wing_virus_variant_c, dog_bite, dysentery: `host_stratum`. 9.5 asks for a WOAH
  Manual chapter or disease page first, then a peer-reviewed review. None of these ids has a WOAH page or chapter
  (index and contents captures). No captured PubMed record states the agent's host or maintenance cycle: I searched
  the dengue abstracts for reservoir, sylvatic, non-human primate and cycle wording and found nothing on dengue's
  own cycle. dog_bite and dysentery have no PubMed capture.
- duck_virus_hepatitis: `host_stratum`; see the next section.

## Cases where a manual rule did not settle a value (manual section quoted)

1. ebola_virus_disease, `benchmark_flags` `ihr` and `us_nndss`. Manual 6.1 says: "A name that appears only as an
   example of a slot ("e.g.", "for example", "such as", "like", in brackets after a slot) is NOT a listing", and "A
   syndrome entry ... is not a listing of any specific disease it may include." IHR Annex 2 (who_ihr_2005_consolidated
   p047, OCR) prints "Viral haemorrhagic fevers (Ebola, Lassa, Marburg)". CDC (cdc_nndss_nnc_2026 p003) prints
   "Viral hemorrhagic fevers" with footnote 2 (p007): "Viral hemorrhagic fever diseases: ... Ebola, ...". In both,
   Ebola is named in a closed list of members, with no "e.g.". The parent entry is a disease-group id
   (`viral_haemorrhagic_fevers`), not one of the manual's slot entries. The manual does not say whether a member
   named this way is a listing. I credited both flags. The same reading gives eastern_equine_encephalomyelitis its
   `us_nndss` flag: it is named in footnote 3 (p007) of the CDC "Arboviral diseases" entry (p003). The CDC entry
   is the only basis for that flag. If the adjudicator reads these members as non-listings, remove `ihr` and
   `us_nndss` from ebola_virus_disease and `us_nndss` from eastern_equine_encephalomyelitis.
2. dengue, `benchmark_flags`: no `ihr`. IHR Annex 2 names dengue fever only as "Other diseases that are of special
   national or regional concern, e.g. dengue fever, Rift Valley fever, and meningococcal disease". That is an "e.g."
   example of a slot (`slot_national_or_regional_concern`), so it is not a listing (6.1, 8.2). The synonym row for
   "dengue fever" (who_ihr_2005_consolidated) was not used for membership (8.2).
3. dysentery and dog_bite, `zoonotic_ref`. Manual 9.3 says "`taylor=no` if recorded as not zoonotic or absent".
   Taylor 2001 classifies agents. "Dysentery" is a syndrome. Its causal agents, such as Shigella spp. (pathogen
   database p003) and Entamoeba histolytica (p007), are recorded separately in bold as zoonotic. "Dog bite" is an
   exposure event, not an agent. 9.3 does not say how to code an entry that is not an agent. I applied it literally,
   as absent: `woah=no_page;taylor=no`.
   - dysentery: exclusion is `syndrome_or_slot`. It is a syndrome entry under 6.1, and DEV-10 item (6) maps the P-form
     dysentery entry to "the `dysentery` syndrome (the P-form slot)". 9.2 makes syndromes out of scope whatever their
     zoonotic status, so the zoonotic_ref value does not change `in_scope`.
   - dog_bite: the exclusion `not_zoonotic` follows from the literal 9.3 code. Dog bite is an entry on the IDSP ToT
     2020 P-form tally sheet (idsp_tot_manual_2020 p229, "19. Dog bite") and in the post-disaster table (p219).
     It is on no current P or L list.
4. duck_virus_hepatitis, `endemicity` = `exotic`. Manual 9.4 says: "If WAHIS ... gives a status for India for the
   disease in the window, WAHIS alone decides this leg". WAHIS reports "Disease absent" in every six-monthly report
   from 2016 to 2025. PubMed nevertheless holds two Indian animal reports of DHAV-2 from Tamil Nadu (PMID 36595200,
   2023, "First report of Duck Hepatitis A virus genotype 2 in India"; PMID 39798824, 2025). Under the rule they do
   not count. The rule settles the value, but the conflict is recorded here.
5. duck_virus_hepatitis, `host_stratum` = `not_classified`. The 9.5 decision question asks whether a domestic species
   is a maintenance or amplifying host, or is named as a source of human infection, and whether a wildlife or vector
   cycle is needed. The WOAH page and chapter describe infection of ducklings ("mallard and Pekin ducklings", Manual
   p002). They do not say whether wild ducks maintain the agent. The agent is not zoonotic, so "source of human
   infection" does not apply. The texts do not settle domestic versus both.
6. ebola_virus_disease, `endemicity` = `exotic`. PMID 31671094 (2019) reports "Filovirus-reactive antibodies in
   humans and bats in Northeast India". It finds serological reactivity to unnamed filoviruses. It does not report a
   locally acquired Ebola virus disease case in an animal or a human. I did not count it under 9.4, which counts
   "reports of locally acquired animal cases" and "locally acquired human cases". This is a judgement on a
   borderline record.
7. eastern_equine_encephalomyelitis, `endemicity`. WAHIS shows "No information" in every six-monthly report. I
   treated that as WAHIS giving no status, so peer-reviewed reports decide the animal leg (manual 9.4), and there
   are none (PubMed count 0). Reading "No information" as a status would also give `exotic`.
8. deformed_wing_virus_variant_c, `zoonotic_ref` `woah=no_page`. The WOAH index (p001) lists a generic "Diseases of
   bees" page, whose text is not among my folders. It has no page for deformed wing virus, and the Manual has no
   chapter for it. I treated the generic page as not a disease page for DWV-C (9.3; ADD-6 index evidence).
9. echinococcosis, `host_stratum` = `both`. This comes from the WOAH disease page (domestic dog-sheep cycle plus
   wildlife cycles), which is first in the 9.5 source order. That page is global, not specific to India. No Indian
   review was needed to settle the code.
10. `taylor=not_checked` was written where `woah=yes`, because WOAH decided the case and S1 does not need Taylor
    (9.3). Where `woah=no` (dourine, duck_virus_hepatitis), Taylor was consulted because S1(b) needs it.
