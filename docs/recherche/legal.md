<!-- capsule-fine:entete -->
<a href="../../README.md"><picture><source media="(prefers-color-scheme: dark)" srcset="../brand/logo/logo-sombre.svg"><img src="../brand/logo/logo-clair.svg" alt="Capsule Fine" height="40"></picture></a>

# Clignotants LED DIY pour MT-07 (L3e) : cadre légal et technique

Research date: 2026-12-05. Every claim has a source URL. "[UNVERIFIED]" marks inferences or
points I could not confirm from a primary text. I read the primary UN texts from EUR-Lex and
from Wayback copies of unece.org, because unece.org blocks automated fetches.

## TL;DR (en français)

- **Feu (composant).** Un clignotant moto neuf s'homologue aujourd'hui sous le **règlement ONU R148, série 01**, catégories **11/11a/11b/11c** à l'avant et **12** à l'arrière. R148 a absorbé et gelé **R50**, l'ancien règlement des feux de catégorie L. **R149** (projecteurs) et **R150** (catadioptres) ne concernent pas les clignotants. **Montage sur la moto.** C'est **R53** qui le régit : 240 mm entre les clignotants avant, 180 mm entre les arrière, hauteur de 350 à 1200 mm, 90 ± 30 éclats/min, témoin obligatoire.
- **Séquentiel.** Le défilement est **explicitement autorisé pour les motos** : R148 §5.6.5 (série 01) / §5.6.11 (série 00), et avant cela R50 §6.8/6.9. Conditions : progression régulière de l'intérieur vers l'extérieur, chaque LED reste allumée jusqu'à la fin de l'éclat, séquence terminée en **≤ 200 ms**, écart ≤ 50 mm entre segments, et surface éclairante dans un rectangle de rapport **largeur/hauteur ≥ 1,7**.
- **Fondu doux.** Le « soft fade » (montée progressive) **n'est prévu nulle part**. R53 §5.8.1 ne permet de faire varier la photométrie pendant un éclat que *par activation séquentielle*. Un fondu visible sort donc du cadre homologable. C'est mon interprétation, aucun texte ne l'interdit en toutes lettres.
- **En France, sans marquage E.** C'est **R321-4 al. 5** du Code de la route : usage d'un dispositif non conforme à un type homologué, contravention de **3e classe** (68 €, 450 € max) et immobilisation possible. R313-1 et R313-14 sont aussi de 3e classe. Au **contrôle technique moto** (depuis le 15/04/2024), le marquage n'est vérifié que si le feu n'est pas d'origine. Couleur, position ou intensité non conforme = défaillance **mineure** (4.4.1.a.6). Feu défectueux = défaillance **majeure** (4.4.1.a.7). Aucun code « absence de marquage E » n'est prévu pour les clignotants.
- **Pas de voie DIY réaliste.** Un particulier ne peut pas obtenir un E-mark pour une pièce unique : il faut un dossier constructeur, des essais par un service technique et une conformité de production. La RTI DREAL homologue un *véhicule*, pas un feu, et la DREAL exige des feux marqués E. Des clignotants séquentiels homologués existent dans le commerce (Kellermann Jetstream, Highsider smart Run / Stripe-Run, marques chinoises « 50R »). La voie légale est d'acheter un feu homologué et, au mieux, d'en piloter l'électronique.

---

## 1. Which regulations apply

| Regulation | Scope | Status |
|---|---|---|
| **R50** | Position, stop and direction-indicator lamps for L-category vehicles (cat. 11, 11a, 11b, 11c front / 12 rear) | Frozen. Merged into R148. R53 still accepts R50 approvals ([R53 04-series text](https://www.marklines.com/statics/unece/pdf_202411/ECE-TRANS-WP.29-2023-91E.pdf), §6.3.2) |
| **R6** | Direction indicators for M/N vehicles (cat. 1, 1a, 1b, 2a, 2b, 5, 6) | Frozen. Merged into R148 |
| **R148** (LSD) | All light-signalling lamps, including cat. 11/11a/11b/11c/12 | **Current.** In force 15 Nov 2019. Consolidates R4, 6, 7, 23, 38, **50**, 77, 87 and 91 "without changing any of the detailed technical requirements" ([EUR-Lex R148 2021/1719](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:42021X1719); [UNECE page](https://unece.org/transport/documents/2021/05/standards/un-regulation-no-148-light-signalling-devices-lsd)) |
| R148 **01 series** | Performance-based rewrite | In force **4 Jan 2023**. From **1 Sep 2026**, Contracting Parties need not accept *new* approvals to the 00 series (§7.2.2) ([R148 Amend.5 / 01 series](https://web.archive.org/web/2024id_/https://unece.org/sites/default/files/2023-06/R148am5e.pdf)) |
| R149 / R150 | Road-illumination devices (headlamps) / retro-reflective devices | Not relevant to indicators ([AEB overview](https://www.aeb.be/en/ece-r148), [Wikipedia WP.29](https://en.wikipedia.org/wiki/World_Forum_for_Harmonization_of_Vehicle_Regulations)) |
| **R53** | *Installation* of lighting on **L3** vehicles | 02 series consolidated on EUR-Lex ([R53 2020/31](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX%3A42020X0031)). A 03 series was proposed in 2019 ([WP.29/2019/80](https://www.marklines.com/statics/unece/pdf_202003/ECE-TRANS-WP29-2019-080e.pdf)). A 04 series was voted at WP.29 in Nov 2023 ([WP.29/2023/91](https://www.marklines.com/statics/unece/pdf_202411/ECE-TRANS-WP.29-2023-91E.pdf)). [UNVERIFIED: exact 04-series entry-into-force date] |
| EU Reg. 168/2013 + Delegated Reg. **3/2014** Annex IX | EU type-approval of L3e vehicles. Makes the UNECE lighting regulations compulsory, with L3 read as L3e | [3/2014 on EUR-Lex](http://data.europa.eu/eli/reg_del/2014/3/oj), [legislation.gov.uk copy](https://www.legislation.gov.uk/eur/2014/3/data.xht) |

**Answer: approval route for a new indicator today.** A new indicator would be approved as a
category **11x (front) / 12 (rear) lamp under UN R148, 01 series**, with marking "148R" plus an
E-number. The lamp can carry a Unique Identifier (UI) instead of the full mark ([R148 00 series §3.3.3, EUR-Lex](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:42021X1719); [AEB](https://www.aeb.be/en/ece-r148)). Secondary sources say approvals already granted under R50/R6 stay valid ([Betalight](https://betalight-tactical.com/knowledge-base/regulations/ece-r148)). [UNVERIFIED: whether authorities still grant *brand-new* R50 approvals. In practice new designs go to R148.]

## 2. Photometric and installation requirements

### 2.1 Category definitions: distance from the passing-beam headlamp
Source: R148 Table 1 ([EUR-Lex](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:42021X1719)).
- **11**: ≥ 75 mm from the passing beam
- **11a**: ≥ 40 mm
- **11b**: ≥ 20 mm
- **11c**: any distance
- **12**: rear indicator for L-category

### 2.2 Luminous intensity (cd)

| Cat. | Min. on reference axis | Max., R148 00 series | Max., R148 01 series |
|---|---|---|---|
| 11  | 90  | 1000 | 1200 |
| 11a | 175 | 1000 | 1200* |
| 11b | 250 | 1200 | 1200* |
| 11c | 400 | 1200 | 1200* |
| 12  | 50  | 500  | 500  |

Sources: 00 series Table 8 ([EUR-Lex](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:42021X1719)); 01 series Table 8 ([R148am5e](https://web.archive.org/web/2024id_/https://unece.org/sites/default/files/2023-06/R148am5e.pdf)).
\*The 01-series table prints "1.20·10²" (120 cd) for 11a/b/c. That is below their own minimum, so it is
an obvious typo for 1.20·10³.

Further intensity rules:
- **Off-axis:** the minimum follows the standard light distribution (Annex 3, Fig. A3-I), given as a percentage of the axis minimum.
- **Floor:** at least **0.3 cd** everywhere in the geometric-visibility field (00 series §5.6.5; 01 series Table 8).
- **Flashing-mode measurement:** allowed for LEDs at f = 1.5 ± 0.5 Hz, pulse > 0.3 s. The reported value is the **peak**. Intensity must still comply after 1 min and after 30 min of flashing at 1.5 Hz and 50 % duty (00 series §5.6.6 and §5.6.10).

### 2.3 Colour
- R148 §5.6.9 (00) / §5.6.7 (01): "The colour of the light emitted shall be amber."
- The coordinates come from R48 (R53 §2.10), in CIE 1931:
  - towards green: **y ≤ x − 0.120**
  - towards red: **y ≥ 0.390**
  - towards white: **y ≥ 0.790 − 0.670x**
- Sources for the coordinates: [UN R65 text, same definition](https://unece.org/fileadmin/DAM/trans/main/wp29/wp29regs/2011/r065r2e.pdf), [Wikipedia "Amber (color)"](https://en.wikipedia.org/wiki/Amber_(color)), [Fluxim](https://www.fluxim.com/research-blogs/how-oledworks-advances-multi-stack-oleds-using-setfos-and-laoss). I did not read these lines directly in the current R48 consolidated text.

### 2.4 Geometric visibility and apparent surface
- **Angles for cat. 11/11a/11b/11c/12:** horizontal **20° inboard / 80° outboard**, vertical **15° up / 15° down**. The downward angle drops to **5°** if the lamp is mounted below 750 mm (R148 Annex 2 table, [01 series](https://web.archive.org/web/2024id_/https://unece.org/sites/default/files/2023-06/R148am5e.pdf); R53 §6.3.4, [EUR-Lex](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX%3A42020X0031)).
- **Apparent surface:** R148 01 series §5.6.3 says "Minimum or maximum area of apparent surface: **No requirements**." There is no minimum area. The constraints are the intensities above and, for sequential lamps, the 1.7 aspect ratio (§3).

### 2.5 Installation on an L3 vehicle (R53, 02 series)
Source: [EUR-Lex 2020/31](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX%3A42020X0031); the 180 mm rule is also in [R53 Rev.4 Amend.2](https://www.marklines.com/statics/unece/pdf_202003/R053r4am2e.pdf).
- **§6.3.1 Number:** two per side.
- **§6.3.3.1 Front width:**
  - at least **240 mm** between the illuminating surfaces
  - outside the vertical planes tangent to the outer edges of the headlamp(s)
  - minimum distance to the passing-beam headlamp set by indicator intensity: 90 cd → 75 mm, 175 cd → 40 mm, 250 cd → 20 mm, 400 cd → ≤ 20 mm
- **Rear width:** at least **180 mm** between the inner edges of the illuminating surfaces.
- **§6.3.3.2 Height:** **350 to 1200 mm** above the ground.
- **§6.3.3.3 Length:** rear indicators no more than **300 mm** forward of the rearmost point of the vehicle.
- **§6.3.6.1 Electrical:** independent of the other lamps. One control per side.
- **§6.3.7 Tell-tale:** **mandatory**. It may be optical, auditory or both. If optical, it must be a **flashing green** lamp. On a failure it must go out, stay steady, or change frequency markedly.
- **§6.3.8.1 Flash rate:** **90 ± 30 flashes per minute** (1.0 to 2.0 Hz).
- **§6.3.8.3 Timing:** the light must appear **≤ 1 s** after the control is operated, and the first extinction must come **≤ 1.5 s** after it.
- **§6.3.8.4 Failure:** if one lamp fails (other than a short circuit), the other lamps on that side must keep flashing or stay lit.
- **On-time ratio:** R53 02 series sets **no duty-cycle requirement** for normal indicator flashing. The only "on time = off time ± 10 %" rule is for the anti-theft status indication (§6.3.6.3). R148 tests at a 50 % duty factor. [Note: check the 03/04 series text if you need certainty.]
- The French CT instruction repeats that the tell-tale is mandatory ([IT CL F4 B](https://www.utac-otc.com/Categorie_L/Documents/IT%20CL%20F4B-ECLAIRAGE-20241125.pdf) §4.9).

## 3. Sequential (dynamic) indicators

**Yes, allowed for L-category.**
- **R50 §6.8, renumbered §6.9 in Rev.4:** "For direction indicator lamps of categories **11, 11a, 11b, 11c or 12** the flash may be produced by sequential activation of their light sources if…" ([R50 Rev.4](https://web.archive.org/web/2024id_/https://unece.org/sites/default/files/2023-09/R050r4e%20.pdf); [R50 Rev.3 Amend.4](https://www.unece.org/fileadmin/DAM/trans/main/wp29/wp29regs/2018/R050r3am4e.pdf)). [UNVERIFIED: it was probably added by Supplement 20, in force 10 Feb 2018.]
- The first proposal for L-vehicles was discussed at GRE-76 in 2016. India asked to drop the 1.7 ratio for two-wheelers ([GRE-76-05](https://unece.org/DAM/trans/doc/2016/wp29gre/GRE-76-05e.pdf)), but the ratio **is** in the adopted R50 Rev.4 text.
- **R148 00 series §5.6.11 / 01 series §5.6.5:** same text, for categories 1, 1a, 1b, 2a, 2b, **11, 11a, 11b, 11c, 12** ([EUR-Lex R148](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:42021X1719); [01 series](https://web.archive.org/web/2024id_/https://unece.org/sites/default/files/2023-06/R148am5e.pdf)).
- **R53 §5.8.1 (installation side):** "The photometric characteristics of a direction indicator lamp … specified in UN Regulation No 50 or 148 **may be varied during a flash by sequential activation** of light sources as specified in … §5.6.11 of R148 or §6.8 of R50" ([EUR-Lex R53](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX%3A42020X0031)). §2.21 defines "sequential activation" as light sources wired to switch on in a predetermined sequence.

**Conditions (R148 §5.6.11 / R50 §6.9), checked in flashing mode:**
- **(a)** Each light source, once activated, **stays lit until the end of the ON cycle**. No chaser and no moving dot.
- **(b)** The sequence proceeds in a **uniform, progressive manner from inboard to outboard** of the light-emitting surface.
- **(c)** **One signal**, with no interruption and no vertical oscillation (at most one change of vertical direction).
  - Gaps between distinct parts must be **≤ 50 mm**.
  - The parts must not overlap vertically.
  - The gaps must not be used for any other lighting function.
- **(d)** The variation must **finish ≤ 200 ms after the start of the ON cycle**. After that, the lamp stays fully and steadily lit until it goes off.
- **(e)** The rectangle around the light-emitting surface, with its long sides parallel to the H-plane, must have a **horizontal : vertical ratio ≥ 1.7**. A round or square lamp therefore cannot be sequential.
- The full photometry must still be met. The reported value is the peak in flashing mode (§2.2).
- A lamp able to run in different modes (sequential or not) without optical change is not a different type (R148 §2.x "type" definition).
- A GRE draft would add that an indicator with both modes "shall not switch between both modes once activated" ([GRE/2023/9/Rev.3](https://unece.org/sites/default/files/2024-08/ECE-TRANS-WP.29-GRE-2023-09r3e.pdf)). [UNVERIFIED: whether it was adopted.]

**Soft fade (gradual rise or fall): not provided for.**
- R53 §5.8.1 permits varying the photometry during a flash **only** "by sequential activation of light sources". A PWM ramp of the whole lamp is a different variation, and no paragraph allows it.
- R148 test procedures assume a near-square pulse: voltage rise and fall time < 0.01 s, no overshoot (§5.6.6(a)).
- SAE's 2018 GRE paper notes that R6/R48 allow sequential indicators and that "no other lamp should be sequentially illuminated" ([GRE/2018/20](https://unece.org/DAM/trans/doc/2018/wp29gre/ECE-TRANS-WP29-GRE-2018-20e.pdf)).
- No text says "fading is forbidden". The 200 ms rule is the only explicit timing window for any variation.
- **Defensible design:** a sweep that finishes within 200 ms, with each segment snapping on (or ramping within a few ms), then fully on until switch-off. A per-segment fade-in that ends within the 200 ms may be argued as part of the sequence, but it is a grey zone. A slow (≥ 200 ms) fade-in or fade-out of the whole lamp is outside the approvable envelope. [Interpretation, UNVERIFIED with any approval authority.]
- Timing limits: the first light must appear ≤ 1 s after the switch, and the flash rate must stay at 60 to 120 per minute (R53).

## 4. France

### 4.1 Code de la route
- **R321-4 al. 5** (version in force since 25 Jul 2022, décret 2022-1040): *using* a device that does not conform to a type-approved type, where approval is required, is a **contravention de 3e classe**. Al. 4: *selling* one is **4e classe**. The vehicle may be immobilised or impounded (L325-1 to L325-3) ([Légifrance R321-4](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000046086891); [natinf](https://natinf.fr/article/R321-4)).
- **R313-1:** a vehicle may only carry lighting and signalling devices provided for by the Code, installed as prescribed. **3e classe**, plus immobilisation.
- **R313-31 III:** the minister may ban lighting devices "non conformes à des types ayant reçu son agrément" ([Légifrance section R313](https://www.legifrance.gouv.fr/codes/section_lc/LEGITEXT000006074228/LEGISCTA000006177087/)).
- **R313-14** (version of 30 Nov 2024):
  - Indicators must be fixed, flashing, and give a **non-dazzling orange** light to the front and rear.
  - Breaking the article is **3e classe**.
  - At night or in poor visibility, a vehicle with missing, non-compliant or faulty indicators can be immobilised ([Légifrance R313-14](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000050678275)).
  - The I applies to vehicles with a PTAC > 0.5 t. For motorcycles, the obligation comes in practice from the vehicle's type-approval ([April Moto](https://www.april-moto.com/reglementation-des-clignotants-a-moto/)).
- **3e classe amounts:**
  - 68 € forfaitaire
  - 45 € minorée
  - 180 € majorée
  - 450 € maximum before a judge
  - Sources: [LegiPermis](https://www.legipermis.com/infractions/contravention-3eme-classe.html); payment rules on [amendes.gouv.fr](https://www.amendes.gouv.fr/fr/tai/faq).
- No licence points found for these offences. [UNVERIFIED]

### 4.2 Contrôle technique moto
- **Legal basis:** arrêté du 23 oct. 2023 ([Légifrance](https://www.legifrance.gouv.fr/jorf/id/JORFTEXT000048242538)). Rollout from **15 Apr 2024**, then every 3 years ([Service-Public A16861](https://www.service-public.gouv.fr/particuliers/actualites/A16861?lang=en), [F37538](https://www.service-public.gouv.fr/particuliers/vosdroits/F37538?lang=en)).
- **After a failed CT:** a major (S) or critical (R) defect requires a **contre-visite within 2 months**. Minor defects do not.
- **UTAC instruction [IT CL F4 indice B](https://www.utac-otc.com/Categorie_L/Documents/IT%20CL%20F4B-ECLAIRAGE-20241125.pdf)** (applies from 1 Jan 2025):
  - "La position et la couleur émise [et] le marquage d'un dispositif ne sont contrôlés par rapport aux prescriptions **qu'en cas de modification par rapport aux dispositifs d'origine**." A DIY indicator *is* a modification, so its marking can be checked.
  - Indicator defects:
    - **4.4.1.a.6** "Couleur émise, position ou intensité non conforme aux exigences": **Mineure**
    - **4.4.1.a.7** "Dispositif défaillant (feu défectueux, manquant ou mal fixé; commutation inopérante)": **Majeure**
  - An LED lamp counts as failed if more than **1/3 of its LEDs** are out.
  - Indicators mandatory on L3e first registered from 11/12/1986: two per side, orange front and rear. The tell-tale is mandatory.
  - **No specific "absence de marquage E" defect** exists for indicators. How a controller would code an unmarked DIY lamp (a.6 mineure, or a.7 if it is judged non-functional) is **uncertain**. Popular press says non-homologated lighting can be flagged major ([Motards.net](https://motards.net/articles/actu/controle-technique-moto/), [Motoplanete](https://www.motoplanete.com/actualite-moto/articles/18659/controle-technique-moto-point-de-controle-par-fonction/page.html)), but the official table above only shows mineure or majeure for indicators.
  - The CT does not check flash frequency or sequential timing for L vehicles (no such item in IT CL F4 B).

### 4.3 Insurance
- **Disclosure:** a modification that increases risk must be declared (Code des assurances L113-2).
- **Good faith:** the payout is reduced in proportion to the premium difference (**L113-9**).
- **Bad faith:** the contract can be voided (**L113-8**), but only if bad faith is proven ([Pappers L113-9](https://justice.pappers.fr/loi/LEGITEXT000006073984/article/LEGIARTI000006792066); [automob.fr](https://automob.fr/assurance-moto-accessoires-non-declares/)).
- **Third-party victims are compensated anyway.** The insurer may then claim the money back from the policyholder ([tout-savoir-assurance](https://www.tout-savoir-assurance.com/risques-equipement-non-homologue/), [JMP Avocat](https://jmp-avocat-indemnisation.fr/blog-dommages-corporels/scooter-moto-debride-accident-assurance-indemnisation)).
- **Own damage:** contracts often exclude non-compliant vehicles.
- **In an injury claim**, the rider's own fault is weighed only if causal. An unapproved indicator mainly matters if visibility of the signal is disputed. These are secondary sources, not case law. [UNVERIFIED]

### 4.4 Is there a legal route for a one-off DIY indicator?
- **E-mark (component approval):**
  - Granted to a *manufacturer* after tests by a technical service. In France, UTAC is the designated technical service for lighting; e.g. the [arrêté du 28 oct. 2021](https://www.legifrance.gouv.fr/loda/id/JORFTEXT000044310608/2026-03-13) names UTAC and says tests are paid by the applicant.
  - R148 requires conformity-of-production arrangements, with periodic COP checks (normal frequency once every two years) ([R148 FR](https://unece.org/sites/default/files/2021-05/R148f.pdf)).
  - **No public UTAC tariff** for a lamp approval was found.
  - For an individual with one prototype, this is not realistic. [Cost UNVERIFIED; a 1,800 to 2,400 € figure online is for *vehicle* tests, not lamps ([dreal-homologation.fr](https://dreal-homologation.fr/blog/role-procedure-couts-utac-homologation/))].
- **RTI (réception à titre isolé, DREAL):**
  - RTI applies to a *vehicle* after a "transformation notable" (R321-16; DREAL procedures: [DREAL PACA](https://www.paca.developpement-durable.gouv.fr/informations-sur-la-reception-de-vehicules-a12084.html?lang=fr), [ministère](https://www.ecologie.gouv.fr/politiques-publiques/homologation-vehicules)). For L vehicles the reference is the arrêté du 17 août 2016 ([arrêté 1954 note](https://www.legifrance.gouv.fr/loda/id/JORFTEXT000000283741)).
  - DREAL FAQs state that lighting and signalling devices without (e)/(E) approval **must be replaced**, unless the manufacturer certifies none exists for the vehicle ([DREAL ARA FAQ](https://www.auvergne-rhone-alpes.developpement-durable.gouv.fr/foire-aux-questions-a20731.html?lang=fr), [DREAL Normandie FAQ](https://www.normandie.developpement-durable.gouv.fr/foire-aux-questions-a6597.html?lang=fr); quoted from search snippets, the pages block automated fetch).
  - So RTI does not legalise a DIY lamp.
- **Practical legal path:**
  - Buy E-marked cat. 11x/12 sequential lamps and design your own controller/flasher. It must keep 90 ± 30/min, the tell-tale and failure behaviour.
  - Do not change the lamp's internal sequencing. The sequence is part of the approved type (R148 §2.x).
  - Keep the R53 spacing and visibility rules.
  - [Note: driving an approved lamp's segments yourself, if it exposes them, would no longer match the approved type.]

## 5. Commercial E-marked sequential motorcycle indicators

| Product | Claim | Mark seen | Source |
|---|---|---|---|
| Kellermann **Jetstream** (16 LEDs, front and rear; DF 3-in-1 rear) | "ECE-geprüft", sequential | Approval number on the lens, not published online | [product](https://www.kellermann-online.com/en/jetstream/192.200), [manual](https://www.kellermann-online.com/media/b0/6e/b2/1688104289/AA_Jetstream-JetstreamDF_48x150_ENG_2.pdf), [press text](https://www.kellermann-online.com/media/04/9d/79/1647250815/Jetstream_Text_D.pdf) |
| Kellermann **Axera** | Sequential ("Lauflicht") | n/a | [product](https://www.kellermann-online.com/en/axera/145.100) |
| Highsider **smart Run**, **Run-TS**, **pro Stripe-Run** | "E-geprüft" front and rear; LEDs light from inside to outside | n/a | [Run](https://highsider.de/produkt/highsider-smart-led-sequenz-blinker-run/), [Run-TS](https://highsider.de/en/products/highsider-smart-run-ts-led-lauflicht-blinker), [Stripe-Run](https://highsider.de/produkt/highsider-stripe-run-sequenz-blinker-modul/) |
| Generic "running effect" indicator | "E4 Prüfzeichen 50R-002908" | **E4 50R-002908** (as listed) | [desertcart listing](https://mauritius.desertcart.com/products/146712794-led-motorcycle-running-effect-indicator-with-relay-sequential-black-universal) |
| Generic 9-LED flowing indicator | E24 | **E24 50R-000169** (as listed) | [Alibaba](https://www.alibaba.com/product-detail/E24-E-mark-Water-Flowing-Sequential_62347260054.html) |
| Area1 running-effect indicator | "tested according to ECE 50R 11+12" | n/a | [Amazon UK](https://www.amazon.co.uk/Universal-Motorcycle-Running-Approved-Indicator/dp/B07NPR8F8V) |

Approval numbers on marketplace listings are seller claims and were not checked against an
authority database. The "50R" marks confirm that sequential L-category lamps were approved under R50
before the move to R148.

## Open points / uncertainty
- Exact R53 03/04-series text for §6.3 was only partly read; the 04 series changes I saw are references only.
- Whether a per-segment ramp shorter than 200 ms would pass type-approval: only a technical service can answer.
- How CT controllers code an unmarked indicator in practice: there is no case data.
- UTAC or other technical-service pricing for an R148 lamp approval was not found publicly.
