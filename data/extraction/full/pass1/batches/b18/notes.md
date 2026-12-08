# Notes, pass 1, batch b18

Diseases: vesicular_stomatitis, vibriosis, west_nile_fever, western_equine_encephalomyelitis, yellow_fever.

## Disease names without a synonym row

none

## Registered governing sources not available as text, and the cells this made unlocated

none. Every governing source of manual 2.2 had a text folder among the inputs. `ihip_casedef_manual` has no
folder; its register row says it is resolved (no separate manual; the current IHIP case definitions are the
registered 2024 P and L sets), so it was not treated as an unavailable source. Section-38 notifications and a
NADRS / Bharat Pashudhan list are not registered.

## Sources whose absence made universe cells not_classified

- vibriosis `host_stratum`: no WOAH disease page or Terrestrial Manual chapter exists (woah_disease_pages__index,
  woah_terrestrial_manual__contents), and no peer-reviewed review of the host role of non-cholera Vibrio species is
  among the folders (the PubMed capture holds abstracts of isolation and case reports only). The agent lives in the
  aquatic environment and seafood; none of the three strata of 9.5 can be chosen from the texts I have.

## Cases where a manual rule did not settle a value or rating, and judgement calls

- Manual 2.3 M1 for diseases on no human list (vesicular_stomatitis, western_equine_encephalomyelitis): the ToT
  manual's generic provisions (reporters, cycle, units, platforms, route p33, cross-sector p37 and p180-181) do not
  apply to them. M1 says a side is unlocated when a disease named on another instrument's list is not carried over;
  these two are named on no human list at all, so I coded the human side absent (as R30 in 6.10 does for diseases
  listed on neither side). Yellow fever IS on the 2024 P and L lists but not on the ToT list (p41), so its human
  dimensions 3, 4, 8, 9 and the dimension-10 route are unlocated (not_transferred=idsp_tot_manual_2020 p41).
- west_nile_fever human side, dimensions 3, 4, 8, 9, 10: located at rank 3 through the own lists of
  ncdc_sssz_operational_guidelines_2023 (p12, entry 10 "West Nile Virus") and ncdc_nohp_pcz_operational_guidelines
  (p63, "West Nile Fever" in the list of targeted zoonotic diseases). Judgement calls:
  - dimension 4: "on real time basis" (SSSZ p29; also "Real time" in the p25 table) coded `immediate`; 6.4 does
    not list the words "real time".
  - dimension 9: NOHP p36 "The RC will facilitate data sharing between the health, veterinary sector ..." coded
    `mandatory` ("will" with a named actor). The section is introduced by "programme activities are envisaged";
    I read the RC role as an existing assignment (10 RCs exist), not a future mechanism. SSSZ p23 (AIIMS "can play a
    key role" in joint outbreak investigations with Animal Husbandry, under "It is envisaged to collaborate with
    AIIMS") was treated as a plan and not kept.
  - dimension 10: NOHP p63 mentions "IHR perspectives" for zoonoses of pandemic potential only, without reporting
    or notification, so no international route; SSSZ p25 (data sharing with NPMU NOHP-PCZ of NCDC) gives
    `national_route`.
  - dimension 8 data link: NOHP p39 (proposed integration of NADRS and IDSP "could not be formalized as yet"; a
    joint portal "is proposed") = `planned_link`. napre_2021 p81/p99 (rabies only) and
    ncdc_technical_guidance_zoonotic_disease p67 (no own list naming these diseases) were not applied.
- Animal side (Act 27 of 2009 as amended; s.4 quoted from the India Code copy because serial 65 amends s.4(1) and
  s.4(3)): the owner and Veterinarian quotes contain the India Code amendment markers "]" and "2[" as printed;
  no bracket was added. s.4(2) (Village Officer visits "for reporting any outbreak"), which serial 65 does not
  touch, is cited from pcicda_act_2009 p3 in the dimension-8 rationale for the `outbreak` unit token. Dimension 8
  unit `individual_case` read from s.4(3) (report when "any animal is infected"); no platform is named at rank 1,
  so no platform row (2.4 A). Dimension 4 animal = `none`: no governing animal source at any rank states a time
  limit for these scheduled diseases (s.42(2)(aa) only empowers rules on time of reporting; no such rules are
  registered; the LHDCP "immediately" reporting at p14 belongs to the FMD programme).
- No animal governing source other than the Act names vesicular stomatitis, West Nile fever or western equine
  encephalomyelitis (LHDCP covers "exotic and emergent diseases" without a list naming them), so animal dimensions
  5-7 and 9 are absent.
- west_nile_fever human dimension 6: the L-form entry "An Acute Encephalitic Syndrome (AES) case" coded
  `neurological`; there is no epidemiological criterion at rank 2. Dimension 7: no specimen named at rank 2
  (specimens appear only at rank 3, SSSZ p37: lower_rank).
- yellow_fever human dimension 5: L-form "A presumptive case" read as a tier label (M2) giving `probable`, with L-form
  placement giving `confirmed`. The L-form exclusion "in the absence of recent yellow fever vaccination" was not
  coded as an epidemiological link.
- Universe, benchmark_flags: vesicular stomatitis is printed in Annex II (list of diseases) of the registered
  Regulation (EU) 2016/429 text (p174) but not in Implementing Regulation (EU) 2018/1882; coded `eu_ah` from the
  2016/429 text as registered. Directive 2003/99/EC lists "viruses transmitted by arthropods" generically; not
  counted as a listing of West Nile fever, WEE or yellow fever.
- Universe, zoonotic_ref for vesicular stomatitis: the WOAH disease page is an empty stub (DEV-11, no page); the
  Terrestrial Manual chapter decides (`woah=yes`). Yellow fever: the WOAH page has text but no zoonosis statement;
  the linked disease card (ADD-7) states "YFV is zoonotic".
- Universe, endemicity for west_nile_fever: WAHIS gives "No information" for India in every semester, which I did
  not treat as a WAHIS status; the human leg decides (endemic).
- Universe, host_stratum for vesicular stomatitis coded `domestic` from the WOAH chapter; the chapter calls the
  vector role unclear, so `both` was not chosen.
- IHR Annex 2 obligation quotes are from the OCR page p47 (ok_ocr; the native page has no list text) and need the
  author's confirmation against the page image.
