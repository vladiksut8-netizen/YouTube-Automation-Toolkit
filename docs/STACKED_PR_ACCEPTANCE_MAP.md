# AI Agent Hub stacked PR acceptance map

Checked: 2026-12-31
Repository source of truth: live GitHub PR metadata, GitHub Compare API, commit-specific workflow runs, Issue #3, and the Roadmap proposal in PR #18.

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

## Corrected branch comparisons

The previous 2026-12-28 table incorrectly mixed per-PR comparisons with stacked-branch comparisons. Re-running GitHub Compare API on 2026-12-31 against each PR's own recorded Base SHA and Head SHA returned **ahead with zero behind** for all seven individual PR comparisons. This does not establish that each PR's base is aligned to the preceding PR's head; that separate check is recorded below.

| Base SHA → Head SHA | Status | Ahead | Behind |
|---|---|---:|---:|
| #8: 3c463ad54d1093a2ad489aa7400f4f6811fb15a2 → 9d6ad292f90d4b3fb7a6f5dcee662adb91c35703 | ahead | 6 | 0 |
| #9: 36c041c4cdcb7219c36860ca032bd13f0caeb323 → f60fa0e3c0bb46043bc45e177225c69c977b1241 | ahead | 13 | 0 |
| #10: 6bf3857ecee85beffd4f7445824d512e9e287414 → a0876719017da40e352e943a8be966970c5104a1 | ahead | 17 | 0 |
| #11: 0e200a7514b40c1ca9939460f0f398df22a8324e → e465e302ee3045418f243272312c827bb6b72466 | ahead | 10 | 0 |
| #12: e465e302ee3045418f243272312c827bb6b72466 → d670a9f95b15fef60abd2b98c4111e5f8583304c | ahead | 8 | 0 |
| #13: d670a9f95b15fef60abd2b98c4111e5f8583304c → 68f040c6bac87ef495e1f7a8f9d9676338778d76 | ahead | 3 | 0 |
| #14: 68f040c6bac87ef495e1f7a8f9d9676338778d76 → 23dfe88fb32246e37d6a5c858d1060b3f5bea08a | ahead | 2 | 0 |

Interpretation of the per-PR table:
- Each PR head is ahead of its own recorded base with zero commits behind.
- This is not a stacked-chain alignment check and does not contradict the separate stale-base findings below.
- This does not approve merges or prove the final combined tree is correct. Continue reviewing per-file diffs and tests.
- Repeated edits in README.md, ROADMAP.md, agent_hub/__main__.py, tests/test_agent_hub.py, and workflow configuration are review hotspots, not proof of duplicate or faulty functionality.
- PR #8 is six commits ahead of its recorded main base, with no behind commits.
- PR #9–#14 each have a successful Agent Hub offline workflow on their exact recorded Head SHA. PR #8 has no workflow run on its exact Head SHA.


## Stacked base alignment — separate check (2026-12-31)

The following comparisons check whether each downstream PR's recorded Base SHA exactly matches, or descends from, the preceding PR's Head SHA. This is distinct from comparing each PR's own base to its own head.

| Predecessor Head → Downstream Base | Status | Ahead | Behind |
|---|---|---:|---:|
| #8 head 9d6ad292f90d4b3fb7a6f5dcee662adb91c35703 → #9 base 36c041c4cdcb7219c36860ca032bd13f0caeb323 | behind | 0 | 4 |
| #9 head f60fa0e3c0bb46043bc45e177225c69c977b1241 → #10 base 6bf3857ecee85beffd4f7445824d512e9e287414 | behind | 0 | 1 |
| #10 head a0876719017da40e352e943a8be966970c5104a1 → #11 base 0e200a7514b40c1ca9939460f0f398df22a8324e | behind | 0 | 1 |
| #11 head e465e302ee3045418f243272312c827bb6b72466 → #12 base e465e302ee3045418f243272312c827bb6b72466 | identical | 0 | 0 |
| #12 head d670a9f95b15fef60abd2b98c4111e5f8583304c → #13 base d670a9f95b15fef60abd2b98c4111e5f8583304c | identical | 0 | 0 |
| #13 head 68f040c6bac87ef495e1f7a8f9d9676338778d76 → #14 base 68f040c6bac87ef495e1f7a8f9d9676338778d76 | identical | 0 | 0 |

Direct predecessor-head to downstream-head comparisons also return diverged for #8→#9 (13 ahead / 4 behind), #9→#10 (17 ahead / 1 behind), and #10→#11 (10 ahead / 1 behind). Therefore the first three downstream PR bases are stale relative to their predecessor PR heads. GitHub currently reports each individual PR as mergeable, but that does not make the stack bases aligned. Do not mechanically retarget or rebase: first inspect the exact commits and per-file patches, then decide on a reviewed stacking correction.

PRs #11→#12, #12→#13, and #13→#14 have exact base/head SHA matches and are aligned.

## Exact CI evidence

| PR | Head SHA | Workflow run | Conclusion |
|---|---|---:|---|
| #9 | f60fa0e3c0bb46043bc45e177225c69c977b1241 | 46419492564 | success |
| #10 | a0876719017da40e352e943a8be966970c5104a1 | 46419500351 | success |
| #11 | e465e302ee3045418f243272312c827bb6b72466 | 46419506368 | success |
| #12 | d670a9f95b15fef60abd2b98c4111e5f8583304c | 46581906953 | success |
| #13 | 68f040c6bac87ef495e1f7a8f9d9676338778d76 | 47102646586 | success |
| #14 | 23dfe88fb32246e37d6a5c858d1060b3f5bea08a | 48528774139 | success |

The live 2026-12-31 connector check returned those exact workflow runs with conclusion success. PR #20's documentation commit has no PR-triggered workflow run. PR #8 had no run. PR #6's exact audit SHA also had no PR-triggered workflow run. Analyzer PR #4 and #5 each had successful exact-SHA workflow runs: #4 run 46364458555 and #5 run 46323857836.

These are GitHub-hosted CI results, not tests on the owner's computer and not proof that Ollama/Qwen ran locally.

## Review hotspots and security details

- Review the complete resulting tree across #8–#14, especially README.md, ROADMAP.md, agent_hub/__main__.py, agent_hub/core.py, agent_hub/github_issues.py, agent_hub/ollama_adapter.py, tests/test_agent_hub.py, and .github/workflows/agent-hub-tests.yml.
- PR #11's exact adapter SHA e465e302... creates an opener with redirect blocking but does not explicitly disable environment proxies. PR #12's exact adapter SHA d670a9f9... adds ProxyHandler({}) alongside _NoRedirect. Preserve this hardening.
- PR #13 adds proxy-free/redirect-blocked GitHub Intake transport; PR #14 adds canonical Issue URL provenance checks. Preserve both in the final tree.
- The Ollama adapter must remain explicitly invoked, loopback-only, proxy-free, redirect-blocked, bounded, and must not execute model output.
- Re-run the workflow on the final candidate SHA(s).
- Keep all PRs open and unmerged until a human review decision.

## Separate workstreams

- Windows preflight PRs #15–#17 and diagnostics PR #19 are supporting local-verification work; they do not prove local execution. No current-Head CI evidence for those PRs was confirmed in this check.
- Analyzer Issue #1 / PRs #4–#6 remain a separate safety track. PR #4 and #5 overlap in analyzer source, tests, workflow, and README; do not merge both unchanged.
- Issue #7 remains a separate Analyzer P1 follow-up.

## Current decision

No PR was retargeted, rebased, merged, closed, or deleted during this review. No changes were made to main. No additional providers or paid services were connected. This document is a review map only; it does not approve or perform any merge.
