# Notes, batch b27 (pass2, universe only)

## Disease names without a synonym row
none

## Registered governing sources not available to me, and cells made unlocated
none (no dimension ratings or facts were requested in this task). All seven benchmark texts of manual 9.1, the 2024 P and L sets, the Schedule sources (jan_vishwas_act_2026, indiacode copy) and the Tiwari priority paper were among my folders.

## Sources whose absence made universe cells not_classified
- streptococcal_toxic_shock_syndrome: zoonotic_ref, endemicity, host_stratum, in_scope and exclusion_reason are not_classified. The only registered text naming it (cdc_nndss_nnc_2026 p006) does not name the agent, and the Taylor 2001 lookup needs an agent species; I did not infer one. WOAH has no page or chapter for it (index and manual contents).
- endemicity and host_stratum are not_classified for the out-of-scope diseases (streptococcus_iniae_infection, syphilis, taura_syndrome): they are excluded as not_zoonotic (9.2), so neither column affects scope, and I did not code them.

## Cases where a manual rule did not settle a value (judgement calls)
- 9.3 / DEV-11, Taura syndrome: the WOAH disease page (woah_disease_pages__taura_syndrome p001) has no description but does carry Aquatic Code and Aquatic Manual chapter links, so it is not the empty stub DEV-11 describes. I coded woah=no (page exists, makes no statement that humans are infected). The Aquatic Manual chapter is not among my folders. If the author reads the page as a stub, the value is woah=no_page;taylor=no, still not zoonotic (same scope result).
- 9.3, surra and swine vesicular disease: the WOAH disease pages are empty stubs (DEV-11), so I used the Terrestrial Manual chapters. Surra chapter p003 says "some rare human cases have been described" (woah=yes). The SVD chapter p002 reports seroconversion in laboratory workers and mild human disease, never the word zoonotic; I coded woah=yes on "infects humans" (9.3).
- 9.3, VISA and VRSA: the disease names do not state the agent; cdc_nndss_nnc_2026 p006 prints them as sub-entries under "Staphylococcus aureus infection". I mapped them to S. aureus for the Taylor lookup (taylor=yes). Manual 8 does not say how to map an agent for the Taylor lookup.
- 9.3, syphilis: agent Treponema pallidum taken from the case definitions in eu_dec_2018_945 p044; Taylor records it as not zoonotic.
- 9.4, VISA: the 2016 and 2023 records are heterogeneous VISA (hVISA); only the 2020 report (PMID 32140317) finds VISA proper. Manual 9.4 does not say whether hVISA counts. Endemic holds with the three years cited.
- 9.4, strangles: strangles is absent from the WAHIS India file, so the animal leg rests on peer-reviewed reports (2025 and 2026 only, so sporadic). The 2022 PubMed hit is a Korean study and the 2025 BMJ hit is unrelated.
- 9.4, swine vesicular disease: no WAHIS row and no Indian report, so exotic, although the disease is on the Indian Schedule; 9.2 admits it on the Schedule entry.
- 9.4, surra: the WAHIS file has no surra rows for 2026; the latest report with a surra status is Jul-Dec-2025 (present).
- 9.5, surra: coded both because the WOAH chapter says wild animals can be a reservoir (p002); the chapter does not say this for India.
- 9.1 benchmark_flags: Staphylococcus aureus appears in eu_dec_2018_945 only in a footnote on antimicrobial resistance (p002), not as an own entry on the disease list, so no eu_hum flag. Reg. (EU) 2016/429 Annex II (p174) lists swine vesicular disease and Taura syndrome in crustaceans; Reg. (EU) 2018/1882 (p004) lists surra and (p008) Taura syndrome virus; both read as eu_ah.
- 9.2: staphylococcus_aureus_infection, _visa, _vrsa and strangles are on no Indian list or priority list, so they are benchmark-only and enter because they are endemic or sporadic and zoonotic by the primary rule.
