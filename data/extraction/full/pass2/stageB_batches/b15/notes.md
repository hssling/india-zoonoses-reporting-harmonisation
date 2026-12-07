## Disease names without a synonym row
none

## Registered governing sources not available to me, and the cells this made unlocated
none for the universe table. (ihip_casedef_manual has no text and is not a list source per the register note; the current P and L lists were read from idsp_pform_casedef_2024 and idsp_lform_casedef_2024, manual 9.1.) The WOAH Aquatic Manual chapters are not among my folders; only the empty WOAH disease-page stubs for IHN, IHHN and IMN were.

## Sources whose absence made universe cells not_classified
- ili: zoonotic_ref, endemicity and host_stratum are not_classified. ILI is a syndrome, so there is no agent to look up at WOAH, Taylor 2001 or WAHIS. in_scope=no with exclusion_reason=syndrome_or_slot was decided from manual 9.2 (syndromes are syndrome_or_slot) without the zoonosis cell.
- host_stratum is not_classified for hepatopancreatic_parvovirus_infection, hiv_infection, ichthyophthirius_multifiliis_infection, infectious_bovine_rhinotracheitis, infectious_bursal_disease, infectious_haematopoietic_necrosis, infectious_hypodermal_and_haematopoietic_necrosis and infectious_myonecrosis. All eight are not zoonotic (manual 9.3 primary rule) and so out of scope. I coded host_stratum only for the in-scope zoonosis (hepatitis_e), where the stratum matters. For HIV the three 9.5 classes do not fit a human-only agent; for the farmed aquatic agents 9.5 does not say whether farmed fish and shrimp count as domestic animals.

## Manual rules that did not settle a value
- 9.4 (endemicity), "reports of ... locally acquired animal cases in at least 3 different calendar years": the manual does not say whether the year is the year of publication or of the cases. I used the publication year. For hepatopancreatic_parvovirus_infection the 2017 PubMed record is a review ("Current status of viral diseases in Indian shrimp aquaculture") that names HPV as a significant agent in Indian shrimp, not a case report. I counted it as one report, giving two years (2017, 2025) and `sporadic`. If it is not counted, the result is still `sporadic` (one report, 2025).
- 9.4, "latest six-monthly report available at the cut-off": the WAHIS extract has a Jul-Dec-2026 semester with HPAI rows only. For the other diseases the latest semester with a row is Jul-Dec-2025, and I used that.
- 9.3, hiv_infection: the WOAH index lists a page "Immunodeficiency virus infection" (animal lentiviruses); I did not treat it as a page for HIV (no folder is available and the name is a different disease), so woah=no_page.
- 9.1 benchmark_flags for ili: the EU 2018/945 text uses "ILI" only in its abbreviation list and lists "Influenza" and "Influenza A/H5N1" as diseases; with 8.3 keeping ili apart from influenza, no benchmark names ILI as an entry, so `none`.
- 9.1 benchmark_flags for infectious_bovine_rhinotracheitis: the eu_ah flag rests on Implementing Regulation (EU) 2018/1882 (category C+D+E entry, p005); Regulation 2016/429 Annex II as printed does not name it.
- 9.2 on_idsp_p for hepatitis_e: the 2024 P form has only the syndrome entry "Acute Viral Hepatitis" (6.1: a syndrome is not a listing of a specific disease), so on_idsp_p=no; the L form lists "Hepatitis E" (p002), so on_idsp_l=yes.
- hepatopancreatic_parvovirus_infection: the Schedule entry (k)11 "Hepatopancreatic parvovirus" is mapped to this id by the synonym table; no other source lists it. schedule_group for the Schedule diseases: IBR b, IBD f, IHN i, Ich i, IHHN k, IMN k, HPV k (Jan Vishwas Act 2026, pp141-144).
