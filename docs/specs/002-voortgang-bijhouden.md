# Feature Specification: Voortgang bijhouden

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
| Feature ID      | 002                                                                                |
| Stories         | 005, 006, 007, 008                                                                 |
| Status          | Draft (concept, zonder interview opgesteld)                                        |
| Author          | Claude Code, nog niet doorgenomen met de projecteigenaar                           |
| Created         | 2026-11-30                                                                         |
| Last updated    | 2026-11-30                                                                         |
| Epic / Parent   | Story map Doelolingo, activiteit "Dagelijks voortgang bijhouden"                   |
| Arc42 reference | Geen (er is nog geen arc42-documentatie)                                           |

Alle ID's (FR, SC, NFR, EC, SUC) in deze spec zijn lokaal. Verwijzingen naar andere specs noemen het specnummer, bijvoorbeeld "spec 001, FR-007".

### 1.1 Problem Statement

Een groot doel haal je door dagelijks kleine stappen te zetten, maar zonder eenvoudige manier om die vast te leggen verdwijnt het doel uit zicht. Gebruikers weten dan niet hoe ver ze zijn en verliezen hun motivatie. Bijhouden moet daarom zo weinig moeite kosten dat het in een paar seconden gebeurt.

### 1.2 Goal

Een gebruiker legt dagelijks in seconden vast wat hij of zij heeft gedaan, met een afgevinkte stap of een gelogd getal, eventueel met een notitie of stemming, en ziet direct hoe ver het doel is.

### 1.3 Non-Goals

- Herinneringen, streaks en badges (spec 003).
- Weekoverzicht en grafieken van de voortgang in de tijd (spec 004).
- Het aanpassen van het doel zelf, zoals de einddatum (spec 004).
- Het later bewerken of verwijderen van gelogde voortgang.
- Samen voortgang bijhouden of delen.

## 2. User Stories

### US-005: Stap afvinken

**As a** gebruiker met een actief doel,
**I want** een stap met één tik af te vinken,
**so that** bijhouden me geen moeite kost.

### US-006: Voortgang loggen met een getal

**As a** gebruiker met een actief doel,
**I want** voortgang te loggen met een getal, zoals kilometers, euro's of pagina's,
**so that** ik precies zie hoeveel ik heb gedaan.

### US-007: Notitie of stemming toevoegen

**As a** gebruiker met een actief doel,
**I want** een korte notitie of stemming aan mijn voortgang toe te voegen,
**so that** ik later weet hoe het ging en wat ik voelde.

### US-008: Voortgangsbalk zien

**As a** gebruiker met een actief doel,
**I want** een voortgangsbalk per doel te zien,
**so that** ik in één oogopslag weet hoe ver ik ben.

## 3. Functional Requirements

| ID     | Requirement                                                                                                                                                                    | Priority | User Story |
| ------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | -------- | ---------- |
| FR-001 | The system shall let the user mark a step as done with a single action.                                                                                                        | Must     | US-005     |
| FR-002 | The system shall let the user undo marking a step as done.                                                                                                                     | Must     | US-005     |
| FR-003 | The system shall record the date and time at which a step was marked done.                                                                                                     | Must     | US-005     |
| FR-004 | The system shall display done steps differently from open steps, without relying on colour alone.                                                                              | Should   | US-005     |
| FR-005 | The system shall let the user set a unit and an optional target value on a goal, so progress can be logged as numbers. The unit is fixed by the type of goal (FR-017), except for the type "anders", where it is free text (for example "kilometers"). | Must     | US-006     |
| FR-006 | The system shall let the user log a number for a goal on a chosen date. The date defaults to today and shall not lie in the future.                                            | Must     | US-006     |
| FR-007 | The system shall reject a logged value that is not a number, or that is zero or negative.                                                                                      | Must     | US-006     |
| FR-008 | The system shall show the total of all logged values for a goal, and, when a target value is set, that total next to the target.                                               | Should   | US-006     |
| FR-009 | The system shall let the user add a note of at most 500 characters to a progress entry or to a completed step.                                                                 | Must     | US-007     |
| FR-010 | The system shall let the user pick one mood from a fixed set of five (zeer slecht, slecht, neutraal, goed, zeer goed) with a progress entry or a completed step.               | Should   | US-007     |
| FR-011 | The system shall allow a progress entry to be saved without a note and without a mood.                                                                                         | Must     | US-007     |
| FR-012 | The system shall show a progress bar per goal in the list of goals and on the detail page of the goal.                                                                         | Must     | US-008     |
| FR-013 | The system shall calculate progress as the number of done steps divided by the number of steps of the goal. This also holds for a goal with a target value: the logged total does not influence the percentage. | Must     | US-008     |
| FR-014 | The system shall show the progress as a percentage next to the bar and update it immediately after a step is marked done or undone.                                            | Should   | US-008     |
| FR-015 | The system shall show 0% and a hint to add steps for a goal that has no steps.                                                                                                 | Should   | US-008     |
| FR-016 | When the user changes the unit of a goal that already has logged values, the system shall warn that the logged values are not converted and ask for confirmation. | Should   | US-006     |
| FR-017 | The system shall give every goal a type that decides the unit of its progress: "sport" logs time spent in minutes, "lezen" logs pages, "sparen" logs euros and "anders" takes a free unit chosen by the user. The unit of the first three is fixed and cannot be overridden. A goal without a type is "anders". | Must     | US-006     |
| FR-018 | The system shall let the user choose the type of goal when the goal is created, with a template suggesting one (Sportdoel: sport, Spaardoel: sparen, Studie: anders), and change it afterwards. Changing the type to one with a different unit when numbers are already logged shall ask for confirmation (FR-016). | Must     | US-006     |
| FR-019 | The system shall show, for every progress entry, the day the progress took place and the moment the entry was filled in, and show when a step was marked done. | Should   | US-006     |

## 4. Acceptance Scenarios

### SC-001: Stap afvinken met één tik (FR-001, FR-003)

```gherkin
Given ik heb het doel "Dertig keer zwemmen dit jaar" met de open stap "Twee keer per week een uur zwemmen"
When ik die stap met één tik afvink
Then staat de stap als gedaan
  And is de afvinkdatum vandaag
```

### SC-002: Afvinken ongedaan maken (FR-002)

```gherkin
Given ik heb een stap vandaag afgevinkt
When ik het afvinken ongedaan maak
Then staat de stap weer als open
  And is er geen afvinkdatum meer
```

### SC-003: Gedane stap ziet er anders uit (FR-004)

```gherkin
Given ik heb een doel met één gedane en één open stap
When ik het doel bekijk
Then zie ik het verschil tussen de gedane en de open stap
  And is dat verschil ook zichtbaar zonder kleuren, bijvoorbeeld door een vinkje
```

### SC-004: Eenheid en doelwaarde instellen (FR-005)

```gherkin
Given ik heb een doel "Dertig keer zwemmen dit jaar"
When ik de eenheid "kilometers" en de doelwaarde 100 instel
Then toont het doel de eenheid "kilometers" en de doelwaarde 100
```

### SC-005: Getal loggen voor vandaag (FR-006)

```gherkin
Given ik heb een doel met de eenheid "kilometers"
When ik 12 invul zonder een datum te kiezen en opsla
Then staat er een voortgangsregel van 12 kilometers met de datum van vandaag
```

### SC-006: Getal loggen voor een eerdere dag (FR-006)

```gherkin
Given ik heb een doel met de eenheid "kilometers"
When ik 8,5 invul met de datum van gisteren en opsla
Then staat er een voortgangsregel van 8,5 kilometers met de datum van gisteren
```

### SC-007: Getal loggen voor een datum in de toekomst (FR-006)

```gherkin
Given ik heb een doel met de eenheid "kilometers"
When ik 5 invul met de datum van morgen en opsla
Then zie ik de melding dat de datum niet in de toekomst mag liggen
  And is er niets gelogd
```

### SC-008: Geen getal ingevuld (FR-007)

```gherkin
Given ik heb een doel met de eenheid "kilometers"
When ik "veel" invul en opsla
Then zie ik de melding dat ik een getal moet invullen
  And is er niets gelogd
```

### SC-009: Nul of een negatief getal (FR-007)

```gherkin
Given ik heb een doel met de eenheid "kilometers"
When ik 0 invul en opsla, en daarna -3
Then zie ik beide keren de melding dat het getal groter dan nul moet zijn
  And is er niets gelogd
```

### SC-010: Totaal en doelwaarde tonen (FR-008)

```gherkin
Given ik heb een doel met de eenheid "kilometers" en de doelwaarde 100
  And ik heb 12 en 8,5 kilometer gelogd
When ik het doel bekijk
Then zie ik 20,5 van 100 kilometer
```

### SC-011: Notitie bij voortgang (FR-009)

```gherkin
Given ik log 12 kilometer
When ik de notitie "Lekker tempo, wel zwaar tegenwind" toevoeg en opsla
Then staat de notitie bij die voortgangsregel
```

### SC-012: Notitie te lang (FR-009)

```gherkin
Given ik log 12 kilometer
When ik een notitie van 501 tekens invul en opsla
Then zie ik de melding dat de notitie maximaal 500 tekens mag zijn
  And is er niets opgeslagen
```

### SC-013: Stemming kiezen (FR-010)

```gherkin
Given ik vink een stap af
When ik de stemming "goed" kies
Then is de stemming "goed" bij die stap vastgelegd
```

### SC-014: Opslaan zonder notitie en stemming (FR-011)

```gherkin
Given ik log 12 kilometer
When ik geen notitie schrijf en geen stemming kies en opsla
Then wordt de voortgang opgeslagen
```

### SC-015: Voortgangsbalk op overzicht en detailpagina (FR-012)

```gherkin
Given ik heb een doel met voortgang
When ik de lijst met doelen en de detailpagina van dat doel bekijk
Then zie ik op beide plekken een voortgangsbalk bij het doel
```

### SC-016: Voortgang op basis van stappen (FR-013)

```gherkin
Given ik heb een doel met twintig stappen waarvan vijf gedaan
When ik de voortgangsbalk bekijk
Then staat de balk op 25 procent
```

### SC-017: Balk werkt direct bij (FR-014)

```gherkin
Given ik heb een doel met twintig stappen waarvan vijf gedaan
When ik een zesde stap afvink
Then staat de balk direct op 30 procent
  And zie ik die 30 procent ook als tekst naast de balk
```

### SC-018: Doel zonder stappen (FR-015)

```gherkin
Given ik heb een doel zonder stappen
When ik de voortgangsbalk bekijk
Then staat de balk op 0 procent
  And zie ik een hint om stappen toe te voegen
```

### SC-019: Getal loggen zonder eenheid (FR-005, FR-006)

```gherkin
Given ik heb een doel zonder eenheid
When ik probeer een getal te loggen
Then vraagt het systeem eerst om een eenheid in te stellen
  And is er nog niets gelogd
```

### SC-020: Eenheid wijzigen terwijl er getallen zijn gelogd (FR-016)

```gherkin
Given ik heb een doel met de eenheid "kilometers" en 20,5 kilometer gelogd
When ik de eenheid wijzig naar "mijl"
Then waarschuwt het systeem dat de gelogde getallen niet worden omgerekend
  And vraagt het systeem om bevestiging
When ik bevestig
Then toont het doel 20,5 mijl
```

### SC-021: Sportdoel logt direct in minuten (FR-017)

```gherkin
Given ik maak een doel van het type "sport"
When ik het doel open
Then staat de eenheid "minuten" vast
  And kan ik meteen een getal loggen zonder zelf een eenheid in te stellen
```

### SC-022: Leesdoel en spaardoel hebben hun eigen eenheid (FR-017)

```gherkin
Given ik heb een doel van het type "lezen" en een doel van het type "sparen"
When ik voor beide een getal log
Then toont het leesdoel het getal in "pagina's"
  And toont het spaardoel het getal in "euro's"
```

### SC-023: Een vaste eenheid is niet te overschrijven (FR-017)

```gherkin
Given ik heb een doel van het type "sport"
When ik probeer de eenheid "kilometers" in te stellen
Then blijft de eenheid "minuten"
```

### SC-024: Een doel van het type anders houdt een vrije eenheid (FR-017)

```gherkin
Given ik heb een doel van het type "anders" zonder eenheid
When ik de eenheid "kilometers" instel
Then kan ik getallen in kilometers loggen
```

### SC-025: Sjabloon stelt het soort doel voor (FR-018)

```gherkin
Given ik zit op het scherm "Nieuw doel"
When ik het sjabloon "Spaardoel" kies
Then staat het soort doel op "sparen"
  And kan ik het soort doel nog wijzigen voordat ik opsla
```

### SC-026: Het soort doel wijzigen met gelogde getallen (FR-018, FR-016)

```gherkin
Given ik heb een doel van het type "sport" met 45 minuten gelogd
When ik het soort doel wijzig naar "sparen"
Then waarschuwt het systeem dat de gelogde getallen niet worden omgerekend
  And vraagt het systeem om bevestiging
When ik bevestig
Then toont het doel 45 euro's
```

### SC-027: Wanneer een regel is ingevuld (FR-019)

```gherkin
Given ik log vandaag voortgang voor gisteren
When ik de lijst met vastgelegde voortgang bekijk
Then zie ik als datum gisteren
  And zie ik als moment van invullen vandaag, met de tijd
```

## 5. Domain Model

_Uitbreiding op het domeinmodel van spec 001 (Goal, Milestone, Step). Hieronder staan alleen de nieuwe of gewijzigde onderdelen._

### 5.1 Entities

#### Goal (uitgebreid)

| Attribute   | Type    | Constraints                            | Description                                |
| ----------- | ------- | -------------------------------------- | ------------------------------------------ |
| goalType    | enum    | required, [sport, lezen, sparen, anders], default anders | Soort doel; bepaalt de eenheid   |
| unit        | string  | optional, max 50 chars                 | Eenheid voor gelogde voortgang. Vast voor sport (minuten), lezen (pagina's) en sparen (euro's); vrij voor anders. |
| targetValue | decimal | optional, > 0, requires unit           | Doelwaarde in de gekozen eenheid           |

#### Step (uitgebreid)

| Attribute   | Type     | Constraints | Description                                         |
| ----------- | -------- | ----------- | --------------------------------------------------- |
| completedAt | datetime | optional    | Moment van afvinken. Leeg als de stap open is.      |

#### ProgressEntry

_Een vastgelegd stukje voortgang: een gelogd getal en/of de notitie en stemming bij een afgevinkte stap._

| Attribute | Type     | Constraints                                    | Description                                      |
| --------- | -------- | ---------------------------------------------- | ------------------------------------------------ |
| id        | UUID     | PK, generated                                  |                                                  |
| goalId    | UUID     | required, FK to Goal                           |                                                  |
| stepId    | UUID     | optional, FK to Step                           | Gevuld als de regel bij een afgevinkte stap hoort |
| entryDate | date     | required, not in the future                    | Dag waarop de voortgang plaatsvond               |
| value     | decimal  | optional, > 0, max 2 decimals                  | Gelogd getal                                     |
| note      | string   | optional, max 500 chars                        |                                                  |
| mood      | enum     | optional, [zeer slecht, slecht, neutraal, goed, zeer goed] |                                      |
| createdAt | datetime | generated, immutable                           |                                                  |

### 5.2 Relationships

- A **Goal** has many **ProgressEntries**. A **ProgressEntry** belongs to exactly one **Goal**.
- A **ProgressEntry** optionally refers to one **Step**. A **Step** can have several **ProgressEntries**.

### 5.4 Domain Rules and Invariants

- **Eenheid bij doelwaarde**: een doelwaarde bestaat alleen als er een eenheid is.
- **Positief getal**: een gelogd getal is altijd groter dan nul.
- **Geen toekomst**: de datum van een voortgangsregel ligt nooit na vandaag.
- **Geschiedenis blijft**: het ongedaan maken van het afvinken wist alleen `Step.completedAt`. Bijbehorende voortgangsregels met notitie of stemming blijven bestaan.
- **Voortgangspercentage**: gedane stappen gedeeld door alle stappen van het doel, naar beneden afgerond op een heel getal. 100 procent betekent dat alle stappen gedaan zijn en er minstens één stap is.
- **Totaal**: het gelogde totaal is de som van alle `value`'s van het doel.
- **Eenheid wijzigen**: bij een doel met gelogde getallen vraagt het wijzigen van de eenheid om bevestiging. De getallen worden niet omgerekend en tonen na bevestiging de nieuwe eenheid.
- **Soort doel bepaalt de eenheid**: bij het type sport, lezen of sparen is de eenheid vast en wordt een meegestuurde eenheid genegeerd. Alleen bij anders bepaalt de gebruiker de eenheid. Een bestaand doel zonder soort is anders en houdt zijn eigen eenheid.
- **Moment van invullen**: `ProgressEntry.createdAt` is het moment waarop de regel is ingevuld, los van `entryDate`, de dag waarop de voortgang plaatsvond. Beide worden getoond.

## 6. Non-Functional Requirements

| ID      | Category    | Requirement                                                                                                                         |
| ------- | ----------- | ----------------------------------------------------------------------------------------------------------------------------------- |
| NFR-001 | Performance | Na het afvinken van een stap of het loggen van een getal staat de bijgewerkte voortgangsbalk binnen 1 seconde op het scherm.        |
| NFR-002 | Reliability | Een afgevinkte stap of gelogd getal wordt precies één keer opgeslagen, ook bij dubbel klikken of tikken.                            |
| NFR-003 | Reliability | Als opslaan mislukt, blijven de ingevulde gegevens zichtbaar en krijgt de gebruiker een foutmelding.                                |
| NFR-004 | Security    | Notities worden altijd als gewone tekst getoond en nooit als uitvoerbare inhoud.                                                    |
| NFR-005 | Accuracy    | Gelogde getallen worden bewaard met maximaal twee decimalen en zonder afrondingsfouten opgeteld.                                    |

## 7. Edge Cases and Error Scenarios

| ID   | Scenario                                                          | Expected Behavior                                                                                         |
| ---- | ----------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------- |
| EC-1 | Gebruiker tikt twee keer snel op het afvinken van dezelfde stap   | De stap staat één keer als gedaan en er ontstaat één afvinkmoment.                                        |
| EC-2 | Gebruiker typt een getal met komma als decimaalteken ("8,5")      | Wordt herkend als 8,5.                                                                                    |
| EC-3 | Gebruiker typt meer dan twee decimalen ("8,555")                  | Foutmelding met het maximale aantal decimalen. Er wordt niet stilzwijgend afgerond.                       |
| EC-4 | Gebruiker typt een extreem groot getal (boven 1.000.000)          | Foutmelding met de maximale waarde.                                                                       |
| EC-5 | Laatste open stap wordt afgevinkt                                 | De balk staat op 100 procent. Het vieren en archiveren hoort bij spec 004.                                |
| EC-6 | Er wordt een stap toegevoegd aan een doel dat op 100 procent staat | De balk zakt onder 100 procent.                                                                           |
| EC-7 | Een afgevinkte stap wordt verwijderd                              | De voortgang wordt herberekend. Voortgangsregels met notitie of stemming blijven in de geschiedenis.     |
| EC-8 | Notitie alleen uit spaties                                        | Behandeld als geen notitie.                                                                               |
| EC-9 | Een stemming zonder notitie                                       | Toegestaan.                                                                                               |
| EC-10 | Eenheid of doelwaarde wordt gewijzigd nadat er al getallen zijn gelogd | Bij een gewijzigde eenheid waarschuwt het systeem dat de getallen niet worden omgerekend en vraagt bevestiging (FR-016). Na bevestiging blijven ze staan en tonen de nieuwe eenheid. |

## 8. Success Criteria

| ID      | Criterion                                                                                                              |
| ------- | ---------------------------------------------------------------------------------------------------------------------- |
| SUC-001 | Alle acceptatiescenario's SC-001 tot en met SC-027 slagen in geautomatiseerde tests.                                   |
| SUC-002 | Minstens 4 van 5 testgebruikers vinken zonder uitleg een stap af en loggen een getal binnen 30 seconden.               |
| SUC-003 | NFR-001 is gehaald bij een doel met 200 stappen.                                                                       |
| SUC-004 | Na een week testgebruik zijn er geen open bugs met ernst "kritiek" of "hoog".                                          |

## 9. Dependencies and Constraints

### 9.1 Dependencies

- Spec 001 (Doel opstellen): doelen, mijlpalen en stappen moeten bestaan.
- Latere specs bouwen hierop voort: spec 003 (streaks, herinneringen en badges) en spec 004 (overzichten en grafieken) gebruiken `ProgressEntry` en `Step.completedAt`.

### 9.2 Constraints

- Geen inloggen of accounts.
- Datums gaan uit van de lokale datum van de gebruiker.
- Gelogde voortgang is niet bewerkbaar en niet verwijderbaar in deze spec.

### 9.3 Architecture References

Er is nog geen arc42-documentatie in dit project. Verwijzingen worden toegevoegd zodra die bestaat.

## 10. Open Questions

| #   | Question                                                                                                                                                      | Owner            | Status | Resolution |
| --- | ------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------- | ------ | ---------- |
| 1   | Deze spec is een concept dat zonder interview is opgesteld. Kloppen de aannames, zoals de stemmingsschaal van vijf niveaus en een maximum van 500 tekens voor een notitie? | Projecteigenaar  | Opgelost | Bevestigd door de projecteigenaar op 2026-11-30: de aannames kloppen en de voortgangsbalk telt gedane stappen. |
| 2   | Mag voortgang voor een eerdere dag worden ingevoerd? Aanname: ja, tot en met vandaag, nooit in de toekomst. | Projecteigenaar  | Opgelost | Bevestigd op 2026-11-30: voortgang mag voor een eerdere dag worden ingevoerd, tot en met vandaag. |
| 3   | Wat gebeurt er met gelogde getallen als de eenheid achteraf wordt gewijzigd? Aanname: de getallen blijven staan en tonen de nieuwe eenheid. | Projecteigenaar  | Opgelost | Besluit op 2026-11-30: het systeem waarschuwt dat de getallen niet worden omgerekend en vraagt bevestiging (FR-016). |
| 4   | Moet de eenheid van de voortgang afhangen van het soort doel? | Projecteigenaar  | Opgelost | Besluit op 2026-11-30: ja. Sport logt gesporte tijd in minuten, lezen pagina's, sparen euro's en anders blijft vrij (FR-017). Het soort doel wordt gekozen in het formulier, een sjabloon stelt het voor, en bestaande doelen kunnen achteraf een soort krijgen (FR-018). Bestaande doelen worden "anders" en houden hun eenheid. |
| 5   | Moet bij voortgang ook de datum van invulling worden getoond? | Projecteigenaar  | Opgelost | Besluit op 2026-11-30: ja. Naast de datum waarop de voortgang plaatsvond, toont de lijst het moment waarop de regel is ingevuld (FR-019). |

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
