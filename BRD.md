# Nykaa | Customer retention brief
Independent educational simulation · Indian beauty retail · 2024–25

## Decision
The CRM lead needs a shortlist for a win-back pilot. Marketing needs to distinguish recent first purchases from established high spenders. Leadership needs sales concentration, inactivity and state comparisons before allocating budget.

## Measures and acceptance
Use one line per invoice and product. Recognize gross INR sales as quantity × unit price on valid positive lines with known buyers. Exclude returns and invalid records. Count orders by unique invoice and customers by ID. Mean spend divides sales by buyers. State is the simulated home market.

At 31 December 2025 score days since last purchase (lower is better), unique orders and total spend (higher is better) from 1 to 5. Assign exactly one segment per customer. Flag at least 90 days without a purchase as inactive. This rule is a proxy for churn, not a prediction. The observation window may miss earlier purchases.

Deliver three navigable pages, a scored list and recommendations. Accept when valid rows plus exclusions reconcile to raw rows, joining scores preserves sales, all six segments appear and the last month-end inactive count matches the snapshot. No campaign execution, causal claims or live customer data.
