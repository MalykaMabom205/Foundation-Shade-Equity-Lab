# Data dictionary and analysis boundaries

Sources: The Pudding, 2018 Beauty Brawl, 625 rows; 2021 The Naked Truth, 6,816 historical listing rows. Original source license and attribution are retained. The final research uses those two documented Pudding snapshots, not the initially proposed Kaggle customer-review data.

| Field/concept | Meaning |
|---|---|
| research_shade_id | Stable source-row identifier, not a retailer SKU. |
| hex_srgb | Normalized six-digit digital swatch. |
| L_star, a_star, b_star | CIELAB derived assuming sRGB and D65; not calibrated skin measurements. |
| core_named_foundation | Title-based unvalidated product scope. |
| distinct_line_colors | Unique color within each product-line unit; not a global count. |
| digital_L_bin | Digital lightness bands (<35; 35 to <50; 50 to <65; 65 to <80; ≥80). |
| lower_L40 | Digital L* below 40, exploratory threshold. |
| undertone_status / undertone_labels | Text-rule evidence: single, mixed, unresolved, or absent; canonical cool, warm, neutral, olive. Unknown is not neutral. |
| delta_e00, delta_e76, rgb_distance | Digital color distances; smaller is closer. |
| delta_L | Candidate L* minus reference L*; positive is lighter. |
| source_rows | Source shade records; repeated swatches retained for named retrieval. |
| n_total, n_applicable | All queries in subgroup vs policy-applicable queries. |
| candidate_rows, candidate_brands | Qualifying shade rows and distinct other brands before truncation. |
| any_share, five_share | Fractions of applicable queries with at least 1 and 5 qualifying brands. |
| paired_n / five_loss_pp | Same-query eligibility count and percentage-point decrease after label constraint. |
| conditional_p025 / conditional_p975 | Percentiles from 2,000 query-brand reweighting resamples, fixed candidate catalog; not population inference. |
| sparse_brand_support / small_n | Flags limited observed support. |

Coverage collapses repeated HEX within line; matcher evaluates named shade rows. Do not substitute 5,777 distinct within-line colors for the 5,832 query denominator. The snapshots have different sampling frames; no temporal trend claim. Thresholds are exploratory, not cosmetic standards.
