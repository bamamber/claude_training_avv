# Feature Specification: Gemotiveerd blijven

<!--
  TEMPLATE INSTRUCTIONS
  =====================
  Fill in each section focusing on WHAT the feature does and WHY - not HOW it should
  be implemented.

  Usage:
  - One spec per feature or functional slice; a spec may cover one or more stories
  - Feature ID: the next free spec number in docs/specs/, independent of story numbers
  - Store in docs/specs/ and version-control alongside your code
  - Use [NEEDS CLARIFICATION: question] markers for unresolved decisions (max 3)
  - Remove optional sections that don't apply - don't leave them as N/A
  - Reference your arc42 architecture docs where relevant rather than duplicating them
-->

## 1. Overview

| Field           | Value                                                                              |
| --------------- | ---------------------------------------------------------------------------------- |
| Feature ID      | 003                                                                                |
| Stories         | 009, 010, 011, 012                                                                 |
| Status          | Draft (concept, zonder interview opgesteld)                                        |
| Author          | Claude Code, nog niet doorgenomen met de projecteigenaar                           |
| Created         | 2026-11-30                                                                         |
| Last updated    | 2026-11-30                                                                         |
| Epic / Parent   | Story map Doelolingo, activiteit "Gemotiveerd blijven"                             |
| Arc42 reference | Geen (er is nog geen arc42-documentatie)                                           |

Alle ID's (FR, SC, NFR, EC, SUC) in deze spec zijn lokaal. Verwijzingen naar andere specs noemen het specnummer, bijvoorbeeld "spec 002, FR-001".

### 1.1 Problem Statement

De motivatie om aan een groot doel te werken zakt vaak na de eerste dagen weg. Mensen vergeten het, en een gemiste dag voelt snel als falen, waarna ze helemaal stoppen. Zonder een zichtbare reeks, een duwtje op het juiste moment en kleine beloningen verdwijnt het doel uit beeld.

### 1.2 Goal

De gebruiker blijft op koers doordat de app een reeks opeenvolgende dagen toont, op een zelfgekozen tijd herinnert, een badge geeft bij afgeronde mijlpalen en lange streaks en bemoedigend reageert na een gemiste dag.

### 1.3 Non-Goals

- Het bijhouden van voortgang zelf (spec 002).
- Weekoverzicht, grafieken en het vieren van een afgerond doel (spec 004).
- Ranglijsten, uitdagingen tussen gebruikers en andere sociale functies.
- Beloningen met echte waarde, zoals tegoeden of kortingen.
- Inloggen en accounts.

## 2. User Stories

### US-009: Streak zien

**As a** gebruiker met een actief doel,
**I want** mijn streak van opeenvolgende dagen te zien,
**so that** ik gemotiveerd blijf om de reeks door te zetten.

### US-010: Herinnering op een zelfgekozen tijd

**As a** gebruiker met een actief doel,
**I want** een herinnering te krijgen op een tijd die ik zelf kies,
**so that** ik mijn stap niet vergeet.

### US-011: Badges bij mijlpalen en streaks

**As a** gebruiker met een actief doel,
**I want** badges te verdienen bij mijlpalen en bij een lange streak,
**so that** ik beloond word voor het bereiken van tussendoelen.

### US-012: Bemoedigend bericht na een gemiste dag

**As a** gebruiker met een actief doel,
**I want** een bemoedigend bericht te krijgen als ik een dag mis,
**so that** ik me niet schuldig voel en weer verder ga.

## 3. Functional Requirements

| ID     | Requirement                                                                                                                                                                                                   | Priority | User Story |
| ------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------- | ---------- |
| FR-001 | The system shall count a day as active for a goal when the user marked at least one step of that goal done, or logged progress for that goal, on that day (spec 002). The streak is counted per goal. | Must     | US-009     |
| FR-002 | The system shall show the current streak: the number of consecutive active days ending today, or ending yesterday when today has no activity yet.                                                              | Must     | US-009     |
| FR-003 | The system shall show the longest streak the goal has had.                                                                                                                                                    | Should   | US-009     |
| FR-004 | The system shall reset the current streak to zero after a full day without activity has passed.                                                                                                               | Must     | US-009     |
| FR-005 | The system shall let the user set a reminder for a goal with a time of day and the days of the week on which it applies.                                                                                      | Must     | US-010     |
| FR-006 | The system shall let the user switch a reminder on and off without deleting it.                                                                                                                               | Should   | US-010     |
| FR-007 | The system shall remind the user at the chosen time, unless the day is already active for that goal. The reminder is shown as a notification inside the app: at the chosen time when the app is open, otherwise the first time the user opens the app after that time on the same day. | Must     | US-010     |
| FR-008 | The system shall interpret the reminder time in the user's local time.                                                                                                                                        | Must     | US-010     |
| FR-009 | The system shall award a badge when the last open step of a milestone is marked done.                                                                                                                         | Must     | US-011     |
| FR-010 | The system shall award at most one badge per milestone and shall not take a badge away when a step is later marked open again.                                                                                | Should   | US-011     |
| FR-011 | The system shall show the earned badges on the goal's detail page with the milestone title, or the streak length for a streak badge, and the date earned.                                                                                               | Must     | US-011     |
| FR-012 | The system shall show a short celebration message at the moment a badge is awarded.                                                                                                                           | Should   | US-011     |
| FR-013 | The system shall show an encouraging message when the user opens the app after a day without activity on a goal.                                                                                              | Must     | US-012     |
| FR-014 | The system shall pick the message from a fixed set and shall not show the same message twice in a row.                                                                                                        | Should   | US-012     |
| FR-015 | The system shall show the encouraging message at most once per day and not for a goal created today.                                                                                                          | Must     | US-012     |
| FR-016 | The system shall include the next open step in the encouraging message so the user can restart with a small action.                                                                                           | Could    | US-012     |
| FR-017 | The system shall award a badge when a goal reaches a streak of 7, 30 and 100 consecutive active days, at most once per threshold per goal. | Should   | US-011     |

## 4. Acceptance Scenarios

### SC-001: Afvinken maakt de dag actief (FR-001)

```gherkin
Given ik heb een doel en vandaag nog niets gedaan
When ik een stap van dat doel afvink
Then telt vandaag als actieve dag voor dat doel
```

### SC-002: Loggen maakt de dag actief (FR-001)

```gherkin
Given ik heb een doel met een eenheid en vandaag nog niets gedaan
When ik een getal log
Then telt vandaag als actieve dag voor dat doel
```

### SC-003: Streak tonen (FR-002)

```gherkin
Given ik was gisteren en eergisteren actief en vandaag ook
When ik het doel bekijk
Then zie ik een streak van drie dagen
```

### SC-004: Vandaag nog niet actief (FR-002)

```gherkin
Given ik was de afgelopen drie dagen actief, en vandaag nog niet
When ik het doel bekijk
Then zie ik nog steeds een streak van drie dagen
  And zie ik dat vandaag nog kan worden toegevoegd
```

### SC-005: Streak wordt nul na een gemiste dag (FR-004)

```gherkin
Given ik had een streak van drie dagen
When er een volledige dag zonder activiteit voorbij gaat
Then is mijn huidige streak nul
```

### SC-006: Langste streak (FR-003)

```gherkin
Given ik had eerder een streak van vijf dagen en nu een streak van twee dagen
When ik het doel bekijk
Then zie ik een huidige streak van twee dagen
  And zie ik een langste streak van vijf dagen
```

### SC-007: Herinnering instellen (FR-005)

```gherkin
Given ik heb een doel
When ik een herinnering instel voor 19:30 op maandag, woensdag en vrijdag
Then toont het doel een herinnering met die tijd en die dagen
```

### SC-008: Herinnering aan- en uitzetten (FR-006)

```gherkin
Given ik heb een herinnering voor mijn doel
When ik de herinnering uitzet en later weer aanzet
Then blijven tijd en dagen behouden
  And krijg ik tijdens de uitgezette periode geen herinnering
```

### SC-009: Herinnering op de gekozen tijd (FR-007)

```gherkin
Given ik heb een herinnering voor 19:30 op elke dag, vandaag nog niets gedaan voor dit doel en de app staat open
When het 19:30 is
Then zie ik in de app een herinnering voor dit doel
```

### SC-010: Geen herinnering als de dag al actief is (FR-007)

```gherkin
Given ik heb een herinnering voor 19:30 en ik heb vandaag al een stap van dit doel afgevinkt
When het 19:30 is
Then krijg ik geen herinnering voor dit doel
```

### SC-011: Herinnering volgt de lokale tijd (FR-008)

```gherkin
Given ik heb een herinnering voor 19:30
When mijn tijdzone verandert
Then krijg ik de herinnering om 19:30 in mijn nieuwe lokale tijd
```

### SC-012: Badge bij het afronden van een mijlpaal (FR-009)

```gherkin
Given ik heb een mijlpaal "Tien keer gezwommen" met twee stappen waarvan één gedaan
When ik de laatste open stap afvink
Then verdien ik een badge voor die mijlpaal
```

### SC-013: Badge maar één keer per mijlpaal (FR-010)

```gherkin
Given ik heb de badge voor een mijlpaal al
When ik een stap van die mijlpaal ongedaan maak en opnieuw afvink
Then heb ik nog steeds precies één badge voor die mijlpaal
```

### SC-014: Badge blijft na ongedaan maken (FR-010)

```gherkin
Given ik heb de badge voor een mijlpaal
When ik een stap van die mijlpaal weer open zet
Then blijft de badge staan
```

### SC-015: Badges tonen (FR-011)

```gherkin
Given ik heb badges voor twee mijlpalen
When ik de detailpagina van het doel bekijk
Then zie ik twee badges met de titel van de mijlpaal en de datum waarop ik ze verdiende
```

### SC-016: Felicitatie bij een badge (FR-012)

```gherkin
Given ik rond een mijlpaal af
When de badge wordt toegekend
Then zie ik direct een korte felicitatie
```

### SC-017: Bemoedigend bericht na een gemiste dag (FR-013)

```gherkin
Given ik was gisteren niet actief voor mijn doel dat langer dan een dag bestaat
When ik de app vandaag open
Then zie ik een bemoedigend bericht voor dat doel
```

### SC-018: Bericht maximaal één keer per dag (FR-015)

```gherkin
Given ik heb vandaag al een bemoedigend bericht gezien voor mijn doel
When ik de app opnieuw open
Then zie ik het bericht niet nog een keer
```

### SC-019: Geen bericht op de dag van aanmaken (FR-015)

```gherkin
Given ik heb vandaag een doel aangemaakt
When ik de app later vandaag opnieuw open
Then zie ik geen bemoedigend bericht voor dat doel
```

### SC-020: Bericht noemt de volgende stap (FR-016)

```gherkin
Given ik was gisteren niet actief en mijn volgende open stap is "Twee keer per week een uur zwemmen"
When ik het bemoedigende bericht zie
Then staat daarin ook de stap "Twee keer per week een uur zwemmen"
```

### SC-021: Afwisselende berichten (FR-014)

```gherkin
Given ik heb op een vorige dag een bemoedigend bericht gezien
When ik opnieuw een gemiste dag heb
Then verschilt het nieuwe bericht van het vorige
```

### SC-022: App is dicht op het gekozen tijdstip (FR-007)

```gherkin
Given ik heb een herinnering voor 19:30 en vandaag nog niets gedaan voor dit doel
  And de app is dicht om 19:30
When ik om 20:15 de app open
Then zie ik direct de herinnering voor dit doel
```

### SC-023: Streak-badge bij zeven dagen (FR-017)

```gherkin
Given ik heb een streak van zes dagen voor mijn doel
When ik vandaag een stap afvink en daarmee zeven dagen achter elkaar actief ben
Then verdien ik een streak-badge voor zeven dagen
  And zie ik die badge op de detailpagina met de datum van vandaag
```

### SC-024: Geen streak-badge onder de drempel (FR-017)

```gherkin
Given ik heb een streak van vijf dagen voor mijn doel
When ik vandaag een stap afvink en daarmee zes dagen achter elkaar actief ben
Then verdien ik geen streak-badge
```

### SC-025: Streak-badge maar één keer per drempel (FR-017)

```gherkin
Given ik heb de streak-badge voor zeven dagen al verdiend
  And mijn streak is daarna verbroken
When ik opnieuw zeven dagen achter elkaar actief ben
Then heb ik nog steeds precies één streak-badge voor zeven dagen
```

## 5. Domain Model

_Uitbreiding op de domeinmodellen van spec 001 en 002. Hieronder staan alleen de nieuwe onderdelen._

### 5.1 Entities

#### Reminder

| Attribute  | Type    | Constraints                                          | Description                         |
| ---------- | ------- | ---------------------------------------------------- | ----------------------------------- |
| id         | UUID    | PK, generated                                        |                                     |
| goalId     | UUID    | required, FK to Goal                                 |                                     |
| timeOfDay  | time    | required                                             | Tijdstip in lokale tijd             |
| weekdays   | set     | required, at least one of [ma, di, wo, do, vr, za, zo] | Dagen waarop de herinnering geldt |
| enabled    | boolean | default true                                         | Aan of uit                          |

#### Badge

| Attribute   | Type     | Constraints                         | Description                       |
| ----------- | -------- | ----------------------------------- | --------------------------------- |
| id          | UUID     | PK, generated                       |                                   |
| goalId      | UUID     | required, FK to Goal                |                                   |
| type        | enum     | required, [milestone, streak]       | Soort badge                       |
| milestoneId | UUID     | FK to Milestone, required for type milestone, unique | Mijlpaal waarvoor de badge is |
| streakDays  | integer  | required for type streak, [7, 30, 100] | Streak-drempel van de badge    |
| awardedAt   | datetime | generated, immutable                | Moment van toekenning             |

#### EncouragementMessage

_Een vaste, door de app beheerde set bemoedigende teksten._

| Attribute | Type   | Constraints               | Description |
| --------- | ------ | ------------------------- | ----------- |
| id        | UUID   | PK                        |             |
| text      | string | required, unique          |             |

#### Goal (uitgebreid)

| Attribute                  | Type | Constraints | Description                                          |
| -------------------------- | ---- | ----------- | ---------------------------------------------------- |
| lastEncouragementShownOn   | date | optional    | Dag waarop voor het laatst een bericht is getoond    |
| lastEncouragementMessageId | UUID | optional    | Het laatst getoonde bericht                          |

### 5.2 Relationships

- A **Goal** has many **Reminders**. A **Reminder** belongs to exactly one **Goal**.
- A **Goal** has many **Badges**. A **Milestone** has at most one **Badge**. A **Goal** has at most one streak **Badge** per threshold (7, 30 and 100 days).
- De streak is geen opgeslagen entiteit, maar wordt afgeleid uit de actieve dagen (spec 002).

### 5.3 Value Objects

#### Streak

| Attribute | Type    | Constraints | Description                              |
| --------- | ------- | ----------- | ---------------------------------------- |
| current   | integer | >= 0        | Huidige reeks opeenvolgende actieve dagen |
| longest   | integer | >= current  | Langste reeks tot nu toe                 |

### 5.4 Domain Rules and Invariants

- **Actieve dag**: een dag waarop minstens één stap van het doel is afgevinkt of voortgang is gelogd. De dag wordt bepaald door `Step.completedAt` of `ProgressEntry.entryDate` (spec 002), in de lokale datum van de gebruiker.
- **Streak**: het aantal opeenvolgende actieve dagen tot en met vandaag, of tot en met gisteren als vandaag nog niets heeft opgeleverd. Een doel zonder activiteit heeft streak nul.
- **Eén badge per mijlpaal**: een mijlpaal geeft hoogstens één badge. Een mijlpaal zonder stappen geeft nooit een badge.
- **Streak-badges**: een doel verdient een streak-badge bij 7, 30 en 100 opeenvolgende actieve dagen, hoogstens één keer per drempel. Een verbroken en opnieuw opgebouwde streak levert geen tweede badge voor dezelfde drempel op.
- **Badge blijft**: een toegekende badge wordt niet ingetrokken.
- **Eén herinnering per doel**: een doel heeft hoogstens één herinnering.- **Geen herinnering of bericht voor een afgerond of gearchiveerd doel** (spec 004).
- **Bericht**: hoogstens één keer per dag per doel, niet op de dag dat het doel is aangemaakt, en nooit hetzelfde bericht twee keer achter elkaar.

## 6. Non-Functional Requirements

| ID      | Category    | Requirement                                                                                                                                |
| ------- | ----------- | ------------------------------------------------------------------------------------------------------------------------------------------ |
| NFR-001 | Performance | De streak wordt binnen 1 seconde berekend en getoond, ook bij een doel met 365 dagen aan voortgang.                                        |
| NFR-002 | Reliability | Als de app open is, verschijnt de herinnering binnen 1 minuut na het gekozen tijdstip. Anders verschijnt ze bij het eerstvolgende openen van de app die dag.                                                     |
| NFR-003 | Reliability | Het toekennen van een badge gebeurt precies één keer, ook bij dubbel afvinken van dezelfde laatste stap.                                    |
| NFR-004 | Privacy     | Herinneringen en berichten bevatten geen gegevens die iemand anders kan zien, zoals de reden of notities, behalve de titel van het doel.   |
| NFR-005 | Tone        | Bemoedigende berichten bevatten geen verwijten en geen woorden als "gefaald" of "mislukt".                                                  |

## 7. Edge Cases and Error Scenarios

| ID   | Scenario                                                                    | Expected Behavior                                                                                           |
| ---- | --------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------- |
| EC-1 | Activiteit om 23:59 en om 00:01                                             | Telt als twee verschillende dagen, volgens de lokale tijd van de gebruiker.                                 |
| EC-2 | Tijdzonewissel of zomer- en wintertijd                                      | De reminder blijft op dezelfde lokale tijd. Dagen worden niet dubbel of niet geteld.                        |
| EC-3 | Voortgang wordt achteraf voor gisteren ingevoerd (spec 002)                 | Gisteren telt als actieve dag en de streak wordt opnieuw berekend.                                          |
| EC-4 | Het afvinken van de enige activiteit van een dag wordt ongedaan gemaakt     | De dag is niet meer actief en de streak wordt opnieuw berekend. Een toegekende badge blijft.               |
| EC-5 | De laatste open stap van een mijlpaal wordt verwijderd, de rest is gedaan   | De mijlpaal telt als afgerond en de badge wordt toegekend.                                                  |
| EC-6 | Een mijlpaal zonder stappen                                                 | Geeft geen badge.                                                                                           |
| EC-7 | Een stap wordt afgevinkt in meerdere mijlpalen tegelijk                     | Niet mogelijk. Een stap hoort bij één mijlpaal, dus hoogstens één badge per afvinkactie.                    |
| EC-8 | Herinnering staat aan terwijl het doel op 100 procent staat                 | Er komt geen herinnering meer voor een doel zonder open stappen.                                            |
| EC-9 | Gebruiker heeft meerdere doelen met een gemiste dag                         | Per doel hoogstens één bericht per dag. Zo veel mogelijk samengevoegd tot één melding.                     |
| EC-10 | De app is dicht op het gekozen tijdstip                    | De herinnering verschijnt bij het eerstvolgende openen van de app die dag, tenzij de dag dan al actief is. |
| EC-11 | Een streak van zeven dagen ontstaat doordat voortgang achteraf voor een eerdere dag wordt ingevoerd | De streak-badge voor zeven dagen wordt toegekend. |
| EC-12 | Een streak wordt verbroken en later opnieuw opgebouwd tot dezelfde drempel | Er komt geen tweede badge voor dezelfde drempel. |

## 8. Success Criteria

| ID      | Criterion                                                                                                              |
| ------- | ---------------------------------------------------------------------------------------------------------------------- |
| SUC-001 | Alle acceptatiescenario's SC-001 tot en met SC-025 slagen in geautomatiseerde tests.                                   |
| SUC-002 | Minstens 4 van 5 testgebruikers kunnen zonder hulp een herinnering instellen en hun streak vinden.                     |
| SUC-003 | NFR-001 en NFR-002 worden gehaald.                                                                                     |
| SUC-004 | Na een week testgebruik zijn er geen open bugs met ernst "kritiek" of "hoog".                                          |

## 9. Dependencies and Constraints

### 9.1 Dependencies

- Spec 001 (Doel opstellen): doelen, mijlpalen en stappen.
- Spec 002 (Voortgang bijhouden): `Step.completedAt` en `ProgressEntry` bepalen de actieve dagen, en het afronden van stappen bepaalt de badges.
- Spec 004 (Terugkijken en bijsturen): bepaalt wanneer een doel afgerond of gearchiveerd is, en dus wanneer herinneringen stoppen.

### 9.2 Constraints

- Geen inloggen of accounts.
- Geen sociale of competitieve functies.
- De set bemoedigende berichten is vast en wordt door de app beheerd.

### 9.3 Architecture References

Er is nog geen arc42-documentatie in dit project. Verwijzingen worden toegevoegd zodra die bestaat.

## 10. Open Questions

| #   | Question                                                                                                                                                   | Owner            | Status | Resolution |
| --- | ---------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------- | ------ | ---------- |
| 1   | Deze spec is een concept dat zonder interview is opgesteld. De streak per doel is bevestigd door de projecteigenaar. Kloppen de aannames over de badges en de berichten? | Projecteigenaar  | Opgelost | Bevestigd op 2026-11-30: badges bij mijlpalen en bij streaks van 7, 30 en 100 dagen, en een vaste set bemoedigende berichten die de app beheert. |
| 2   | Mag een doel meerdere herinneringen hebben, bijvoorbeeld ochtend en avond? Aanname: één herinnering per doel. | Projecteigenaar  | Opgelost | Bevestigd op 2026-11-30: één herinnering per doel. |
| 3   | Komen er ook badges voor streaks, zoals 7 dagen achter elkaar? Aanname: nee, alleen voor mijlpalen. | Projecteigenaar  | Opgelost | Besluit op 2026-11-30: ja, ook voor streaks, bij 7, 30 en 100 dagen (FR-017). |
| 4   | Story 011 in de story map zegt "Ik verdien badges bij mijlpalen" en noemt streaks niet. Moet de story map worden aangepast, bijvoorbeeld naar "badges bij mijlpalen en streaks"? | Projecteigenaar  | Opgelost | Story map bijgewerkt op 2026-11-30: story 011 noemt nu "badges bij mijlpalen en bij lange streaks". |

---

<!--
  CHECKLIST
  =========
  - [x] Problem statement is clear and concise
  - [x] Every US-NNN matches a story map number listed in the Stories row
  - [x] All user stories have acceptance scenarios
  - [x] Each functional requirement traces to a user story
  - [x] Domain model covers all entities mentioned in the requirements
  - [x] Domain rules and invariants are listed
  - [x] Edge cases cover failure modes, not just happy paths
  - [x] Non-functional requirements are specific and measurable
  - [ ] Arc42 references point to the right sections (no arc42 documentation exists yet)
  - [x] No more than 3 [NEEDS CLARIFICATION] markers remain
  - [x] Open questions are assigned and have a resolution path
-->
