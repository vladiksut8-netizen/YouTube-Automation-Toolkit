# AI Agent Hub stacked PR acceptance map

Checked: 2026-12-28
Repository source of truth: GitHub pull request metadata, commit comparisons, workflow runs, Issue #3, and ROADMAP.md in PR #18.

## Approved sequence

1. Review and safely accept the AI Agent Hub foundation.
2. Verify the first local Qwen worker through Ollama on the owner's computer. CI is not local verification.
3. Design/connect any additional agents only through officially supported interfaces and after separate explicit approval.
4. Integrate YouTube Analyzer as the Hub's first managed project.

The Analyzer P0 track (Issue #1 and PR #6) remains separate; it must not silently reorder the Hub-first sequence.

## PR snapshot

| PR | Head branch | Base branch | Base SHA | Head SHA | State |
|---|---|---|---|---|---|
| #8 | feat/agent-hub-dry-run-mvp | main | 3c463ad54d1093a2ad489aa7400f4f6811fb15a2 | 9d6ad292f90d4b3fb7a6f5dcee662adb91c35703 | open, draft, unmerged |
| #9 | feat/agent-hub-offline-core | feat/agent-hub-dry-run-mvp | 36c041c4cdcb7219c36860ca032bd13f0caeb323 | f60fa0e3c0bb46043bc45e177225c69c977b1241 | open, draft, unmerged |
| #10 | feat/agent-hub-github-intake | feat/agent-hub-offline-core | 6bf3857ecee85beffd4f7445824d512e9e287414 | a0876719017da40e352e943a8be966970c5104a1 | open, draft, unmerged |
| #11 | feat/agent-hub-ollama-local | feat/agent-hub-github-intake | 0e200a7514b40c1ca9939460f0f398df22a8324e | e465e302ee3045418f243272312c827bb6b72466 | open, draft, unmerged |
| #12 | docs/hub-status-and-local-safety-20261201 | feat/agent-hub-ollama-local | e465e302ee3045418f243272312c827bb6b72466 | d670a9f95b15fef60abd2b98c4111e5f8583304c | open, draft, unmerged |
| #13 | fix/github-intake-network-hardening | docs/hub-status-and-local-safety-20261201 | d670a9f95b15fef60abd2b98c4111e5f8583304c | 68f040c6bac87ef495e1f7a8f9d9676338778d76 | open, draft, unmerged |
| #14 | fix/github-issue-url-provenance-20261210 | fix/github-intake-network-hardening | 68f040c6bac87ef495e1f7a8f9d9676338778d76 | 23dfe88fb32246e37d6a5c858d1060b3f5bea08a | open, draft, unmerged |

## Branch comparisons and overlap

GitHub Compare API results:

| Base branch | Head branch | Status | Ahead | Behind |
|---|---|---|---:|---:|
| feat/agent-hub-dry-run-mvp | feat/agent-hub-offline-core | diverged | 13 | 4 |
| feat/agent-hub-offline-core | feat/agent-hub-github-intake | diverged | 17 | 1 |
| feat/agent-hub-github-intake | feat/agent-hub-ollama-local | diverged | 10 | 1 |
| feat/agent-hub-ollama-local | docs/hub-status-and-local-safety-20261201 | ahead | 8 | 0 |
| docs/hub-status-and-local-safety-20261201 | fix/github-intake-network-hardening | ahead | 3 | 0 |
| fix/github-intake-network-hardening | fix/github-issue-url-provenance-20261210 | ahead | 2 | 0 |

Interpretation:
- The #8–#11 stack is not a clean fast-forward chain at the recorded refs. Do not retarget/rebase automatically.
- The comparisons show repeated edits in README.md, agent_hub/__main__.py, tests/test_agent_hub.py, and workflow configuration. These are review hotspots, not proof that the final files are duplicated or incorrect.
- The later #12–#14 stack is a fast-forward sequence at the recorded refs.
- PR #8 compared with its recorded main base is six commits ahead, with no behind commits. Its diff adds the Hub workflow and design docs and updates ROADMAP.md.
- PR #8 has no workflow run on its exact head. PR #9–#14 each have a successful Agent Hub offline workflow on their exact recorded head SHA.

## Exact CI evidence

| PR | Head SHA | Workflow run | Conclusion |
|---|---|---:|---|
| #9 | f60fa0e3c0bb46043bc45e177225c69c977b1241 | 46419492564 | success |
| #10 | a0876719017da40e352e943a8be966970c5104a1 | 46419500351 | success |
| #11 | e465e302ee3045418f243272312c827bb6b72466 | 46419506368 | success |
| #12 | d670a9f95b15fef60abd2b98c4111e5f8583304c | 46581906953 | success |
| #13 | 68f040c6bac87ef495e1f7a8f9d9676338778d76 | 47102646586 | success |
| #14 | 23dfe88fb32246e37d6a5c858d1060b3f5bea08a | 48528774139 | success |

These are GitHub-hosted CI results, not tests on the owner's computer and not proof that Ollama/Qwen ran locally.

## Required review before acceptance

- Review the complete resulting tree across #8–#14, especially README.md, ROADMAP.md, agent_hub/__main__.py, agent_hub/core.py, agent_hub/github_issues.py, agent_hub/ollama_adapter.py, tests/test_agent_hub.py, and .github/workflows/agent-hub-tests.yml.
- Reconcile the three diverged comparisons in #8–#11 while preserving unique changes; do not assume mergeable=true proves stack correctness.
- Verify that the GitHub Intake network restrictions and issue URL provenance checks are present in the final tree.
- Verify the Ollama adapter is explicitly invoked, loopback-only, proxy-free, redirect-blocked, bounded, and does not execute model output.
- Re-run the workflow on the final candidate SHA(s).
- Keep all PRs open and unmerged until a human review decision.

## Separate workstreams

- Windows preflight PRs #15–#17 and diagnostics PR #19 are supporting local-verification work; they do not prove local execution.
- Analyzer Issue #1 / PRs #4–#6 remain a separate safety track. PR #4 and #5 overlap in analyzer source, tests, workflow, and README; do not merge both unchanged.
- Issue #7 remains a separate Analyzer P1 follow-up.

## Current decision

No PR was retargeted, rebased, merged, closed, or deleted during this review. No changes were made to main. This document is a review map only; it does not approve or perform any merge.
