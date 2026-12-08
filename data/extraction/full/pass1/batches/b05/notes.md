# Notes, pass1, batch b05

## Disease names without a synonym row

- "Cysticercosis" (plain name, own entry on the disease list of ncdc_sssz_operational_guidelines_2023 p012, and in its tables pp022-026). The synonym table maps only "cysticercosis and agents thereof" (eu_dir_2003_99) to `cysticercosis`, so no rows were written from this source. It would not change any rating: cysticercosis is on neither side's dimension-1 list (G1), and no side has an international obligation (dimension 10 not_applicable).
- "Neurocysticercosis" (ncvbdc_nppcja_operational_guidelines_2014 p047; ncdc_nohp_pcz_operational_guidelines p063, inside a bracketed group heading "Food Borne and Parasitic Zoonosis").
- "Taenia Solium/Cysticercosis" (dahd_lhdcp_operational_guidelines_2025 p061).

## Registered governing sources not available

- ihip_casedef_manual has no text folder. The register marks it RESOLVED (no separate manual; the 2024 P and L sets are the current IHIP lists, ruling R68), so I did not treat it as an unavailable governing source and no cell was made unlocated by it.
- Otherwise none. Every other registered human-side and animal-side governing source was among my folders.

## Sources whose absence made universe cells not_classified

- none. The two not_classified cells are not caused by a missing folder:
  - dengue host_stratum: no WOAH disease page or Terrestrial Manual chapter exists (index and contents read), and no peer-reviewed review in the registered dengue capture says whether a domestic animal is a host. Manual 9.5 does not settle a human-mosquito agent with no domestic host, and no source in my folders describes the cycle.
  - cyclosporiasis host_stratum: no WOAH page or chapter, and no review in the registered capture names a domestic animal host or a source of human infection.

## Cases a manual rule did not settle

- dengue, IHR Annex 2 (`ihr` flag, dimension 10 human obligation). who_ihr_2005_consolidated p047 (OCR) names "dengue fever" only after "e.g." under "Other diseases that are of special national or regional concern". Manual 6.10 asks whether the disease is "named in IHR (2005) Annex 2"; the example-is-not-a-listing rule of 6.1 (R12) is written for the national lists of dimension 1. I applied 6.10 literally (named = obligation applies; `ihr` flag set). If R12 were applied to Annex 2, the human side would be skipped and dengue dimension 10 would be not_applicable.
- dengue, generic provisions of ncdc_technical_guidance_zoonotic_disease (dimensions 8, 9, 10 human). I applied them through the guidance's own list, Box 5 p035 (item "6. Dengue"), under 2.3 M1.
- dengue dimension 4. No rank-2 or rank-3 source states a time limit for the first report of a single dengue case (the technical guidance p072 timeline is for outbreak alerts, which 6.4 does not apply to a single case). The weekly IDSP cycle was coded from idsp_tot_manual_2020 p051 (rank 4); dengue is an entry on that manual's own list (p041).
- eastern_equine_encephalomyelitis dimension 4. Section 4 of Act 27 of 2009 gives no time limit; section 23(2) (pcicda_act_2009 p008, a provision serial 65 does not touch) requires the Veterinarian to report "forthwith". I took this as the shortest limit that applies to a reporter (6.4), giving `immediate`.
- cryptosporidiosis host_stratum. Manual 9.5 lists the WOAH chapter or page first and then "a peer-reviewed review". The WOAH page has no description and there is no chapter. The basis is an Indian peer-reviewed study (PMID 32095634), not a review, that names dairy cattle as the source of human infection. The only review in the capture (PMID 37016532) does not discuss hosts.
