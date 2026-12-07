# Notes, pass2, batch b06

## Disease names without a synonym row
none

## Registered governing sources not available to me, and the cells this made unlocated
none (this stage codes only the universe table; every list source and all seven benchmark texts were among my folders). ihip_casedef_manual has no text and is resolved in the register as the 2024 P and L sets, which I read.

## Sources whose absence made universe cells not_classified
None absent. I wrote not_classified in endemicity and host_stratum for seven diseases that are out of scope as not_zoonotic (caligus_infestation, cancer, candida_auris, candida_auris_screening, caprine_arthritis_encephalitis, carbapenemase_producing_organisms, carbapenemase_producing_organisms_screening) and for host_stratum of california_serogroup_virus_disease (exotic, no host source in my folders). Manual 9.4 and 9.5 apply to zoonoses in the audited universe (9.2); for these rows I did not code them, so the cell is "not yet classified", not a finding.

## Cases where a manual rule did not settle a value
- california_serogroup_virus_disease, zoonotic_ref taylor=yes: Taylor 2001 lists "California encephalitis virus" (zoonotic yes), not the serogroup. Manual 9.3 does not say whether the namesake member stands for the serogroup, and 8.3 has no keep-apart rule for california_serogroup_virus_disease versus california_encephalitis_virus_disease. I coded taylor=yes; if no, the row would be not_zoonotic instead of benchmark_only_exotic (out of scope either way).
- campylobacteriosis host_stratum: manual 9.5 asks whether a wildlife cycle also maintains the agent. PubMed abstracts (PMID 29163646 captive wildlife 0.8 percent; PMID 34260789 crows, hypothesis only) do not show it, so I coded domestic.
- campylobacteriosis benchmark_flags: woah is not set because Terrestrial Code ch. 1.3 text names only bovine genital campylobacteriosis, although the WOAH disease page (an empty stub, DEV-11) is headed "Listed Disease". Manual 9.1 says flags come from the benchmark texts only. eu_ah is set from Reg. (EU) 2016/429 Annex II (eu_reg_2016_429 p174).
- candida_auris_screening and carbapenemase_producing_organisms_screening are surveillance categories of the same agent or trait; manual 9.2 has no rule for them, so I used not_zoonotic (9.3, Taylor and WOAH absent) rather than syndrome_or_slot.
- caligus_infestation (Schedule group i) and caprine_arthritis_encephalitis (group c) are on the Schedule in force but not zoonotic under 9.3; per 9.2 they are out of scope.
