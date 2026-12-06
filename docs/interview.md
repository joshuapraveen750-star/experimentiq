# Résumé and interview preparation

## Résumé bullets

- Built a reproducible dbt, SQL and Python pipeline for a randomized email experiment covering 64,000 customers. Reconciled warehouse metrics to customer-level calculations and automated checks for outcomes, allocation and financial formulas.
- Quantified two-week purchase lift of 0.681 percentage points for the men's campaign and 0.311 points for the women's campaign against holdout. Applied multiple-comparison correction and reported uncertainty.
- Built an Excel contribution model with editable volume, margin and cost drivers, six rollout scenarios, break-even thresholds and a chart tied to the model.

## Technical interview answers

**How did you define success?** I used whether a customer made any purchase in the two weeks after assignment. I included every assigned customer, even if they never visited. Filtering to visits would condition on an outcome the treatment can change.

**Why two tests?** Each campaign was compared to the same no-email holdout. I used Fisher's exact test for each binary comparison and Bonferroni to control the two-test family. I used Newcombe intervals with a 97.5% nominal level per contrast. The shared holdout does not invalidate the Bonferroni correction.

**How did you assess randomization?** I checked the arm sizes against the source's 1:1:1 allocation. The chi-square diagnostic returned p = 0.904. This is one check. The published extract lacks IDs and randomization logs, so I could not verify deduplication or assignment mechanisms independently.

**How did you separate business impact from statistical significance?** Conversion lift answers whether purchase probability changed. I estimated the difference in mean revenue across all assigned customers, then multiplied by a scenario margin and subtracted variable and fixed email costs. The costs are assumptions. The two-week experiment cannot establish annual profit or future campaign performance.

**Would you roll this out?** I would prioritize the men's campaign for a follow-up randomized rollout because its estimated revenue lift is higher and its base scenario has a larger contribution. I did not test the two campaigns directly against one another. I would retain a holdout, track actual costs and add unsubscribe and longer-term revenue guardrails.
