# SignalToStory node reference

[Project overview](../README.md) · [Runtime prompts](Prompt-Library.md) · [Call inputs](../setup/workflow-links.csv) · [Table fields](../setup/tables.csv) · [Credential roles](../setup/credentials.csv)

## How to read the graphs

This reference covers **nine workflows, 268 executable nodes and 299 connections** in the inactive exports. The 40 sticky notes are excluded from the node tables. Names, types, connections and call targets come from the workflow exports and relinking map. The explanations describe the pilot logic. The source JSON contains the full conditions and code.

Each table follows the node order in its file. Read the destination column to trace execution. True and false identify IF outputs. Error identifies a configured error branch. A model, tool or parser attaches to its parent through a special connection. These attachments describe capabilities and do not run as sequential steps. A call to a separate workflow returns control to its caller.

| Jump to workflow | Workflow name | Nodes | Connections | Workflow calls |
| --- | --- | ---: | ---: | ---: |
| [STS-00](#sts-00) | SignalToStory Agent | 71 | 80 | 6 |
| [STS-01](#sts-01) | Feedback Classification | 15 | 14 | 0 |
| [STS-02](#sts-02) | Product Knowledge Retrieval | 24 | 28 | 0 |
| [STS-03](#sts-03) | Jira Backlog Search | 12 | 11 | 1 |
| [STS-04](#sts-04) | Jira Action Check | 24 | 25 | 2 |
| [STS-05](#sts-05) | PRD Knowledge Ingestion | 16 | 16 | 0 |
| [STS-06](#sts-06) | Draft for PM Review | 21 | 22 | 3 |
| [STS-07](#sts-07) | Controlled Jira Write | 43 | 52 | 1 |
| [STS-08](#sts-08) | Controlled Jira Comment | 42 | 51 | 1 |

**Example trace.** For a draft, start with Node 08 in STS-00. Follow its call to STS-06, then the classification and backlog checks. In STS-03, follow the product evidence call to STS-02. A failed search ends the proposal path. A verified result can continue to the readiness checks in STS-06. The agent cannot call STS-07 or STS-08.

## STS-00

**SignalToStory Agent** · [Inspect workflow JSON](../workflows/STS-00-SignalToStory-Agent.json)

The private trigger separates agent questions, content review and Jira decisions. The five tools are attached to Node 02. Review commands and responses are validated in workflow code. No Jira writer is attached to the agent.

| Node name | n8n type | Operation or service | Connected to |
| --- | --- | --- | --- |
| 01 - Chat Trigger | Chat Trigger | Receive private editor input. | Jira command? |
| 02 - SignalToStory AI Agent | AI Agent | Choose permitted tools for this request. | Verify product evidence |
| 03 - OpenRouter Chat Model | OpenRouter Chat Model | `openai/gpt-4.1-mini` for tool selection. | Model for → 02 - SignalToStory AI Agent |
| 04 - Read Customer Feedback | Data Table Tool | Read `sts_feedback`. | Tool for → 02 - SignalToStory AI Agent |
| 05 - Customer Feedback Classification | Call n8n Workflow Tool | Call [STS-01](#sts-01). | Tool for → 02 - SignalToStory AI Agent |
| 06 - Product Knowledge Retrieval | Call n8n Workflow Tool | Call [STS-02](#sts-02). | Tool for → 02 - SignalToStory AI Agent |
| Verify product evidence | Code | Check this turn’s tool results before showing the answer. | 09 - Review request |
| 07 - Jira Backlog Search | Call n8n Workflow Tool | Call [STS-03](#sts-03). | Tool for → 02 - SignalToStory AI Agent |
| 08 - User Story Generation | Call n8n Workflow Tool | Call [STS-06](#sts-06). | Tool for → 02 - SignalToStory AI Agent |
| Ask the agent? | IF | Branch on the named condition. | True → 02 - SignalToStory AI Agent<br>False → 09 - Review request |
| 09 - Review request | Code | Parse the chat command or verify a returned draft. | Read case? |
| Read case? | IF | Branch on the named condition. | True → Load versions<br>False → Return agent answer |
| Load versions | Data Table | Read `sts_cases`. | Success → Load decisions<br>Error → Read unavailable |
| Load decisions | Data Table | Read `sts_approvals`. | Success → Plan version<br>Error → Read unavailable |
| Plan version | Code | Choose a new version, resume a case or show history. | New version? |
| New version? | IF | Branch on the named condition. | True → Save draft snapshot<br>False → Review saved draft? |
| Save draft snapshot | Data Table | Insert into `sts_cases`. | Success → Reload case<br>Error → Save unavailable |
| Review saved draft? | IF | Branch on the named condition. | True → Reload case<br>False → Show case history or guidance |
| Reload case | Data Table | Read `sts_cases`. | Success → Prepare exact review<br>Error → Save unavailable |
| Prepare exact review | Code | Compare the saved version with the exact text to display. | Exact match? |
| Exact match? | IF | Branch on the named condition. | True → PM decision<br>False → Pause review |
| PM decision | Chat | Collect a button decision. | Declined? |
| Declined? | IF | Branch on the named condition. | True → Choose next step<br>False → Check human response |
| Choose next step | Chat | Collect the PM’s follow-up choice. | Check human response |
| Check human response | Code | Interpret the PM’s response and any follow-up choice. | Record decision? |
| Record decision? | IF | Branch on the named condition. | True → Recheck latest version<br>False → Leave pending |
| Recheck latest version | Data Table | Read `sts_cases`. | Success → Compare signed-off text<br>Error → Check unavailable |
| Compare signed-off text | Code | Reject changed text or a superseded version. | Still current? |
| Still current? | IF | Branch on the named condition. | True → Set reviewed stage<br>False → Block stale approval |
| Set reviewed stage | Data Table | Update `sts_cases`. | Success → Stage recorded?<br>Error → Verify both tables |
| Stage recorded? | IF | Branch on the named condition. | True → Append decision<br>False → Verify both tables |
| Append decision | Data Table | Insert into `sts_approvals`. | Success → Verify decision receipt<br>Error → Verify both tables |
| Verify decision receipt | Code | Check the returned content decision against the saved proposal. | Return receipt |
| Return receipt | Chat | Show the result in private chat. | End of path |
| Return agent answer | Chat | Show the result in private chat. | End of path |
| Show case history or guidance | Chat | Show the result in private chat. | End of path |
| Pause review | Chat | Show the result in private chat. | End of path |
| Leave pending | Chat | Show the result in private chat. | End of path |
| Block stale approval | Chat | Show the result in private chat. | End of path |
| Read unavailable | Chat | Show the result in private chat. | End of path |
| Save unavailable | Chat | Show the result in private chat. | End of path |
| Check unavailable | Chat | Show the result in private chat. | End of path |
| Verify both tables | Chat | Show the result in private chat. | End of path |
| Jira command? | IF | Branch on the named condition. | True → 10 - Jira request<br>False → Ask the agent? |
| 10 - Jira request | Code | Parse the Jira reference and review mode. | Reference valid? |
| Reference valid? | IF | Branch on the named condition. | True → Load Jira decisions<br>False → Show Jira commands |
| Load Jira decisions | Data Table | Read `sts_jira_approvals`. | Success → Review prior actions<br>Error → Jira review unavailable |
| Review prior actions | Code | Check for a prior action or an unresolved attempt. | New review allowed? |
| New review allowed? | IF | Branch on the named condition. | True → Check request via STS-04<br>False → Show action history or stop |
| Check request via STS-04 | Execute Sub-workflow | Call [STS-04](#sts-04). | Success → Prepare Jira review<br>Error → Check unavailable or changed |
| Prepare Jira review | Code | Bind the proposed action, target and text to the review. | Show action buttons? |
| Show action buttons? | IF | Branch on the named condition. | True → PM Jira decision<br>False → Show preview or pause |
| PM Jira decision | Chat | Collect a button decision. | Validate Jira response |
| Validate Jira response | Code | Check the response to the Jira decision prompt. | Approval button? |
| Approval button? | IF | Branch on the named condition. | True → Fresh check via STS-04<br>False → Reload Jira decisions |
| Fresh check via STS-04 | Execute Sub-workflow | Call [STS-04](#sts-04). | Success → Reload Jira decisions<br>Error → Recheck unavailable |
| Reload Jira decisions | Data Table | Read `sts_jira_approvals`. | Success → Compare before saving<br>Error → Recheck unavailable |
| Compare before saving | Code | Recheck the proposal and previous decisions before appending. | Store this decision? |
| Store this decision? | IF | Branch on the named condition. | True → Log Jira decision<br>False → No Jira signoff |
| Log Jira decision | Data Table | Insert into `sts_jira_approvals`. | Success → Read back Jira receipts<br>Error → Reconcile Jira receipt |
| Read back Jira receipts | Data Table | Read `sts_jira_approvals`. | Success → Verify action receipt<br>Error → Reconcile Jira receipt |
| Verify action receipt | Code | Match the reread decision with the expected action. | Show Jira receipt |
| Show Jira receipt | Chat | Show the result in private chat. | End of path |
| Show Jira commands | Chat | Show the result in private chat. | End of path |
| Show action history or stop | Chat | Show the result in private chat. | End of path |
| Show preview or pause | Chat | Show the result in private chat. | End of path |
| No Jira signoff | Chat | Show the result in private chat. | End of path |
| Jira review unavailable | Chat | Show the result in private chat. | End of path |
| Check unavailable or changed | Chat | Show the result in private chat. | End of path |
| Recheck unavailable | Chat | Show the result in private chat. | End of path |
| Reconcile Jira receipt | Chat | Show the result in private chat. | End of path |

[Back to workflow index](#how-to-read-the-graphs)

## STS-01

**Feedback Classification** · [Inspect workflow JSON](../workflows/STS-01-Feedback-Classification.json)

Look up one report and the earliest matching import. Compare the learner’s need with approved current rules. A failed prerequisite returns a review request or a missing-record result before the model runs.

| Node name | n8n type | Operation or service | Connected to |
| --- | --- | --- | --- |
| Feedback request | Sub-workflow Trigger | Accept the declared workflow input. | Read feedback |
| Read feedback | Data Table | Read `sts_feedback`. | Feedback found? |
| Feedback found? | IF | Branch on the named condition. | True → Find first matching report<br>False → No matching feedback |
| No matching feedback | Edit Fields | Return the requested ID and not_found. | End of path |
| Find first matching report | Data Table | Read `sts_feedback`. | Source verified? |
| Source verified? | IF | Branch on the named condition. | True → Read approved current rules<br>False → Source needs review |
| Source needs review | Edit Fields | Keep the original ID and request source review. | End of path |
| Read approved current rules | Data Table | Read `sts_rules`. | Current rules found? |
| Current rules found? | IF | Branch on the named condition. | True → Collect current rules<br>False → Missing baseline |
| Missing baseline | Edit Fields | Return needs_review if the baseline is absent. | End of path |
| Collect current rules | Aggregate | Group approved rows into one rules list. | Classify learner intent |
| Classify learner intent | Basic LLM Chain | Classify one report using the current rules. | Return classification |
| GPT-4.1 Mini via OpenRouter | OpenRouter Chat Model | `openai/gpt-4.1-mini` for intent classification. | Model for → Classify learner intent |
| Check classification fields | Structured Output Parser | Enforce the five-field JSON schema. | Parser for → Classify learner intent |
| Return classification | Edit Fields | Preserve source fields and flag repeat imports. | End of path |

[Back to workflow index](#how-to-read-the-graphs)

## STS-02

**Product Knowledge Retrieval** · [Inspect workflow JSON](../workflows/STS-02-Product-Knowledge-Retrieval.json)

Validate the classification against the source. Check structured rules and decisions before ranking five draft sections. Return relevant evidence, conflicts or an explicit review need.

| Node name | n8n type | Operation or service | Connected to |
| --- | --- | --- | --- |
| Knowledge request | Sub-workflow Trigger | Accept the declared workflow input. | Check request |
| Check request | Code | Validate one classification and its input fields. | Clear single need? |
| Clear single need? | IF | Branch on the named condition. | True → Get original feedback<br>False → Return input issue |
| Get original feedback | Data Table | Read `sts_feedback`. | Success → Case supplied?<br>Error → Source read failed |
| Case supplied? | IF | Branch on the named condition. | True → Get saved case<br>False → Verify source and case |
| Get saved case | Data Table | Read `sts_cases`. | Success → Verify source and case<br>Error → Source read failed |
| Verify source and case | Code | Match the saved source and any referenced case. | Source verified? |
| Source verified? | IF | Branch on the named condition. | True → Get approved rules<br>False → Return source issue |
| Get approved rules | Data Table | Read `sts_rules`. | Success → One opportunity<br>Error → Policy read failed |
| One opportunity | Code | Pass one product area to the next lookup. | Get prior decisions |
| Get prior decisions | Data Table | Read `sts_decisions`. | Success → Check exact evidence<br>Error → Policy read failed |
| Check exact evidence | Code | Check the expected policy rows, scope and decisions. | Evidence complete? |
| Evidence complete? | IF | Branch on the named condition. | True → Embed learner need<br>False → Return evidence gap |
| Embed learner need | HTTP Request | Embedding service · POST | Success → Check 768 dimensions<br>Error → Search unavailable |
| Check 768 dimensions | Code | Reject an invalid embedding before search. | Usable vector? |
| Usable vector? | IF | Branch on the named condition. | True → Find five draft sections<br>False → Search unavailable |
| Find five draft sections | HTTP Request | Pinecone · POST | Success → Return product evidence<br>Error → Search unavailable |
| Return product evidence | Code | Validate sections, evaluate conflicts and cite evidence. | End of path |
| Return input issue | Code | Return the invalid-input result. | End of path |
| Return source issue | Code | Pass through the source discrepancy. | End of path |
| Return evidence gap | Code | Return the missing-evidence result. | End of path |
| Source read failed | Code | Flag an unavailable source or case. | End of path |
| Policy read failed | Code | Flag a failed rules or decision read. | End of path |
| Search unavailable | Code | Return a review request after a failed retrieval. | End of path |

[Back to workflow index](#how-to-read-the-graphs)

## STS-03

**Jira Backlog Search** · [Inspect workflow JSON](../workflows/STS-03-Jira-Backlog-Search.json)

Consult the product decision first. Search the STS project only if a backlog comparison is warranted. A failed or partial read leaves coverage unknown.

| Node name | n8n type | Operation or service | Connected to |
| --- | --- | --- | --- |
| Backlog request | Sub-workflow Trigger | Accept the declared workflow input. | Read STS-02 evidence |
| Read STS-02 evidence | Execute Sub-workflow | Call [STS-02](#sts-02). | Success → Check product decision<br>Error → Evidence unavailable |
| Check product decision | Code | Check whether the product answer needs a backlog search. | Search needed? |
| Search needed? | IF | Branch on the named condition. | True → Search STS in Jira<br>False → Return product decision |
| Search STS in Jira | HTTP Request | Jira Read · GET | Success → Verify complete backlog<br>Error → Jira unavailable |
| Verify complete backlog | Code | Check the response, final page and issue fields. | Complete search? |
| Complete search? | IF | Branch on the named condition. | True → Compare learner need<br>False → Return incomplete search |
| Compare learner need | Code | Compare issue scope and learner need using pilot patterns. | End of path |
| Return product decision | Code | Return the product outcome without a Jira search. | End of path |
| Return incomplete search | Code | Report incomplete coverage. | End of path |
| Evidence unavailable | Code | Stop when product evidence cannot be checked. | End of path |
| Jira unavailable | Code | Leave backlog coverage unknown after a failed read. | End of path |

[Back to workflow index](#how-to-read-the-graphs)

## STS-04

**Jira Action Check** · [Inspect workflow JSON](../workflows/STS-04-Jira-Action-Check.json)

Recheck a saved content decision against the source and the current backlog, then reread the saved evidence for changes. This workflow has no Jira write permission.

| Node name | n8n type | Operation or service | Connected to |
| --- | --- | --- | --- |
| Case and version | Sub-workflow Trigger | Accept the declared workflow input. | Check request |
| Read-only rehearsal | Manual Trigger | Start an editor test. | Example FB-017 v1 |
| Example FB-017 v1 | Code | Supply a synthetic case and version for the manual path. | Check request |
| Check request | Code | Validate case ID and positive draft version. | One case? |
| One case? | IF | Branch on the named condition. | True → Read all versions<br>False → Invalid input |
| Read all versions | Data Table | Read `sts_cases`. | Success → Read approval history<br>Error → History unavailable |
| Read approval history | Data Table | Read `sts_approvals`. | Success → Check approval<br>Error → History unavailable |
| Check approval | Code | Compare the latest saved draft with the approval. | Current content? |
| Current content? | IF | Branch on the named condition. | True → Classify again via STS-01<br>False → Approval unavailable |
| Classify again via STS-01 | Execute Sub-workflow | Call [STS-01](#sts-01). | Success → Match original report<br>Error → Report unavailable |
| Match original report | Code | Match the refreshed source to the reviewed report. | Same source? |
| Same source? | IF | Branch on the named condition. | True → Refresh Jira via STS-03<br>False → Source needs review |
| Refresh Jira via STS-03 | Execute Sub-workflow | Call [STS-03](#sts-03). | Success → Reload versions<br>Error → Search unavailable |
| Reload versions | Data Table | Read `sts_cases`. | Success → Reload decisions<br>Error → Reload unavailable |
| Reload decisions | Data Table | Read `sts_approvals`. | Success → Check again after search<br>Error → Reload unavailable |
| Check again after search | Code | Repeat the approval checks after the backlog read. | Return read-only decision |
| Return read-only decision | Code | Return a recommendation with no grant to write. | End of path |
| Invalid input | Code | Return the request validation result. | End of path |
| Approval unavailable | Code | Return the approval stop reason. | End of path |
| Source needs review | Code | Report a source discrepancy. | End of path |
| History unavailable | Code | Report an incomplete history read. | End of path |
| Report unavailable | Code | Report an unavailable classification. | End of path |
| Search unavailable | Code | Report an unavailable backlog check. | End of path |
| Reload unavailable | Code | Stop when the saved state cannot be reloaded. | End of path |

[Back to workflow index](#how-to-read-the-graphs)

## STS-05

**PRD Knowledge Ingestion** · [Inspect workflow JSON](../workflows/STS-05-PRD-Knowledge-Ingestion.json)

Run manually in a controlled lab. A partial collection stops processing. An existing complete collection goes to verification. The review copy blocks an attempted upload to an empty collection.

| Node name | n8n type | Operation or service | Connected to |
| --- | --- | --- | --- |
| Manual run | Manual Trigger | Start an editor test. | 15 draft sections |
| 15 draft sections | Code | Load embedded PRD sections and a test query. | Read namespaces |
| Read namespaces | HTTP Request | Pinecone · GET | Check destination |
| Check destination | Code | Check the namespace listing and accept only counts of 0 or 15. | Empty namespace? |
| Empty namespace? | IF | Branch on the named condition. | True → One item per section<br>False → Read back all IDs |
| One item per section | Code | Block new indexing in this copy before splitting sections. | Embed sections locally |
| Embed sections locally | HTTP Request | Embedding service · POST | Validate 15 vectors |
| Validate 15 vectors | Code | Validate the embedding batch and dimensions. | Index 15 drafts |
| Index 15 drafts | HTTP Request | Pinecone · POST | Check write receipt |
| Check write receipt | Code | Require 15 acknowledged upserts. | Allow indexing |
| Allow indexing | Wait | Allow time for the index to update. | Read back all IDs |
| Read back all IDs | HTTP Request | Pinecone · POST | Compare all fields |
| Compare all fields | Code | Compare the fetched records with the expected fields. | Embed test question |
| Embed test question | HTTP Request | Embedding service · POST | Search top five |
| Search top five | HTTP Request | Pinecone · POST | Retrieval check |
| Retrieval check | Code | Check the search result against the test query. | End of path |

[Back to workflow index](#how-to-read-the-graphs)

## STS-06

**Draft for PM Review** · [Inspect workflow JSON](../workflows/STS-06-Draft-for-PM-Review.json)

Accept a single feedback ID. Reclassify it, compare scope, retrieve cited evidence and check the readiness rows. A supported proposal uses a pilot template. A missing prerequisite returns a stop reason.

| Node name | n8n type | Operation or service | Connected to |
| --- | --- | --- | --- |
| Draft request | Sub-workflow Trigger | Accept the declared workflow input. | One feedback ID? |
| One feedback ID? | IF | Branch on the named condition. | True → Classify through STS-01<br>False → Request a single ID |
| Classify through STS-01 | Execute Sub-workflow | Call [STS-01](#sts-01). | Success → Check one report<br>Error → Source unavailable |
| Check one report | Code | Check the classification belongs to the requested report. | Clear and original? |
| Clear and original? | IF | Branch on the named condition. | True → Search via STS-03<br>False → Return source question |
| Search via STS-03 | Execute Sub-workflow | Call [STS-03](#sts-03). | Success → Check coverage<br>Error → Coverage unknown |
| Check coverage | Code | Check the backlog outcome and proposed next action. | Draft or comment? |
| Draft or comment? | IF | Branch on the named condition. | True → Read cited product evidence<br>False → Return decision or investigation |
| Read cited product evidence | Execute Sub-workflow | Call [STS-02](#sts-02). | Success → Read readiness checklist<br>Error → Evidence unavailable |
| Read readiness checklist | Data Table | Read `sts_readiness`. | Success → Find saved case<br>Error → Evidence unavailable |
| Find saved case | Data Table | Read `sts_cases`. | Success → Check scope and prior case<br>Error → Evidence unavailable |
| Check scope and prior case | Code | Check cited evidence, readiness and prior cases. | Ready to draft? |
| Ready to draft? | IF | Branch on the named condition. | True → Prepare PM review<br>False → Return readiness issue |
| Prepare PM review | Code | Build the exact story or evidence comment for review. | End of path |
| Request a single ID | Code | Ask for one supported feedback ID. | End of path |
| Source unavailable | Code | Report an unavailable classification. | End of path |
| Return source question | Code | Pass through a source issue or clarification. | End of path |
| Coverage unknown | Code | Stop when coverage cannot be established. | End of path |
| Return decision or investigation | Code | Return the decision or investigation instead of a draft. | End of path |
| Return readiness issue | Code | Pass through the failed readiness check. | End of path |
| Evidence unavailable | Code | Stop when a required evidence read fails. | End of path |

[Back to workflow index](#how-to-read-the-graphs)

## STS-07

**Controlled Jira Write** · [Inspect workflow JSON](../workflows/STS-07-Controlled-Jira-Write.json)

In the configured pilot, a separate private command initiates a single story attempt. The shared copy blocks execution before the case can be reserved. Use the recovery path if the outcome is uncertain.

| Node name | n8n type | Operation or service | Connected to |
| --- | --- | --- | --- |
| Private Jira chat | Chat Trigger | Receive private editor input. | Read private command |
| Read private command | Code | Parse private input and enforce the export lock. | Exact command? |
| Exact command? | IF | Branch on the named condition. | True → Read action approvals<br>False → Command help |
| Read action approvals | Data Table | Read `sts_jira_approvals`. | Success → Read saved versions<br>Error → Case read failed |
| Read saved versions | Data Table | Read `sts_cases`. | Success → Validate decision<br>Error → Case read failed |
| Validate decision | Code | Validate the story decision against case history. | Eligible for review? |
| Eligible for review? | IF | Branch on the named condition. | True → Fresh request?<br>False → Approval unavailable |
| Fresh request? | IF | Branch on the named condition. | True → Revalidate via STS-04<br>False → Lookup only |
| Revalidate via STS-04 | Execute Sub-workflow | Call [STS-04](#sts-04). | Success → Check Story fields<br>Error → Preflight unavailable |
| Check Story fields | HTTP Request | Jira Read · GET | Success → Search before creation<br>Error → Preflight unavailable |
| Search before creation | HTTP Request | Jira Read · GET | Success → Check exact proposal<br>Error → Preflight unavailable |
| Check exact proposal | Code | Compare the refreshed proposal with the approved action. | Execute once? |
| Execute once? | IF | Branch on the named condition. | True → Reserve exact case<br>False → Preview or stop |
| Reserve exact case | Data Table | Update `sts_cases`. | Success → Prepare one attempt<br>Error → Hold for review |
| Prepare one attempt | Code | Check story fields and prior markers before reservation. | Reservation verified? |
| Reservation verified? | IF | Branch on the named condition. | True → Consume exact receipt<br>False → Reservation denied |
| Consume exact receipt | Data Table | Update `sts_jira_approvals`. | Success → Recheck versions<br>Error → Hold for review |
| Recheck versions | Data Table | Read `sts_cases`. | Success → Recheck approvals<br>Error → Hold for review |
| Recheck approvals | Data Table | Read `sts_jira_approvals`. | Success → Build approved Story<br>Error → Hold for review |
| Build approved Story | Code | Recheck the reservation and form the story payload. | Final write gate? |
| Final write gate? | IF | Branch on the named condition. | True → Create one STS Story<br>False → Final check stopped |
| Create one STS Story | HTTP Request | Jira Write · POST · No automatic retry. | Success → Interpret response<br>Error → Interpret response |
| Interpret response | Code | Determine whether to verify by key or recover by marker. | Jira returned a key? |
| Jira returned a key? | IF | Branch on the named condition. | True → Read issue by key<br>False → Recover by marker |
| Read issue by key | HTTP Request | Jira Read · GET | Success → Verify issue content<br>Error → Investigate outcome |
| Lookup only | Code | Require a unique matching issue for recovery. | Recover by marker |
| Recover by marker | HTTP Request | Jira Read · GET | Success → Verify issue content<br>Error → Investigate outcome |
| Verify issue content | Code | Compare the Jira response with the approved story. | Verified exact Story? |
| Verified exact Story? | IF | Branch on the named condition. | True → Save verified issue<br>False → Escalate uncertainty |
| Save verified issue | Data Table | Update `sts_cases`. | Success → Verify saved result<br>Error → Verify storage manually |
| Verify saved result | Code | Verify the stored result or escalate for reconciliation. | Return Jira receipt |
| Return Jira receipt | Chat | Show the result in private chat. | End of path |
| Command help | Chat | Show the result in private chat. | End of path |
| Approval unavailable | Chat | Show the result in private chat. | End of path |
| Preview or stop | Chat | Show the result in private chat. | End of path |
| Reservation denied | Chat | Show the result in private chat. | End of path |
| Final check stopped | Chat | Show the result in private chat. | End of path |
| Escalate uncertainty | Chat | Show the result in private chat. | End of path |
| Case read failed | Chat | Show the result in private chat. | End of path |
| Preflight unavailable | Chat | Show the result in private chat. | End of path |
| Hold for review | Chat | Show the result in private chat. | End of path |
| Investigate outcome | Chat | Show the result in private chat. | End of path |
| Verify storage manually | Chat | Show the result in private chat. | End of path |

[Back to workflow index](#how-to-read-the-graphs)

## STS-08

**Controlled Jira Comment** · [Inspect workflow JSON](../workflows/STS-08-Controlled-Jira-Comment.json)

In the configured pilot, check the target issue and project markers before posting the approved evidence. Verify the exact saved text and destination. The shared copy blocks execution.

| Node name | n8n type | Operation or service | Connected to |
| --- | --- | --- | --- |
| Private Jira chat | Chat Trigger | Receive private editor input. | Read private command |
| Read private command | Code | Parse private input and enforce the export lock. | Exact command? |
| Exact command? | IF | Branch on the named condition. | True → Read action approvals<br>False → Command help |
| Read action approvals | Data Table | Read `sts_jira_approvals`. | Success → Read saved versions<br>Error → Case unavailable |
| Read saved versions | Data Table | Read `sts_cases`. | Success → Validate decision<br>Error → Case unavailable |
| Validate decision | Code | Check the comment decision and previous attempts. | Eligible for review? |
| Eligible for review? | IF | Branch on the named condition. | True → Fresh request?<br>False → Prior result or stop |
| Fresh request? | IF | Branch on the named condition. | True → Revalidate via STS-04<br>False → Lookup only |
| Revalidate via STS-04 | Execute Sub-workflow | Call [STS-04](#sts-04). | Success → Check permissions<br>Error → Preflight unavailable |
| Check permissions | HTTP Request | Jira Read · GET | Success → Read target comments<br>Error → Preflight unavailable |
| Read target comments | HTTP Request | Jira Read · GET | Success → Check every STS issue<br>Error → Preflight unavailable |
| Check every STS issue | HTTP Request | Jira Read · GET | Success → Check exact proposal<br>Error → Preflight unavailable |
| Check exact proposal | Code | Match the target and content with refreshed evidence. | Execute once? |
| Execute once? | IF | Branch on the named condition. | True → Reserve exact case<br>False → Preview or stop |
| Reserve exact case | Data Table | Update `sts_cases`. | Success → Prepare one attempt<br>Error → Hold for review |
| Prepare one attempt | Code | Check comment access and existing action markers. | Reservation verified? |
| Reservation verified? | IF | Branch on the named condition. | True → Consume exact receipt<br>False → Reservation denied |
| Consume exact receipt | Data Table | Update `sts_jira_approvals`. | Success → Recheck versions<br>Error → Hold for review |
| Recheck versions | Data Table | Read `sts_cases`. | Success → Recheck approvals<br>Error → Hold for review |
| Recheck approvals | Data Table | Read `sts_jira_approvals`. | Success → Build approved comment<br>Error → Hold for review |
| Build approved comment | Code | Verify the reservation and form the approved comment. | Final write gate? |
| Final write gate? | IF | Branch on the named condition. | True → Post one comment<br>False → Final check stopped |
| Post one comment | HTTP Request | Jira Write · POST · No automatic retry. | Success → Reload target comments<br>Error → Reload target comments |
| Lookup only | Code | Check for an existing comment before retrying anything. | Reload target comments |
| Reload target comments | HTTP Request | Jira Read · GET | Success → Reload project markers<br>Error → Check outcome |
| Reload project markers | HTTP Request | Jira Read · GET | Success → Verify comment<br>Error → Check outcome |
| Verify comment | Code | Compare the target, marker and exact comment content. | Exact comment? |
| Exact comment? | IF | Branch on the named condition. | True → Save comment receipt<br>False → Review uncertainty |
| Save comment receipt | Data Table | Update `sts_cases`. | Success → Verify saved receipt<br>Error → Verify local storage |
| Verify saved receipt | Code | Check the stored receipt against the verified comment. | Return Jira receipt |
| Return Jira receipt | Chat | Show the result in private chat. | End of path |
| Command help | Chat | Show the result in private chat. | End of path |
| Prior result or stop | Chat | Show the result in private chat. | End of path |
| Preview or stop | Chat | Show the result in private chat. | End of path |
| Reservation denied | Chat | Show the result in private chat. | End of path |
| Final check stopped | Chat | Show the result in private chat. | End of path |
| Review uncertainty | Chat | Show the result in private chat. | End of path |
| Case unavailable | Chat | Show the result in private chat. | End of path |
| Preflight unavailable | Chat | Show the result in private chat. | End of path |
| Hold for review | Chat | Show the result in private chat. | End of path |
| Check outcome | Chat | Show the result in private chat. | End of path |
| Verify local storage | Chat | Show the result in private chat. | End of path |

[Back to workflow index](#how-to-read-the-graphs)

