import time
from typing import Dict, Any, List

class MetricsCollector:
    """Collects and aggregates AI execution and retry metrics across a pipeline execution."""

    def __init__(self):
        self.total_retries = 0
        self.total_provider_switches = 0
        self.ai_execution_time = 0.0
        self.final_provider = ""
        self.final_model = ""
        self.retry_delays: List[float] = []

    def record_retry(self, delay: float) -> None:
        """Records a retry attempt with its delay."""
        self.total_retries += 1
        self.retry_delays.append(delay)

    def record_switch(self) -> None:
        """Records a provider or model failover switch."""
        self.total_provider_switches += 1

    def record_execution(self, elapsed: float, provider: str, model: str) -> None:
        """Records a successful execution latency and updates final endpoint metadata."""
        self.ai_execution_time += elapsed
        self.final_provider = provider
        self.final_model = model

    def get_average_retry_delay(self) -> float:
        """Calculates the average retry delay across all recorded retries."""
        if not self.retry_delays:
            return 0.0
        return sum(self.retry_delays) / len(self.retry_delays)

    def reset(self) -> None:
        """Resets the metrics collector for a new run."""
        self.total_retries = 0
        self.total_provider_switches = 0
        self.ai_execution_time = 0.0
        self.final_provider = ""
        self.final_model = ""
        self.retry_delays.clear()

    def get_report(self) -> Dict[str, Any]:
        """Generates the metrics summary dictionary matching the pipeline report format."""
        return {
            "total_retries": self.total_retries,
            "total_provider_switches": self.total_provider_switches,
            "execution_time": round(self.ai_execution_time, 2),
            "final_provider": self.final_provider,
            "final_model": self.final_model,
            "average_retry_delay": round(self.get_average_retry_delay(), 2)
        }

# Global metrics tracker instance
METRICS = MetricsCollector()
