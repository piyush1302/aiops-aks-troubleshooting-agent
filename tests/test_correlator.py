from agent.correlator import PodTelemetry, diagnose_pod


def test_diagnoses_oom_killed_pod() -> None:
    report = diagnose_pod(
        PodTelemetry(
            pod_name="api-01",
            namespace="workloads-prod",
            phase="Running",
            restart_count=4,
            waiting_reason="CrashLoopBackOff",
            last_exit_code=137,
            memory_utilization_pct=97.5,
        )
    )
    assert report.severity == "HIGH"
    assert "OOMKilled" in report.root_cause
    assert report.confidence >= 0.9


def test_diagnoses_acr_image_pull_failure() -> None:
    report = diagnose_pod(
        PodTelemetry(
            pod_name="worker-02",
            namespace="workloads-prod",
            phase="Pending",
            waiting_reason="ImagePullBackOff",
            events=["Failed to pull image from entprodacr01.azurecr.io"],
        )
    )
    assert report.severity == "HIGH"
    assert "Azure Container Registry" in report.root_cause


def test_diagnoses_healthy_pod() -> None:
    report = diagnose_pod(
        PodTelemetry(
            pod_name="web-01",
            namespace="workloads-prod",
            phase="Running",
            restart_count=0,
            memory_utilization_pct=42.0,
        )
    )
    assert report.severity == "INFO"
