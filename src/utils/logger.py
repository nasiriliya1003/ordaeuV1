
"""Structured append-only logger. Each line is valid JSON."""
import json
import time
from datetime import datetime
from pathlib import Path


class ORDAEULogger:
    def __init__(self, log_dir: str = "logs"):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.log_file = self.log_dir / f"ordaeu_{datetime.now().strftime('%Y%m%d')}.jsonl"
        self._t0: float = 0.0

    def start_turn(self, user_input: str):
        self._t0 = time.perf_counter()
        self._write("turn_start", {"input": user_input[:200]})

    def end_turn(self, response: str):
        ms = round((time.perf_counter() - self._t0) * 1000)
        self._write("turn_end", {"length": len(response), "ms": ms})

    def log_tool_call(self, tool: str, args: dict, success: bool):
        self._write("tool_call", {"tool": tool, "args": str(args)[:200], "ok": success})

    def log_metrics(self, metrics: dict):
        self._write("metrics", metrics)

    def log_adaptation(self, trigger: str, action: str, success: bool):
        self._write("adaptation", {"trigger": trigger, "action": action, "ok": success})

    def log_memory_write(self, data_type: str, importance: float, persisted: bool):
        self._write("memory", {"type": data_type, "imp": importance, "saved": persisted})

    def log_warning(self, message: str):
        self._write("warning", {"msg": message})

    def _write(self, event: str, data: dict):
        record = {"ts": datetime.now().isoformat(), "event": event, **data}
        with open(self.log_file, "a") as f:
            f.write(json.dumps(record) + "\n")
