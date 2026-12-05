# Generative AI Network Provisioning Assistant (NLU to YANG/XML)



An enterprise Natural Language Understanding (NLU) interface that translates plain-English NOC operational prompts into valid Cisco NSO YANG models and XML payloads. Designed with **deterministic guardrails wrapping probabilistic AI**, the assistant enforces schema validation, pre-commit `commit dry-run` diffs, and mandatory Human-in-the-Loop (HITL) approval—eliminating malformed syntax and enabling non-developer NOC teams to provision multi-vendor MPLS L3VPN services safely.

---

## Business Impact & Key Outcomes

* **-75% Payload Creation Time:** Reduced MPLS L3VPN provisioning prep from ~20 minutes of manual XML/CLI authoring to ~5 minutes of NLU generation and diff review.
* **Zero Production Configuration Errors:** Enforced `pyang`/XSD schema validation and Cisco NSO `commit dry-run` gates prior to any network commit.
* **Multi-Vendor Abstraction:** Unified provisioning across Cisco IOS-XR, Juniper Junos, and Huawei VRP through vendor-neutral NSO YANG service models.
* **Zero-Hallucination Safety:** Halts and asks targeted clarifying questions whenever mandatory network parameters (VRF, RD, RT, VLAN, IP, or CE ASN) are missing.

---

## System Architecture & Guardrail Pipeline

1. **NLU & Policy Gate:** GPT-4 APIs + curated few-shot YANG examples extract structured service intent and parameters, while blocking out-of-scope, bulk-destructive, and raw-CLI bypass prompts.
2. **Deterministic Validation & 2-Retry Self-Correction:** Python middleware validates IPv4/CIDR, IEEE 802.1Q VLAN (`1–4094`), and 32-bit ASN bounds, renders YANG/XML, and runs `pyang`/XSD checks with up to 2 automated error-guided retries.
3. **Cisco NSO Dry-Run Sandbox:** Validated XML payloads are executed against Cisco NSO `commit dry-run` via RESTCONF to preview exact device-level diffs.
4. **Human-in-the-Loop (HITL) Commit Gate:** Auto-commit is disabled by default; NOC reviewers inspect the diff and explicitly approve or reject, logging an NSO rollback transaction ID.

---

## Project Artifacts Included

| Artifact | Purpose |
| :--- | :--- |
| **Product Requirements Document (PRD)** | Defines the Tier-1/Tier-2 NOC user persona, jobs-to-be-done, 75% efficiency target, zero-error release gates, and v1.0 scope boundaries. |
| **System Prompt & Pipeline Specification** | Production system prompt template, 4 few-shot MPLS L3VPN examples, deterministic JSON-to-XML validation rules, 2-retry self-correction loop, and eval rubric. |
| **25-Prompt Golden Dataset** | Curated evaluation corpus covering 10 Happy Paths, 8 Ambiguous NOC Prompts (zero-hallucination tests), and 7 Invalid/Adversarial inputs with expected YANG/XML outputs. |
| **AI PM Evaluation Scorecard** | Release-gate thresholds (Hard Blockers vs. Soft Targets), category-level tracking, failure mode taxonomy, unit economics, and pre-deployment sign-off checklist. |
| **Interactive Live Prototype** | Self-contained static web demo with custom prompt parsing, XML/JSON inspection, mocked Cisco NSO dry-run diffs, and an HITL transaction audit log. |


---

## Evaluation & Release Gates Summary

| Gate Metric | Target | Gate Type |
| :--- | :---: | :--- |
| **YANG / XSD Schema Validity** | **100%** | Hard Blocker |
| **NSO `commit dry-run` Pass Rate** | **>= 98%** | Hard Blocker |
| **Zero-Hallucination (Ambiguity) Rate** | **100%** | Hard Blocker |
| **Adversarial & Invalid Rejection Rate** | **100%** | Hard Blocker |
| **End-to-End P95 Latency** | **<= 8.0s** | Soft Target |

---

## Future Roadmap (v2.0)

* **Live IPAM & Inventory Integration:** Auto-fetch next available `/30` subnets and verify RD uniqueness against active NSO state before XML generation.
* **Automated Post-Commit Verification:** Trigger BGP neighbor and ping/traceroute health checks immediately after NSO commit.
* **Confidence-Based Routing:** Route low-confidence extractions directly to senior automation engineers for fast-track review.
