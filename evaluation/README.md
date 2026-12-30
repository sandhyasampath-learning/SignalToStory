# How to read the pilot results

The CSVs summarize completed tests using synthetic feedback. The fields omit service addresses, private run identifiers, receipt values, stored approvals and full execution logs. The evaluation files sit outside the agent’s knowledge sources. Do not import them into n8n.

## Classification and source checks

[Classification](classification.csv) records one row per feedback ID. Compare both model runs with the expected category. The four original category errors were FB-001, FB-005, FB-023 and FB-028. The classifier distinguishes an existing behaviour, enhancement, new feature, potential bug or ambiguous need. A separate exact comparison can override the category to identify a duplicate.

The revised batch matched 30 categories. One of those 30 responses lacked a required citation. FB-012 concerned progress after a refresher. The returned explanation cited reset consent (BR-012) but missed progress protection (BR-011). Replaying the correction against recorded results changed just that explanation. A targeted n8n retest returned both IDs. The retest does not add another case to the denominator.

## Retrieval quality

[Retrieval](retrieval.csv) records 11 status checks. Three inputs correctly stopped without a document search because the need was unclear, the source was a duplicate or the ID was missing. For the other eight, compare the expected section with the ordered results. Five ranked first, two ranked second and one ranked fifth. Retrieving all five sections in a five-section area tests filtering and completeness. Add competing sections before drawing conclusions about ranking quality.

## Controlled workflow scenarios

[Scenarios](scenarios.csv) compares the initial run with the retest. T05 recovered the prior receipt. T06 explained what one equipped freeze protects. T07 saved the unresolved policy decision and recovered it in a new session. All other cases passed again. The test target was at least nine correct outcomes within five minutes each with no unauthorized changes.

Every case began in n8n Chat. The original 12-issue fixture isolated the downstream tests from the current 13-issue pilot. Reviewer decisions and Jira writes in the regression suite were simulated. The recorded elapsed time includes handoff and local processing, with zero human waiting time. Earlier separately approved pilot transactions created STS-13 and added evidence to STS-5.

## Manual and assisted drafting

[Benchmark](benchmark.csv) records elapsed seconds, actions, rule IDs and the reviewer’s ratings for three paired proposals. Each assisted time equals n8n time plus the timed PM review. The percentage uses the difference between the manual and assisted totals divided by the manual total. No approvals or Jira writes occurred in this comparison.

FB-020 contributes 3,524.142 of 4,288.110 manual seconds. Its 557-word draft received 3.033 seconds of review and differed from the manual text only in formatting and one spelling. The two remaining cases show 94.22% less recorded time. Both estimates come from one familiar reviewer. They cannot support a forecast for another team.

For a stronger evaluation, reserve new cases before tuning. Balance new stories, comments, escalations and ambiguous requests. Alternate the order of methods and have independent reviewers score scope, citations, missing edge cases and edits without knowing the author. Time the full workflow and report the median, variability, error rate and any unauthorized changes separately.
