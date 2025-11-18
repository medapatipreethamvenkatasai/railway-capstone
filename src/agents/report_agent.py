# src/agents/report_agent.py (top)
import os, io, json
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from PIL import Image
import numpy as np

# Calculate project root reliably (two levels up from this file: src/agents -> src -> project root)
HERE = os.path.dirname(os.path.abspath(__file__))            # .../railway-capstone/src/agents
PROJECT_ROOT = os.path.dirname(os.path.dirname(HERE))       # .../railway-capstone
REPORTS_DIR = os.path.join(PROJECT_ROOT, 'data', 'reports')
os.makedirs(REPORTS_DIR, exist_ok=True)

class ReportAgent:
    """Generates a PDF report for an incident. Expects detection dict with 'mask' as numpy array."""
    def __init__(self, reports_dir=REPORTS_DIR):
        self.reports_dir = reports_dir

    def _create_overlay_image(self, image_pil, mask, alpha=0.5):
        # image_pil: PIL.Image, mask: numpy array HxW floats 0..1
        img = image_pil.convert('RGBA')
        mask_u8 = (mask * 255).astype('uint8')
        mask_img = Image.fromarray(mask_u8).convert('L').resize(img.size)
        red = Image.new('RGBA', img.size, color=(255,0,0,0))
        red.putalpha(mask_img.point(lambda p: int(p*alpha)))
        overlay = Image.alpha_composite(img, red)
        return overlay.convert('RGB')

    def generate_pdf(self, image_path, detection, incident_meta):
        """
        image_path: path to original image
        detection: dict with keys 'mask' (HxW numpy), 'bbox', 'score', 'area', 'trace_id'
        incident_meta: dict with incident fields (incident_id, severity, timestamp, notes)
        returns: saved filepath
        """
        # load image
        img = Image.open(image_path).convert('RGB')
        mask = detection.get('mask')
        if isinstance(mask, list):
            mask = np.array(mask)
        # ensure mask HxW float
        mask = mask.astype('float32')
        overlay = self._create_overlay_image(img, mask, alpha=0.5)

        # Prepare file
        fname = f"report_{incident_meta['incident_id']}.pdf"
        outpath = os.path.join(self.reports_dir, fname)

        # Save overlay image temporarily
        tmp_img_path = outpath + ".jpg"
        overlay.save(tmp_img_path)

        # Create PDF
        c = canvas.Canvas(outpath, pagesize=letter)
        width, height = letter
        # Title
        c.setFont("Helvetica-Bold", 16)
        c.drawString(50, height-50, "Railway Track Incident Report")
        # Meta
        c.setFont("Helvetica", 10)
        c.drawString(50, height-80, f"Incident ID: {incident_meta['incident_id']}")
        c.drawString(50, height-95, f"Timestamp: {incident_meta.get('timestamp')}")
        c.drawString(50, height-110, f"Image: {os.path.basename(image_path)}")
        c.drawString(50, height-125, f"Severity: {incident_meta.get('severity')}")
        c.drawString(50, height-140, f"Score: {detection.get('score'):.3f}  Area: {detection.get('area')}")
        c.drawString(50, height-155, f"Trace ID: {detection.get('trace_id')}")

        # Insert overlay image
        # scale image to fit page width (leaving margin)
        max_w = width - 100
        max_h = height - 260
        img_pil = Image.open(tmp_img_path)
        w,h = img_pil.size
        scale = min(max_w/w, max_h/h, 1.0)
        new_w, new_h = int(w*scale), int(h*scale)
        img_pil = img_pil.resize((new_w, new_h))
        img_buffer = io.BytesIO()
        img_pil.save(img_buffer, format='JPEG')
        img_buffer.seek(0)
        c.drawImage(ImageReader(img_buffer), 50, height-260-new_h, width=new_w, height=new_h)

        # Notes
        c.setFont("Helvetica", 10)
        notes = incident_meta.get('notes','')
        c.drawString(50, 50, f"Notes: {notes}")

        c.save()

        # cleanup temp image
        try:
            os.remove(tmp_img_path)
        except:
            pass

        return outpath

# helper used by reportlab drawImage
from reportlab.lib.utils import ImageReader
