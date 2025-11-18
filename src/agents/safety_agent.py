# src/agents/safety_agent.py
import json, uuid, os
from datetime import datetime
from src.observability import log_event

PENDING_FILE = os.path.join('..','data','pending_approvals.jsonl')

class SafetyAgent:
    """
    Rule-based severity classifier.
    If severity == 'Critical' -> create pending approval op stored in PENDING_FILE.
    """
    def __init__(self, pending_file=PENDING_FILE, area_threshold=2000, score_threshold=0.7):
        self.pending_file = pending_file
        self.area_threshold = area_threshold
        self.score_threshold = score_threshold
        os.makedirs(os.path.dirname(self.pending_file), exist_ok=True)
        open(self.pending_file, 'a').close()

    def evaluate(self, detection, image_id=None):
        score = float(detection.get('score', 0.0))
        area = int(detection.get('area', 0))
        if score >= self.score_threshold and area >= self.area_threshold:
            severity = 'Critical'
        elif score >= 0.5:
            severity = 'Medium'
        else:
            severity = 'Low'

        # Log the classification
        try:
            log_event(detection.get("trace_id"), "safety_agent", "severity_classified", {
                "severity": severity,
                "score": score,
                "area": area
            })
        except Exception:
            pass

        result = {'severity': severity, 'score': score, 'area': area}

        if severity == 'Critical':
            op = {
                'op_id': str(uuid.uuid4()),
                'timestamp': datetime.utcnow().isoformat() + 'Z',
                'image_id': image_id,
                'detection': {
                    'bbox': detection.get('bbox'),
                    'score': score,
                    'area': area,
                    'trace_id': detection.get('trace_id')
                },
                'status': 'pending'
            }
            with open(self.pending_file, 'a') as f:
                f.write(json.dumps(op) + '\n')

            # Log pending approval creation
            try:
                log_event(detection.get("trace_id"), "safety_agent", "critical_pending_approval", {"op_id": op["op_id"]})
            except Exception:
                pass

            result['wait_for_approval'] = True
            result['op_id'] = op['op_id']
        else:
            result['wait_for_approval'] = False

        return result

    def list_pending(self):
        with open(self.pending_file, 'r') as f:
            return [json.loads(l) for l in f if l.strip()]

    def approve(self, op_id, approver='human_reviewer'):
        lines = []
        approved = None
        with open(self.pending_file, 'r') as f:
            for l in f:
                if not l.strip(): continue
                rec = json.loads(l)
                if rec.get('op_id') == op_id:
                    rec['status'] = 'approved'
                    rec['approved_by'] = approver
                    rec['approved_at'] = datetime.utcnow().isoformat() + 'Z'
                    approved = rec
                else:
                    lines.append(l)
        with open(self.pending_file, 'w') as f:
            for l in lines:
                f.write(l)

        if approved:
            try:
                log_event(op_id, "safety_agent", "approval_granted", {"op_id": op_id, "approved_by": approver})
            except Exception:
                pass

        return approved
