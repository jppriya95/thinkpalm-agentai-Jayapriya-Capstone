import json
import os
from datetime import datetime
from typing import Dict, List, Any

MEMORY_FILE = os.path.join(os.path.dirname(__file__), "cbu_taas_long_term_memory.json")


class LongTermMemory:
    """Persists prior CBU TAAS test runs, covered scenarios, and defect signatures."""

    def __init__(self, filepath: str = MEMORY_FILE):
        self.filepath = filepath
        if not os.path.exists(self.filepath):
            self._seed_initial_memory()

    def _seed_initial_memory(self) -> None:
        seed_data = {
            "project": "CBU TAAS - Telecom Billing & VoIP Gateway",
            "runs": [
                {
                    "run_id": "RUN-2026-101",
                    "timestamp": "2026-11-20T10:15:00",
                    "module": "VoIP SIP Trunk & Billing CDR",
                    "covered_cases": [
                        "test_valid_cdr_post_200",
                        "test_invalid_msisdn_400"
                    ],
                    "known_defects": [
                        "HTTP 504 Gateway Timeout on /api/v1/billing/cdr/batch when payload > 500 records",
                        "SIP 408 Request Timeout during IMS registration fallback"
                    ],
                    "coverage_score": 45
                }
            ]
        }
        with open(self.filepath, "w", encoding="utf-8") as f:
            json.dump(seed_data, f, indent=2)

    def load_history(self) -> Dict[str, Any]:
        with open(self.filepath, "r", encoding="utf-8") as f:
            return json.load(f)

    def get_context_summary(self) -> str:
        data = self.load_history()
        runs = data.get("runs", [])
        if not runs:
            return "No prior CBU TAAS test runs found."

        lines = [f"Total Prior Runs: {len(runs)}"]
        for r in runs[-3:]:  # Last 3 runs for context window hygiene
            lines.append(
                f"- [{r['run_id']} | {r['timestamp']}] Module: {r['module']} | "
                f"Coverage: {r['coverage_score']}% | "
                f"Covered: {', '.join(r['covered_cases'])} | "
                f"Known Issues: {'; '.join(r['known_defects'])}"
            )
        return "\n".join(lines)

    def save_run(
        self,
        module: str,
        covered_cases: List[str],
        known_defects: List[str],
        coverage_score: int,
    ) -> Dict[str, Any]:
        data = self.load_history()
        run_id = f"RUN-2026-{101 + len(data['runs'])}"
        entry = {
            "run_id": run_id,
            "timestamp": datetime.now().isoformat(timespec="seconds"),
            "module": module,
            "covered_cases": covered_cases,
            "known_defects": known_defects,
            "coverage_score": coverage_score,
        }
        data["runs"].append(entry)
        with open(self.filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        return entry
