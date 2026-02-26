# Taiwanese Credit Card Default Prediction

## Overview
Whether a client defaults or not is a critical question when trying to maximize a bank's profit while keeping the trust of account holders. In this mini-project, I identify factors associated with default risk, estimate an appropriate econometric model, and evaluate its predictive performance. I estimated a Logistic Regression model to evaluate predictive performance and determine the marginal effects of various demographic and behavioral variables.

## Dataset
I work with a dataset of customers' default payments in Taiwan. It contains 30,000 observations and 24 variables, including the target binary variable (Default in October). You can find the dataset here: https://archive.ics.uci.edu/dataset/350/default+of+credit+card+clients.

### Notes on Dataset Inconsistencies
During the exploratory data analysis and cleaning phases, I identified several inconsistencies originating from the raw data source. I applied specific logical rules to handle these before modeling:

1. **Undefined Repayment Statuses:** The original assignment defined repayment status in the range of `[-1, 9]`, but the dataset contained values ranging from `[-2, 8]`, with `-2` being completely undefined. I opted to reassign all `-2` values to `-1`. Simply adding `1` to all values was rejected, as it would have catastrophically shifted the mean of all months to `1`.
2. **Contradictory Payment Records:** I found logical mismatches between repayment statuses and actual paid amounts. For example, client ID 1's record stated that a July bill of 689 TWD was "paid duly," yet the `PAY_AMT` in July was recorded as 0. While shifting the `PAY_AMT` by one month helps align some of the data, it results in the omission of an entire variable and still does not perfectly resolve all discrepancies.
3. **Target Variable Interpretation:** I confirmed that the target variable strictly refers to the month of October. Therefore, if a client had late payments in September (`PAY_X > 0`) but has a default payment value of `0`, it is interpreted as the client successfully paying everything they owed by October.

## Methodology
* **Model:** Since the dependent variable is binary, I chose the logit model over the probit model due to the interpretability of its results.
* **Variable Transformation:** * Regrouped the `PAY` variable such that values less than or equal to zero are considered 'good', values equal to one are considered 'late', and two and more are 'defaulted'.
  * Binned non-linear continuous variables, such as `BILL_AMT`, into deciles alongside an aggregate variable of `PAY_AMT`.
  * Converted demographic data like `EDUCATION`, `MARRIAGE`, and `SEX` into dummy variables.

## Key Findings
* **Behavior Over Demographics:** Looking at payment history variables, the strongest predictors of default are past repayment behaviors. The variable 'defaulted' has the largest positive impact, increasing the probability of default by approximately 24.6 percentage points.
* **Credit Limits:** Borrowers with higher credit limits are generally viewed as more creditworthy by lenders and are less likely to default.
* **Model Performance:** The econometric analysis successfully identified the key determinants of credit default, achieving a robust predictive performance with an AUC of 0.77. The accuracy of the model is 81.6%. Although the model demonstrates high specificity, its sensitivity is relatively low at the standard 50% threshold.

## Conclusion & Business Recommendation
Since the transition from 'late' to 'defaulted' introduces a massive jump in risk, the bank should automate interventions, like SMS reminders immediately after the first missed payment. Waiting for a client to reach two and more months delay is often too late to recover the debt.

> **Note:** This README was drafted with AI assistance based on the project's final econometric report.