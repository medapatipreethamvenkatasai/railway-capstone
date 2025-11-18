# src/run_pipeline.py
import os
from PIL import Image

from src.inference_tool import InferenceTool
from src.agents.vision_agent import VisionAgent
from src.agents.safety_agent import SafetyAgent
from src.agents.maintenance_agent import MaintenanceAgent
from src.agents.report_agent import ReportAgent

def run_once(image_path):
    print("Image:", image_path)
    img = Image.open(image_path).convert('RGB')
    tool = InferenceTool()
    va = VisionAgent(tool)
    sa = SafetyAgent()
    ma = MaintenanceAgent()
    ra = ReportAgent()

    detection = va.run(img)
    print("Vision result — score:", round(detection['score'],4), "area:", detection['area'], "bbox:", detection['bbox'])
    eval_res = sa.evaluate(detection, image_id=os.path.basename(image_path))
    print("Safety evaluation:", eval_res)

    if eval_res.get('wait_for_approval'):
        print(" -> This case is CRITICAL and awaiting human approval. Op ID:", eval_res.get('op_id'))
        print("List pending ops:", sa.list_pending())
        # simulate human approval for demo:
        approved = sa.approve(eval_res.get('op_id'))
        if approved:
            print("Approved op:", approved['op_id'])
            inc = ma.create_incident(os.path.basename(image_path), detection, 'Critical', notes='Auto-approved in demo')
            print("Incident stored:", inc['incident_id'])
            # Generate report
            report_path = ra.generate_pdf(image_path, detection, inc)
            print("PDF report saved:", report_path)
    else:
        inc = ma.create_incident(os.path.basename(image_path), detection, eval_res['severity'], notes='Auto-reported')
        print("Incident stored:", inc['incident_id'])
        report_path = ra.generate_pdf(image_path, detection, inc)
        print("PDF report saved:", report_path)


def main():
    proc_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'processed')
    files = [f for f in sorted(os.listdir(proc_dir)) if f.lower().endswith(('.jpg','.jpeg','.png'))]
    if not files:
        raise SystemExit("No processed images found")
    run_once(os.path.join(proc_dir, files[0]))


if __name__ == '__main__':
    main()

