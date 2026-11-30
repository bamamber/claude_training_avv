# Feature Specification: Terugkijken en bijsturen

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
| Feature ID      | 004                                                                                |
| Stories         | 013, 014, 015, 016                                                                 |
| Status          | Draft (concept, zonder interview opgesteld)                                        |
| Author          | Claude Code, nog niet doorgenomen met de projecteigenaar                           |
| Created         | 2026-11-30                                                                         |
| Last updated    | 2026-11-30                                                                         |
| Epic / Parent   | Story map Doelolingo, activiteit "Terugkijken en bijsturen"                        |
| Arc42 reference | Geen (er is nog geen arc42-documentatie)                                           |

Alle ID's (FR, SC, NFR, EC, SUC) in deze spec zijn lokaal. Verwijzingen naar andere specs noemen het specnummer, bijvoorbeeld "spec 002, FR-006".

### 1.1 Problem Statement

Wie weken aan een groot doel werkt, ziet zelf moeilijk wat het oplevert: patronen blijven verborgen, de planning raakt achterhaald, en het afronden van een doel verloopt zonder moment van trots. Aanpassen voelt riskant, omdat gebruikers bang zijn hun geschiedenis kwijt te raken.

### 1.2 Goal

De gebruiker kijkt terug op een week en op het verloop in de tijd, past een doel aan zonder zijn geschiedenis te verliezen, en sluit een afgerond doel af met een viering en archivering.

### 1.3 Non-Goals

- Het later bewerken of verwijderen van gelogde voortgang (spec 002).
- Herinneringen, streaks en badges (spec 003), behalve het tonen van behaalde badges in overzichten.
- Exporteren van gegevens naar een bestand.
- Vergelijken met andere gebruikers, delen of samen doelen bekijken.
- Automatische adviezen of voorspellingen op basis van de voortgang.

## 2. User Stories

### US-013: Weekoverzicht

**As a** gebruiker met een actief doel,
**I want** een weekoverzicht te zien van wat ik gehaald heb,
**so that** ik zie wat mijn week heeft opgeleverd.

### US-014: Grafiek van de voortgang

**As a** gebruiker met een actief doel,
**I want** een grafiek van mijn voortgang in de tijd te bekijken,
**so that** ik patronen en tempo kan zien.

### US-015: Doel aanpassen zonder geschiedenis te verliezen

**As a** gebruiker met een actief doel,
**I want** een doel aan te passen (datum of stappen) zonder mijn geschiedenis te verliezen,
**so that** ik kan bijsturen als mijn situatie verandert.

### US-016: Afgerond doel vieren en archiveren

**As a** gebruiker die een doel heeft gehaald,
**I want** een afgerond doel te vieren en te archiveren,
**so that** ik trots kan zijn en mijn lijst overzichtelijk blijft.

## 3. Functional Requirements

| ID     | Requirement                                                                                                                                                                                                                                                                                | Priority | User Story |
| ------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------- | ---------- |
| FR-001 | The system shall show a weekly overview with, for the chosen week, the number of steps done, the total of logged values per goal (spec 002), the number of active days and the badges earned (spec 003).                                                                                   | Must     | US-013     |
| FR-002 | The system shall start the weekly overview on the current week, and let the user go back to earlier weeks and forward up to the current week. A week runs from Monday to Sunday.                                                                                                           | Should   | US-013     |
| FR-003 | The system shall show a message instead of empty figures for a week without activity.                                                                                                                                                                                                      | Must     | US-013     |
| FR-004 | The system shall show a chart per goal of the progress over time, as the cumulative percentage of steps done per day from the day the goal was created up to today. For a goal with a unit, the user can switch between the percentage of steps done and the cumulative logged total (spec 002).         | Must     | US-014     |
| FR-005 | The system shall let the user choose the period of the chart: the last 4 weeks, the last 12 weeks or the whole goal.                                                                                                                                                                        | Should   | US-014     |
| FR-006 | The system shall make the chart readable without colour and provide the same data as text, for example as a table.                                                                                                                                                                         | Should   | US-014     |
| FR-007 | The system shall show a message instead of a chart when a goal has activity on fewer than two days.                                                                                                                                                                                        | Must     | US-014     |
| FR-008 | The system shall let the user edit the title, reason, end date, unit and target value of a goal. The end date can be set, changed or removed.                                                                                                                                               | Must     | US-015     |
| FR-009 | The system shall not delete or change any progress entry, completed step or badge when a goal, its milestones or its steps are edited.                                                                                                                                                     | Must     | US-015     |
| FR-010 | When a new end date lies before dates already in use, the system shall list the affected milestone target dates and manually set step dates and ask the user to confirm. On confirmation the affected target dates are cleared and the affected step dates become proposed dates again. The user does not have to adjust these dates first. | Must     | US-015     |
| FR-011 | The system shall record each edit of a goal in a change history with the changed field, the old value, the new value and the moment of the change, and let the user view it.                                                                                                               | Should   | US-015     |
| FR-012 | When all steps of a goal are done and the goal has at least one step, the system shall offer to celebrate and complete the goal with a summary of the days taken, the steps done, the badges earned and the longest streak.                                                                | Must     | US-016     |
| FR-013 | The system shall let the user archive a completed goal. An archived goal disappears from the list of active goals and stays viewable in an archive.                                                                                                                                         | Must     | US-016     |
| FR-014 | The system shall show an archived goal read-only with all its data, including progress, badges and history.                                                                                                                                                                                | Must     | US-016     |
| FR-015 | The system shall let the user restore an archived goal to the list of active goals.                                                                                                                                                                                                        | Should   | US-016     |
| FR-016 | The system shall stop reminders and encouraging messages (spec 003) for a completed or archived goal.                                                                                                                                                                                      | Must     | US-016     |
| FR-017 | The system shall let the user set a completed goal back to active. | Should   | US-016     |
| FR-018 | The system shall not allow steps or milestones to be added to a completed goal until it is set back to active, and shall tell the user so. | Must     | US-016     |

## 4. Acceptance Scenarios

### SC-001: Weekoverzicht van deze week (FR-001)

```gherkin
Given ik heb deze week vier stappen afgevinkt, 20 kilometer gelogd en op drie dagen iets gedaan
When ik het weekoverzicht open
Then zie ik vier gedane stappen, 20 kilometer en drie actieve dagen
```

### SC-002: Badges in het weekoverzicht (FR-001)

```gherkin
Given ik heb deze week een badge verdiend
When ik het weekoverzicht open
Then zie ik die badge in het overzicht
```

### SC-003: Terugbladeren naar een eerdere week (FR-002)

```gherkin
Given ik zit in het weekoverzicht van deze week
When ik naar de vorige week ga
Then zie ik de cijfers van die vorige week van maandag tot en met zondag
```

### SC-004: Niet verder dan de huidige week (FR-002)

```gherkin
Given ik zit in het weekoverzicht van deze week
When ik probeer naar de volgende week te gaan
Then blijf ik in de huidige week
```

### SC-005: Week zonder activiteit (FR-003)

```gherkin
Given ik heb vorige week niets gedaan
When ik het weekoverzicht van vorige week open
Then zie ik een bericht dat er geen activiteit was
  And zie ik geen lege cijfers
```

### SC-006: Grafiek van de voortgang (FR-004)

```gherkin
Given ik heb een doel met voortgang op meerdere dagen
When ik de grafiek open
Then zie ik per dag het cumulatieve percentage gedane stappen vanaf de dag dat het doel is aangemaakt tot vandaag
```

### SC-007: Periode van de grafiek kiezen (FR-005)

```gherkin
Given ik zit in de grafiek van een doel dat al vijftien weken bestaat
When ik "laatste 4 weken" kies
Then toont de grafiek alleen de laatste vier weken
```

### SC-008: Grafiek zonder kleur te lezen (FR-006)

```gherkin
Given ik zit in de grafiek van een doel
When ik dezelfde gegevens als tekst bekijk
Then zie ik per dag de datum en het percentage in een tabel
```

### SC-009: Te weinig gegevens voor een grafiek (FR-007)

```gherkin
Given ik heb een doel met activiteit op slechts één dag
When ik de grafiek open
Then zie ik een bericht dat er nog te weinig gegevens zijn voor een grafiek
```

### SC-010: Titel en reden aanpassen (FR-008)

```gherkin
Given ik heb een doel "Dertig keer zwemmen dit jaar"
When ik de titel aanpas naar "Veertig keer zwemmen dit jaar" en opsla
Then toont het doel de nieuwe titel
```

### SC-011: Einddatum verplaatsen (FR-008)

```gherkin
Given ik heb een doel met een einddatum over zes maanden
When ik de einddatum aanpas naar over acht maanden en opsla
Then toont het doel de nieuwe einddatum
```

### SC-012: Einddatum verwijderen (FR-008)

```gherkin
Given ik heb een doel met een einddatum
When ik de einddatum verwijder en opsla
Then heeft het doel geen einddatum meer
  And plant het systeem voortaan over de standaardperiode (spec 001)
```

### SC-013: Geschiedenis blijft behouden bij aanpassen (FR-009)

```gherkin
Given ik heb een doel met afgevinkte stappen, gelogde getallen en een badge
When ik de einddatum van het doel aanpas
Then zijn alle afgevinkte stappen, gelogde getallen en badges nog aanwezig
```

### SC-014: Einddatum vervroegen over bestaande datums heen (FR-010)

```gherkin
Given ik heb een doel met einddatum 1 oktober en een mijlpaal met streefdatum 20 september
When ik de einddatum vervroeg naar 10 september
Then toont het systeem dat die mijlpaal na de nieuwe einddatum valt
  And vraagt het systeem om bevestiging voordat het opslaat
```

### SC-015: Bevestigen wist de streefdatum (FR-010)

```gherkin
Given het systeem toont dat een streefdatum na de nieuwe einddatum valt
When ik bevestig
Then is de einddatum 10 september
  And is de streefdatum van die mijlpaal leeg
```

### SC-016: Aanpassing wordt vastgelegd in de geschiedenis (FR-011)

```gherkin
Given ik heb de titel van een doel aangepast
When ik de wijzigingsgeschiedenis bekijk
Then zie ik het veld "titel", de oude titel, de nieuwe titel en het moment van de wijziging
```

### SC-017: Doel vieren zodra alle stappen klaar zijn (FR-012)

```gherkin
Given ik heb een doel met tien stappen waarvan negen gedaan
When ik de laatste stap afvink
Then krijg ik een aanbod om het doel te vieren
  And zie ik een samenvatting met aantal dagen, aantal stappen, badges en langste streak
```

### SC-018: Geen viering zonder stappen (FR-012)

```gherkin
Given ik heb een doel zonder stappen
When ik het doel bekijk
Then krijg ik geen aanbod om het doel te vieren
```

### SC-019: Doel archiveren (FR-013)

```gherkin
Given ik heb een afgerond doel gevierd
When ik het doel archiveer
Then staat het niet meer in de lijst met actieve doelen
  And staat het in het archief
```

### SC-020: Gearchiveerd doel is alleen te lezen (FR-014)

```gherkin
Given ik heb een gearchiveerd doel
When ik het open
Then zie ik de voortgang, badges en geschiedenis
  And kan ik niets aanpassen
```

### SC-021: Doel terugzetten (FR-015)

```gherkin
Given ik heb een gearchiveerd doel
When ik het doel terugzet
Then staat het weer in de lijst met actieve doelen
```

### SC-022: Geen herinneringen voor een gearchiveerd doel (FR-016)

```gherkin
Given ik heb een gearchiveerd doel met een herinnering
When het tijdstip van de herinnering aanbreekt
Then krijg ik geen herinnering voor dat doel
  And krijg ik geen bemoedigend bericht voor dat doel
```

### SC-023: Wisselen tussen twee weergaven van de grafiek (FR-004)

```gherkin
Given ik heb een doel met de eenheid "kilometers" en voortgang op meerdere dagen
When ik in de grafiek wissel van "percentage stappen" naar "gelogd totaal"
Then toont de grafiek per dag het cumulatieve aantal gelogde kilometers
```

### SC-024: Stap toevoegen aan een voltooid doel (FR-018)

```gherkin
Given ik heb een voltooid doel
When ik probeer een stap toe te voegen
Then zie ik de melding dat het doel eerst moet worden teruggezet naar actief
  And is er geen stap toegevoegd
```

### SC-025: Voltooid doel terugzetten naar actief (FR-017)

```gherkin
Given ik heb een voltooid doel
When ik het doel terugzet naar actief
Then staat het weer in de lijst met actieve doelen
  And kan ik er weer stappen aan toevoegen
```

## 5. Domain Model

_Uitbreiding op de domeinmodellen van spec 001, 002 en 003. Hieronder staan alleen de nieuwe of gewijzigde onderdelen._

### 5.1 Entities

#### Goal (uitgebreid)

| Attribute   | Type     | Constraints                                  | Description                                  |
| ----------- | -------- | -------------------------------------------- | -------------------------------------------- |
| status      | enum     | required, [active, completed, archived], default active | Levensfase van het doel          |
| completedAt | datetime | optional                                     | Moment waarop het doel is voltooid           |
| archivedAt  | datetime | optional                                     | Moment waarop het doel is gearchiveerd       |

#### GoalChange

_Een vastgelegde wijziging aan een doel._

| Attribute | Type     | Constraints                                                | Description               |
| --------- | -------- | ---------------------------------------------------------- | ------------------------- |
| id        | UUID     | PK, generated                                              |                           |
| goalId    | UUID     | required, FK to Goal                                       |                           |
| field     | enum     | required, [title, reason, endDate, unit, targetValue]      | Gewijzigd veld            |
| oldValue  | string   | optional                                                   | Waarde voor de wijziging  |
| newValue  | string   | optional                                                   | Waarde na de wijziging    |
| changedAt | datetime | generated, immutable                                       |                           |

### 5.2 Relationships

- A **Goal** has many **GoalChanges**. A **GoalChange** belongs to exactly one **Goal**.
- Het weekoverzicht en de grafiek zijn afgeleid uit `Step.completedAt`, `ProgressEntry` (spec 002) en `Badge` (spec 003) en worden niet zelf opgeslagen.

### 5.3 Value Objects

#### CelebrationSummary

| Attribute     | Type    | Constraints | Description                                    |
| ------------- | ------- | ----------- | ---------------------------------------------- |
| daysTaken     | integer | >= 1        | Dagen van aanmaken tot voltooien               |
| stepsDone     | integer | >= 1        | Aantal gedane stappen                          |
| badgesEarned  | integer | >= 0        | Aantal verdiende badges                        |
| longestStreak | integer | >= 0        | Langste streak (spec 003)                      |

### 5.4 Domain Rules and Invariants

- **Geschiedenis is onveranderlijk**: een `GoalChange`, een voortgangsregel, een afgevinkte stap en een badge worden door het aanpassen van het doel nooit gewijzigd of verwijderd.
- **Alleen-lezen na archivering**: een gearchiveerd doel kan niet worden bewerkt. Pas na terugzetten kan dat weer.
- **Voltooid is vergrendeld voor nieuwe stappen**: aan een voltooid doel kunnen geen stappen of mijlpalen worden toegevoegd. Na terugzetten naar actief kan dat weer, en `completedAt` wordt dan leeg.
- **Voltooid**: een doel kan alleen als voltooid worden gemarkeerd als het minstens één stap heeft en alle stappen gedaan zijn.
- **Weken**: een week loopt van maandag tot en met zondag, in de lokale tijd van de gebruiker.
- **Geen einddatum in het verleden**: dezelfde regel als in spec 001 geldt ook bij het aanpassen van de einddatum.
- **Verwijderde stappen**: als een gedane stap wordt verwijderd, blijven de bijbehorende voortgangsregels in de geschiedenis staan (`stepId` wordt dan leeg).
- **Archief en herinneringen**: een voltooid of gearchiveerd doel krijgt geen herinneringen of bemoedigende berichten meer. Na terugzetten staan herinneringen uit totdat de gebruiker ze weer aanzet.

## 6. Non-Functional Requirements

| ID      | Category      | Requirement                                                                                                                      |
| ------- | ------------- | -------------------------------------------------------------------------------------------------------------------------------- |
| NFR-001 | Performance   | Het weekoverzicht en de grafiek worden binnen 1 seconde getoond bij een doel met 200 stappen en 365 dagen aan voortgang.         |
| NFR-002 | Reliability   | Het aanpassen van een doel, inclusief het vastleggen van de wijzigingsgeschiedenis, slaagt helemaal of niet.                     |
| NFR-003 | Accessibility | De grafiek heeft een tekstalternatief met dezelfde gegevens en is niet alleen met kleur te begrijpen.                            |
| NFR-004 | Data          | Gearchiveerde doelen en hun geschiedenis blijven onbeperkt bewaard totdat de gebruiker ze zelf verwijdert.                       |
| NFR-005 | Security      | Titels, redenen en notities in overzichten worden altijd als gewone tekst getoond en nooit als uitvoerbare inhoud.               |

## 7. Edge Cases and Error Scenarios

| ID   | Scenario                                                                      | Expected Behavior                                                                                          |
| ---- | ----------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------- |
| EC-1 | Een week loopt over de jaargrens                                              | Het weekoverzicht toont de dagen van beide jaren als één week.                                             |
| EC-2 | Activiteit om 23:59 op zondag en om 00:01 op maandag                          | Valt in verschillende weken, volgens de lokale tijd van de gebruiker.                                      |
| EC-3 | Einddatum wordt naar het verleden aangepast                                   | Foutmelding dat de einddatum niet in het verleden mag liggen (zoals in spec 001).                          |
| EC-4 | Alle open stappen worden verwijderd terwijl de rest gedaan is                 | Het doel telt als voltooid en het aanbod om te vieren verschijnt.                                          |
| EC-5 | Een stap wordt toegevoegd aan een voltooid doel                               | Niet mogelijk: het systeem meldt dat het doel eerst moet worden teruggezet naar actief (FR-017 en FR-018).               |
| EC-6 | Een gedane stap wordt verwijderd                                              | De voortgang wordt herberekend. Voortgangsregels met notitie of stemming blijven in de geschiedenis.       |
| EC-7 | Gebruiker sluit de viering af zonder te archiveren                            | Het doel blijft voltooid in de lijst, en archiveren kan later.                                             |
| EC-8 | Een doel wordt teruggezet uit het archief terwijl alle stappen nog gedaan zijn | Het doel is actief en staat op 100 procent. Het aanbod om te vieren verschijnt niet opnieuw.              |
| EC-9 | Twee wijzigingen kort na elkaar aan hetzelfde veld                            | Elke wijziging krijgt een eigen regel in de geschiedenis.                                                  |
| EC-10 | Grafiek bij een doel van één dag oud                                         | Bericht dat er te weinig gegevens zijn (FR-007).                                                           |

## 8. Success Criteria

| ID      | Criterion                                                                                                                  |
| ------- | -------------------------------------------------------------------------------------------------------------------------- |
| SUC-001 | Alle acceptatiescenario's SC-001 tot en met SC-025 slagen in geautomatiseerde tests.                                       |
| SUC-002 | Minstens 4 van 5 testgebruikers vinden zonder hulp hun weekoverzicht en kunnen een einddatum aanpassen.                    |
| SUC-003 | NFR-001 is gehaald.                                                                                                        |
| SUC-004 | Na het aanpassen van een doel is 100 procent van de bestaande voortgang, badges en gedane stappen nog aanwezig.            |
| SUC-005 | Na een week testgebruik zijn er geen open bugs met ernst "kritiek" of "hoog".                                              |

## 9. Dependencies and Constraints

### 9.1 Dependencies

- Spec 001 (Doel opstellen): doelen, mijlpalen, stappen, de planning en de regel voor de einddatum. Het wijzigen van de einddatum van een bestaand doel was daar bewust buiten scope gelaten.
- Spec 002 (Voortgang bijhouden): `Step.completedAt` en `ProgressEntry` leveren de gegevens voor overzicht en grafiek.
- Spec 003 (Gemotiveerd blijven): badges en de streak worden in het weekoverzicht en de viering getoond, en herinneringen stoppen bij een voltooid of gearchiveerd doel.

### 9.2 Constraints

- Geen inloggen of accounts.
- Geen exporteren, delen of vergelijken met andere gebruikers.
- Datums en weken gaan uit van de lokale tijd van de gebruiker.

### 9.3 Architecture References

Er is nog geen arc42-documentatie in dit project. Verwijzingen worden toegevoegd zodra die bestaat.

## 10. Open Questions

| #   | Question                                                                                                                                                           | Owner            | Status | Resolution |
| --- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ---------------- | ------ | ---------- |
| 1   | Deze spec is een concept dat zonder interview is opgesteld. Kloppen de aannames, zoals een week van maandag tot en met zondag en de keuze voor "alleen lezen" na archivering? | Projecteigenaar  | Opgelost | Bevestigd op 2026-11-30: een week loopt van maandag tot en met zondag en een gearchiveerd doel is alleen-lezen tot het wordt teruggezet. |
| 2   | Wordt een doel automatisch voltooid zodra de laatste stap is afgevinkt, of pas na bevestiging van de gebruiker? Aanname: het systeem biedt de viering aan en de gebruiker bevestigt. | Projecteigenaar  | Opgelost | Bevestigd op 2026-11-30: het systeem biedt de viering aan en de gebruiker bevestigt (FR-012). |
| 3   | Wordt een voltooid doel weer actief als de gebruiker er een stap aan toevoegt? Aanname was: ja. | Projecteigenaar  | Opgelost | Besluit op 2026-11-30: nee. Een voltooid doel is vergrendeld voor nieuwe stappen en moet eerst worden teruggezet naar actief (FR-017 en FR-018). |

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
