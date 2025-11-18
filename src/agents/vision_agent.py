# src/agents/vision_agent.py
import uuid
import time
from PIL import Image
from src.inference_tool import InferenceTool
from src.observability import log_event

class VisionAgent:
    """Simple VisionAgent that calls InferenceTool and returns structured results."""
    def __init__(self, inference_tool):
        self.tool = inference_tool
        self.name = "vision_agent"

    def run(self, image):
        trace_id = str(uuid.uuid4())
        start = time.time()

        result = self.tool.detect_fault(image)

        end = time.time()
        result["agent"] = self.name
        result["trace_id"] = trace_id
        result["inference_time_s"] = round(end - start, 4)

        # Observability: log the inference event with score/area/bbox
        try:
            log_event(trace_id, self.name, "vision_inference_complete", {
                "score": float(result.get("score", 0.0)),
                "area": int(result.get("area", 0)),
                "bbox": result.get("bbox")
            })
        except Exception:
            # Don't let logging break the main flow — fail silently but print for debug
            print("Warning: failed to log vision event")

        return result


if __name__ == "__main__":
    # Quick self-test when running this file directly.
    try:
        tool = InferenceTool()
        img_path = "data/processed/track1.jpg"
        img = Image.open(img_path).convert("RGB")
        out = VisionAgent(tool).run(img)
        print("Self-test output:")
        for k, v in out.items():
            if k == "mask":
                try:
                    import numpy as np
                    v = np.asarray(v)
                    print(f"mask: shape={v.shape}, min={v.min():.4f}, max={v.max():.4f}")
                except Exception:
                    print("mask: (could not summarize)")
            else:
                print(f"{k}: {v}")
    except Exception as e:
        print("Error during self-test:", e)

