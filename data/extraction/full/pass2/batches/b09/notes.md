## Disease names without a synonym row
none

## Registered governing sources not available to me, and cells made unlocated
none. Every registered governing source of both sides had a text folder (ihip_casedef_manual is resolved by R68; no NADRS or section-38 source is registered).
Cell made unlocated by manual 2.3 M1: kala_azar human dimension 9 (generic cross-notification text in ncdc_technical_guidance_zoonotic_disease p68-69 is not carried over, because kala-azar is not an entry on that instrument's own list, Box 5 p35); rating not_determinable.

## Sources whose absence made universe cells not_classified
No source was missing. host_stratum is not_classified for kyasanur_forest_disease and leprosy: no WOAH page or chapter exists and the PubMed abstracts in the folder do not state whether a domestic animal maintains the agent or is a named source of human infection (manual 9.5).

## Cases where a manual rule did not settle a value or rating
- Manual 2.3 M1 versus an animal side that lists the disease nowhere: for kala_azar, kyasanur_forest_disease and leprosy the animal side is coded absent (the Act's generic duties apply to scheduled diseases only), and for leishmaniosis the human side is coded absent (8.3 keeps it apart from kala_azar). M1 says a generic provision that does not apply leaves the side unlocated, never absent; I read M1 as covering diseases that are entries on another instrument of the same side, not diseases listed nowhere on that side.
- Manual 6.2 / 2.4 A, dimension 2 human: I took the 2024 P- and L-form list entries (rank 2) as the strongest-rank provision supplying `executive_instrument`; the manual does not say whether a bare list entry without a reporting-duty sentence counts as a legal-basis provision.
- Manual 6.4 and 2.4 A, dimension 4 human for leptospirosis and KFD: no rank 2 or rank 3 source gives a reporting time limit except ncdc_sssz_operational_guidelines_2023 p25 (sentinel-site P and L form entries "Real time"); I coded `immediate` from it. "Real time" is not in the word list of 6.4 and applies to sentinel sites only.
- Manual 6.9 for KFD human dimension 9: ncdc_cd_alert_kfd p5 says monkey surveillance is "to be carried out ... in collaboration with Forest and Veterinary Department"; coded `mandatory` ("is to be"), but the text names no report passed to the other sector.
- Manual 6.9 for leptospirosis human dimension 9: ncdc_technical_guidance_zoonotic_disease p69 says the animal sector "may be notified and shall be requested to visit"; coded `discretionary` because the notification itself is optional (the wording also contains "shall").
- Manual 6.8 data_link: written only for leptospirosis (the only disease where both sides have a located dimension-8 rule); the passage (ncdc_technical_guidance_zoonotic_disease p51, "Efforts are ongoing for data integration") is a plan, so `planned_link`.
- Manual 7.5 for kala_azar human test: "Rapid diagnostic test (RDT)" names no antibody or antigen type, so it maps to `other_test`; "Biopsy" and "bone marrow/spleen aspirate" give specimen `tissue`.
- Manual 6.3 for animal dimension 3: Village Officer duties (section 4 and section 30) were not coded as a separate reporter; owner_or_public and practitioner (Veterinarian) only.
- Leprosy: dimension 1 is absent on both sides, so dimensions 1-10 are not_applicable (G1, D10); no facts rows were written although ncdc-side NLEP documents (nlep_nsp_roadmap_2023_27, nlep_pep_guidelines) contain leprosy case-definition and surveillance text (the NSP roadmap p33 lists "Leprosy is not notifiable disease").
- Manual 9.3 for kala_azar: the WOAH folder for kala_azar is the Leishmaniosis chapter 3.1.11 (identical to the leishmaniosis folder); I coded woah=yes from it.
