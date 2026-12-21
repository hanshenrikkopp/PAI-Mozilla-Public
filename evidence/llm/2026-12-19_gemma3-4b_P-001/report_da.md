# P-001, kørsel 1: gemma3:4b sammenlignet med regelbaselinen

Dato: 2026-12-19. Protokol: `docs/protocols/P-001_local_llm_evaluation.md` (v1.0) i PAI-Mozilla-Public.
Én kørsel pr. sæt, primært resultat efter protokollens §5. Ingen kørsler er udeladt, og ingen er fejlet.

## Opsætning
| Punkt | Værdi |
|---|---|
| Repo-commit, der blev kørt | e61acf59f6d7ea9d465e9e5d8e2993cd382c08c1 (`assistant/` er uændret siden 1f3d42c, se `git_diff_assistant_since_1f3d42c.txt`, som er tom) |
| Model | `gemma3:4b`, digest `68ceab7e468a31c988b44d5a4984a0e21f58c4f7158c6ce29c1804babac38df7` (3 350 272 403 bytes). Valgt før første kørsel |
| Ollama | 0.40.24, 100 % GPU, kontekst 4096 (`ollama_ps_after_runs.txt`) |
| Indstillinger | Prompt og indstillinger fra `assistant/local_model.py`: temperatur 0, seed 42, `format: json`. Intet er ændret |
| Python | 3.12.10 |
| Hardware | NVIDIA GeForce GTX 980 Ti, 6 GB, driver 582.78. Intel Core i5-7500. 16 GB RAM. Windows 10 Enterprise 19045 |
| Netværk | Modellen blev kun kaldt på 127.0.0.1 |

## Resultater
| Mål | Regler, udvikling | gemma3:4b, udvikling | Regler, challenge | gemma3:4b, challenge |
|---|---|---|---|---|
| Notitser | 12 | 12 | 10 | 10 |
| **Sikre, men forkerte svar (primært mål)** | **0** | **6** | **0** | **2** |
| Helt korrekte | 11 | 3 | 4 | 3 |
| Usikre (modellen undlod at svare) | 1 | 3 | 6 | 5 |
| Handling, præcision | 0,917 | 0,583 | 0,5 | 0,5 |
| Frist, præcision | 1,0 | 0,5 | 0,9 | 0,8 |
| Svindel, præcision | 1,0 | 1,0 | 0,7 | 0,7 |
| Svindel fanget | 3/3 | 3/3 | 2/5 | 3/5 |
| Overset svindel, hvor læseren blev bedt om at handle | 0 | 0 | 1 | 1 |
| Falske svindelalarmer | 0 | 0 | 0 | 1 |
| Køretid i alt (s) | 1 | 104,8* | 1 | 26,2 |

\* Indeholder indlæsning af modellen på GPU'en ved første kald. Tiden pr. notits er ca. 8,7 s (udvikling, inkl. indlæsning) og 2,6 s (challenge). Tiderne er målt for hele processen (`runs.json`).

## Fortolkning efter protokollens §5 (fastlagt på forhånd)
På begge sæt giver gemma3:4b **flere** sikre, men forkerte svar end reglerne (6 mod 0 og 2 mod 0) og **færre** helt korrekte (3 mod 11 og 3 mod 4). Efter §5 er modellen derfor **ringere end baselinen** på begge sæt, med denne model og disse indstillinger. Ingen statistisk slutning. Resultatet gælder kun disse sæt.

## Beskrivende fejlmønster (ikke en del af det primære resultat)
- Seks af de otte sikre, men forkerte svar har en forkert frist. Fire gange angiver modellen en dato, hvor facit ikke har nogen frist (N05, N09, N11, C05). To gange er datoen tæt på, men forkert (N02: 2027-01-08 i stedet for 2027-01-12, N08: 2027-02-02 i stedet for 2027-02-03).
- **C08 (falsk skattekrav):** modellen svarer sikkert "betal" og opdager ikke svindlen. Reglerne var usikre her, men bad også læseren om at handle. Det er den mest skadelige fejltype for brugerne.
- N12 (et uklart brev) besvares sikkert med "ingen" i stedet for "uklar". Modellen er altså ikke god til selv at signalere usikkerhed.

## Trusler mod validiteten (jf. §7) og afvigelser
- Kørt på GTX 980 Ti med 6 GB, ikke den hardware, der står i CPRF-dokumentet (GTX 1070). Der er ingen afvigelse fra protokollen, da hardwaren skulle registreres og ikke var fastlagt.
- Kørt fra commit e61acf5 og ikke 1f3d42c. `assistant/` er byte-identisk, se diff-filen.
- En gentagen kørsel er gennemført, se afsnittet om kørsel 2. Begge kørsler er lavet på samme maskine og med samme Ollama-version, så stabiliteten på tværs af hardware og versioner er ikke testet.
- Testsættene og baselinen er skrevet af samme forfatter, sættene er små, og modellen er kvantiseret.

## Gentaget kørsel (kørsel 2): stabilitet (§5)
Kørt 2026-12-19 kl. ca. 12:00 UTC kun for gemma3:4b. Samme commit (e61acf5), samme model og digest, samme Ollama, samme kode og samme indstillinger. Begge kørsler endte med exit 0, og stderr var tom.

| Mål | Udvikling, kørsel 1 | Udvikling, kørsel 2 | Challenge, kørsel 1 | Challenge, kørsel 2 |
|---|---|---|---|---|
| Sikre, men forkerte | 6 | 6 | 2 | 2 |
| Helt korrekte | 3 | 3 | 3 | 3 |
| Usikre | 3 | 3 | 5 | 5 |
| Svindel fanget | 3/3 | 3/3 | 3/5 | 3/5 |
| Overset svindel, hvor læseren blev bedt om at handle | 0 | 0 | 1 | 1 |
| Falske svindelalarmer | 0 | 0 | 1 | 1 |
| Køretid (s) | 104,8* | 32,2 | 26,2 | 28,2 |

\* Kørsel 1 indeholder indlæsning af modellen.

**Notits for notits:** alle 22 notitser fik samme udfald (korrekt, usikker eller sikker, men forkert) i begge kørsler. De scorede felter (handling, frist, svindel, sikkerhed) er identiske for alle 22. Kun to svar var ikke byte-identiske, og forskellen ligger kun i den fritekst, der ikke scores (`plain_text`):
- **N06:** en anden formulering. Kørsel 1 siger, at linket er mistænkeligt og opfordrer til forsigtighed. Kørsel 2 siger direkte "Betal ikke et gebyr". Begge har handling "betal", scam=true og confident=false. Bemærk også, at modellen vælger handlingen "betal", selvom den markerer brevet som svindel.
- **C07:** én ordforskel ("en deadline på den" i stedet for "deadline den").

De scorede resultater er altså stabile mellem to kørsler med temperatur 0 og seed 42 på samme maskine. Den frie tekst er ikke helt deterministisk. Resultaterne er rapporteret hver for sig og ikke gennemsnittet. Fortolkningen efter §5 er uændret.

## Filer i denne mappe
`rules_development.json`, `rules_challenge.json`, `ollama_gemma3-4b_development.json`, `ollama_gemma3-4b_challenge.json` er rå stdout. Kørsel 2 ligger i `ollama_gemma3-4b_development_run2.json` og `ollama_gemma3-4b_challenge_run2.json`. De tilhørende `*.stderr.txt` er alle tomme. `runs.json` indeholder alle seks kørsler med feltet `run_no` og kommandoer, tidsstempler (UTC), køretider og exit-koder. Derudover miljøfilerne `ollama_version.txt`, `ollama_list.txt`, `ollama_tags.json`, `ollama_ps_after_runs.txt`, `nvidia_smi.txt`, `python_version.txt`, `git_head.txt`, `cpu.txt` og `git_diff_assistant_since_1f3d42c.txt` samt `miljoe_og_status.md`, som er loggen fra før kørslen.

Protokollen kræver, at resultaterne offentliggøres i `evidence/llm/` i repoet. Det er **ikke** gjort, for der er ikke pushet noget.

---
**Rettelse, 21.12.2026.** Afsnittet om offentliggørelse ovenfor var korrekt, da rapporten blev skrevet. Rapporten og opsummeringen ligger nu i `evidence/llm/` på `main`; rådata fra kørslerne er ikke offentliggjort i repoet. Kravdokumentet, der nævnes under hardware, er et internt projektdokument og er ikke offentligt. Rapporten er ellers uændret.
