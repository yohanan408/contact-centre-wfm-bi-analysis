# Contact Centre Workforce Management & Business Intelligence Analysis

An end-to-end business intelligence and workforce management analysis of contact centre operations, focusing on operational data quality, service performance, workforce capacity, agent productivity and operational decision-making.

The project demonstrates the application of Python, statistical analysis, SQL-style data modelling concepts and Microsoft Power BI to investigate operational datasets, validate performance indicators and translate findings into actionable business recommendations.

---

## Table of Contents

- [Project Overview](#project-overview)
- [Business Objectives](#business-objectives)
- [Dataset Overview](#dataset-overview)
- [Tools and Technologies](#tools-and-technologies)
- [Project Methodology](#project-methodology)
- [Key Analytical Areas](#key-analytical-areas)
- [Key Performance Indicators](#key-performance-indicators)
- [Key Findings](#key-findings)
- [Power BI Dashboard](#power-bi-dashboard)
- [Repository Structure](#repository-structure)
- [Installation and Usage](#installation-and-usage)
- [Documentation](#documentation)
- [Limitations and Assumptions](#limitations-and-assumptions)

---

## Project Overview

Workforce management (WFM) is essential to maintaining service quality, operational efficiency and appropriate staffing levels in contact centres.

This project investigates a contact centre operational dataset containing call-level, agent-level and interval-level information across multiple sites, queues and communication channels.

The analysis focuses on identifying data quality issues, evaluating service performance, examining workforce availability and assessing the relationship between staffing conditions and operational outcomes.

Python was used for data auditing, statistical analysis and independent KPI validation, while Microsoft Power BI was used to develop an interactive dashboard for operational performance monitoring.

The project follows a structured analytical workflow:

**Data Auditing → Data Validation → KPI Analysis → Statistical Investigation → Dashboard Development → Business Recommendations**

## Business Objectives

The primary objectives were to:

1. **Assess data quality:** Identify missing values, inconsistencies, duplicate records and discrepancies across operational datasets.
2. **Evaluate service performance:** Measure service level, average speed of answer, abandonment, average handling time and customer satisfaction.
3. **Analyse workforce performance:** Examine agent productivity, schedule adherence, absenteeism and occupancy.
4. **Investigate staffing adequacy:** Compare required, scheduled and actual staffing levels across operational intervals.
5. **Examine operational relationships:** Investigate whether absenteeism, schedule adherence and staffing coverage are associated with service performance.
6. **Support decision-making:** Translate analytical findings into recommendations for workforce planning and operational management.

## Dataset Overview

The project uses a multi-table Excel workbook containing operational data from a contact centre environment.

The main datasets include:

| Dataset | Description | Analytical Purpose |
|---|---|---|
| `Call_Detail` | Individual contact records, including queue, channel, waiting time, handling time and customer feedback. | Service performance and customer experience |
| `Agent_Daily` | Daily agent-level workforce and productivity records. | Agent productivity, attendance and adherence |
| `Interval_Staffing` | Interval-level contact volumes, forecasts and staffing requirements. | Workforce capacity and staffing coverage |
| `Agent_Roster` | Agent information, including assigned site and primary queue. | Agent allocation and roster reconciliation |
| `Queue_Targets` | Queue and channel-specific performance thresholds. | KPI target validation |

The raw Excel workbook is excluded from version control.

See [`data/README.md`](data/README.md) for additional information about the data directory.

## Tools and Technologies

| Technology | Application |
|---|---|
| Python | Data quality auditing and statistical analysis |
| Pandas | Data manipulation, aggregation and validation |
| NumPy | Numerical operations |
| SciPy | Statistical testing and correlation analysis |
| Matplotlib | Analytical visualisations |
| Microsoft Power BI | Interactive dashboard development |
| DAX | KPI calculations and dashboard measures |
| Excel | Source data and initial inspection |
| Git and GitHub | Version control and project documentation |

## Project Methodology

### 1. Data Quality Auditing

The operational datasets were examined for:

- Missing and incomplete records.
- Duplicate identifiers and timestamps.
- Inconsistent agent assignments.
- Conflicting operational figures across source tables.
- Implausible workforce and productivity values.
- Differences in reporting granularity.

The objective was to establish the reliability and limitations of the available data before interpreting performance indicators.

### 2. KPI Definition and Validation

Operational KPIs were defined using documented business logic and independently recalculated using Python.

This provided an additional validation layer for the dashboard calculations and helped identify inconsistencies arising from differences in source tables and metric definitions.

### 3. Statistical Investigation

Statistical methods were applied to investigate relationships between workforce conditions and service performance.

The analysis included:

- Pearson correlation.
- Spearman rank correlation.
- Mann–Whitney U testing.
- Confidence intervals for correlation estimates.
- Comparative analysis of operational groups.

### 4. Dashboard Development

Microsoft Power BI was used to consolidate the analytical findings into an interactive reporting environment.

The dashboard was designed to communicate service performance, workforce efficiency, staffing adequacy and operational exceptions.

### 5. Business Recommendations

The final stage translated the analytical findings into recommendations addressing data governance, workforce planning, service-level performance and operational monitoring.

## Key Analytical Areas

### A. Data Quality and Reconciliation

Investigated discrepancies between call records, agent rosters and workforce datasets.

The analysis examined whether agents recorded against particular sites and queues were consistent with their roster assignments.

It also investigated missing agent identifiers and the relationship between missing identifiers and abandoned contacts.

Implementation: [`analysis/agent_id_mismatch.py`](analysis/agent_id_mismatch.py)

### B. Workforce Absenteeism and Service Performance

Investigated the relationship between agent absenteeism, schedule adherence, staffing coverage and service performance.

The analysis aggregated observations at the date × site × queue level, producing 360 operational observations.

Pearson and Spearman correlations were calculated to examine linear and monotonic relationships. A Mann–Whitney U test was also used to compare service-level outcomes between observations with and without recorded absenteeism.

Implementation: [`analysis/absence_service_correlation.py`](analysis/absence_service_correlation.py)

### C. Independent KPI Validation

Developed a Python script to independently recompute operational KPIs from the source tables.

Because the operational datasets do not fully reconcile, metrics were calculated using their respective source tables rather than forcing inconsistent records into a single calculation.

Implementation: [`analysis/kpi_checks.py`](analysis/kpi_checks.py)

## Key Performance Indicators

The analysis covered the following operational indicators:

| KPI | Definition |
|---|---|
| Service Level (SL) | Percentage of offered contacts answered within the applicable service threshold. |
| Average Speed of Answer (ASA) | Average waiting time for answered contacts. |
| Abandonment Rate | Percentage of offered contacts abandoned before being answered. |
| Average Handle Time (AHT) | Average handling time for answered contacts, including talk, hold and after-call work. |
| Customer Satisfaction (CSAT) | Average customer satisfaction score. |
| Repeat Contact Rate | Percentage of contacts associated with a repeat contact within seven days. |
| Transfer Rate | Percentage of answered contacts transferred. |
| Schedule Adherence | Degree to which agents follow their scheduled activities. |
| Absenteeism Rate | Proportion of scheduled agent-days recorded as absent. |
| Contacts per Productive Hour | Number of contacts handled per productive agent hour. |
| Occupancy Proxy | Handling time relative to productive hours. |
| Forecast Accuracy | Measure of how closely forecast contact volumes match actual offered contacts. |
| Staffing Variance | Difference between actual and required staffing levels. |

Detailed KPI definitions and calculation logic are available in [`docs/02_kpi_definitions.pdf`](docs/02_kpi_definitions.pdf).

## Key Findings

The analysis identified several important operational and data quality concerns:

- **Service performance:** The calculated service level was substantially below the stated operational target, indicating a need to investigate service delivery and staffing constraints.
- **Staffing coverage:** Interval-level staffing records revealed substantial gaps between required and actual staffing levels.
- **Agent allocation:** Call-level site and queue assignments showed considerable discrepancies when compared with the agent roster.
- **Data reliability:** The operational tables contained inconsistencies in record volumes and reporting figures, requiring careful source selection for KPI calculations.
- **Workforce monitoring:** Attendance, adherence and productivity indicators provided additional dimensions for investigating operational efficiency.
- **Forecasting:** Forecast accuracy and bias were examined to assess the alignment between forecast and actual contact volumes.

The findings highlight the importance of data governance, consistent operational reporting and reliable workforce information when making contact centre management decisions.

See [`docs/04_insights_and_recommendations.pdf`](docs/04_insights_and_recommendations.pdf) for the detailed findings and recommendations.

## Power BI Dashboard

The Power BI dashboard presents the key operational indicators and analytical findings in a visual reporting environment.

It supports the examination of:

- Service performance and customer experience.
- Workforce productivity and adherence.
- Absenteeism and staffing coverage.
- Contact centre operational performance.
- Areas requiring management attention.

Dashboard screenshots and supporting DAX documentation are available in the [`dashboard/`](dashboard/) directory.

## Repository Structure

```text
contact-centre-wfm-bi-analysis/
│
├── README.md
├── LICENSE
├── requirements.txt
├── .gitignore
│
├── analysis/
│   ├── absence_service_correlation.py
│   ├── agent_id_mismatch.py
│   └── kpi_checks.py
│
├── dashboard/
│   ├── screenshots/
│   └── dax_measures.md
│
├── data/
│   └── README.md
│
├── docs/
│   ├── 01_data_quality_report.pdf
│   ├── 02_kpi_definitions.pdf
│   └── 04_insights_and_recommendations.pdf
│
└── presentation/
    └── findings_deck.pdf
```

## Installation and Usage

### Prerequisites

- Python 3.9 or later.
- pip package manager.
- The source Excel workbook used for the analysis.

### 1. Clone the repository

```bash
git clone https://github.com/yohanan408/contact-centre-wfm-bi-analysis.git

cd contact-centre-wfm-bi-analysis
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Provide the source dataset

Place the Excel workbook in the project root directory.

The expected default filename is:

```text
Call_Centre_WFM_BI_Assessment_Dataset.xlsx
```

Alternatively, provide a custom workbook path using the `--data` argument.

### 4. Run KPI validation

```bash
python analysis/kpi_checks.py
```

To specify a different workbook:

```bash
python analysis/kpi_checks.py --data path/to/workbook.xlsx
```

### 5. Run the absenteeism and service performance analysis

```bash
python analysis/absence_service_correlation.py --no-show
```

### 6. Run agent ID reconciliation

```bash
python analysis/agent_id_mismatch.py --no-show
```

Generated analytical charts are saved in:

```text
analysis/output/
```

## Documentation

The repository includes supporting documentation:

| Document | Description |
|---|---|
| [Data Quality Report](docs/01_data_quality_report.pdf) | Data quality observations, inconsistencies and validation findings. |
| [KPI Definitions](docs/02_kpi_definitions.pdf) | KPI definitions, calculation logic and source considerations. |
| [Insights and Recommendations](docs/04_insights_and_recommendations.pdf) | Analytical findings and operational recommendations. |
| [Findings Presentation](presentation/findings_deck.pdf) | Presentation of the project findings. |
| [DAX Measures](dashboard/dax_measures.md) | Supporting Power BI calculation documentation. |

## Limitations and Assumptions

The analysis is subject to several data and methodological limitations:

1. **Source reconciliation:** The operational datasets contain inconsistencies in record counts and reported figures. Consequently, individual KPIs are calculated using their designated source tables.
2. **Data completeness:** Missing values and inconsistent agent assignments limit the reliability of certain workforce and service-level comparisons.
3. **Observational analysis:** Correlations between workforce indicators and service performance do not establish causation.
4. **Aggregation:** Statistical analysis is performed at an aggregated operational level, which may conceal variation within individual agents, queues or intervals.
5. **Staffing interpretation:** Staffing coverage calculations depend on the accuracy and completeness of the recorded required and actual staffing figures.

These limitations were considered when interpreting the results and formulating recommendations.

---

## Project Deliverables

- Python-based data quality and analytical scripts.
- Independent KPI validation.
- Statistical investigation of workforce and service performance.
- Power BI operational dashboard.
- KPI definitions and data quality documentation.
- Analytical findings and business recommendations.

---

*This project demonstrates the application of statistical reasoning, data analysis and business intelligence techniques to a practical contact centre workforce management scenario.*
