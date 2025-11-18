# src/agents/maintenance_agent.py
import json
import uuid
import time
import os
from src.observability import log_event

# Persist path (project-relative)
HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(HERE)
INCIDENTS_PATH = os.path.join(PROJECT_ROOT, "data", "incidents.jsonl")
os.makedirs(os.path.dirname(INCIDENTS_PATH), exist_ok=True)

class MaintenanceAgent:
    """
    Robust maintenance agent: create_incident accepts either:
      - create_incident(image_path, detection, severity, notes='')
      - create_incident(detection=detection, image_path=..., severity=..., notes=...)
      - create_incident(image_id=..., detection=..., severity=..., notes=...)
    This makes notebook / script calls tolerant to parameter ordering.
    """
    def __init__(self, incidents_file=INCIDENTS_PATH):
        self.incidents_file = incidents_file
        os.makedirs(os.path.dirname(self.incidents_file), exist_ok=True)
        open(self.incidents_file, "a").close()

    def create_incident(self, *args, **kwargs):
        """
        Flexible signature. Supported keywords:
          - image_path or image_id
          - detection
          - severity
          - notes (optional)
        """
        # Normalize inputs
        detection = kwargs.get("detection", None)
        image_path = kwargs.get("image_path", None) or kwargs.get("image_id", None)
        severity = kwargs.get("severity", None)
        notes = kwargs.get("notes", "")

        # also support positional args in common orders:
        # (image_path, detection, severity), (detection, severity), etc.
        if not detection and len(args) >= 1:
            # if first arg looks like a detection dict (has 'bbox' or 'mask' keys)
            maybe = args[0]
            if isinstance(maybe, dict) and ("bbox" in maybe or "mask" in maybe or "score" in maybe):
                detection = maybe
                # shift rest
                rest = args[1:]
                if rest:
                    severity = severity or (rest[0] if isinstance(rest[0], str) else severity)
                    if len(rest) > 1 and not image_path:
                        image_path = rest[1]
            else:
                # assume first arg is image_path
                if not image_path:
                    image_path = str(maybe)
                if len(args) >= 2 and not detection:
                    detection = args[1]
                if len(args) >= 3 and not severity:
                    severity = args[2]

        # final validations
        if detection is None:
            raise TypeError("create_incident requires a detection dict (provide detection=...)")
        if severity is None:
            # default to 'Unknown' rather than error
            severity = "Unknown"

        inc = {
            "incident_id": str(uuid.uuid4()),
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "image_path": image_path,
            "bbox": detection.get("bbox"),
            "severity": severity,
            "score": detection.get("score"),
            "area": detection.get("area"),
            "notes": notes,
            "status": "reported",
            "trace_id": detection.get("trace_id")
        }

        with open(self.incidents_file, "a") as f:
            f.write(json.dumps(inc) + "\n")

        # Observability - safe logging
        try:
            log_event(inc.get("trace_id"), "maintenance_agent", "incident_created", {
                "incident_id": inc["incident_id"],
                "severity": inc["severity"],
                "image_path": inc["image_path"]
            })
        except Exception:
            pass

        return inc

    def list_incidents(self, limit=50):
        with open(self.incidents_file, "r") as f:
            items = [json.loads(l) for l in f if l.strip()]
        return items[-limit:]
