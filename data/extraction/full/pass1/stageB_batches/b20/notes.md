# Stage B notes: batch b20, pass1

## Disease names without a synonym row

none

## Registered governing sources not available as text, and the cells this made unlocated

none. This stage codes universe cells only. Every list source the universe columns need was among the folders:
`tiwari_2025_priority_zoonoses`, `idsp_pform_casedef_2024`, `idsp_lform_casedef_2024`, `jan_vishwas_act_2026`
(Schedule substituted by serial 65(O), pp. 140-144) and `indiacode_pcicda_2009_as_on_2026_07_01`. No section-38
notification is registered.

## Sources whose absence made universe cells not_classified

- `nairobi_sheep_disease` `zoonotic_ref` (and so `in_scope` and `exclusion_reason`): the captured WOAH Terrestrial
  Manual chapter 3.8.6 (`woah_terrestrial_manual__nairobi_sheep_disease` p1) has no text of its own; it only says "See
  Chapter 3.10.1. Bunyaviral diseases of animals (excluding Rift Valley fever and Crimean–Congo haemorrhagic fever)".
  The WOAH disease page (`woah_disease_pages__nairobi_sheep_disease` p1) has no description, only a link to the Manual.
  Chapter 3.10.1 and the WOAH page "Bunyaviral diseases of animals ..." (both in the indexes,
  `woah_terrestrial_manual__contents` p1 and `woah_disease_pages__index` p1) are not among my folders. Read literally,
  9.3 would give `woah=no` (a chapter exists and makes no statement that humans are infected), but the chapter is only
  a cross-reference to a chapter I could not read, so I did not code it. Taylor is the fallback only for
  `woah=no_page`, so it could not be used.
- `nairobi_sheep_disease` `host_stratum`: same reason. 9.5 puts the WOAH chapter first, and that chapter (3.10.1) is
  not available. The PubMed records describe a tick-borne disease of small ruminants but I did not code the stratum
  from them while the WOAH source that comes first is missing.
- `host_stratum` of `mikrocytos_mackini_infection`, `milky_haemolymph_disease_of_spiny_lobster` and
  `necrotising_hepatopancreatitis`: there is no WOAH disease page with a description and no Terrestrial Manual
  chapter, and the PubMed captures hold 0 records. No source says anything about hosts.

## Cases where a manual rule did not settle a value

- `host_stratum` of aquatic diseases (`monodon_slow_growth_syndrome`, `myxobolus_infection`, and the three above):
  manual 9.5 defines a domestic animal species as "livestock, poultry, companion or working animal". It does not say
  whether farmed shrimp or cultured fish count. The records do describe infections in cultured carp and farmed
  shrimp. Coded `not_classified`.
- `mumps` `host_stratum`: manual 9.5 offers only `domestic`, `both` and `wildlife_vector_only`. None of them fits an
  agent that no registered source names in any animal host. Taylor 2001 records Mumps virus as not zoonotic, and WOAH
  has no page. Coded `not_classified`.
- `necrotising_hepatopancreatitis` `zoonotic_ref`: the WOAH page names the Aquatic Code and Aquatic Manual chapters as
  links but gives no description. The manual 9.3 sentence (DEV-11) is about pages "with no chapter link". DEV-11 in
  `docs/DEVIATIONS.md` lists this id among the stub-only aquatic ids and says Aquatic Manual chapters stay excluded.
  So I coded `woah=no_page` and let Taylor decide (Hepatobacter absent, so `taylor=no`). The `in_scope` result is the
  same under the literal reading (`woah=no`).
- `taylor=` when the agent is not named. Manual 9.3 counts an agent absent from Taylor's database as `taylor=no`. For
  `milky_haemolymph_disease_of_spiny_lobster` no registered text names the agent. The database has no entry for the
  disease, the host (Panulirus, lobster) or the words of the disease name, so I coded `taylor=no`. For
  `monodon_slow_growth_syndrome` the agent component named in PMID 28523918 (Laem-Singh virus) is absent.
- `taylor=` when WOAH decides. Manual 9.3 says `not_checked` if WOAH decided the case and Taylor was not consulted,
  and that Taylor is consulted when S1 needs it. For `woah=yes` (mpox, new_world_screwworm) S1 does not need Taylor,
  so I wrote `not_checked`. For `woah=no` (myxomatosis) S1(b) needs it, so I consulted it: myxoma virus is absent,
  `taylor=no`.
- `host_stratum` codes that rest on a reading of the WOAH text:
  - `myxomatosis` = `both`: Manual chapter p2 says wild rabbits are reservoirs, insects transmit the virus to domestic
    rabbits, and in farms the virus is also transmitted by direct contact. I read this as domestic rabbits
    amplifying, with a wildlife and vector cycle as well.
  - `new_world_screwworm` = `both`: livestock are hosts of the parasite (husbandry wounds, preventive treatment of
    livestock), and the Florida outbreak was found "predominantly in wildlife".
- Endemicity from review statements. Manual 9.4 counts "peer-reviewed reports" of locally acquired cases. It does not
  say whether a review stating that a disease occurs in India counts as a report.
  - `monodon_slow_growth_syndrome` = `sporadic`: animal leg, from the 2017 review PMID 28523918 ("A more recent disease
    of L. vannamei in India is monodon slow growth syndrome").
  - `nairobi_sheep_disease` = `sporadic`: human leg, from the 2021 review PMID 33797610 ("Ganjam virus (GANV) ...
    infections have also been reported in India", in a review of tick-borne diseases among humans).
  - If such review statements do not count, both diseases are `exotic`.
- `mpox` endemicity: only two report years (2023 and 2026) explicitly describe locally acquired human cases in India.
  The 2024 review PMID 38243966 says the disease "also affects normal straight men and women who have no history of
  travel", but does not place that statement in India, so I did not count it. Counting it would give 3 report years
  (2023, 2024, 2026) and so `endemic`. It is a borderline case for the author.
- `nairobi_sheep_disease` animal leg: WAHIS gives a status ("Disease never reported") in every semester, so under 9.4
  WAHIS alone decides that leg (exotic). PubMed records of NSDV genomes from Indian ticks (PMID 40620900, 2025) were
  therefore not used for the animal leg.
