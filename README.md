# AIOps AKS Troubleshooting Agent

An **AIOps diagnostic & root-cause correlation agent** for **Azure Kubernetes Service (AKS)** that fuses Kubernetes Pod/Event telemetry, container restart exit codes, and Prometheus CPU/Memory saturation signals into actionable remediation runbooks and **Microsoft Teams / Slack / PagerDuty** incident payloads.

## Triage Workflow

```mermaid
flowchart LR
    K8S["AKS Events & Pod Status"] --> COR["AIOps Root-Cause<br/>Correlator"]
    PROM["Prometheus Saturation<br/>Metrics"] --> COR
    COR --> RB["Remediation Runbook<br/>Engine"]
    RB --> OUT["Structured RCA +<br/>Teams / PagerDuty Alert"]
```

## Supported Failure Signatures

- `OOMKilled` (`ExitCode 137`) + memory saturation correlation -> recommends cgroup limit tuning, memory leak profiling, and VPA/HPA scaling.
- `CrashLoopBackOff` -> inspects exit code (`1`, `137`, `143`), startup/liveness probe failures, and missing Key Vault / CSI secret mounts.
- `ImagePullBackOff` / `ErrImagePull` -> checks private ACR Private Endpoint DNS resolution, kubelet Managed Identity (`AcrPull`) RBAC, and image tag immutability.
- `Pending` / Scheduling failures -> diagnoses node selector mismatches, taint tolerations, and subnet IP exhaustion on Azure CNI.

## Quickstart

```bash
pip install -e ".[dev]"
pytest
aks-triage --pod order-service-7d9f --namespace workloads-prod
```
