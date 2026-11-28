# US-06 product cohort comparison refactoring evidence

## Refactoring Commit

`8fc0814` — refactor(us06): extract reusable cohort and percentage helpers

## Problem Identified

The initial implementation of the product cohort comparison contained repeated logic for selecting product cohorts, identifying associated reactions and calculating reaction percentages.

This duplication increased the risk of inconsistent analytical behaviour between the two cohorts and made future maintenance more difficult.

## Refactoring Techniques

### Extract Method

Extracted repeated cohort selection and reaction counting logic into the reusable `_get_cohort_reactions()` helper.

The helper reuses the shared `select_report_cohort()` and `rank_reactions()` functions.

### Eliminate Duplicate Code

Extracted percentage calculation into the `_calculate_percentage()` helper.

Both cohorts now use the same percentage calculation logic while retaining their independent denominators.

The helper also centralizes empty-cohort handling by returning unavailable percentages when the denominator is zero.

## Before and After

| Aspect | Before Refactoring | After Refactoring |
|---|---|---|
| Cohort selection | Repeated for both products | Shared helper function |
| Reaction counting | Repeated processing | Reusable cohort reaction helper |
| Percentage calculation | Separate calculations | Centralized percentage helper |
| Empty-cohort handling | Repeated conditional logic | Centralized handling |
| Maintainability | Greater duplication | Reduced duplication |
| Public function interface | Existing comparison interface | Unchanged |

## Validation Results

| Test Suite | Before Refactoring | After Refactoring |
|---|---:|---:|
| Product comparison tests | 14/14 | 14/14 |
| Full regression suite | 67/67 | 67/67 |

The refactoring preserved the existing analytical behaviour, public function interface and output contract.

## Benefits

- Reduced code duplication.
- Improved readability and maintainability.
- Centralized analytical rules.
- Reduced the risk of inconsistent cohort calculations.
- Preserved existing functionality through regression testing.

The refactoring follows the Don't Repeat Yourself (DRY) principle and improves separation of responsibilities within the analytical module.