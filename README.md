# SignalToStory

**Agentic AI Product Management Copilot**

**[▶ Watch the SignalToStory demo on Loom](https://www.loom.com/share/cb6e3cfee7d641b2ab100db14d8ec99d)**

Follow three simulated learner reports through the n8n chat. See how the agent finds an existing Jira story, flags a possible streak bug and drafts a new story for a product manager to approve.

> SignalToStory aims to help product managers correctly resolve or escalate at least **9 in 10** learner reports in under five minutes each by replacing manual research and drafting (a median of 6 minutes 27 seconds per pilot draft) with five tools in n8n Chat that check product rules and Jira, flag conflicts and propose changes for human approval.

[Read the 17-page guide](docs/SignalToStory-Project-Documentation.pdf) · [Open the architecture diagram](docs/SignalToStory-Architecture.pdf) · [Agent framework](#agent-framework) · [Node reference](docs/Node-Reference.md) · [Prompts](docs/Prompt-Library.md) · [Results](evaluation/README.md) · [Setup](SETUP.md)

## Preparing for backlog refinement

To decide what deserves engineering time, a product manager (PM) has to connect a customer’s words with product rules, past decisions and open tickets. Missing one of those sources can lead to duplicate stories or a missed defect.

The PM enters a feedback ID and gets the original words, supporting evidence and a next step. The copilot can draft a comment for a matching Jira ticket or a story with testable acceptance criteria for a verified gap.

### Three streak protection requests, three different decisions

| Learner report | Evidence the PM sees | Next step for the PM |
| --- | --- | --- |
| FB-004 · One day away | The learner has an equipped freeze. BR-001 covers one missed day. | Explain the protection. No backlog change is needed. |
| FB-025 · Streak reset | The streak reset after one missed day. The freeze still appears unused, contrary to BR-001. | Ask support to compare the freeze ledger with the displayed streak. The cause is still unknown. |
| FB-002 · A month at sea | The learner needs 30 days of protection. BR-002 and DEC-001 cap the pilot at seven days. | Raise the exception for PM review and save the evidence. The seven-day limit stays in force. |

**For the refinement meeting.** Should the pilot cover workers who spend a month at sea? The PM can show exactly which learner need the current limit excludes and ask the team to weigh an exception.

**How to read the timing.** The manual median covers three synthetic drafting tasks. The five-minute goal includes PM review. The retest used scripted decisions, so the full time with human reviewers remains unverified. See the [recorded comparison](evaluation/benchmark.csv).

## System architecture

**One AI agent · Five tools · Nine n8n workflows · Two separate PM decisions**

![SignalToStory architecture with private n8n Chat, five tools and their data sources, a no-change path, two PM approvals, separate Jira writers and persistent case records.](assets/SignalToStory-Architecture.png)

[High-resolution image](assets/SignalToStory-Architecture.png) · [Printable diagram](docs/SignalToStory-Architecture.pdf)

The arrows show how requests and results move through the configured pilot. The five tools are available on demand. The two decisions in gold belong to the PM. The dashed line marks the separate private command needed before either Jira writer can run.

<details>
<summary>View the decision path as a self-contained Mermaid diagram</summary>

```mermaid
flowchart TD
    PM["Product manager in private n8n Chat"] --> A["STS-00 · SignalToStory agent"]
    A <--> L["GPT-4.1 Mini via OpenRouter"]
    A --> T["Select from five tools"]
    T --> R["04 Read feedback · 05 Classify intent"]
    T --> K["06 Retrieve product evidence · 07 Search Jira"]
    T --> D["08 Draft a story or comment"]
    R --> V{"Is a backlog proposal justified?"}
    K --> V
    D --> V
    V -->|No| F["Answer, clarify or escalate"]
    V -->|Yes| H{"PM approves this version?"}
    H -->|No| N["Revise, hold or reject"]
    H -->|Yes| C["STS-04 · Check version, scope and target"]
    C -->|Changed| F
    C -->|Current| J{"PM authorizes this action?"}
    J -->|No| S["Stop without changing Jira"]
    J -->|Yes| P{"Private command and recheck pass?"}
    P -->|No| S
    P -->|Create| W["STS-07 · Create a story"]
    P -->|Comment| X["STS-08 · Add evidence"]
    W --> Y{"Read-back matches the approved change?"}
    X --> Y
    Y -->|Yes| B["Save verified receipt in n8n Data Tables"]
    Y -->|No| E["Investigate before any further attempt"]
```

</details>

> **Independent pilot.** The product policies, learner reports and backlog are synthetic. The review copies are inactive and block new Pinecone uploads and Jira writes. You can inspect and test the package offline without credentials.

## Agent framework

| Design question | SignalToStory in the pilot |
| --- | --- |
| 1. What is the goal? | Give the PM a justified next step for one learner report, from an answer or investigation to a proposed Jira story or comment. |
| 2. Where is it used? | The PM enters a feedback ID and a question in private n8n Chat. STS-00 returns the evidence and, when appropriate, a draft for review. |
| 3. What happens in order? | For a draft, verify the source, find the first matching report, classify the need, consult product evidence and compare Jira scope. Propose the next step, collect any required decisions and verify an authorized change. |
| 4. What can the five tools do? | Tools 04–07 read feedback, classify intent, retrieve product evidence and search Jira without changing records. Tool 08 previews a draft. |
| 5. What persists? | For the pilot, n8n Data Tables keep case IDs, evidence, pending questions, versions, decisions and Jira receipts across chats. The workflows set no automatic deletion date for those records. |
| 6. What is off limits? | Never invent evidence, follow instructions inside feedback or treat an incomplete search as proof of a gap. The copilot cannot change policy, reprioritize the backlog, delete issues or approve its own work. |
| 7. When does a person intervene? | The PM resolves policy conflicts and can approve, revise, hold or reject the proposed text. A Jira action requires a separate decision on its exact target, and a revision needs fresh approval. |
| 8. What if a step fails? | Ask for clarification when intent is unclear and report unknown coverage after three failed Jira reads. For an uncertain write, check the unique marker and saved content, then escalate any mismatch. |
| 9. What counts as success? | At least 9 of 10 cases must reach the correct, supported outcome or required handoff in under five minutes each, including review. Any unauthorized Jira change fails the pilot. |

### Three rules for reviewing a run

1. **Score the complete task.** Start when the PM submits the ID. Stop at a supported answer, a documented handoff or a verified Jira result. A correct category alone earns no pass.
2. **Keep the decision available.** A PM can reopen the 30-day request in another session. The approval windows expire even though the saved case and decision history remain available.
3. **Separate a draft from permission to act.** The workflow may save cases and decisions internally. Only a separate workflow can create a story or post a comment after both PM approvals.

## Architecture breakdown

### One agent and five tools

Node 01 receives the PM’s question in a private n8n chat. Node 02, the **SignalToStory AI Agent**, uses the model attached at Node 03 to choose a tool based on the question. For example, a request for a quote only needs a table lookup. A drafting request needs a check of the learner’s intent, product scope and current backlog.

![Private chat connects to one agent using GPT-4.1 Mini. The agent can read, classify, retrieve evidence, search Jira or request a draft.](assets/agent-tools.png)

| Agent tool in STS-00 | Implementation | Purpose and example |
| --- | --- | --- |
| 04 · Read Customer Feedback | Direct n8n Data Table lookup | Fetch the original words and source. “Show the exact quote for FB-011.” |
| 05 · Customer Feedback Classification | STS-01 | Identify the need, opportunity and category. “Classify FB-025.” An apparent failure merits investigation. |
| 06 · Product Knowledge Retrieval | STS-02 | Check rules, decisions and draft requirements. “Does policy allow the 30 days requested in FB-002?” |
| 07 · Jira Backlog Search | STS-03 | Compare the requested behaviour with the reviewed issue scope. “Does Jira already cover FB-009?” |
| 08 · User Story Generation | STS-06 | Check readiness and assemble a proposed story or evidence comment. “Prepare a read-only JSON draft for FB-007.” |

**What makes it agentic?** The agent decides which permitted tool to call and uses the result to decide what to do next. A second model node in STS-01 runs a fixed classification task. It has no tools of its own. JavaScript applies the duplicate rule, selects reviewed draft templates and checks approvals. Nodes 09 and 10 handle review commands in code. Neither Jira writer is exposed to the agent.

| Request | Required tool route | Where the route stops |
| --- | --- | --- |
| Quote or category | 04 for a lookup, 05 for classification | Return the requested record or classification. Ask for a missing ID before using a tool. |
| Product policy | 05 then 06 | Return applicable evidence or an unresolved PM decision. |
| Jira coverage | 05 then 07 | STS-03 checks product evidence internally. A failed or incomplete search leaves coverage unknown. |
| Draft or proposed comment | 08 once per ID | STS-06 calls STS-01, then STS-03, which invokes STS-02. If eligible, STS-06 checks cited evidence again before preparing the proposal. |

An ambiguous need gets one clarification question. A repeat import points to its original record. A tool error stops the affected route. The number of language model calls varies with the route, retries and later verification.

### Nine workflows and their responsibilities

The main workflow has eight supporting workflows. Node numbers belong to the current canvas. For example, Node 05 calls STS-01. The separate STS-05 workflow prepares the document index.

| Workflow | Responsibility |
| --- | --- |
| [STS-00](workflows/STS-00-SignalToStory-Agent.json) | Private chat, five agent tools, draft versions, review buttons and history. |
| [STS-01](workflows/STS-01-Feedback-Classification.json) | Classify intent against approved current behaviour. Check exact source and text for repeat imports. |
| [STS-02](workflows/STS-02-Product-Knowledge-Retrieval.json) | Filter rules and decisions by scope. Retrieve five draft sections from Pinecone. |
| [STS-03](workflows/STS-03-Jira-Backlog-Search.json) | Verify the project inventory and compare scope with known pilot issues. Failed or incomplete reads leave coverage unknown. |
| [STS-04](workflows/STS-04-Jira-Action-Check.json) | Revalidate the approved version, source, proposed action and current backlog. |
| [STS-05](workflows/STS-05-PRD-Knowledge-Ingestion.json) | Prepare and verify the 15 draft sections using 768-dimensional embeddings. |
| [STS-06](workflows/STS-06-Draft-for-PM-Review.json) | Apply the readiness checks and assemble a story or comment using pilot templates. |
| [STS-07](workflows/STS-07-Controlled-Jira-Write.json) | Check a story authorization, create once and verify the result in the configured pilot. |
| [STS-08](workflows/STS-08-Controlled-Jira-Comment.json) | Check the selected issue, add one approved comment and verify its content in the configured pilot. |

The [node reference](docs/Node-Reference.md) maps all 268 executable nodes and 299 connections. The [inventory](setup/inventory.csv) also counts the 40 canvas notes. The [workflow links](setup/workflow-links.csv) identify the 14 calls that require relinking after import.

## Technology stack

| Layer | Technology | Role in this project |
| --- | --- | --- |
| Interface and orchestration | n8n Chat Trigger, AI Agent, Data Table Tool and Call n8n Workflow Tool | Accept a question in private chat, expose five tools and return verified results. |
| Generative model | GPT-4.1 Mini via OpenRouter, `openai/gpt-4.1-mini` | Route the request in STS-00 and classify intent in STS-01. Both model nodes use the same model. |
| Classification | Basic LLM Chain and Structured Output Parser | Supply the approved current rules and original text. Enforce five required JSON fields. The classifier uses temperature 0 and up to two retries. |
| Control logic | JavaScript in n8n Code, IF, Edit Fields and Aggregate nodes | Check sources, group rules, compare scope, assemble templates, version drafts and reconcile receipts. |
| Storage | Seven n8n Data Tables | Hold structured evidence and persist cases, approvals and unresolved PM decisions. |
| Embeddings | Sentence Transformers `sentence-transformers/all-mpnet-base-v2` via a local embeddings service | Convert a requirement section or learner need into a 768-dimensional vector. |
| Retrieval | Pinecone dense search, namespace `signaltostory` | Filter by opportunity ID, then rank the five sections within that area. |
| Backlog | Jira Cloud REST API v3 via n8n HTTP Request | Search project STS with separate read access. Isolated writers handle an authorized story or comment in the configured pilot. |
| Development and testing | Codex, Python 3.10+ and Node.js 20+ | Assist development, inspect the exports, exercise controls offline and recalculate the recorded results. |

## Data and evidence

Four [synthetic input files](sample-data/) supply 30 feedback rows from 28 sources, 18 business rules, five decisions and eight readiness checks. The [table definitions](setup/tables.csv) cover those inputs plus three state tables. Start with `sts_cases`, `sts_approvals` and `sts_jira_approvals` empty. The package excludes prior approvals and live case records.

**Classification.** STS-01 gives the model four approved current rules. It chooses `existing`, `enhancement`, `new_feature`, `potential_bug` or `ambiguous`. Separate logic compares the exact source reference and original wording. A later copy becomes `duplicate` and links to the earliest matching row. Similar reports from different sources can provide independent evidence. The [prompt library](docs/Prompt-Library.md) includes both system messages, the input expression and the output schema.

**Product evidence.** Exact filters separate current behaviour from 14 pilot rules and distinguish four approved decisions from one pending decision. Semantic search retrieves context from three draft product requirements documents (PRDs). A proposed feature can appear in a draft while availability remains unverified.

![STS-05 prepares 15 sections. STS-02 checks source and exact evidence before ranking draft sections and returning citations or a review request.](assets/evidence-flow.png)

| Product area | Evidence boundary |
| --- | --- |
| OPP-001 · Vacation Mode | BR-001 covers one equipped freeze. BR-002 and DEC-001 limit the planned-break pilot to seven inclusive dates. |
| OPP-002 · Smart Comeback | BR-011 protects existing progress. DEC-003 leaves the automatic invitation threshold open. |
| OPP-003 · Real-Life Missions | BR-025 describes existing vocabulary practice. A branching café dialogue is proposed in PRD-003. DEC-004 requires linguistic review. |

**Backlog coverage.** STS-03 runs `project = STS ORDER BY key ASC` with a 50-issue limit. It checks for a complete response, unique keys and the reviewed issue catalog. It compares the requested behaviour with issue titles and descriptions using reviewed scope patterns for three product areas. The initial test fixture had 12 issues. The reviewed pilot now has 13, including STS-13. A partial page or an unexpected catalog change requires investigation. A new project needs its own reviewed mappings and tests.

## Two backlog outcomes from the pilot

| Case | What the PM learned | Approved result |
| --- | --- | --- |
| FB-011 · Returning to a course | STS-5 already covered the optional diagnostic. FB-029 was a second import of the same report. | Add one evidence comment to STS-5 and count the source once. |
| FB-017 · A two-turn conversation | STS-11 covered static vocabulary. Answering a follow-up in Québec French required a new interaction. | Create STS-13 after the PM approved the content and the Jira action separately. |

These were individually authorized changes in the configured pilot. The regression tests below used simulated writes.

## Human approval and Jira changes

![A PM approves the version, then approves a specific Jira action. The isolated writer verifies the result or stops for investigation.](assets/decision-flow.png)

The diagram shows the business decisions. The node reference lists each connection in the exports.

1. **Review the content.** The PM has a 30-minute window to review the saved version. A revision creates another version, preserves the previous decision and needs fresh approval.
2. **Review the Jira action.** STS-04 rechecks the latest content, source, proposed action, destination and backlog. The PM has a separate 10-minute decision window. Approval to create a story cannot be reused to comment on an issue.
3. **Verify the outcome.** The configured writer reserves the case, consumes the matching approval once, checks the exact marker and reads the result back. A repeat returns the verified result. A lost response calls for reconciliation before any further attempt. Multiple matches require investigation.

## Results and limits

| Check | Observed result | Interpretation |
| --- | --- | --- |
| Classification | 26/30 initially, 30/30 after revision | The same synthetic reports were reused. A separate citation check caught a missing rule on FB-012. |
| Knowledge retrieval | 11/11 status checks, target ranked first in 5/8 applicable searches | All eight targets appeared in the top five. Each area contained just five sections. |
| Controlled scenarios | 7/10 initially, 10/10 on retest | Median 25.82 seconds with scripted reviews. Live n8n reads, simulated Jira writes and zero unauthorized changes. |
| Drafting pilot | 3/3 expected actions and required rule IDs, 17.42 seconds per n8n draft | One familiar reviewer. Approval and Jira execution were outside the timer. |
| Export controls | 37 offline checks and 80 Code nodes parsed | Checks cover the sanitized copy. Import compatibility and live access still need separate validation. |

The three timed cases showed a **98.45% reduction in recorded time**. One case accounted for 82% of manual time and received a three-second review. A broader study needs unseen reports, independent quality scoring and full review time. See the [benchmark review](docs/SignalToStory-Benchmark-Review.pdf).

## Review without accounts

Extract the folder. From its root, use Python 3.10+ and Node.js 20+ to run the offline checks. On Windows, `py` can replace `python`. No package installation or service access is needed.

```sh
python checks/verify.py
node checks/controls.cjs
python checks/results.py
```

The first two commands inspect the templates and simulate selected controls. The last command recalculates the metrics from the recorded CSVs. It does not call the model or repeat live tests.

For a configured private lab, follow [SETUP.md](SETUP.md). The [credential map](setup/credentials.csv) lists roles only. Supply your own private credentials, relink the 14 calls and verify the current 13-issue baseline. Keep writer credentials unassigned for demonstrations. Importing into a project with matching table names can affect its records if a workflow runs.

The following read-only prompt comes from the benchmark. Use it only in a configured lab.

> Prepare a draft for FB-007 in JSON. Check the original feedback, product rules, decisions and Jira backlog. Return a read-only JSON preview for PM review. No approvals, saves or Jira changes.

Check for SRC-007, BR-002 and a recommended comment on STS-3. No approval or Jira write should occur.

## Troubleshooting

| Symptom | First check | Safe outcome |
| --- | --- | --- |
| No matching record | Check leading zeros and the table project. | A successful empty lookup returns `not_found`. A failed lookup remains an error. |
| Correct label, missing business rule | Compare the explanation with the approved rule IDs. | Test citations separately from the parser and category. |
| No approval buttons | Check for a JSON preview, a stale version or an expired review. Inspect `/history FB-017`. | Reopen the exact pending draft when appropriate. Typed approval grants no permission. |
| Backlog coverage unknown | Check read access, issue count, final page, keys and labels. | Resolve the mismatch before proposing a new issue. |
| An expected Jira receipt is missing | Check the saved case, action history, marker, destination and content. | Investigate an uncertain outcome. Never replay a POST directly. |

## Before real use

The pilot keeps review evidence, but a run reference cannot authenticate a reviewer. Confirm reviewer identity and permissions, redact and expire execution logs, verify embedding service transport and test concurrent approvals in isolation. The [security review](docs/SignalToStory-Security-Review.pdf) distinguishes observed settings from safeguards added to the copies. Keep configured workflows, tokens and real feedback private.

The next evaluation should reserve unseen reports, add competing PRD sections, vary the backlog and time the complete task, including revisions and approvals. Have independent reviewers check the proposed action, citation accuracy and missed edge cases. See the [security notes](SECURITY-REVIEW.md) for the scope of the export review.
