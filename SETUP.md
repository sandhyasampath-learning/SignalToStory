# SignalToStory | n8n review copy

**Step 4.19.1 · 30 December 2026 · Synthetic learning project**

A product manager can trace learner feedback to a product rule, compare a request with a Jira backlog, review a versioned proposal and make a separate decision about a Jira action. This folder contains portable, inactive copies of the nine current n8n canvases. The original project remains in place.

For a portfolio review, start with SECURITY-REVIEW.md and the workflow files. No account, import or credential is needed to inspect the logic or run the offline checks. This export has no login data, human approval history or running sessions. It cannot restore a live instance. Keep your original workflows and tables.

## What's included

| File or folder | Use |
| --- | --- |
| workflows/ | Nine n8n JSON templates. Each keeps its original nodes, sticky notes, port connections and canvas positions. |
| setup/inventory.csv | Item and connection counts by workflow. Notes are part of the canvas count. |
| setup/workflow-links.csv | Fourteen calls to rebind, with target workflows and input names. |
| setup/credentials.csv | The credential role and node type for each of 19 assignments. This is a mapping sheet with no values to import. |
| setup/tables.csv | Required columns and types for seven n8n tables. The final optional write_rejection field is included for reconciliation. |
| sample-data/ | Four synthetic inputs from the project materials. Empty state tables must be created separately. |
| checks/ | Offline structure checks and simulated controls. They use Python 3.10+ and Node.js 20+ with no additional packages. |

## Inspect without touching n8n

After reviewing the code, open a terminal in this folder and run the two commands below. On Windows, use py in place of python if necessary. Run the checks on the untouched package. The configuration checks deliberately reject a personalized copy.

    python checks/verify.py
    node checks/controls.cjs

The first command checks the graph, placeholders, credentials, credential roles, destinations and authorization path. The second runs synthetic examples through selected Code nodes using a small local adapter. Neither command opens an n8n session or contacts Jira, Pinecone or OpenRouter. Never run executable files from an unreviewed change.

## Optional private lab setup

Use a separate, empty n8n project. The templates address tables by name, so running them in a project with matching tables can alter existing records. Keep the original export unchanged. Configure only a private working copy. Keep active chats and configured copies private.

1. **Prepare the tables.** For each CSV in sample-data, create the table with the matching file stem. Import all fields as strings and keep feedback in its original order. Expect 30 feedback rows, 18 rules, 5 decisions and 8 readiness checks. The first import of a source is determined by numeric row ID. Check FB-011 and FB-029 against the same source. Create empty sts_cases, sts_approvals and sts_jira_approvals using setup/tables.csv. Use Number for draft_version and read_attempts wherever listed. The write_rejection string records a reviewed scope refusal only. Leave it blank initially. Never seed authorizations.
2. **Import in dependency order.** Use a new workflow for each file. Start with STS-01 (classification), STS-02 (knowledge) and STS-05 (indexing). Then import STS-03 (backlog), STS-04 (action check) and STS-06 (draft). Import STS-00 (agent) last among those. STS-07 and STS-08 are separate private chat workflows. Leave them unconfigured for a read-only demo. All nine files have active set to false. Check the import preview for missing node types before saving.
3. **Relink the tools.** For each row in setup/workflow-links.csv, select the new target workflow in that node. Keep the original input expressions and compare field names after refreshing. The RELINK_STS_XX values are intentionally inert. Keep subworkflow calls restricted to the project or narrower. Reselect a table by name if your version requests it. Verify that the chat triggers in STS-00, STS-07 and STS-08 have public access off.
4. **Review the placeholders** below before assigning any credential. Supply only approved HTTPS hosts in the private copy. Never paste a token, password or authorization header into a node. Create credentials separately in n8n. The OpenRouter nodes use openai/gpt-4.1-mini. The Pinecone header credential supplies Api-Key. Jira uses separate Basic Auth credentials for reading and writing. Use the account email and scoped token only in the n8n credential editor. Keep the write credential unassigned during review.
5. **Start small.** Test STS-01 with FB-004, which should classify the question as existing behaviour. A missing ID should take the not_found branch without using a model. A model call can incur costs. Use only synthetic input. Sanity-check resource and model selections before continuing.
6. **Check retrieval.** STS-05 embeds 15 synthetic PRD sections in the workflow. STS-02 reads the same signaltostory namespace using 768-dimensional sentence-transformers/all-mpnet-base-v2 embeddings. Use an isolated compatible index with a dense embedding field and opportunity metadata. An existing 15-section collection goes to read-back. A partial set stops. New indexing is locked in One item per section. Keep it locked for inspection. If separately authorized to populate a dedicated empty test index, review the destination and the ALLOW_INDEX_WRITE setting first. Verify all 15 records and the top-five retrieval check. Never clear a shared index.
7. **Verify the Jira baseline.** The reviewed STS pilot has 13 issues. The original seed CSV supplies only 12. STS-03 checks seed labels, keys, titles, types, statuses, descriptions and the reviewed STS-13 label. STS-08 also checks the catalog. An incomplete or changed set requires investigation. On a different test site, reconcile the catalog and key map with an authorized reviewer. Never fabricate a receipt, create a new issue to satisfy the check, or remove a comparison. The offline checks use a synthetic fixture to exercise this condition.
8. **Run a private read-only preview** only after all read dependencies are verified. In STS-00, ask “Prepare a read-only JSON draft for FB-007. No approvals, saves or Jira changes.” Check the original quote, BR-002 and the recommendation to add evidence to STS-3. Content review and Jira action approval are separate. STS-00 does not call either writer. A preview cannot authorize a write.

## Configuration reference

| Find in private copy | Destination or meaning |
| --- | --- |
| RELINK_STS_XX | Select the imported subworkflow for each caller. |
| https://embedding.example.invalid | Trusted embedding service root. Preserve /v1/embeddings. |
| https://pinecone.example.invalid | Approved test index host. Preserve the resource paths. |
| REPLACE_JIRA_CLOUD_ID | The private Jira Cloud site ID on the Atlassian gateway. Keep project STS. |
| https://jira.example.invalid | The site root for display links in STS-00, STS-07 and STS-08. |
| REPLACE_VERIFIED_STS13_LABEL | Both comparisons in STS-03 must use the one verified label of the reviewed pilot story. Keep the placeholder until the baseline is reconciled. |
| REPLACE_STORY_TYPE_ID | Four occurrences in STS-07. Use the verified Jira Story type for STS in the private lab only. |
| YOUR_DRAFT_REFERENCE | Instructional example only. Use the reference from a current content approval in private chat. |

The distribution locks are additional checks in the exported copies. In STS-07 and STS-08, Read private command rejects /execute before reserving a case or consuming a receipt. Keep ALLOW_JIRA_WRITES false for any demo. A developer with edit permission can change workflow code, so these flags supplement access control. An authorized write requires a separate configuration review, private credentials, the exact current content approval and a fresh matching Jira action approval. Do not replay an HTTP node. Investigate an uncertain result by its marker before attempting anything else.

The sample CSVs and the examples embedded in the graphs describe a fictional language-learning pilot. They contain no real learner records. Keep execution exports, operator decisions, real ticket data, screenshots with account details, tokens and personalized configuration out of source control.
