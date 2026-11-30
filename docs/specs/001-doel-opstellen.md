# Feature Specification: Doel opstellen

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

| Field           | Value                                                          |
| --------------- | -------------------------------------------------------------- |
| Feature ID      | 001                                                            |
| Stories         | 001, 002, 003, 004                                             |
| Status          | Draft                                                          |
| Author          | Claude Code, samen met de projecteigenaar                      |
| Created         | 2026-11-30                                                     |
| Last updated    | 2026-11-30                                                     |
| Epic / Parent   | Story map Doelolingo, activiteit "Een groot doel opstellen"    |
| Arc42 reference | Geen (er is nog geen arc42-documentatie)                       |

### 1.1 Problem Statement

Mensen met een groot doel, zoals een sportdoel, een spaardoel of een studie, haken vaak af voordat ze echt begonnen zijn. Het doel voelt te groot, hun reden erachter vervaagt zonder deadline, en er is geen overzicht van de weg ernaartoe. Dat gebeurt omdat doelen, stappen en planning verspreid staan over losse notities en apps.

### 1.2 Goal

Een gebruiker kan binnen één sessie een groot doel vastleggen met titel en reden (en desgewenst een einddatum), het opdelen in mijlpalen en kleine stappen (desgewenst vanuit een sjabloon), en direct een planning zien van die stappen.

### 1.3 Non-Goals

- Dagelijks voortgang bijhouden, zoals afvinken en loggen (stories 005 tot 008, aparte spec).
- Herinneringen, streaks en badges.
- Samen aan een doel werken of een doel delen.
- Inloggen en gebruikersaccounts.
- Eigen sjablonen maken of sjablonen delen. Alleen een vaste set voorgedefinieerde sjablonen.
- Het wijzigen van de einddatum van een bestaand doel (story 015, aparte spec).

## 2. User Stories

### US-001: Doel aanmaken

**As a** gebruiker met een groot doel,
**I want** een doel aan te maken met titel, reden en eventueel een einddatum,
**so that** ik weet waarom ik het doe en wanneer het klaar moet zijn.

### US-002: Doel opsplitsen in mijlpalen en stappen

**As a** gebruiker met een groot doel,
**I want** mijn doel op te splitsen in mijlpalen en kleine stappen,
**so that** het doel behapbaar wordt en ik weet waar ik moet beginnen.

### US-003: Sjabloon kiezen

**As a** gebruiker met een groot doel,
**I want** een sjabloon te kiezen voor een veelvoorkomend doel (sportdoel, spaardoel, studie),
**so that** ik niet met een leeg scherm begin.

### US-004: Voorgestelde planning zien

**As a** gebruiker met een groot doel,
**I want** een voorgestelde planning van mijn stappen te zien,
**so that** ik weet wat ik wanneer moet doen.

## 3. Functional Requirements

| ID     | Requirement                                                                                                                                                                                                                         | Priority | User Story |
| ------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------- | ---------- |
| FR-001 | The system shall allow the user to create a goal with a title, a reason and an end date.                                                                                                                                            | Must     | US-001     |
| FR-002 | The system shall require a title and a reason before a goal can be saved. The end date is optional.                                                                                                                                 | Must     | US-001     |
| FR-003 | When an end date is given, the system shall reject an end date in the past.                                                                                                                                                         | Must     | US-001     |
| FR-004 | The system shall show the reason together with the goal wherever the goal is displayed.                                                                                                                                             | Should   | US-001     |
| FR-005 | The system shall allow the user to add milestones to a goal, each with a title and an optional target date.                                                                                                                         | Must     | US-002     |
| FR-006 | The system shall allow the user to add steps to a milestone, each with a title.                                                                                                                                                     | Must     | US-002     |
| FR-007 | The system shall allow the user to edit, reorder and delete milestones and steps.                                                                                                                                                   | Should   | US-002     |
| FR-008 | When the goal has an end date, the system shall reject a milestone target date after that end date.                                                                                                                                 | Must     | US-002     |
| FR-009 | The system shall offer predefined templates, at least "Sportdoel", "Spaardoel" and "Studie", when a goal is created.                                                                                                                | Must     | US-003     |
| FR-010 | When the user picks a template, the system shall pre-fill milestones and steps and suggest an end date based on the template's default duration. The user can change everything before saving.                                      | Must     | US-003     |
| FR-011 | The system shall allow the user to create a goal without a template.                                                                                                                                                                | Must     | US-003     |
| FR-012 | The system shall propose a planning that spreads the steps in milestone order between today and the end date. When the goal has no end date, the system shall plan over a default period of 12 weeks from today.                    | Must     | US-004     |
| FR-013 | The system shall show each step with its proposed date.                                                                                                                                                                             | Must     | US-004     |
| FR-014 | The system shall allow the user to change a proposed date manually. When the goal has an end date, a manual date shall not lie after it.                                                                                            | Should   | US-004     |
| FR-015 | The system shall warn the user when the planning period contains on average more than two steps per day. The planning period runs from today up to and including the end date, or covers the default or chosen planning period.     | Should   | US-004     |
| FR-016 | The system shall update the planning when steps or milestones change, without overwriting dates the user set manually.                                                                                                              | Could    | US-004     |
| FR-017 | When the goal has no end date, the system shall allow the user to change the planning period.                                                                                                                                       | Should   | US-004     |

## 4. Acceptance Scenarios

### SC-001: Eigen sportdoel aanmaken met alle velden (FR-001)

```gherkin
Given ik zit op het scherm "Nieuw doel" en kies geen sjabloon
When ik zelf de titel "Dertig keer zwemmen dit jaar", een einddatum over zes maanden en de reden "Ik wil fitter worden en mijn rug versterken" invul en opsla
Then bestaat het doel met precies deze zelf ingevulde gegevens
  And zie ik het doel terug in mijn lijst met doelen
```

### SC-002: Titel ontbreekt (FR-002)

```gherkin
Given ik zit op het scherm "Nieuw doel" met een einddatum en een reden ingevuld
When ik het doel opsla zonder titel
Then zie ik de melding dat de titel verplicht is
  And is er geen doel opgeslagen
```

### SC-003: Reden ontbreekt (FR-002)

```gherkin
Given ik zit op het scherm "Nieuw doel" met een titel en een einddatum ingevuld
When ik het doel opsla zonder reden
Then zie ik de melding dat de reden verplicht is
  And is er geen doel opgeslagen
```

### SC-004: Doel zonder einddatum opslaan (FR-002)

```gherkin
Given ik zit op het scherm "Nieuw doel" met een titel en een reden ingevuld
When ik het doel opsla zonder einddatum
Then wordt het doel opgeslagen zonder einddatum
```

### SC-005: Einddatum in het verleden (FR-003)

```gherkin
Given ik zit op het scherm "Nieuw doel" met alle velden ingevuld
When ik een einddatum van gisteren kies en opsla
Then zie ik de melding dat de einddatum niet in het verleden mag liggen
  And is er geen doel opgeslagen
```

### SC-006: Einddatum is vandaag (FR-003)

```gherkin
Given ik zit op het scherm "Nieuw doel" met alle velden ingevuld
When ik de datum van vandaag als einddatum kies en opsla
Then wordt het doel opgeslagen
```

### SC-007: Reden zichtbaar bij het doel (FR-004)

```gherkin
Given ik heb zelf een sportdoel aangemaakt met de reden "Ik wil fitter worden en mijn rug versterken"
When ik mijn lijst met doelen en de detailpagina van dat doel bekijk
Then zie ik de reden op beide plekken bij het doel
```

### SC-008: Mijlpaal toevoegen aan een eigen sportdoel (FR-005)

```gherkin
Given ik heb zelf het sportdoel "Dertig keer zwemmen dit jaar" aangemaakt
When ik een mijlpaal "Tien keer gezwommen" toevoeg, eerst met en daarna zonder streefdatum
Then staan beide mijlpalen onder het doel
  And heeft de tweede mijlpaal geen streefdatum
```

### SC-009: Stap toevoegen aan een mijlpaal (FR-006)

```gherkin
Given ik heb een eigen sportdoel met de mijlpaal "Tien keer gezwommen"
When ik zelf de stap "Twee keer per week een uur zwemmen" invul en toevoeg
Then staat de stap onder die mijlpaal
```

### SC-010: Stap zonder titel (FR-006)

```gherkin
Given ik heb een doel met een mijlpaal
When ik een stap probeer toe te voegen zonder titel
Then zie ik de melding dat de titel verplicht is
  And is er geen stap toegevoegd
```

### SC-011: Mijlpalen en stappen bewerken en herordenen (FR-007)

```gherkin
Given ik heb een doel met drie mijlpalen
When ik de titel van de tweede aanpas en de derde naar de eerste plek sleep
Then toont het doel de mijlpalen in de nieuwe volgorde met de aangepaste titel
```

### SC-012: Mijlpaal met stappen verwijderen (FR-007)

```gherkin
Given ik heb een mijlpaal met drie stappen
When ik de mijlpaal verwijder en dat bevestig
Then is de mijlpaal weg
  And zijn de drie bijbehorende stappen ook weg
```

### SC-013: Streefdatum na de einddatum (FR-008)

```gherkin
Given ik heb een doel met einddatum 1 oktober
When ik een mijlpaal toevoeg met streefdatum 2 oktober
Then zie ik de melding dat de streefdatum niet na de einddatum mag liggen
  And is de mijlpaal niet toegevoegd
```

### SC-014: Streefdatum gelijk aan de einddatum (FR-008)

```gherkin
Given ik heb een doel met einddatum 1 oktober
When ik een mijlpaal toevoeg met streefdatum 1 oktober
Then wordt de mijlpaal toegevoegd
```

### SC-015: Sjablonen tonen (FR-009)

```gherkin
Given ik zit op het scherm "Nieuw doel"
When ik de sjablonen bekijk
Then zie ik minimaal "Sportdoel", "Spaardoel" en "Studie"
```

### SC-016: Sjabloon vult het doel voor (FR-010)

```gherkin
Given ik zit op het scherm "Nieuw doel"
When ik het sjabloon "Sportdoel" kies
Then zijn mijlpalen en stappen voorgevuld
  And is er een einddatum voorgesteld op basis van de standaardlooptijd van het sjabloon
  And kan ik alles aanpassen, zoals de titel en de reden, voordat ik opsla
```

### SC-017: Voorgestelde einddatum aanpassen (FR-010)

```gherkin
Given ik heb het sjabloon "Sportdoel" gekozen
When ik de voorgestelde einddatum wijzig en opsla
Then behoudt het doel mijn einddatum en niet de voorgestelde
```

### SC-018: Doel zonder sjabloon (FR-011)

```gherkin
Given ik zit op het scherm "Nieuw doel"
When ik geen sjabloon kies en een doel invul
Then wordt het doel zonder voorgevulde mijlpalen en stappen opgeslagen
```

### SC-019: Planning tonen (FR-012, FR-013)

```gherkin
Given ik heb een doel met twee mijlpalen, tien stappen en een einddatum over tien weken
When ik de planning open
Then heeft elke stap een voorgestelde datum
  And staan de stappen in de volgorde van de mijlpalen
  And ligt geen enkele datum voor vandaag of na de einddatum
```

### SC-020: Planning zonder stappen (FR-012)

```gherkin
Given ik heb een doel zonder stappen
When ik de planning open
Then zie ik een melding dat ik eerst stappen moet toevoegen
  And zie ik geen lege planning
```

### SC-021: Voorgestelde datum handmatig aanpassen (FR-014)

```gherkin
Given ik zie de planning van mijn doel
When ik de datum van een stap wijzig naar een datum voor de einddatum
Then toont de planning mijn datum voor die stap
```

### SC-022: Handmatige datum na de einddatum (FR-014)

```gherkin
Given ik zie de planning van mijn doel met einddatum 1 oktober
When ik de datum van een stap wijzig naar 2 oktober
Then zie ik een melding dat de datum niet na de einddatum mag liggen
  And blijft de oorspronkelijke datum staan
```

### SC-023: Te weinig tijd voor de stappen (FR-015)

```gherkin
Given ik heb een doel met een einddatum over vier dagen (vijf dagen inclusief vandaag) en elf stappen
When ik de planning open
Then zie ik een waarschuwing dat de tijd tot de einddatum te krap is
  And toont de planning de stappen nog steeds
```

### SC-024: Planning bijwerken zonder handmatige datums te verliezen (FR-016)

```gherkin
Given ik heb in de planning de datum van stap A handmatig aangepast
When ik een nieuwe stap toevoeg
Then worden de voorgestelde datums van de andere stappen herberekend
  And behoudt stap A mijn handmatige datum
```

### SC-025: Planning zonder einddatum (FR-012)

```gherkin
Given ik heb een doel zonder einddatum met tien stappen
When ik de planning open
Then zijn de stappen verdeeld over de eerstvolgende 12 weken, in de volgorde van de mijlpalen
  And zie ik dat de standaardperiode van 12 weken is gebruikt
```

### SC-026: Planningsperiode aanpassen (FR-017)

```gherkin
Given ik heb een doel zonder einddatum met tien stappen en een planning over 12 weken
When ik de planningsperiode wijzig naar zes weken
Then zijn de stappen herverdeeld over zes weken
  And behouden stappen met een handmatige datum die datum
```

### SC-027: Precies twee stappen per dag (FR-015)

```gherkin
Given ik heb een doel met een einddatum over vier dagen (vijf dagen inclusief vandaag) en tien stappen
When ik de planning open
Then zie ik geen waarschuwing over te weinig tijd
```

## 5. Domain Model

### 5.1 Entities

#### Goal

_Een groot doel dat de gebruiker wil halen._

| Attribute          | Type     | Constraints                                          | Description                                             |
| ------------------ | -------- | ---------------------------------------------------- | ------------------------------------------------------- |
| id                 | UUID     | PK, generated                                        |                                                         |
| title              | string   | required, max 200 chars                              | Naam van het doel                                       |
| reason             | string   | required, max 1000 chars                             | Het "waarom"                                            |
| endDate            | date     | optional, not in the past when created               | Deadline                                                |
| planningPeriodDays | integer  | optional, > 0, default 84                            | Alleen gebruikt als er geen einddatum is                |
| templateId         | UUID     | optional, FK to Template                             | Sjabloon waarmee het doel is aangemaakt                 |
| createdAt          | datetime | generated, immutable                                 |                                                         |

#### Milestone

_Een tussendoel binnen een doel._

| Attribute  | Type    | Constraints                                          | Description          |
| ---------- | ------- | ---------------------------------------------------- | -------------------- |
| id         | UUID    | PK, generated                                        |                      |
| goalId     | UUID    | required, FK to Goal                                 |                      |
| title      | string  | required, max 200 chars                              |                      |
| targetDate | date    | optional, not after Goal.endDate when that is set    | Streefdatum          |
| position   | integer | required, unique within the goal, >= 1               | Volgorde             |

#### Step

_Een kleine actie onder een mijlpaal._

| Attribute           | Type    | Constraints                                                   | Description                                |
| ------------------- | ------- | ------------------------------------------------------------- | ------------------------------------------ |
| id                  | UUID    | PK, generated                                                 |                                            |
| milestoneId         | UUID    | required, FK to Milestone                                     |                                            |
| title               | string  | required, max 200 chars                                       |                                            |
| position            | integer | required, unique within the milestone, >= 1                   | Volgorde                                   |
| plannedDate         | date    | optional, from today up to Goal.endDate when that is set      | Voorgestelde of handmatige datum           |
| plannedDateIsManual | boolean | default false                                                 | True als de gebruiker de datum zelf zette  |

#### Template

_Een voorgedefinieerd sjabloon. Vast beheerd en niet aan te passen door de gebruiker._

| Attribute           | Type    | Constraints          | Description           |
| ------------------- | ------- | -------------------- | --------------------- |
| id                  | UUID    | PK                   |                       |
| name                | string  | required, unique     | Naam van het sjabloon |
| defaultDurationDays | integer | required, > 0        | Voorgestelde looptijd |

#### TemplateMilestone en TemplateStep

_Dezelfde opzet als Milestone en Step (id, titel, positie), maar horen bij een Template. TemplateMilestone verwijst naar een Template, TemplateStep naar een TemplateMilestone._

#### Initiële sjablonen

| Sjabloon  | Looptijd              | Mijlpalen en stappen                                                                                                                                                                                                                                   |
| --------- | --------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Sportdoel | 12 weken (84 dagen)   | **Basis opbouwen:** kies je sport en wat je wilt bereiken; plan vaste trainingsmomenten in je week; doe een eerste training als nulmeting. **Volume opbouwen:** train drie keer per week; verhoog duur of intensiteit met ongeveer tien procent; neem elke week één rustdag. **Doel bereiken:** doe een proefronde onder doelomstandigheden; bereik je einddoel; evalueer wat goed ging. |
| Spaardoel | 26 weken (182 dagen)  | **Plan maken:** bepaal het bedrag; bepaal wat je per maand kunt sparen; open een aparte spaarrekening. **Sparen:** zet elke maand geld opzij; controleer elke maand je saldo; schrap een uitgave die je kunt missen. **Afronden:** controleer of het bedrag klopt; besteed het geld aan je doel. |
| Studie    | 52 weken (364 dagen)  | **Voorbereiden:** kies het vak of de opleiding; zet deadlines en toetsen op een rij; maak een weekrooster. **Leren:** bestudeer elke week een hoofdstuk; maak oefenopdrachten; vat elke week samen. **Toetsen:** doe een proeftoets; herhaal de moeilijke stof; doe de toets of het examen. |

### 5.2 Relationships

- A **Goal** has many **Milestones** (one-to-many). A **Milestone** belongs to exactly one **Goal**.
- A **Milestone** has many **Steps** (one-to-many). A **Step** belongs to exactly one **Milestone**.
- A **Template** has many **TemplateMilestones**, and a **TemplateMilestone** has many **TemplateSteps**.
- A **Goal** optionally refers to the **Template** it was created from. It is a copy, not a live link.

### 5.4 Domain Rules and Invariants

- **Verplichte velden**: een doel heeft altijd een titel en een reden. De einddatum is optioneel.
- **Einddatum**: als de einddatum van een nieuw doel is ingevuld, ligt die niet voor vandaag. Vandaag zelf mag.
- **Streefdatum**: als het doel een einddatum heeft, heeft een mijlpaal geen streefdatum na die einddatum.
- **Plandatum**: een geplande datum van een stap valt tussen vandaag en de einddatum, beide inclusief. Zonder einddatum is de grens het einde van de planningsperiode, tenzij de gebruiker de datum handmatig zette.
- **Volgorde in de planning**: stappen worden gepland in de volgorde van mijlpaalpositie en daarbinnen stappositie, en de datums nemen daarin niet af.
- **Handmatige datums**: een stap met `plannedDateIsManual = true` behoudt zijn datum bij herberekening.
- **Planningsperiode**: zonder einddatum is de planningsperiode `planningPeriodDays` (standaard 84 dagen) vanaf vandaag.
- **Verwijderen**: een mijlpaal verwijderen verwijdert zijn stappen. Een doel verwijderen verwijdert alles eronder.
- **Sjabloon is een kopie**: na het aanmaken heeft een wijziging aan het sjabloon geen effect op bestaande doelen.
- **Voorgestelde einddatum**: vandaag plus `defaultDurationDays` van het gekozen sjabloon.
- **Datums**: "vandaag" is de lokale datum van de gebruiker.

## 6. Non-Functional Requirements

| ID      | Category    | Requirement                                                                                                                                       |
| ------- | ----------- | ------------------------------------------------------------------------------------------------------------------------------------------------- |
| NFR-001 | Performance | Het opslaan van een doel, mijlpaal of stap geeft binnen 1 seconde een bevestiging bij het verwachte volume (10 doelen, 10 mijlpalen per doel, 20 stappen per mijlpaal). |
| NFR-002 | Performance | De planning voor een doel met 200 stappen wordt binnen 1 seconde getoond en herberekend.                                                          |
| NFR-003 | Reliability | Het aanmaken van een doel met voorgevulde mijlpalen en stappen uit een sjabloon slaagt helemaal of niet. Er ontstaan geen half gevulde doelen.     |
| NFR-004 | Reliability | Als opslaan mislukt, blijven de ingevulde gegevens zichtbaar en krijgt de gebruiker een foutmelding, zodat niets opnieuw getypt hoeft te worden.   |
| NFR-005 | Security    | Door de gebruiker ingevoerde tekst (titel, reden, mijlpalen, stappen) wordt altijd als gewone tekst getoond en nooit als uitvoerbare inhoud.        |
| NFR-006 | Privacy     | Doelen en redenen zijn persoonlijk en worden niet met anderen gedeeld. Delen valt buiten deze spec.                                                |

## 7. Edge Cases and Error Scenarios

| ID   | Scenario                                                                      | Expected Behavior                                                                                                  |
| ---- | ----------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------ |
| EC-1 | Titel of reden bestaat alleen uit spaties                                     | Behandeld als leeg: de melding dat het veld verplicht is.                                                          |
| EC-2 | Titel, mijlpaal of stap is langer dan 200 tekens, of de reden langer dan 1000 | Foutmelding met de maximale lengte. Er wordt niets stilzwijgend afgekapt.                                          |
| EC-3 | Gebruiker klikt twee keer snel op "Opslaan"                                   | Er wordt precies één doel aangemaakt.                                                                              |
| EC-4 | Doel zonder mijlpalen of stappen                                              | Mag worden opgeslagen. De planning toont de melding uit SC-020.                                                    |
| EC-5 | Gemiddeld meer dan twee stappen per dag, of einddatum is vandaag              | Meerdere stappen op één dag zijn toegestaan. De gebruiker krijgt de waarschuwing uit FR-015.                       |
| EC-6 | Gebruiker kiest een sjabloon terwijl er al mijlpalen of stappen zijn ingevuld | Het systeem vraagt eerst bevestiging en overschrijft alleen na akkoord.                                            |
| EC-7 | Gebruiker verlaat het formulier met ongeopgeslagen gegevens                   | Het systeem waarschuwt voor verlies van de invoer.                                                                 |
| EC-8 | Opslaan mislukt, bijvoorbeeld door een opslagfout                             | Foutmelding, de invoer blijft staan en er is niets half opgeslagen (NFR-003 en NFR-004).                           |
| EC-9 | Twee mijlpalen of stappen hebben dezelfde titel                               | Toegestaan, want titels hoeven niet uniek te zijn.                                                                 |
| EC-10 | Wat telt als "vandaag" bij datumcontroles                                    | De lokale datum van de gebruiker.                                                                                  |

## 8. Success Criteria

| ID      | Criterion                                                                                                                                                         |
| ------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| SUC-001 | Alle acceptatiescenario's SC-001 tot en met SC-027 slagen in geautomatiseerde tests.                                                                              |
| SUC-002 | Minstens 4 van 5 testgebruikers maken zonder hulp binnen 3 minuten een doel met reden, drie mijlpalen en bijbehorende stappen aan en zien de planning.            |
| SUC-003 | NFR-001 en NFR-002 worden gehaald bij het verwachte volume van 10 doelen, 10 mijlpalen per doel en 20 stappen per mijlpaal.                                       |
| SUC-004 | Na een week testgebruik zijn er geen open bugs met ernst "kritiek" of "hoog".                                                                                     |

## 9. Dependencies and Constraints

### 9.1 Dependencies

- Deze spec staat op zichzelf en heeft geen afhankelijkheid van andere specs.
- De latere specs voor voortgang (stories 005 tot 008), motivatie (009 tot 012) en terugkijken (013 tot 016) bouwen voort op de entiteiten Goal, Milestone en Step.

### 9.2 Constraints

- Geen inloggen of accounts (buiten scope).
- Geen delen van doelen met anderen (buiten scope).
- Sjablonen zijn vast beheerd en niet door de gebruiker aan te passen.
- Datums gaan uit van de lokale datum van de gebruiker.

### 9.3 Architecture References

Er is nog geen arc42-documentatie in dit project. Verwijzingen worden toegevoegd zodra die bestaat.

## 10. Open Questions

| #   | Question                                                                                                                                                                                       | Owner            | Status | Resolution |
| --- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------- | ------ | ---------- |
| 1   | De story map komt niet meer overeen met deze spec: story 001 noemt de einddatum als vast onderdeel (nu optioneel) en story 003 noemt "marathon" in plaats van "sportdoel". Moet de story map worden aangepast? | Projecteigenaar  | Opgelost | Story map bijgewerkt op 2026-11-30: story 001 noemt de einddatum als optioneel en story 003 noemt "sportdoel". |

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
