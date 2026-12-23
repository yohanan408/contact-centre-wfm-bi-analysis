# Data Documentation

## 1. Data Source and Provenance

This project analyses a contact-centre workforce management (WFM) and business intelligence dataset supplied as part of a recruitment assessment for a Business Intelligence Analyst role.

The dataset contains operational records covering customer interactions, agent information, daily workforce activity, interval-level staffing, and operational performance targets.

The original creator and underlying source system of the dataset were not identified in the assessment materials. Therefore, this project does not attribute the data to a specific organisation, CRM, telephony platform, or publicly available dataset.

## 2. Dataset Overview

The analysis uses five source tables:

| Dataset | Description | Grain |
|---|---|---|
| `Call_Detail` | Customer interaction and call-level performance records. | One row per interaction. |
| `Agent_Roster` | Agent reference and organisational information. | One row per agent. |
| `Agent_Daily` | Daily agent attendance, working hours, productivity, and adherence records. | One row per agent per day. |
| `Interval_Staffing` | Contact volumes, forecasts, and staffing information at interval level. | One row per date, site, queue, channel, and interval. |
| `Queue_Targets` | Operational performance targets for each queue and channel combination. | One row per queue–channel combination. |

## 3. Table Schemas

### 3.1 Call_Detail

Contains interaction-level records used to evaluate customer experience and contact-centre performance.

| Column | Description |
|---|---|
| `Interaction_ID` | Unique identifier for an interaction. |
| `Interaction_Date` | Date on which the interaction occurred. |
| `Start_Timestamp` | Interaction start timestamp. |
| `Site` | Contact-centre location. |
| `Queue` | Queue responsible for handling the interaction. |
| `Channel` | Interaction channel. |
| `Offered_Flag` | Indicates whether the interaction was offered. |
| `Answered_Flag` | Indicates whether the interaction was answered. |
| `Abandoned_Flag` | Indicates whether the interaction was abandoned. |
| `Agent_ID` | Identifier of the assigned agent, where available. |
| `Wait_Seconds` | Time spent waiting before the interaction was answered or abandoned. |
| `Talk_Seconds` | Time spent speaking with the customer. |
| `Hold_Seconds` | Time the customer spent on hold. |
| `ACW_Seconds` | After-call work duration. |
| `Handle_Seconds` | Total interaction handling duration. |
| `Transfer_Flag` | Indicates whether the interaction was transferred. |
| `CSAT_Score` | Customer satisfaction score. |
| `Repeat_Contact_7d_Flag` | Indicates whether the customer made a repeat contact within seven days. |
| `Customer_ID` | Customer identifier. |

### 3.2 Agent_Roster

Contains agent reference information used to support workforce analysis and agent-level reporting.

Confirmed fields used in the analysis:

- `Agent_ID` – unique agent identifier.
- `Site` – agent's assigned contact-centre location.
- `Team` – agent's assigned team.
- `Hire_Date` – agent's hire date, where available.

The roster contains 120 agents distributed across three sites and four teams.

### 3.3 Agent_Daily

Contains daily workforce records used to analyse attendance, working hours, adherence, and agent productivity.

Confirmed fields used in the analysis:

- `Date` – reporting date.
- `Agent_ID` – agent identifier.
- `Scheduled_Hours` – hours scheduled for the agent.
- `Login_Hours` – hours the agent was logged in.
- `Productive_Hours` – productive working hours.
- `Overtime_Hours` – recorded overtime hours.
- `Adherence_Pct` – schedule adherence percentage.
- `Handled_Contacts` – number of contacts handled.
- `Handle_Time_Seconds` – recorded handling time in seconds.

### 3.4 Interval_Staffing

Contains interval-level operational and workforce planning information.

| Column | Description |
|---|---|
| `Date` | Reporting date. |
| `Site` | Contact-centre location. |
| `Queue` | Operational queue. |
| `Channel` | Contact channel. |
| `Interval_Start` | Start time of the reporting interval. |
| `Offered_Contacts` | Number of contacts offered during the interval. |
| `Answered_Contacts` | Number of contacts answered. |
| `Abandoned_Contacts` | Number of contacts abandoned. |
| `AHT_Seconds` | Average handling time in seconds. |
| `Required_Staff` | Staffing requirement for the interval. |
| `Scheduled_Staff` | Number of staff scheduled for the interval. |
| `Actual_Staff` | Number of staff actually available during the interval. |
| `Forecast_Contacts` | Forecast contact volume for the interval. |

### 3.5 Queue_Targets

Contains service and operational targets defined for individual queue–channel combinations.

| Column | Description |
|---|---|
| `Queue` | Queue identifier or name. |
| `Channel` | Contact channel. |
| `Service_Level_Target_Pct` | Target service-level percentage. |
| `Answer_Threshold_Seconds` | Maximum waiting time used to determine whether an answered contact meets the service-level threshold. |
| `AHT_Target_Seconds` | Target average handling time in seconds. |
| `Occupancy_Target_Pct` | Target agent occupancy percentage. |

The table contains eight unique queue–channel combinations.

## 4. Data Model and Relationships

The source tables were integrated into a Power BI analytical model using dimension tables and one-to-many relationships.

Key relationships include:

- `Agent_Roster[Agent_ID]` → `Call_Detail[Agent_ID]`
- `Agent_Roster[Agent_ID]` → `Agent_Daily[Agent_ID]`
- `Queue_Targets[QueueChannel_Key]` → `Interval_Staffing[QueueChannel_Key]`

The analytical model also uses shared dimensions for date, site, queue, and channel to support consistent filtering and reporting.

No direct fact-to-fact relationships were created.

## 5. Data Quality and Analytical Considerations

The source data was subjected to validation and consistency checks before KPI development.

Important considerations include:

- Missing agent identifiers occur in some interaction records, particularly for abandoned contacts.
- Repeated timestamps do not necessarily represent duplicate interactions because distinct interaction identifiers may share the same timestamp.
- The interaction, agent-daily, and interval-staffing tables have different levels of detail and should not be expected to reconcile directly.
- Some staffing intervals contain zero actual staff despite having a positive staffing requirement.
- KPI calculations use the source table appropriate to the metric's definition rather than combining unrelated records.

These considerations are documented further in the project's data quality report and KPI documentation.

## 6. Data Availability and Usage

The original assessment data files are intentionally excluded from this repository.

The `data/` directory contains documentation only. No raw datasets, personal customer information, or agent-level source files are distributed with the project.

This repository presents the analytical workflow, data model, KPI definitions, validation approach, dashboard, and findings without redistributing the original assessment data.
