# Notes (pass2)

## Disease names without a synonym row
none

## Registered governing sources not available to me, and the cells this made unlocated
- epidemic_diseases_act_1897 (human, rank 1): no text folder. Added as stronger_rank_unavailable to every human dimension 2-9 rating coded from a weaker rank. It did not by itself make any cell unlocated.
- ihip_casedef_manual (human, rank 2): no text folder. Made human scrub_typhus dimension 6 unlocated (epi_link has no passage in the P-form set; rule 2.4 A (i)), so rating not_determinable (G3). Added as stronger_rank_unavailable to human dimensions 3, 4, 8, 9 coded from rank 3 or 4.
- woah_tahc_ch1_3 and woah_aahc_ch1_3 (WOAH lists): not available, so animal-side applicability of the dimension-10 obligation is undetermined for all three diseases; dimension 10 = not_determinable (manual 6.10). IHR Annex 2 (who_ihr_2005_consolidated p47, OCR) does not name rabies, brucellosis or scrub typhus, so the human side is skipped.
- pcicda_act_2009_gazette (animal, rank 1): no text folder. I treated it as the same Act as pcicda_act_2009 ("one source for every rule here", manual 2.2) and did not mark animal cells unlocated because of it. If the author reads 2.3 strictly, every animal "absent" cell would be unlocated.
- Section-38 notifications, NADRS/Bharat Pashudhan manual: not registered, so not governing sources; animal-side cells with no provision in the Act or NAPRE are coded absent, not unlocated.
- tiwari_2025_priority_zoonoses, the EU benchmarks and WOAH lists are not in my folders: on_priority, zoonotic_ref, benchmark_flags, endemicity and host_stratum left empty in universe.csv.
- state_matrix.csv: no registered State instruments, header only.

## Cases where a manual rule did not settle a value or rating
- 6.2 / 2.4 A: whether a bare list entry on the P-form set counts as a "provision" for dimension 2 (executive_instrument) is not stated. I coded human dimension 2 = executive_instrument with the P-form entry as the quote. NAPRE p86 (rank 3) names the Epidemic Diseases Act for human rabies notification, which sits uneasily with "no statutory source stated".
- 6.5: whether "suspect" and "suspected or probable" inside the rabies P and L definitions are tier labels. I counted them (labels the text uses), giving confirmed+probable+suspected for human rabies. For scrub typhus "should be suspected as a case of Rickettsial infection" I did not count suspected.
- 7.2: photophobia, anxiety, hypersalivation, abnormal vocalization, multi-organ involvement and endocarditis fit no class and went to other_sign; sensory changes, meningitis and encephalopathy went to neurological.
- 7.5: "isolation in cell culture or laboratory animal" coded as both culture and animal_inoculation.
- 6.8: "IDSP portal" (ToT 2020) not coded as other_named_system because IHIP replaces it in the same manual; hard-copy and email transmission coded paper_or_email (cited). NAPRE's planned dedicated portal not coded as a platform.
- 6.8: the ToT p181 recommendation to share data between IDSP and Animal Husbandry was treated as a recommendation, not a documented link; no data_link row for brucellosis or scrub typhus (link=none_located). Rabies data_link = planned_link (NAPRE p81).
- 6.9: ToT p105 bullet "Inter-sectoral coordination with Animal Husbandry department" (scrub typhus) has no modal word, so it fits neither mandatory nor discretionary: human scrub typhus dimension 9 left unlocated. ToT p181 brucellosis sentence ("Veterinary lab may also test human sample") coded discretionary.
- 6.3: the Act's section 30 (village and department officers bound to give immediate information to the Veterinary Officer) was not coded as an animal reporter because the manual's reporter tokens do not clearly cover officials; section 4 (owner_or_public, practitioner) used. Human reporter for brucellosis and scrub typhus taken from ToT P-form and L-form reporting text (rank 4); recipient "respective District" read as own_sector_authority.
- 6.4: Act section 23(2) ("shall forthwith give a detailed report ... to the Veterinary Officer") taken as the animal first-report limit (immediate); it is triggered after a segregation order, which the manual does not address.
- 2.1: NAPRE (jointly issued, owner names the human centre with DAHD) used for animal-side rabies dimensions 5, 6, 7 and 9 only from passages assigning the procedure to veterinary actors (p87, p91).
