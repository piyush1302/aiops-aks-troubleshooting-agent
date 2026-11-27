from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class PodTelemetry:
    """Normalized Kubernetes pod, event, and Prometheus metric snapshot."""

    pod_name: str
    namespace: str
    phase: str
    restart_count: int = 0
    waiting_reason: Optional[str] = None
    last_exit_code: Optional[int] = None
    events: List[str] = field(default_factory=list)
    memory_utilization_pct: float = 0.0
    cpu_throttling_pct: float = 0.0


@dataclass
class DiagnosisReport:
    """Correlated AIOps root-cause diagnosis and remediation recommendation."""

    pod_name: str
    namespace: str
    root_cause: str
    severity: str
    confidence: float
    evidence: List[str]
    remediation_steps: List[str]


def diagnose_pod(telemetry: PodTelemetry) -> DiagnosisReport:
    """Correlate AKS pod telemetry and Prometheus metrics into a structured RCA."""
    events_joined = " ".join(telemetry.events).lower()

    if (
        telemetry.last_exit_code == 137
        or "oomkilled" in events_joined
        or telemetry.memory_utilization_pct >= 95.0
    ):
        return DiagnosisReport(
            pod_name=telemetry.pod_name,
            namespace=telemetry.namespace,
            root_cause="Container OOMKilled due to memory limit exhaustion",
            severity="HIGH",
            confidence=0.95,
            evidence=[
                f"last_exit_code={telemetry.last_exit_code}",
                f"memory_utilization_pct={telemetry.memory_utilization_pct:.1f}%",
                f"restarts={telemetry.restart_count}",
            ],
            remediation_steps=[
                "Inspect heap/RSS growth in Dynatrace or Prometheus container_memory_working_set_bytes.",
                "Increase memory request/limit in Helm values overlay via GitOps PR.",
                "Configure memory-based HPA or VerticalPodAutoscaler (VPA) recommendation mode.",
            ],
        )

    if telemetry.waiting_reason in {"ImagePullBackOff", "ErrImagePull"} or "acr" in events_joined:
        return DiagnosisReport(
            pod_name=telemetry.pod_name,
            namespace=telemetry.namespace,
            root_cause="Container image pull failure from Azure Container Registry",
            severity="HIGH",
            confidence=0.92,
            evidence=[
                f"waiting_reason={telemetry.waiting_reason}",
                "ACR pull or Private Endpoint DNS failure detected in events.",
            ],
            remediation_steps=[
                "Verify AKS kubelet Managed Identity has AcrPull role assignment on target ACR.",
                "Validate privatelink.azurecr.io resolution via Hub Private DNS Zone.",
                "Confirm immutable image tag exists in ACR and was promoted by CI pipeline.",
            ],
        )

    if telemetry.waiting_reason == "CrashLoopBackOff" or telemetry.restart_count >= 3:
        return DiagnosisReport(
            pod_name=telemetry.pod_name,
            namespace=telemetry.namespace,
            root_cause="Application startup failure causing CrashLoopBackOff",
            severity="HIGH",
            confidence=0.88,
            evidence=[
                f"waiting_reason={telemetry.waiting_reason}",
                f"last_exit_code={telemetry.last_exit_code}",
                f"restarts={telemetry.restart_count}",
            ],
            remediation_steps=[
                "Review previous container logs (`kubectl logs --previous`) for config/secret errors.",
                "Check Azure Key Vault CSI SecretProviderClass mount and Workload Identity client ID.",
                "Verify startupProbe/livenessProbe initialDelaySeconds against cold-start latency.",
            ],
        )

    if telemetry.phase == "Pending" or "insufficient" in events_joined or "subnet" in events_joined:
        return DiagnosisReport(
            pod_name=telemetry.pod_name,
            namespace=telemetry.namespace,
            root_cause="Pod scheduling blocked by node capacity, taints, or Azure CNI IP exhaustion",
            severity="MEDIUM",
            confidence=0.86,
            evidence=[f"phase={telemetry.phase}", *telemetry.events[:3]],
            remediation_steps=[
                "Inspect Cluster Autoscaler logs and AKS node pool max-count headroom.",
                "Verify Azure CNI subnet free IP addresses and pod CIDR allocation.",
                "Audit nodeAffinity and tolerations in the Helm deployment template.",
            ],
        )

    return DiagnosisReport(
        pod_name=telemetry.pod_name,
        namespace=telemetry.namespace,
        root_cause="Pod healthy — no active fault signature detected",
        severity="INFO",
        confidence=0.99,
        evidence=[f"phase={telemetry.phase}", f"restarts={telemetry.restart_count}"],
        remediation_steps=["Continue baseline Prometheus & Azure Monitor AMA telemetry collection."],
    )
