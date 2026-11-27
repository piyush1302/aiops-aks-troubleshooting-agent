import argparse
import json
from dataclasses import asdict
from agent.correlator import PodTelemetry, diagnose_pod


def build_sample_snapshot(pod: str, namespace: str) -> PodTelemetry:
    return PodTelemetry(
        pod_name=pod,
        namespace=namespace,
        phase="Running",
        restart_count=6,
        waiting_reason="CrashLoopBackOff",
        last_exit_code=137,
        events=["Back-off restarting failed container", "OOMKilled in previous termination"],
        memory_utilization_pct=98.4,
        cpu_throttling_pct=14.2,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="AIOps AKS Root-Cause Diagnostic CLI")
    parser.add_argument("--pod", required=True, help="Target Kubernetes pod name")
    parser.add_argument("--namespace", default="workloads-prod", help="Target namespace")
    args = parser.parse_args()

    snapshot = build_sample_snapshot(args.pod, args.namespace)
    report = diagnose_pod(snapshot)
    print(json.dumps(asdict(report), indent=2))


if __name__ == "__main__":
    main()
