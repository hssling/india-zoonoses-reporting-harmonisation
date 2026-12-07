## Disease names without a synonym row
none

## Registered governing sources not available to me, and the cells this made unlocated
Stage B universe task: no facts or ratings were coded, so no unlocated cells arise. Not among my text folders: ihip_casedef_manual (no text registered), idsp_pform_casedef_2024_v20240627, pubmed_india_2016_2026 (the whole-source folder holds only the index; the per-disease folders were used), woah_disease_pages for diseases outside my list, woah Aquatic Manual.

## Sources whose absence made universe cells not_classified
- host_stratum = not_classified for edwardsiella_tarda_infection, enteric_fever, enteric_septicaemia_of_catfish, enterocytozoon_hepatopenaei_infection, epizootic_haematopoietic_necrosis and epizootic_ulcerative_syndrome. No WOAH Terrestrial Manual chapter or WOAH disease page text gives host information for them (the EHP, EHN and EUS pages have no description; no page exists for the others), and the manual does not settle the two cases below.
- All seven benchmark lists were among my folders, so no benchmark_flags cell is not_classified.

## Cases where a manual rule did not settle a value
- 9.5 (host stratum) for fish and shrimp diseases: the codes are defined for "livestock, poultry, companion or working animal"; the manual does not say whether farmed fish or shrimp are domestic animals. Left not_classified rather than guessed.
- 9.5 for enteric_fever: Salmonella Typhi is a human-restricted agent; none of `domestic`, `both`, `wildlife_vector_only` describes it ("maintained only in wildlife and/or arthropod vectors" is false). Left not_classified.
- 9.3 / DEV-11 for epizootic_haematopoietic_necrosis and epizootic_ulcerative_syndrome: the WOAH pages have no description of the disease but do carry Aquatic Code and Manual chapter links. DEV-11's parenthesis ("with no chapter link") says an empty stub is a page without chapter link, so I treated them as pages making no statement that humans are infected (woah=no). Reading them as no page would give woah=no_page, Taylor 2001 does not record either agent (taylor=no), and the same not_zoonotic result.
- 9.3 for epizootic_haemorrhagic_disease: the WOAH page shows only generic "Terrestrial Code / Terrestrial Manual" links (no chapter named), but the Terrestrial Manual chapter 3.1.7 text is available and states "There is no known risk of human infection with EHDV", so woah=no from the chapter.
- 9.3 for enteric_fever: the WOAH index has "Salmonellosis (S. enterica, all serovars)", which the synonym table ties to non_typhoidal_salmonellosis, not to enteric fever; I coded woah=no_page. If that page were taken as the page for typhoid it would give woah=no or yes without a typhoid statement; the not_zoonotic result stands either way only if it says nothing about S. Typhi infecting animals.
- 9.4 for enzootic_bovine_leucosis: WAHIS reports "Disease absent" for India in every semester, so WAHIS alone decides the animal leg (exotic), although PMID 30044055 (2018) reports BLV genotype 6 in Indian cattle. Rule 9.4 (WAHIS first) followed literally.
- 9.4 for epizootic_haemorrhagic_disease: WAHIS gives No information in every semester; the one PubMed record tested Indian cervids for EHDV and reports only PPRV positive, so no locally acquired case is reported (exotic).
- 9.4 for edwardsiella_tarda_infection: the 2019 and 2021 Indian records (isolate characterisation, laboratory strain) do not state a locally acquired case, so I counted only the 2020 animal report and the 2023 human case (sporadic). Counting 2019 and 2021 would make the animal leg endemic.
- 9.4 for ehrlichiosis: canine Ehrlichia canis infections were counted as animal cases of the disease id; the Taylor zoonotic species are other Ehrlichia species.
- 9.2: ehrlichiosis is listed on no Indian instrument I read (P/L 2024, Schedule, priority list); I did not read the 2020 ToT manual or the NCDC zoonoses manual for it, so in_scope = yes rests on the benchmark-only route (zoonotic, endemic).
- Source tidy-up: the first command I ran listed the folder data/extraction/full/pass2/stageB_batches/b10 (file names only, one file, batch.txt); I did not open any file in it or in any other extraction folder.
