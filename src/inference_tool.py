import io
import numpy as np
from PIL import Image
import torch
from torchvision import transforms
from segmentation_models_pytorch import Unet

class InferenceTool:
    """
    Loads a segmentation UNet model and exposes detect_fault(image)
    which returns:
    - mask
    - bbox
    - score
    - area
    """

    def __init__(self, model_path='models/unet_resnet18.pth', device=None, input_size=(512,512)):
        self.device = device or ('cuda' if torch.cuda.is_available() else 'cpu')
        self.input_size = input_size

        # Build model architecture (same as training)
        self.model = Unet(encoder_name='resnet18', in_channels=3, classes=1)
        self.model.to(self.device)
        self.model.eval()

        # Try loading model weights
        try:
            self.model.load_state_dict(torch.load(model_path, map_location=self.device))
            print(f"Loaded model from {model_path}")
        except Exception as e:
            print(f"⚠️ Warning: model weights not found at {model_path}: {e}")
            print("Proceeding with untrained model (for pipeline testing).")

        # Preprocessing
        self.preprocess = transforms.Compose([
            transforms.Resize(self.input_size),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485,0.456,0.406],
                                 std=[0.229,0.224,0.225])
        ])

    def _pil_to_tensor(self, pil_img):
        return self.preprocess(pil_img).unsqueeze(0).to(self.device)

    def _resize_mask(self, mask_tensor, original_size):
        import torch.nn.functional as F
        prob = torch.sigmoid(mask_tensor)
        prob = prob.squeeze().detach().cpu().numpy()
        pil = Image.fromarray((prob*255).astype('uint8'))
        pil = pil.resize(original_size, resample=Image.BILINEAR)
        return np.array(pil) / 255.0

    def _mask_to_bbox(self, mask, thr=0.5):
        ys, xs = np.where(mask >= thr)
        if len(xs) == 0:
            return [0,0,0,0]
        return [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]

    def detect_fault(self, img):
        if not isinstance(img, Image.Image):
            img = Image.open(io.BytesIO(img)).convert("RGB")
        orig_size = img.size  # (W,H)

        tensor = self._pil_to_tensor(img)

        with torch.no_grad():
            out = self.model(tensor)  # (1,1,H,W)

        mask = self._resize_mask(out, orig_size)
        bbox = self._mask_to_bbox(mask)
        score = float(mask.max())
        area = int((mask >= 0.5).sum())

        return {
            "mask": mask,
            "bbox": bbox,
            "score": score,
            "area": area
        }
