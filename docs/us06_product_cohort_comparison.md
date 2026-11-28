# US-06: Product Cohort Comparison

## 1. User Story

As a safety analyst, I want to compare reaction terms across two selected product cohorts so that I can see how reported patterns differ given the sizes of the two groups.

## 2. Objective

The objective is to provide a reusable analytical function that compares reported reaction patterns across two product cohorts while accounting for differences in cohort sizes and preventing duplicate report counting.

## 3. Acceptance Criteria

- Display the number of distinct reports in each product cohort and the number of reports mentioning each displayed reaction.
- Calculate reaction percentages using the distinct report count of the corresponding cohort as the denominator.
- Return unavailable percentages for empty cohorts.
- Apply a common date range and explicitly identify the applicable comparison filters.
- Verify different denominators, overlapping reports and empty cohorts using synthetic fixtures.
- Explain that product cohorts can overlap and percentages represent shares of submitted reports.

## 4. Data Requirements

The implementation uses three prepared datasets supplied by the shared data-loading module.

| Dataset | Required Columns | Purpose |
|---|---|---|
| Reports | REPORT_ID, DATINTRECEIVED | Identify eligible reports within the selected date range |
| Drugs | REPORT_ID, DRUGNAME | Identify reports associated with each selected product |
| Reactions | REPORT_ID, PT_NAME_ENG | Identify reported reaction terms within each cohort |

The shared REPORT_ID field connects the three datasets.

## 5. Analytical Methodology

### 5.1 Cohort Selection

Both product cohorts are selected using the same inclusive initial receipt date range.

The existing select_report_cohort() function is reused to identify eligible reports associated with each selected product.

### 5.2 Distinct Report Counting

Distinct REPORT_ID values determine the size of each product cohort.

Multiple drug or reaction records associated with the same report do not increase the cohort denominator.

The existing rank_reactions() function is reused to calculate the number of distinct reports mentioning each reaction term.

### 5.3 Reaction Percentage Calculation

For each product cohort:

Reaction percentage = (Distinct reports mentioning the reaction / Total distinct reports in the cohort) × 100

Each cohort uses its own denominator, enabling comparisons between groups of different sizes.

### 5.4 Overlapping Cohorts

A report may mention both selected products. Such reports are included in both relevant cohorts.

The overlap count is calculated using the intersection of the two sets of distinct report identifiers.

Combined distinct report counts must account for this overlap to avoid double-counting.

### 5.5 Empty Cohort Handling

When a product cohort contains no reports, its reaction counts are zero and its percentages are unavailable.

Unavailable percentages are represented as NaN in the analytical output and N/A in the formatted dashboard tables.

A reaction absent from a non-empty cohort has a valid percentage of 0%.

### 5.6 Reaction Alignment

An outer merge aligns reaction terms appearing in either product cohort.

Missing reaction counts are replaced with zero, while unavailable percentages for empty cohorts are preserved.

The analytical output includes all available reaction terms in alphabetical order.

## 6. Technical Implementation

| File | Responsibility |
|---|---|
| canada_vigilance/analytics/comparisons.py | Product cohort comparison analytics |
| canada_vigilance/cohorts.py | Shared cohort selection |
| canada_vigilance/analytics/rankings.py | Distinct reaction report counting |
| canada_vigilance/dashboard.py | Top-N comparison table preparation |
| app.py | Interactive comparison interface |
| tests/test_us06_comparisons.py | Analytical unit tests |
| tests/test_us06_dashboard.py | Dashboard preparation tests |

### 6.1 Function Interface

```python
from canada_vigilance.analytics.comparisons import compare_product_cohorts

result = compare_product_cohorts(
    reports=reports,
    drugs=drugs,
    reactions=reactions,
    start_date="2024-01-01",
    end_date="2025-12-31",
    product_a="PREDNISONE",
    product_b="METHOTREXATE",
)
```

### 6.2 Result Object

The function returns a ProductComparison object containing:

| Attribute | Description |
|---|---|
| product_a | First selected product |
| product_b | Second selected product |
| cohort_a_count | Distinct reports in Cohort A |
| cohort_b_count | Distinct reports in Cohort B |
| overlap_count | Distinct reports belonging to both cohorts |
| start_date | Common reporting window start |
| end_date | Common reporting window end |
| comparison | Reaction comparison DataFrame |

### 6.3 Comparison Output Contract

| Column | Data Type | Description |
|---|---|---|
| PT_NAME_ENG | String-like | Reported reaction term |
| cohort_a_count | Integer | Distinct reports mentioning the reaction in Cohort A |
| cohort_a_percentage | Float | Percentage of Cohort A reports mentioning the reaction |
| cohort_b_count | Integer | Distinct reports mentioning the reaction in Cohort B |
| cohort_b_percentage | Float | Percentage of Cohort B reports mentioning the reaction |

## 7. Dashboard Integration

The Product Cohort Comparison tab provides independent product selectors, a common date range, cohort summary metrics, reaction counts, percentages and access to the complete comparison table.

The comparison uses its own product selections independently of the overview product and reaction filters.

The Top-N display control prioritizes reaction terms using the sum of their two cohort report counts. This score determines display order and is not interpreted as a combined distinct report count.

Changing the number of displayed reaction terms does not change cohort denominators or calculated percentages.

## 8. Real-Data Validation

The implementation was evaluated using the prepared Canada Vigilance dataset covering January 1, 2024, to December 31, 2025.

### 8.1 Cohort Summary

| Metric | Result |
|---|---:|
| PREDNISONE distinct reports | 13,857 |
| METHOTREXATE distinct reports | 8,189 |
| Overlapping reports | 2,279 |
| Combined distinct reports | 19,767 |
| Available reaction terms | 4,538 |

### 8.2 Example Reaction Comparison

| Reaction | PREDNISONE Reports | PREDNISONE % | METHOTREXATE Reports | METHOTREXATE % |
|---|---:|---:|---:|---:|
| Off label use | 3,733 | 26.94% | 1,670 | 20.39% |
| Drug ineffective | 2,710 | 19.56% | 1,743 | 21.28% |
| Condition aggravated | 1,912 | 13.80% | 898 | 10.97% |
| Fatigue | 1,262 | 9.11% | 728 | 8.89% |
| Arthralgia | 1,196 | 8.63% | 854 | 10.43% |
| Pneumonia | 1,192 | 8.60% | 748 | 9.13% |

These results illustrate why raw report counts and cohort-specific percentages should be considered together.

## 9. Testing Summary

| Test Category | Passed |
|---|---:|
| Product cohort comparison tests | 14/14 |
| Dashboard preparation tests | 8/8 |
| Full project regression tests at US-06 integration | 75/75 |

The analytical tests cover distinct report counts, different denominators, overlapping cohorts, duplicate child records, empty cohorts, date boundaries, consistent output columns and input data preservation.

Detailed development and testing evidence is maintained separately in the repository's evidence directory.

## 10. Analytical Limitations

Canada Vigilance contains suspected adverse reaction reports rather than a complete population-level record of medication exposure and outcomes.

The comparison does not establish adverse reaction incidence, relative risk, medication safety rankings or causal relationships.

Product cohorts may overlap, and individual reports may mention multiple reactions. Consequently, reaction percentages within a cohort do not necessarily sum to 100%.

Differences in reporting patterns may also reflect reporting practices, product utilization, patient characteristics and other factors not controlled for in this descriptive analysis.