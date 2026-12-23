# DAX Measures — Contact Centre WFM & BI Analysis

This document contains the DAX measures developed for the Contact Centre Workforce Management and Business Intelligence dashboard.

The measures are organised according to the three KPI categories in the assessment:

1. Customer Experience
2. Operational Efficiency
3. Workforce Management

Each measure includes its business purpose, calculation logic, source table, formatting recommendation and relevant assumptions.

---

## 1. Data Model and Calculation Principles

### Source tables

| Table | Grain | Primary use |
|---|---|---|
| `Call_Detail` | One row per interaction | Service performance and customer experience |
| `Agent_Daily` | One row per agent per day | Workforce productivity and attendance |
| `Interval_Staffing` | One row per staffing interval | Staffing and forecasting |
| `Queue_Targets` | Queue-channel combination | Service and occupancy targets |

### Calculation principles

- Preserve the distinction between interaction-level, agent-day-level and interval-level data.
- Use the appropriate source table for each KPI.
- Aggregate numerators and denominators before calculating overall rates.
- Exclude ineligible or missing observations where required by the KPI definition.
- Preserve the existing report filter context so measures respond to applicable date, site, queue, channel and team filters.
- Do not interpret correlation as causation.
- Document unresolved data discrepancies rather than concealing them.

**Important relationship:** `Queue_Targets[QueueChannel_Key]` has an active relationship with `Call_Detail[QueueChannel_Key]`. This allows service-level thresholds to be retrieved using `RELATED()`.

---

# 2. Customer Experience

## 2.1 Offered Contacts

**Purpose:** Counts all customer interactions offered to the contact centre.

**Source:** `Call_Detail`

```dax
// Counts all offered customer interactions.
// Each row represents one interaction.

Offered Contacts =
CALCULATE(
    COUNTROWS(Call_Detail),
    Call_Detail[Offered_Flag] = 1
)
```

**Format:** Whole number.

**Validated result:** 26,377.

## 2.2 Answered Within Threshold

**Purpose:** Counts offered interactions that were answered within the applicable service-level threshold.

**Source:** `Call_Detail`, `Queue_Targets`

```dax
// Counts offered interactions that:
// 1. Were answered.
// 2. Have a valid waiting time.
// 3. Were answered within their queue-channel threshold.
//
// RELATED retrieves the applicable threshold through
// the active QueueChannel_Key relationship.

Answered Within Threshold =
CALCULATE(
    COUNTROWS(Call_Detail),
    Call_Detail[Offered_Flag] = 1,
    Call_Detail[Answered_Flag] = 1,
    FILTER(
        Call_Detail,
        NOT ISBLANK(Call_Detail[Wait_Seconds])
            &&
        Call_Detail[Wait_Seconds]
            <= RELATED(
                Queue_Targets[Answer_Threshold_Seconds]
            )
    )
)
```

**Format:** Whole number.

**Validated result:** 2,298.

## 2.3 Service Level %

**Purpose:** Measures the percentage of offered interactions answered within the applicable service-level threshold.

**Formula:** Answered within threshold / Offered contacts.

```dax
// Divides qualifying answered interactions by all
// offered interactions, including abandoned contacts.

Service Level % =
DIVIDE(
    [Answered Within Threshold],
    [Offered Contacts],
    0
)
```

**Format:** Percentage, 2 decimal places.

**Validated result:** 8.71%.

**Interpretation:** Only 8.71% of offered interactions were answered within the applicable threshold.

## 2.4 Average Speed of Answer (ASA)

**Purpose:** Calculates the average waiting time before an agent answers an interaction.

**Source:** `Call_Detail`

```dax
// Calculates the arithmetic mean of valid waiting
// times for answered interactions only.
//
// Abandoned and unanswered interactions are excluded.

Average Speed of Answer (ASA) =
CALCULATE(
    AVERAGE(Call_Detail[Wait_Seconds]),
    Call_Detail[Answered_Flag] = 1,
    NOT ISBLANK(Call_Detail[Wait_Seconds])
)
```

**Format:** Decimal number, 2 decimal places.

**Unit:** Seconds.

**Validated result:** 76.96 seconds.

## 2.5 Abandoned Contacts

**Purpose:** Counts offered interactions abandoned before being answered.

**Source:** `Call_Detail`

```dax
// Counts offered interactions with an abandonment flag.

Abandoned Contacts =
CALCULATE(
    COUNTROWS(Call_Detail),
    Call_Detail[Offered_Flag] = 1,
    Call_Detail[Abandoned_Flag] = 1
)
```

**Format:** Whole number.

**Validated result:** 1,596.

## 2.6 Abandonment Rate %

**Purpose:** Measures the proportion of offered interactions abandoned by customers.

**Formula:** Abandoned contacts / Offered contacts.

```dax
// Uses all offered interactions as the denominator.
// Abandoned interactions remain part of the denominator.

Abandonment Rate % =
DIVIDE(
    [Abandoned Contacts],
    [Offered Contacts],
    0
)
```

**Format:** Percentage, 2 decimal places.

**Validated result:** 6.05%.

## 2.7 Average CSAT

**Purpose:** Calculates the average customer satisfaction rating among valid responses.

**Source:** `Call_Detail[CSAT_Score]`

```dax
// Calculates the mean of valid customer satisfaction
// ratings. AVERAGE automatically ignores blank values.

Average CSAT =
AVERAGE(
    Call_Detail[CSAT_Score]
)
```

**Format:** Decimal number, 2 decimal places.

**Unit:** Rating out of 5.

**Validated result:** 3.96 / 5.

**Qualification:** Blank CSAT ratings belong to abandoned interactions and are excluded from the calculation.

## 2.8 Repeat Contact Rate %

**Purpose:** Measures the proportion of eligible interactions followed by another customer contact within seven days.

**Source:** `Call_Detail`

```dax
// Numerator: interactions flagged as repeat contacts.
// Denominator: interactions with a nonblank repeat-contact
// flag, including both repeat and non-repeat outcomes.
//
// Abandoned interactions with blank flags are excluded.

Repeat Contact Rate % =
VAR RepeatContacts =
    CALCULATE(
        COUNTROWS(Call_Detail),
        Call_Detail[Repeat_Contact_7d_Flag] = 1
    )

VAR EligibleContacts =
    COUNT(
        Call_Detail[Repeat_Contact_7d_Flag]
    )

RETURN
    DIVIDE(
        RepeatContacts,
        EligibleContacts,
        0
    )
```

**Format:** Percentage, 2 decimal places.

**Validated result:** 12.08%.

**Qualification:** This measures the proportion of eligible interactions flagged as having a subsequent contact within seven days. It is not necessarily the percentage of distinct customers who contacted the centre again.

---

# 3. Operational Efficiency

## 3.1 Answered Interactions — Call Detail

**Purpose:** Provides the interaction-level answered-contact count used as the denominator for AHT.

**Source:** `Call_Detail`

```dax
// Counts interactions successfully answered by an agent.
// This is an interaction-level supporting measure.
//
// It is deliberately separate from the Contacts Handled
// KPI, which uses Agent_Daily.

Answered Interactions (Call Detail) =
CALCULATE(
    COUNTROWS(Call_Detail),
    Call_Detail[Answered_Flag] = 1
)
```

**Format:** Whole number.

**Validated result:** 24,781.

## 3.2 Average Handle Time (AHT)

**Purpose:** Calculates the average time spent handling an answered customer interaction.

**Source:** `Call_Detail`

```dax
// AHT includes:
// - Talk time
// - Hold time
// - After-call work (ACW)
//
// Only answered interactions contribute to the numerator
// and denominator.

Average Handle Time =
DIVIDE(
    CALCULATE(
        SUM(Call_Detail[Talk_Seconds])
            + SUM(Call_Detail[Hold_Seconds])
            + SUM(Call_Detail[ACW_Seconds]),
        Call_Detail[Answered_Flag] = 1
    ),
    CALCULATE(
        COUNTROWS(Call_Detail),
        Call_Detail[Answered_Flag] = 1
    )
)
```

**Format:** Decimal number, 2 decimal places.

**Unit:** Seconds.

**Validated result:** 335.99 seconds.

**Qualification:** AHT remains based on interaction-level handling records. It does not use the Agent_Daily handled-contact total as its denominator.

## 3.3 Contacts Handled

**Purpose:** Measures the total number of contacts recorded as handled at the agent-day level.

**Source:** `Agent_Daily`

```dax
// Sums the agent-level handled-contact records.
// Agent_Daily is the selected source for this KPI.

Contacts Handled =
SUM(
    Agent_Daily[Handled_Contacts]
)
```

**Format:** Whole number.

**Validated result:** 158,674.

**Important data-quality qualification:** The Call_Detail answered-interaction count is 24,781. These two source totals do not reconcile. The Agent_Daily figure is retained for the Contacts Handled KPI, while Call_Detail remains the source for interaction-level AHT.

## 3.4 Total Productive Hours

**Purpose:** Calculates total recorded productive hours across agent-day records.

**Source:** `Agent_Daily`

```dax
// Aggregates productive hours across the selected
// reporting period and filter context.

Total Productive Hours =
SUM(
    Agent_Daily[Productive_Hours]
)
```

**Format:** Decimal number, 2 decimal places.

## 3.5 Contacts per Productive Hour

**Purpose:** Measures the number of handled contacts per productive hour.

**Formula:** Total handled contacts / Total productive hours.

```dax
// Uses the ratio of aggregate contacts to aggregate
// productive hours rather than averaging agent-level rates.

Contacts per Productive Hour =
DIVIDE(
    [Contacts Handled],
    [Total Productive Hours],
    0
)
```

**Format:** Decimal number, 2 decimal places.

**Unit:** Contacts per hour.

**Validated result:** 7.11 contacts per productive hour.

## 3.6 Occupancy Proxy

**Purpose:** Measures the proportion of recorded productive hours represented by recorded contact handling time.

**Source:** `Agent_Daily`

```dax
// Numerator: total agent-day handling time in seconds.
// Denominator: total productive hours converted to seconds.
//
// This is explicitly an occupancy proxy because
// Productive_Hours has not been confirmed to represent
// conventional ready/available time, including idle time.

Occupancy Proxy =
DIVIDE(
    SUM(Agent_Daily[Handle_Time_Seconds]),
    SUM(Agent_Daily[Productive_Hours]) * 3600,
    0
)
```

**Format:** Percentage, 2 decimal places.

**Validated result:** 77.09%.

**Qualification:** `Agent_Daily[Handle_Time_Seconds]` is used consistently at agent-day grain. It does not reconcile with `Call_Detail[Handle_Seconds]`; the discrepancy is documented rather than concealed.

## 3.7 Worked Agent Days

**Purpose:** Counts agent-day records representing days on which agents were scheduled and actually logged in.

**Source:** `Agent_Daily`

```dax
// Counts scheduled agent-days with actual login activity.
// Absence and non-worked days are excluded.

Worked Agent Days =
CALCULATE(
    COUNTROWS(Agent_Daily),
    Agent_Daily[Scheduled_Hours] > 0,
    Agent_Daily[Login_Hours] > 0,
    Agent_Daily[Absent_Flag] = 0
)
```

**Format:** Whole number.

## 3.8 Contacts per Worked Agent-Day

**Purpose:** Measures average handled-contact output per worked agent-day.

**Formula:** Total handled contacts / Worked agent-days.

```dax
// Measures daily agent output across the selected
// reporting period.

Contacts per Worked Agent-Day =
DIVIDE(
    [Contacts Handled],
    [Worked Agent Days],
    0
)
```

**Format:** Decimal number, 2 decimal places.

**Validated result:** 50.6 contacts per worked agent-day.

## 3.9 Contacts per Scheduled Hour

**Purpose:** Measures handled-contact output relative to scheduled working hours.

**Source:** `Agent_Daily`

```dax
// Measures contact output against total scheduled hours.
// This complements the worked-agent-day productivity rate.

Contacts per Scheduled Hour =
DIVIDE(
    [Contacts Handled],
    SUM(Agent_Daily[Scheduled_Hours]),
    0
)
```

**Format:** Decimal number, 2 decimal places.

**Validated result:** 5.90 contacts per scheduled hour.

**Qualification:** Agent Productivity is represented using two complementary output measures because the original assessment definition was ambiguous.

---

# 4. Workforce Management

## 4.1 Total Scheduled Hours

**Purpose:** Calculates the total hours agents were scheduled to work.

**Source:** `Agent_Daily`

```dax
// Aggregates scheduled working hours across agent-day records.

Total Scheduled Hours =
SUM(
    Agent_Daily[Scheduled_Hours]
)
```

**Format:** Decimal number, 2 decimal places.

**Validated result:** 26,901 hours.

## 4.2 Total Actual Hours

**Purpose:** Calculates the total hours agents actually logged into the system.

**Source:** `Agent_Daily`

```dax
// Login_Hours represents actual logged-in hours
// for the scheduled agent-day records.

Total Actual Hours =
SUM(
    Agent_Daily[Login_Hours]
)
```

**Format:** Decimal number, 2 decimal places.

**Validated result:** 22,311 hours.

## 4.3 Actual Hours Variance

**Purpose:** Measures the difference between actual logged-in hours and scheduled hours.

**Formula:** Actual hours - Scheduled hours.

```dax
// Negative values indicate an actual-hours shortfall.
// Positive values indicate hours exceeding the schedule.

Actual Hours Variance =
[Total Actual Hours] - [Total Scheduled Hours]
```

**Format:** Decimal number, 2 decimal places.

**Validated result:** -4,590 hours.

## 4.4 Scheduled Hours Attainment %

**Purpose:** Measures the proportion of scheduled hours actually logged by agents.

**Formula:** Actual hours / Scheduled hours.

```dax
// Calculates the ratio of aggregate actual hours
// to aggregate scheduled hours.

Scheduled Hours Attainment % =
DIVIDE(
    [Total Actual Hours],
    [Total Scheduled Hours],
    0
)
```

**Format:** Percentage, 2 decimal places.

**Validated result:** 82.94%.

**Qualification:** Schedule attainment is different from schedule adherence. Attainment compares total hours; adherence measures compliance with scheduled activities.

## 4.5 Average Schedule Adherence %

**Purpose:** Measures how closely agents' actual activities aligned with their scheduled activities on worked days.

**Source:** `Agent_Daily`

```dax
// Calculates the arithmetic mean of valid daily
// adherence percentages.
//
// Excludes:
// - Agent-days without scheduled hours.
// - Agent-days without login activity.
// - Recorded absence days.
// - Blank adherence values.
//
// Absence is measured separately under absenteeism.

Average Schedule Adherence % =
CALCULATE(
    AVERAGE(Agent_Daily[Adherence_Pct]),
    Agent_Daily[Absent_Flag] = 0,
    Agent_Daily[Scheduled_Hours] > 0,
    Agent_Daily[Login_Hours] > 0,
    NOT ISBLANK(Agent_Daily[Adherence_Pct])
)
```

**Format:** Percentage, 2 decimal places.

**Validated result:** 90.54%.

**Qualification:** This is the arithmetic mean of valid worked-day adherence values, not an hours-weighted adherence calculation.

## 4.6 Scheduled Agent-Days

**Purpose:** Counts agent-day records on which agents were scheduled to work.

**Source:** `Agent_Daily`

```dax
// Counts scheduled agent-days.
// Days with zero scheduled hours are excluded.

Scheduled Agent Days =
CALCULATE(
    COUNTROWS(Agent_Daily),
    Agent_Daily[Scheduled_Hours] > 0
)
```

**Format:** Whole number.

## 4.7 Absent Agent-Days

**Purpose:** Counts scheduled agent-days on which agents were recorded as absent.

**Source:** `Agent_Daily`

```dax
// Counts only records marked absent among
// agent-days with scheduled working hours.

Absent Agent Days =
CALCULATE(
    COUNTROWS(Agent_Daily),
    Agent_Daily[Absent_Flag] = 1,
    Agent_Daily[Scheduled_Hours] > 0
)
```

**Format:** Whole number.

## 4.8 Absenteeism Rate %

**Purpose:** Measures the proportion of scheduled agent-days recorded as absent.

**Formula:** Absent agent-days / Scheduled agent-days.

```dax
// Excludes days when agents were not scheduled.
// This is an agent-day rate, not an hours-based rate.

Absenteeism Rate % =
DIVIDE(
    [Absent Agent Days],
    [Scheduled Agent Days],
    0
)
```

**Format:** Percentage, 2 decimal places.

**Validated result:** 5.40%.

## 4.9 Required Staffing

**Purpose:** Calculates the aggregate staffing requirement across all recorded intervals.

**Source:** `Interval_Staffing`

```dax
// Aggregates the estimated staffing requirement
// across the selected intervals.

Required Staffing =
SUM(
    Interval_Staffing[Required_Staff]
)
```

**Format:** Whole number.

**Validated result:** 28,033.

## 4.10 Scheduled Staffing

**Purpose:** Calculates the aggregate number of agents scheduled across recorded intervals.

**Source:** `Interval_Staffing`

```dax
// Aggregates planned staffing across intervals.

Scheduled Staffing =
SUM(
    Interval_Staffing[Scheduled_Staff]
)
```

**Format:** Whole number.

**Validated result:** 27,986.

## 4.11 Scheduled Staffing Coverage %

**Purpose:** Measures the extent to which planned staffing covers the estimated staffing requirement.

**Formula:** Scheduled staffing / Required staffing.

```dax
// Compares planned staffing with the estimated
// staffing requirement across the reporting period.

Scheduled Staffing Coverage % =
DIVIDE(
    [Scheduled Staffing],
    [Required Staffing],
    0
)
```

**Format:** Percentage, 2 decimal places.

**Validated result:** Approximately 99.8%.

## 4.12 Actual Staffing

**Purpose:** Calculates the aggregate number of agents recorded as actually staffed across intervals.

**Source:** `Interval_Staffing`

```dax
// Aggregates actual staffing recorded in each interval.
// Recorded zero values are retained.

Actual Staffing =
SUM(
    Interval_Staffing[Actual_Staff]
)
```

**Format:** Whole number.

## 4.13 Actual Staffing Coverage %

**Purpose:** Measures whether actual staffing met the estimated staffing requirement.

**Formula:** Actual staffing / Required staffing.

```dax
// Measures actual staffing coverage against the
// estimated staffing requirement.

Actual Staffing Coverage % =
DIVIDE(
    [Actual Staffing],
    [Required Staffing],
    0
)
```

**Format:** Percentage, 2 decimal places.

**Validated result:** 75.25%.

**Qualification:** The dataset contains 5,457 intervals with zero recorded Actual_Staff despite some answered contacts. The aggregate coverage figure must therefore be interpreted alongside this data-quality issue.

## 4.14 Scheduled Staffing Variance

**Purpose:** Measures the difference between scheduled staffing and required staffing.

**Formula:** Scheduled staffing - Required staffing.

```dax
// Positive: scheduled staffing surplus.
// Zero: scheduled requirement met.
// Negative: scheduled staffing shortfall.

Scheduled Staffing Variance =
[Scheduled Staffing] - [Required Staffing]
```

**Format:** Whole number.

**Validated result:** -47 staffing units across intervals.

## 4.15 Staffing Variance

**Purpose:** Measures the operational difference between actual staffing and required staffing.

**Formula:** Actual staffing - Required staffing.

```dax
// Positive: actual staffing surplus.
// Zero: staffing requirement met.
// Negative: actual staffing shortage.
//
// The result represents aggregate agent-interval
// differences, not unique individual agents.

Staffing Variance =
[Actual Staffing] - [Required Staffing]
```

**Format:** Whole number.

**Validated result:** -6,938 agent-intervals.

## 4.16 Forecast Accuracy %

**Purpose:** Measures forecast accuracy using interval-level absolute errors relative to total actual offered contacts.

**Source:** `Interval_Staffing`

```dax
// Actual demand is represented by Offered_Contacts.
// Forecast errors are calculated separately for each
// interval before being aggregated.
//
// This avoids allowing overforecasting in one interval
// to cancel underforecasting in another.

Forecast Accuracy % =
VAR ActualContacts =
    SUM(Interval_Staffing[Offered_Contacts])

VAR AbsoluteError =
    SUMX(
        Interval_Staffing,
        ABS(
            Interval_Staffing[Offered_Contacts]
                - Interval_Staffing[Forecast_Contacts]
        )
    )

RETURN
    IF(
        ActualContacts > 0,
        1 - DIVIDE(
            AbsoluteError,
            ActualContacts
        ),
        BLANK()
    )
```

**Format:** Percentage, 2 decimal places.

**Validated result:** 90.1%.

**Qualification:** This is an interval-level absolute-error accuracy measure. It is not the same as calculating accuracy from the difference between aggregate forecast and actual volumes.

## 4.17 Forecast Error

**Purpose:** Measures the net difference between forecasted and actual offered contacts.

**Formula:** Forecast contacts - Offered contacts.

```dax
// Positive values indicate overforecasting.
// Negative values indicate underforecasting.

Forecast Error =
SUM(Interval_Staffing[Forecast_Contacts])
    - SUM(Interval_Staffing[Offered_Contacts])
```

**Format:** Whole number.

## 4.18 Forecast Bias %

**Purpose:** Measures the direction and relative magnitude of aggregate forecasting bias.

**Formula:** Forecast error / Actual offered contacts.

```dax
// Positive values indicate overforecasting.
// Negative values indicate underforecasting.
//
// Uses aggregate forecast error rather than
// interval-level absolute errors.

Forecast Bias % =
DIVIDE(
    [Forecast Error],
    SUM(Interval_Staffing[Offered_Contacts]),
    0
)
```

**Format:** Percentage, 2 decimal places.

**Validated result:** -3.4%.

**Interpretation:** The aggregate forecast was approximately 3.4% below actual offered contact volume.

---

# 5. KPI Summary and Formatting

| KPI | Primary measure | Format |
|---|---|---|
| Service Level | `Service Level %` | Percentage |
| Average Speed of Answer | `Average Speed of Answer (ASA)` | Seconds |
| Abandonment Rate | `Abandonment Rate %` | Percentage |
| Customer Satisfaction | `Average CSAT` | Score / 5 |
| Repeat Contact Rate | `Repeat Contact Rate %` | Percentage |
| Average Handle Time | `Average Handle Time` | Seconds |
| Contacts Handled | `Contacts Handled` | Whole number |
| Contacts per Productive Hour | `Contacts per Productive Hour` | Contacts/hour |
| Occupancy Proxy | `Occupancy Proxy` | Percentage |
| Agent Productivity | `Contacts per Worked Agent-Day`; `Contacts per Scheduled Hour` | Contacts/day; contacts/hour |
| Scheduled vs Actual Hours | `Total Scheduled Hours`; `Total Actual Hours`; `Scheduled Hours Attainment %` | Hours; percentage |
| Schedule Adherence | `Average Schedule Adherence %` | Percentage |
| Absenteeism | `Absenteeism Rate %` | Percentage |
| Staffing Requirement vs Scheduled | `Scheduled Staffing Coverage %`; `Actual Staffing Coverage %` | Percentage |
| Staffing Variance | `Staffing Variance` | Agent-intervals |
| Forecast Accuracy | `Forecast Accuracy %` | Percentage |

---

# 6. Important Data and Interpretation Notes

1. **Different source grains:** Call_Detail, Agent_Daily and Interval_Staffing represent different operational grains. Their totals should not be assumed to reconcile.

2. **Contacts Handled versus Answered Interactions:** The official Contacts Handled KPI uses Agent_Daily[Handled_Contacts]. The Call_Detail answered-interaction count remains a separate supporting measure for AHT.

3. **Occupancy Proxy:** Productive_Hours has not been established as conventional available/ready time. The measure must retain the proxy label.

4. **Schedule Adherence:** The calculation uses valid worked days. Absenteeism is evaluated independently.

5. **Absenteeism:** This is based on scheduled agent-days, not scheduled hours.

6. **Staffing Coverage:** Scheduled and actual staffing coverage are reported separately. Aggregate coverage does not establish that every interval was adequately staffed.

7. **Staffing Variance:** The operational difference between actual and required staffing is not statistical variance in the mathematical sense.

8. **Forecast Accuracy:** Interval-level absolute errors are used to prevent overforecasting and underforecasting from cancelling each other out.

9. **Repeat Contact Rate:** Only records with a valid repeat-contact flag are included in the eligible denominator.

10. **Filter context:** The measures are designed to retain applicable report filters. Visuals should use the appropriate dimension tables and active model relationships.

---

*End of DAX Measures Documentation*

*Project: Contact Centre Workforce Management & Business Intelligence Analysis*  
*Reporting period: November 2026*
