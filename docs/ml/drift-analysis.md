
# Data Drift Analysis

## 1. Overview

This phase evaluates changes in the data distributions across the chronological datasets used to develop the late delivery prediction model.

Two types of drift are investigated:

- **Feature Drift:** changes in the distributions of input features.
- **Target Drift:** changes in the distribution of the target variable (`is_late_delivery`).

The objective is to identify temporal distribution changes that could affect the model's reliability in a production environment.

## 2. Dataset Partitions

The analysis uses three mutually exclusive chronological partitions:

| Dataset | Number of records | Late deliveries | Late rate |
|---|---:|---:|---:|
| Internal Train | 61,731 | 5,554 | 9.00% |
| Validation | 15,433 | 1,251 | 8.11% |
| Test | 19,292 | 1,021 | 5.29% |
| **Total** | **96,456** | **7,826** | **8.11%** |

The datasets represent different periods, allowing temporal distribution changes to be investigated.

## 3. Feature Drift Analysis

### 3.1 Methodology

Feature drift is measured using the **Population Stability Index (PSI)**.

PSI compares the distribution of a feature between a reference dataset and a comparison dataset.

The following thresholds are used as practical heuristics:

| PSI | Interpretation |
|---|---|
| PSI < 0.10 | Low drift |
| 0.10 ≤ PSI < 0.25 | Moderate drift |
| PSI ≥ 0.25 | High drift |

These thresholds are indicative and are not universal statistical rules.

For numerical features, quantile-based bins are constructed using the reference dataset.

For categorical features, the analysis considers the union of categories and applies additive smoothing to avoid zero-frequency issues.

### 3.2 Results

Three comparisons were performed:

- Internal Train vs Validation
- Internal Train vs Test
- Validation vs Test

#### Internal Train vs Test

| Feature | PSI | Drift Level |
|---|---:|---|
| purchase_month | 7.6150 | High |
| estimated_delivery_days | 0.4289 | High |
| total_freight | 0.3018 | High |

Other features showed low drift.

#### Internal Train vs Validation

| Feature | PSI | Drift Level |
|---|---:|---|
| purchase_month | 7.9640 | High |
| total_freight | 0.2672 | High |
| estimated_delivery_days | 0.1099 | Moderate |

Other features showed low drift.

#### Validation vs Test

| Feature | PSI | Drift Level |
|---|---:|---|
| purchase_month | 15.4808 | High |
| estimated_delivery_days | 0.1935 | Moderate |

Other features showed low drift.

### 3.3 Interpretation

The analysis identifies three features with notable temporal distribution changes:

- **purchase_month:** very high PSI values indicate substantial changes in the monthly distribution. This is consistent with the chronological nature of the dataset partitions.
- **estimated_delivery_days:** changes in estimated delivery durations may influence the model's predictions.
- **total_freight:** variations in freight costs suggest changes in shipping characteristics across periods.

Most other features remain relatively stable according to the selected PSI thresholds.

## 4. Target Drift Analysis

### 4.1 Methodology

Target drift is evaluated by comparing the distribution of the target variable:

`is_late_delivery`

The analysis measures the proportion of late and on-time deliveries in each partition.

### 4.2 Results

| Dataset | On-time rate | Late rate |
|---|---:|---:|
| Internal Train | 91.00% | 9.00% |
| Validation | 91.89% | 8.11% |
| Test | 94.71% | 5.29% |

Late delivery rate differences:

| Comparison | Change in late rate |
|---|---:|
| Internal Train vs Validation | -0.89 percentage points |
| Internal Train vs Test | -3.70 percentage points |
| Validation vs Test | -2.81 percentage points |

### 4.3 Interpretation

The proportion of late deliveries decreases over the chronological partitions.

The late delivery rate falls from 9.00% in Internal Train to 5.29% in Test, representing a decrease of 3.70 percentage points.

This indicates a change in target distribution, also known as prior probability shift.

It may affect model calibration and the precision-recall trade-off, particularly because late deliveries are already a minority class.

## 5. Key Findings

The drift analysis highlights the following observations:

1. Significant temporal feature drift is observed in `purchase_month`.
2. `estimated_delivery_days` and `total_freight` also exhibit distribution changes.
3. The late delivery rate decreases across chronological partitions.
4. Most remaining features show relatively stable distributions.

These findings highlight the importance of monitoring both input data and target distributions over time.

## 6. Limitations

- PSI measures changes in feature distributions; it does not directly measure model performance degradation.
- Target distribution changes do not, by themselves, prove concept drift.
- Concept drift requires investigating changes in the relationship between input features and the target.
- The analysis is based on historical data and does not represent a live production monitoring system.
- The selected PSI thresholds are practical heuristics and should be interpreted in context.

## 7. Conclusion

The drift analysis reveals meaningful temporal changes in both input features and the target distribution.

These observations motivate the implementation of a model monitoring strategy that tracks data quality, feature distributions, prediction behavior, and model performance over time.

This phase provides a foundation for the next stage: **Model Monitoring and Performance Tracking**.
