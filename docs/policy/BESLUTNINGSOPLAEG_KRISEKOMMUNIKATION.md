# Beslutningsoplæg: Borgernes krisekommunikation, når internet og mobilnet er slået ud

Udkast 0.1, 19. december 2026. PAI (uafhængigt forskningsprojekt). Status: **udkast til drøftelse**, ikke juridisk rådgivning.

Oplægget skelner hele vejen mellem tre ting:
- **Gældende ret i dag**: hvad der står i reglerne nu, med kilde.
- **Kan ske i dag med tilladelse**: hvad myndighederne allerede har hjemmel til at give.
- **Forslag**: hvad PAI foreslår ændret eller præciseret.

## 1. Problemet

I en krigssituation, ved sabotage eller ved langvarigt strømsvigt kan internet og mobilnet falde ud i timer eller dage. Myndighederne kan stadig nå befolkningen via radio. Borgerne har til gengæld i dag ingen fælles, enkel og lovlig måde at sige "vi er OK", "vi har brug for hjælp" eller "vi mangler medicin" til deres lokalområde og til myndighederne. Det rammer hårdest ældre, sårbare og ikke-teknisk kyndige.

PAI undersøger en løsning, der virker uden internet. Den bruger udstyr, folk allerede har, og en lille, billig radio. Den skal kunne betjenes uden teknisk viden, sende faste kriseberskeder i sikre kapsler og modtage beskeder fra myndigheder, som kan verificeres som ægte. Den tekniske beskrivelse står i [PAI Connect-konceptet](../connect/CONCEPT.md).

## 2. Det kan lade sig gøre i dag inden for gældende regler

| Løsning | Gældende grundlag | Bemærkning |
|---|---|---|
| Telefoner, tablets og pc'er taler sammen lokalt over Wi-Fi og Bluetooth, og beskeder videresendes fra enhed til enhed | Tilladelsesfri brug af typegodkendt udstyr | Rækkevidde fra få til nogle hundrede meter pr. led |
| Ejerens egen router bruges uændret som lokalt adgangspunkt og beskedlager | Ingen ændring af udstyret | Kræver strøm |
| Små LoRa-radioer på licensfri kortrækkende frekvenser sender korte, signerede og krypterede statusbeskeder fra hus til hus og til hjælpepunkter | Tilladelsesfri brug efter de danske regler for kortrækkende udstyr (de præcise grænser i gældende bekendtgørelse skal bekræftes) | Typisk nogle kilometer pr. led ved god antenneplacering |
| Licenserede radioamatører driver en kortbølgeforbindelse mellem hjælpepunkter med åbne, ukrypterede beskeder om egne forhold | BEK nr. 499 af 29/05/2026, bilag 4 | Indholdet er begrænset til amatørsager og personlige bemærkninger |

## 3. Regler, der allerede viger eller kan tilpasses i krise (gældende ret)

- **Frekvensloven § 32** (LBK nr. 119 af 21/01/2026). Ministeren kan fastsætte regler om frekvensanvendelse "i tilfælde af krise og krig samt katastrofer og andre ekstraordinære situationer i fredstid". Hjemlen findes altså allerede.
- **Frekvensloven § 13.** Digitaliseringsstyrelsen kan udstede **forsøgstilladelser** til at afprøve en bestemt teknologi eller tjeneste, også hvis brugen ikke følger frekvensplanen.
- **Frekvensloven § 2, stk. 2.** Beredskabstjenesters brug af frekvenser er udtrykkeligt nævnt som et væsentligt samfundshensyn.
- **Model for kriseregler.** I efteråret 2026 var et udkast til bekendtgørelse i høring. Med hjemmel i § 32 og § 54, stk. 2, giver det **Forsvaret** ret til at bruge civile frekvenser uden tilladelse i krise, krig og katastrofer (Digitaliseringsstyrelsens sag 2026-25969, høringsfrist 11. november 2026). Om det er vedtaget, er ikke undersøgt. Udkastet viser, at modellen er juridisk mulig. I dag omfatter den kun Forsvaret, ikke borgere eller frivillige.
- **ITU's radioreglement**, som Danmark er bundet af:
  - nr. 30.2–30.3: en station i nød må bruge ethvert middel, den har, for at tilkalde hjælp;
  - nr. 25.3: radioamatører må formidle internationale beskeder for andre "kun i nødsituationer eller ved katastrofehjælp";
  - nr. 25.9A: administrationerne opfordres til at sætte amatørstationer i stand til at dække kommunikationsbehov ved katastrofehjælp.
- **Tampere-konventionen** om telekommunikation ved katastrofer. Danmark ratificerede den 2. juni 2003, og den trådte i kraft 8. januar 2005. Den forpligter parterne til at mindske regulatoriske barrierer for telekommunikation til katastrofehjælp.

## 4. Det, der kræver tilladelse eller afklaring nu

1. **Forsøgstilladelse efter § 13** til PAI's kontrollerede forsøg, fx med længere sendetid end normalt på en kortrækkende frekvens eller signerede kriseberskeder.
2. **Skriftlig afklaring fra Digitaliseringsstyrelsen** af tre spørgsmål:
   - a) Må radioamatører i Danmark formidle statusbeskeder for andre borgere i en krise?
   - b) Er en offentligt dokumenteret digital signatur, hvor indholdet kan læses, forenelig med forbuddet mod kryptering?
   - c) Må CB-radio (27 MHz) bruges til data?

## 5. Forslag til regelændringer

| Nr. | Forslag | Hjemmel | Hvad det muliggør |
|---|---|---|---|
| F1 | En bekendtgørelse om **borgernes og frivilliges krisekommunikation**. Når myndighederne har erklæret krise, må typegodkendte borgerenheder skifte til en national kriseprofil: længere tilladt sendetid og en reserveret kanal til korte kriseberskeder | Frekvensloven § 32 | Flere husstande kan nå hinanden og hjælpepunkter, uden at hver enkelt skal gøre noget |
| F2 | Udtrykkelig dansk regel om **nød- og katastrofetrafik for radioamatører**: formidling af borgeres statusbeskeder og myndighedsmeddelelser i erklæret krise | Frekvensloven § 32; ITU nr. 25.3 og 25.9A | Frivillige kan bygge en landsdækkende kortbølgebro mellem hjælpepunkter |
| F3 | Præcisering af, at **åbne digitale signaturer** ikke er kryptering | Bekendtgørelsens bilag 4 | Borgerne kan se, at en besked er ægte, uden at indholdet skjules |
| F4 | En frivillig **"nødtilstand" i routere**, hvor ejeren på forhånd har givet samtykke, aftalt med teleudbyderne | Teleberedskab; aftale med udbydere | Eksisterende routere kan danne lokale net i krise. Ideen er undersøgt af TU Darmstadt (CityMesh, 2011–2012) |
| F5 | **National tillidsinfrastruktur** for myndighedsbeskeder: offentlige nøgler fordeles i fredstid, så borgernes udstyr offline kan kontrollere, at en besked er ægte | Beredskabs- og digitaliseringsregler (skal undersøges) | Falske myndighedsbeskeder kan afvises, selv uden net |
| F6 | **Strøm til hjælpepunkter**: batteri eller solceller til radio og router ved udpegede hjælpepunkter | Kommunal beredskabsplanlægning | Nettet virker også under strømsvigt |

## 6. Det, vi beder om nu

1. Et møde med Digitaliseringsstyrelsen om spørgsmålene i afsnit 4 og om en forsøgstilladelse.
2. At F1 og F2 tages med, når regler efter frekvenslovens § 32 skal udarbejdes for civilsamfundet, på samme måde som for Forsvaret.
3. En kontakt i Beredskabsstyrelsen og i en kommune, der vil være forsøgskommune.

## 7. Faglige forbehold

- Oplægget bygger på regler, der er læst den 19. december 2026. Bekendtgørelserne ændres ofte. BEK nr. 499/2026 er ændret ved BEK nr. 1035 af 23/11/2026, som ikke er læst endnu.
- Den præcise danske gennemførelse af kortrækkende frekvenser i 869 MHz-båndet er ikke bekræftet.
- Der er ikke foretaget en juridisk analyse af beredskabsloven, databeskyttelse ved helbredsoplysninger eller teleudbydernes forpligtelser. Det bør ske, før oplægget sendes.
- Ingen af PAI's tekniske løsninger er afprøvet fysisk endnu. Rækkevidde og kapacitet er beregnet, ikke målt.

## Kilder

- Frekvensloven, LBK nr. 119 af 21/01/2026, §§ 2, 6, 13, 32: https://www.retsinformation.dk/eli/lta/2026/119
- BEK nr. 499 af 29/05/2026 om anvendelse af radiofrekvenser uden tilladelse samt om amatørradioprøver og kaldesignaler m.v., bilag 4 og 5: https://www.retsinformation.dk/api/pdf/256437
- Høring over udkast til bekendtgørelse om Forsvarets frekvensanvendelse i krise, krig og katastrofer, sag 2026-25969: https://hoeringsportalen.dk/Hearing/Details/71642 (fundet via en nyhedsomtale; høringsmaterialet er ikke læst direkte)
- ITU Radio Regulations, nr. 25.3 og 25.9A (artikel 25) og nr. 30.2–30.3 (kapitel VII). Tekst gengivet efter https://lral.lv/oldwww/hp/yl2dx/S25.html og https://life.itu.int/radioclub/rr/chapt-7.pdf. Skal kontrolleres mod den gældende ITU-udgave.
- Tampere-konventionen, FN's traktatsamling, kapitel XXV-4: https://treaties.un.org/doc/Publication/MTDSG/Volume%20II/Chapter%20XXV/XXV-4.en.xml
- TU Darmstadt, CityMesh: https://www.informatik.tu-darmstadt.de/telekooperation/research_tk/completed_projects_tk/citymesh/index.en.jsp
- LexBot-forespørgsel 19.12.2026 (lav kildesikkerhed; anbefaler skriftlig afklaring hos Digitaliseringsstyrelsen). AI-svar er ikke retskilder.
