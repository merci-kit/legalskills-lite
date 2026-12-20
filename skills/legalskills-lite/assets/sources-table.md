# Copy-ready source ledger + search-log skeleton (`sources.md`)

Replace the example rows with your own; keep all columns in both tables. Every source row needs `Type`, `Jurisdiction`, and `Pinpoint`. Every row is audited even when `Result` is not `verified`. `EPOCH = YYYY-MM-DD` must appear in the draft. Use a verified `http(s)://` source URL so `lite.py verify` can fetch it and confirm existence, relevance, and verbatim quotation.

| ID | Jurisdiction | Citation | Proposition | Type | Pinpoint | Source | Retrieved | In force at EPOCH | Quote / Excerpt | Weight | Status | Court | Ratio / Obiter | Subsequent Treatment | Citator Status | Result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A1 | <jurisdiction> | <citation> | <proposition> | legislation | <article/section> | https://<official-source> | <YYYY-MM-DD> | yes — <version/date detail> | "<operative wording>" | binding | in force | n/a | n/a | n/a | n/a | verified |

For `Type = case_law`, fill Court, Ratio / Obiter (`ratio` or `obiter`), Subsequent Treatment (must reference a search log ID such as `N1`), and Citator Status (`checked clear`, `negative treatment`, or `no public citator`). For other types, use `n/a` in those four fields.

| ID | Jurisdiction | Scope | Terms | Period | Date | Result | Source | Retrieved | Verified |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| N1 | <jurisdiction> | <scope/topic> | <search terms> | <period> | <YYYY-MM-DD> | <negative or positive search result> | https://<official-search-source> | <YYYY-MM-DD> | verified |
