# Notes: pass1, batch b11 (measles, melioidosis, mers, mpox, new_world_screwworm)

## Disease names without a synonym row

none

## Registered governing sources not available as text, and the cells this made unlocated

- `ihip_casedef_manual` (human, rank 2) has no text folder. Its register row says it is RESOLVED: there is no
  separate manual; the current IHIP case definitions are the registered 2024 P and L sets (ruling R68). It was
  therefore not treated as an unavailable source, and no cell was made unlocated on its account. If this reading is
  wrong, every human cell coded `absent` in this batch becomes `unlocated` (manual 2.3).
- No other governing source of either side was missing. The NADRS / Bharat Pashudhan list (animal, rank 2) and
  section-38 notifications are not registered, so they are not unavailable sources.

## Sources whose absence made universe cells not_classified

- host_stratum `measles`: neither a WOAH disease page nor a Terrestrial Manual chapter exists, and no registered
  peer-reviewed source among the batch folders addresses animal hosts of measles virus (the PubMed captures are
  Indian occurrence searches).
- host_stratum `melioidosis`: the WOAH chapter (3.6.10) describes B. pseudomallei as a soil bacterium that infects
  humans and animals from the environment. None of the three 9.5 codes fits an environmental (sapronotic)
  reservoir: no domestic maintenance host or named animal source of human infection, and no wildlife or vector
  maintenance. Manual 9.5 does not settle this, so the cell is `not_classified`.

## Cases where a manual rule did not settle a value or rating, and the readings used

1. Unlocated vs absent for a side that lists the disease nowhere (manual 2.3, M1, against 5 G4/G5, 10 and 14 S5).
   M1 makes a side unlocated when an instrument's generic procedures are not carried over to a disease. It was
   applied only where the disease is listed on that side but is not an entry on the instrument's own list:
   MERS and mpox (human: listed on the 2024 P/L sets, not on the ToT 2020 lists p40-41 or its zoonoses list p180,
   so they are `not_transferred=idsp_tot_manual_2020`). Where a side lists the disease on none of its lists
   (measles and mpox on the animal side, new world screwworm on the human side), the other dimensions of that side
   were coded `absent`, following manual 10 ("an absent animal side is a gap (G4/G5)") and the S5 description
   of the extractors' ratings as not_aligned through G4/G5.
2. Mpox, human, dimension 3: the rank-3 instruments (`ncdc_cd_alert_mpox_2024` p4, `mohfw_mpox_management_guidelines_2022`
   p6) say "Report any suspected case immediately to the DSU/State Surveillance Units (SSUs) and CSU" without naming
   who reports. The wording fits no reporter code, so the side is unlocated (manual 2.3, last sentence); the
   community reporting tool (CD alert p8, "may be used by the community") is not a duty. The same passage was used
   for dimension 4 (`immediate`) and dimension 10 (`national_route`).
3. Measles, human, dimension 4: `idsp_tot_manual_2020` p253 makes "A single case of probable measles from a tribal or
   remote area" an outbreak-response trigger, and p107 says every outbreak is reported to the District immediately.
   The trigger is limited to tribal or remote areas, so it is not a rule that a single case of measles triggers
   immediate reporting (manual 6.4); the weekly cycle (p51) was coded. The IHIP feature "Capture real-time or daily
   surveillance data" (p81) describes the platform and states no time limit.
4. Measles, human, dimension 9: the ToT cross-sector mechanism (pp180-181) is written for zoonoses; measles is an
   entry on the ToT lists but is grouped as a vaccine-preventable disease (p39), not a zoonosis, so the provision
   does not apply and the side is `absent`.
5. Animal side, dimension 3 (MERS, new world screwworm): the Act s.4(1) as amended (India Code p7) names the reporter
   inside an amendment bracket, so the quote is the duty-and-recipient words that follow it; s.4(3)'s recipient
   words (also inside an amendment bracket) are cited in the rationale. The Village Officer's duty to "visit the area
   ... for reporting any outbreak" (s.4(2)) was not coded as a separate reporter.
6. Animal side, dimension 8: s.4 states no reporting system; "report the same in writing" was not read as naming
   paper forms, registers or email (manual 6.8), so there is no `platform` row. Units: s.4(1) (report of an animal
   believed infective) = `individual_case`; s.4(2) (reporting any outbreak) = `outbreak`.
7. Data link (dimension 8): the passages on linking NADRS/NADRES with IDSP/IHIP are plans (`napre_2021` pp81, 88, 99;
   `ncdc_nohp_pcz_operational_guidelines` p39; `ncdc_technical_guidance_zoonotic_disease` p67) and sit in
   instruments whose lists do not name any disease of this batch (rabies-only plan; NOHP and technical-guidance
   priority lists). No `data_link` row was written; every rationale says `link=none_located`.
8. Measles universe: WOAH has morbillivirosis pages (canids and felids, marine mammals, non-human primates, other
   hosts) but no measles page or chapter; these were not read as a measles page (DEV-13: no inference from a related
   group page), so `woah=no_page`. Taylor 2001's bold table records "Measles virus" as zoonotic, so the literal
   primary rule gives zoonotic and measles is in scope. This result rests entirely on the Taylor lookup.
9. Melioidosis: listed on no Indian list (not on the 2024 P/L sets, the ToT lists, the Schedule or the priority
   list), so it is a benchmark-only zoonosis (us_nndss, us_nlrad). It is in scope because its human leg is endemic
   (9.2). Dimensions 1-9 are `not_applicable` (G1). The ZDPHI manual chapter (p181) states "Melioidosis is not
   included as a notifiable disease in India"; it gives no case definition or reporting provision, so no facts rows
   were written. Dimension 10 is `not_applicable` (melioidosis is not on the WOAH list or in IHR Annex 2).
10. Host stratum for MERS (`domestic`) and new world screwworm (`both`) is coded from the WOAH host statements,
    although neither has been reported in India (WAHIS "Disease never reported"); 9.5 asks the question "in India".
11. Tier tokens: the MERS P-form entry is unlabelled (probable by placement) and the L-form entry reads "A presumptive
    case with" (probable and confirmed); mpox likewise. The rank-3 mpox texts (suspected, probable, confirmed) are
    weaker-rank and only noted as `lower_rank`.
