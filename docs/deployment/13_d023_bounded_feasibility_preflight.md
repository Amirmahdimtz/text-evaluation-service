# D-023 — Bounded synthetic feasibility preparation and execution gates

2026-12-06 · **D-023 CONFIRMED / PREPARATION IN_PROGRESS / RENTAL NO_GO / LIVE NOT AUTHORIZED**.

Owner approved the sequence amendment. This document controls the limited exception to D-021/D-022 no-rental rule, not a Stage11 PASS. Use the already verified code SHA `04f050acd650de0c72b08549c91bcdefb5d6fd42` (nine CI workflows; 868 full regression tests). Later docs-only commits do not imply a new test run. No dependency or production configuration change. No customer data, no shared workload, no external inference.

## 1. Before booking — F0 checklist

| Gate | Required evidence | State |
|---|---|---|
| F0-01 | Owner decision for synthetic-only feasibility, 2 models x 2 contracts, 80 generation dispatches max | PASS (D-023) |
| F0-02 | Pinned public inventory, acquired exact bytes, file checksums and approval/legal record for both models, independently verified against upstream metadata where available | PARTIAL (inventory below; no bytes acquired) |
| F0-03 | Reviewed fixed runtime image digest/platform, package/OS vulnerability and license review, GPU/driver compatibility documented, offline kernel/cache dependencies and tested launch configuration | PARTIAL (candidate below; digest and scan OPEN) |
| F0-04 | Approved artifact acquisition/transfer and isolated destination design, precomputed full-template token budget for both contracts and models, private evidence storage | OPEN |
| F0-05 | Written provider quote: exact exclusive GPU/usable VRAM, CPU/RAM/free disk, OS/driver, container support, host/network control, billing/transfer/storage/tax and shutoff policy | OPEN |
| F0-06 | Owner approves specific offer, currency, maximum all-inclusive spend, reservation duration, operator, no-egress controls and bounded live scope | OPEN |

Only after F0 complete can the owner authorize booking. Actual hardware identity and isolation tests are necessarily on the provisioned host (F1); documentary provider claims alone do not satisfy F1. Do not book merely because D-023 is confirmed.

## 2. Pinned public artifact inventory (desk verification)

Both pinned trees list Apache-2.0. Preserve LICENSE and README alongside config and tokenizer artifacts. Exact public tree links:

- https://huggingface.co/Qwen/Qwen2.5-7B-Instruct/tree/a09a35458c702b33eeacc393d103063234e8bc28 — 15.2 GB displayed; four shards.
- https://huggingface.co/Qwen/Qwen3-14B/tree/40c069824f4251a91eefaf281ebe4c544efd3e18 — 29.6 GB displayed; eight shards.

Total ~44.8 decimal GB, rounded public sizes, not a disk usage or verified byte count. Both require the following eight non-weight files: LICENSE, README.md, config.json, generation_config.json, merges.txt, tokenizer.json, tokenizer_config.json, vocab.json, plus model.safetensors.index.json (nine files total). Model 1 expects model-00001-of-00004.safetensors through model-00004-of-00004.safetensors; model 2 expects model-00001-of-00008.safetensors through model-00008-of-00008.safetensors. Exclude .gitattributes from serving payload; retain public revision metadata separately. No pickle, executable repository code or mutable main revisions.

On an independently authorized acquisition workstation, use approved version-pinned acquisition tooling (Hugging Face CLI version to be recorded), e.g. the `hf download` command with exact repo, `--revision`, `--local-dir` to a new dedicated directory and explicit file allowlist from the preceding inventory. No network downloads in serving runtime. The existing `stage11_serving_artifact_match.py` compares config/tokenizer bytes only and is insufficient for weight provenance. Before transfer: verify exact shard index/filenames, size and SHA-256 per regular file against trusted upstream data where available, reject unexpected files and links; freeze a canonical sorted inventory of relative filename, size_bytes and sha256 with source repository and revision; hash the canonical inventory and separately the tokenizer subset, approve and protect manifest independently of payload. On destination, repeat checks against the approved immutable manifest; verify effective served paths and active runtime separately. Do not hash download cache metadata or use an untrusted self-generated manifest as proof of upstream authenticity. Public API inventory query could not be retrieved during desk review; do not invent SHA-256 values. No bytes received.

## 3. Runtime compatibility shortlist

Candidate for review: `vllm/vllm-openai:v0.34.0`, CUDA 13.0; release notes identify PyTorch 2.14 and CUDA 13-only artifacts from the preceding release family. The tag is not an immutable approved image. Official sources:
- https://github.com/vllm-project/vllm/releases
- https://github.com/vllm-project/vllm/security/advisories
- https://docs.nvidia.com/cuda/archive/13.0.1/cuda-toolkit-release-notes/index.html
- https://docs.vllm.ai/en/v0.34.0/usage/security/

CUDA 13 requires the R580-or-newer driver family for ordinary minor-version compatibility; exact image/kernel/architecture compatibility can require more. Historical R570 driver is not an acceptable assumed match. Require the exact supported host driver and GPU compute capability, pinned Linux amd64 image digest, full image SBOM/security and license review, actual vLLM/CUDA/PyTorch/Transformers/xgrammar versions and approved offline dependencies. No mutable latest tag, old 0.10.2 fallback or blind CUDA driver update. Final runtime selection OPEN.

vLLM API-key protection does not cover every route. Use dedicated instance, deny-by-default ingress/egress, loopback-only client path and restricted service network/route allowlist for /v1/models and /v1/chat/completions. No unauthenticated inference or operational endpoint accessible to untrusted clients; verify actual auth negatives without generation. No developer mode, remote-code trust, tool execution, arbitrary adapters or public serving. Restrict process/container access, immutable read-only model mounts, no real secrets in arguments/logs or source. Offline flags do not replace firewall and packet evidence. Freeze launch arguments only after pinned image CLI inspection; do not assume prior version flags still work. Tokenizer and chat template preflight must calculate actual request budget for V1/V2, with common approved context cap (8192 proposed), explicit thinking behavior and output cap; no generation for tokenization.

## 4. Quote target (not a booking)

Single exclusive 48 GB-class NVIDIA CUDA GPU, 16 vCPU, 64 GiB RAM, 200 GiB free SSD/NVMe, Linux x86_64. Confirm storage sufficient for acquired model files, image/cache, verified copies and evidence. Actual usable GPU memory and driver/architecture must satisfy the reviewed runtime; no GPU sharing. Request quote for at most 6 hours with preparation completed beforehand. Include minimum billing increment, currency, total compute, transfer, storage, tax/fees, termination and retained volumes. The all-inclusive maximum monetary spend is OPEN and must be explicitly approved. Provider must allow verified network isolation and offline artifact import; do not use public inference APIs or claim a private cloud is organizational Production.

## 5. After authorized booking — F1/R1 before inference

Record exact host inventory, exclusive allocation and free resources; verify fixed artifact bytes and active image identity, actual driver/kernel compatibility, model credential isolation, no-egress and untrusted-route denial, safe logging, startup/memory and tokenizer/context budget. No model warmup/generation outside the approved budget; startup may allocate GPU, so must be within the separately authorized host operation. If mandatory evidence is missing or fails, stop and release resources under approved policy. Do not create approval.json with placeholders. Only after owner/operator confirms F1 and live scope, populate the existing private manifest described in docs/ai/06_r0_07_bounded_campaign_runbook.md. Do not commit paths, internal topology, credentials, actual private evidence or approval.json.

## 6. A/B feasibility only

Use exactly the existing R0-07 runner. Default dry run: `python -m scripts.benchmark.run_r0_07_feasibility`. With explicit approved live manifest, execute four unique slots sequentially, two per loaded model. A = three short criteria; B = seventeen generation criteria plus one deterministic novelty abstention, only on qualifying slot. Maximum 20 generation dispatches per slot, 80 total; one in-flight, one attempt, no retries. Per-criterion <=120s, campaign expiry <=160min including inter-slot time; all bounds may be reduced by operator. Metadata requests are separate, no unbudgeted generation. Stop on timeout/transport/identity/security/OOM/resource/budget failure; schema rejection stops that slot under existing runner policy, no retry. Observe server-side completion/cancellation and stop externally if required. Record planned/attempted/valid/failed/not-run, latency, token counts, safe metadata and device snapshots; peak VRAM and true phase timing only with actual instrumentation. No phase C/D or official grade.

R2-A/B result is feasibility only: PASS/FAIL/REASSESSMENT_REQUIRED with evidence, never expert accuracy, R2 full or Stage11 PASS. R0-04-Q, R0-05 independent quality/SLO, R0-08 artifact/runtime/host and budget open; 56 real gates unchanged. Production remains prohibited. No runtime tests executed by this documentation amendment.
