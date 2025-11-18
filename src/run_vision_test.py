# src/run_vision_test.py
import os
import sys
import traceback

# Ensure project root is on sys.path so imports like 'src.inference_tool' work.
THIS_DIR = os.path.dirname(os.path.abspath(__file__))  # .../railway-capstone/src
PROJECT_ROOT = os.path.dirname(THIS_DIR)               # .../railway-capstone
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from src.inference_tool import InferenceTool
from src.agents.vision_agent import VisionAgent
from PIL import Image

PRO_DIR = os.path.join(PROJECT_ROOT, 'data', 'processed')

def pick_first_image():
    files = [f for f in sorted(os.listdir(PRO_DIR)) if f.lower().endswith(('.jpg','.jpeg','.png'))]
    if not files:
        raise FileNotFoundError(f'No images found in {PRO_DIR}')
    return os.path.join(PRO_DIR, files[0])

def main():
    try:
        img_path = pick_first_image()
        print("Using image:", img_path)
        img = Image.open(img_path).convert('RGB')

        tool = InferenceTool()   # will warn if model missing but still build pipeline
        agent = VisionAgent(tool)

        result = agent.run(img)
        print("\n== Detection Result ==")
        # Print keys and simple summaries (avoid dumping huge mask array)
        for k, v in result.items():
            if k == 'mask':
                try:
                    import numpy as np
                    v = np.asarray(v)
                    print(f"mask: ndarray shape {v.shape} min {v.min():.4f} max {v.max():.4f}")
                except Exception:
                    print("mask: (could not summarize)")
            else:
                print(f"{k}: {v}")
    except Exception:
        print("Error while running vision test:")
        traceback.print_exc()

if __name__ == '__main__':
    main()
