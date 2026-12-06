# R0-08 — Candidate resources, artifact acquisition and bounded rental envelope

2026-12-06 · D-021/D-022 · **PARTIAL / PROPOSAL_ONLY**. This is desk preparation, not permission to acquire a server or run a model. R0-07 offline gate passed; R0-04-Q and R0-05 independent-quality/resource decisions remain open.

## Candidate sources (public metadata only)

Keep the original two model candidates rather than silently replacing either with the historical shared Qwen3-8B-AWQ.

| Slot model | Official repository / immutable upstream revision observed | Parameters | Layers / KV heads / head dim | Weight dtype candidate |
|---|---|---:|---|---|
| 1 | Qwen/Qwen2.5-7B-Instruct @ a09a35458c702b33eeacc393d103063234e8bc28 | 7.62B | 28 / 4 / 128 | BF16 |
| 2 | Qwen/Qwen3-14B @ 40c069824f4251a91eefaf281ebe4c544efd3e18 | 14.8B | 40 / 8 / 128 | BF16 |

[Qwen2.5 pinned files](https://huggingface.co/Qwen/Qwen2.5-7B-Instruct/tree/a09a35458c702b33eeacc393d103063234e8bc28) · [Qwen2.5 config](https://huggingface.co/Qwen/Qwen2.5-7B-Instruct/blob/main/config.json) · [Qwen2.5 card](https://huggingface.co/Qwen/Qwen2.5-7B-Instruct) · [Qwen3 pinned files](https://huggingface.co/Qwen/Qwen3-14B/tree/40c069824f4251a91eefaf281ebe4c544efd3e18) · [Qwen3 config](https://huggingface.co/Qwen/Qwen3-14B/blob/main/config.json) · [Qwen3 card](https://huggingface.co/Qwen/Qwen3-14B). These are explicit public revision candidates, not a claim that the latest revision was selected or that local weights were acquired/verified. Both cards declare Apache-2.0; artifact-specific legal review, upstream file hashes/signatures and destination hashes remain pending. No weight/tokenizer bytes downloaded in this review.

## VRAM calculation and proposed host

Use 8192 total context tokens (prompt + completion, subject to offline tokenizer calculation), one sequence, BF16 KV, no quantization, no simultaneous model load. Formula: weights = params * 2 / 2^30 GiB; KV = 2 * layers * KV heads * head dim * 2 * 8192 / 2^30 GiB. Round only presentation.

| Candidate | Weight GiB | KV GiB | Weight + KV | + illustrative 4 GiB runtime allowance |
|---|---:|---:|---:|---:|
| Qwen2.5-7B | 14.19 | 0.44 | 14.63 | 18.63 |
| Qwen3-14B | 27.57 | 1.25 | 28.82 | 32.82 |

4 GiB is an explicit planning allowance, NOT measured memory or an upper bound. Kernel/activation/graph cache/runtime overhead can exceed it; vLLM may reserve a larger KV cache than one sequence. Proposed initial engineering capacity screen: 80% of actual physical VRAM >= estimated weights + KV + allowance; preserve at least 20% nominal physical headroom and measure startup, reservation and peak before proceeding. This is a conservative planning screen, not proof of capacity, not a guarantee of no OOM or a runtime flag mandate.

A 24 GiB GPU cannot hold Qwen3-14B BF16 weights alone. Use a single exclusive **48 GB-class NVIDIA CUDA GPU** as the first quote target, with actual usable VRAM and driver/runtime/kernel support verified; 80 GB-class only if the approved workload or measured overhead requires it. Proposed host: 16 vCPU, 64 GiB RAM, 200 GiB free SSD/NVMe, Linux x86_64, dedicated instance and no competing GPU workload. These CPU/RAM/storage are provisional engineering allocations, not measured requirements; weights alone total ~41.76 GiB and acquisition + validated copies + runtime images/cache + DB/log/backup require more storage. Confirm actual artifact sizes, extraction/retention, RAM and disk availability before booking. No multi-GPU, AWQ or CPU offload assumed. A 24 GB-only budget would require explicit new candidate/quantization decision and equivalent benchmark; do not silently substitute a quantized model.

## Runtime and acquisition gates

Separate GPU serving image from Python application lock. Historical vLLM 0.10.2 is not a trusted/current deployment pin. [Official release list](https://github.com/vllm-project/vllm/releases) and [security advisories](https://github.com/vllm-project/vllm/security/advisories) reviewed 2026-12-06; the v0.34.0 release is a reference for review, not approved. [GHSA-xgh8-qwjh-q853](https://github.com/vllm-project/vllm/security/advisories/GHSA-xgh8-qwjh-q853) has conflicting affected/patched range metadata at review time; the narrative identifies 0.34.0 as fixed. Do not infer security clearance from one advisory or choose a runtime based solely on a tag. Exact patched supported vLLM/CUDA/PyTorch/Transformers/xgrammar container digest remains OPEN until GPU architecture compatibility, full-image/dependency CVE review and artifact availability verified.

Prepare on an explicitly authorized acquisition workstation before renting: obtain exact pinned revisions with only reviewed safetensors weights/index/config/generation config/tokenizer/chat template/vocabulary/license/notice files; no unreviewed pickle or executable repository code. Record full revision and exact allowlisted inventory, SHA-256 per file, file size, source and approval record; compare against trusted upstream digests where published, hash authenticated manifest, scan image/dependencies and preserve exact image digest/bytes. Transfer through approved channel to isolated storage, verify all bytes again and use read-only artifact mounts; no model download from inference process. Trust remote code disabled; offline flags supplement actual firewall/no-egress, not a substitute. Keep model serving credential enforcement, loopback-only API, no arbitrary route exposure, telemetry/request logging disabled or redacted. Do not log prompts or raw responses. Restrict model/API access to authorized operators. Do not reuse existing shared server artifacts without proof and authorization.

For R0-07 approval.json, use distinct safe served model IDs (e.g. candidate-1 and candidate-2), not mutable directory aliases; set revision to exact upstream SHA, artifact_sha256 to digest of canonical full verified inventory manifest, tokenizer_sha256 to canonical tokenizer-file inventory digest and runtime_sha256 to verified immutable image digest without sha256 prefix. Existing comparison utility stage11_serving_artifact_match.py only compares local tokenizer/config and cannot attest weights or active runtime. Record actual served path/image by independently trusted deployment record. No placeholder hashes accepted for live authorization. Verify tokenized full request/template/schema budget before choosing max_output_tokens and common context cap; 8192 proposed, actual output token cap OPEN. Same runtime/settings for both contracts and sequential candidates; explicit thinking policy verified against both tokenizers. No automatic fallback.

## Bounded first trial quote request (not a booking)

Proposed maximum exclusive reservation: **6 hours**, conditional on both models and runtime artifacts prepared before rental, no long corpus or load testing. Allocate up to 2h40m for the R0-07 A/B campaign (absolute UTC expiry enforced by runner across the same directory, including time between slots), remaining 3h20m planning allowance for provisioning, preflight, model loading before campaign, verification, export and shutdown. Earlier theoretical 160-minute sum of request caps excludes setup; implemented expiry is stricter and may terminate before 80 requests. Record unstarted criteria, no automatic extension or retry. Phase C/D and real protected E2E/R5 need separate workload budgets. Resource stop on OOM, unexpected resource/identity, missing GPU snapshots, security/no-egress failure, budget expiry or operator alert; client cancellation alone is not proof GPU execution stopped.

Quote actual provider, currency, GPU allocation, hourly/minimum billing, CPU/RAM/storage/transfer/tax, no hidden charges; compare all-inclusive price to owner-approved cost ceiling. If billed hourly without a minimum, proposed quote ceiling arithmetic = 6 * all-inclusive hourly GPU/host rate + additional storage/transfer/tax; avoid double counting. Provider, rates, billing increments, approved total spending, approved time and host authorization all OPEN. No price claim, no reservation made. No server purchase until full original R0 gate or explicit separately approved bounded feasibility amendment. Independent quality acceptance remains blocked without expert reference; Stage11 and 12 remain blocked/not started.

## R0-08 disposition

PARTIAL: two upstream candidates pinned at desk-review level, theoretical resource estimate, isolation/artifact and bounded quote plan prepared. Actual approved runtime/image, artifact inventory/hash, verified host and budget/permission still missing. No model selected, no server or GPU operation, no runtime tests executed in this documentation change. Independent R0-09 review can proceed under D-022, but it cannot approve rental or final release while these gates are open.
