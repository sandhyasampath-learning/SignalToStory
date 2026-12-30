# SignalToStory | Security review

30 December 2026 · Step 4.19.1 · Scope limited to the workflow templates and observed settings.

**Decision.** The sanitized copies are suitable for private review and preparation of a synthetic portfolio. Keep the configured originals private. A live deployment, public release, token-scope audit and independent penetration test are outside this review.

## What was verified

- The nine editor canvases contain 308 items, including 40 notes, with 299 connections. Every executable node is reachable. The five separate QA and permission-check workflows were excluded. The copied graphs contained no pinned items.
- Nineteen credential assignments used four distinct credential records. Both model nodes shared one OpenRouter binding. Five HTTP nodes used Pinecone. Ten Jira reads used a different credential from the two Jira POST nodes. No credential values were opened. This establishes wiring only. The granted token scopes were not retested.
- STS-00 calls STS-01, STS-02, STS-03, STS-04 and STS-06. It cannot directly invoke either Jira writer. It can persist drafts, decisions and unresolved policy questions in local n8n tables. Content review has a 30-minute window. Jira action review has a separate 10-minute window.
- Each writer checks the approval, calls STS-04, reserves the exact case, consumes the specific approval, rereads the records and checks a final gate before the only POST on that graph. All paths to a Jira POST pass through these nodes. Each POST has automatic retries off. All 20 HTTP nodes have redirects off. A lost response needs reconciliation. A repeated or inconsistent marker requires human investigation.
- STS-05 can write to Pinecone. The empty namespace branch checks count and validates 15 sections. The copy stops before uploading. The existing-set path performs verification. The original workflow can upload to an empty index.
- The source graphs were checked for hard-coded account references and common secret patterns. Checks on the final JSON found no matching key, bearer token, private key, email, private endpoint, original credential object, source webhook ID or pinned execution data. Scanning cannot exclude every possible secret or unsafe runtime input.

## What changed in the copies

The export came from the nine editor canvases. It preserves workflow names, nodes, node type versions, layouts and connections. It excludes instance metadata, version history, credential bindings, webhook IDs, pinned data, execution history and approval rows. Node and editor field IDs were regenerated. The project tables use names. Fourteen subworkflow calls require local relinking. Service hosts, tenant IDs, the Story type and a real pilot action marker were replaced. The reviewed synthetic descriptions and draft PRD sections remain embedded because the checks use them.

All templates are inactive. The three chats explicitly have public access off. The copies request same-owner subworkflow calls, v1 execution order, no saved success or error runs, no manual execution history and no progress snapshots. Check these settings on import. The templates explicitly select GPT-4.1 Mini, which was implicit in the copied model nodes. Separate locks in the copies stop Jira execution commands and new Pinecone indexing before the write paths. No original node, saved credential, retention setting or Jira record was changed.

## Findings to address before real use

| Area | Observation | Next control |
| --- | --- | --- |
| Execution history | STS-00, STS-07 and STS-08 showed saved manual, successful and failed executions with redaction off. Recorded data could include full learner quotes, draft text, issue details and tool output. | Restrict editor access, choose retention and redaction appropriate to the data, verify pruning and protect audit storage. Test these controls after import. Existing history was left intact. |
| Reviewer identity | The pilot records a private editor execution reference for each approval. The reference identifies a run. It cannot independently establish a named PM or their role. | Bind approval to an authenticated reviewer, check the role and retain a protected audit record. Keep public chat off. |
| Service boundaries | The original embedding URL used HTTP. Trust and isolation of that network were not verified. Model input can include learner text. A credential used for a project-filtered query may have wider access. | Verify transport and endpoint ownership, require protected transport across networks, minimize inputs, restrict credential destinations and recheck scopes and expiry. |
| Portability | The catalog is specific to 13 synthetic issues including a verified STS-13 label. Seven table names are resolved within the project. | Use a clean project and an isolated board. Verify mappings, baseline integrity and the optional write_rejection field. Start with empty case and approval tables for a new demo. |
| Recovery and concurrency | This review inspected reservation, receipt and marker checks. It did not test live concurrent writes or a multi-user deployment. | Exercise simultaneous decisions, timeouts and duplicate detection in a dedicated sandbox before enabling external changes. Never retry an uncertain POST directly. |

## Verification record

The structure check verified the graph, connections, declared roles, subworkflow input keys, destination allowlist, write paths and selected secret patterns. Node.js parsed all 80 Code nodes and ran 37 simulated assertions, including approval rejection, expiry, changed draft handling, incomplete search, duplicate markers, uncertain responses and the distribution locks. The controlled scenarios use synthetic objects, including a stand-in label for the local catalog. No external services were called in these checks. They do not establish live import compatibility, token validity or production safety.

For the original platform guidance see [n8n workflow export](https://docs.n8n.io/workflows/export-import/), [workflow settings](https://docs.n8n.io/workflows/settings/) and [Chat Trigger](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-langchain.chattrigger/).
