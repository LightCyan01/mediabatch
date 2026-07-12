from mediabatch.core.baseupscaler import BaseUpscaler
from mediabatch.core.ncnnupscale import NcnnUpscale
from mediabatch.utils.utils import convert_to_rgb, save_image, get_device, load_images
from pathlib import Path
from tqdm import tqdm
import torch

class ImageUpscale(BaseUpscaler):
    def __init__(self, model_path):
        model_path = Path(model_path)
        self._ncnn = (
            NcnnUpscale(model_path)
            if model_path.suffix.lower() in (".param", ".bin")
            else None
        )

        if self._ncnn is None:
            upscaler = BaseUpscaler.load_from_file(model_path)
            super().__init__(upscaler._model)
            self._device = get_device()
            self.model = self._model.to(self._device).eval()
        
    def run(self, image_tensor: torch.Tensor):
        with torch.no_grad():
            return self.model(image_tensor.to(self._device))
        
    def process_image(self, image_path, output_dir = None) -> None:
        #load and convert image to RGB
        image = convert_to_rgb(image_path)
        
        if self._ncnn:
            output_image = self._ncnn.run(image)
        else:
            image_tensor = self.pil_to_tensor(image)
            output_image = self.tensor_to_pil(self.run(image_tensor))
        
        #save image
        if output_dir:
            save_image(output_image, image_path, output_dir)
        else:
            save_image(output_image, image_path)
        
    def process_batch_image(self, input_dir, output_dir=None) -> None:
        
        image_files = load_images(input_dir)
        
        if not image_files:
            print(f"No images found in {input_dir}")
            return

        for image_file in tqdm(image_files, desc="Upscaling images", unit="img"):
            if output_dir:
                self.process_image(image_file, output_dir)
            else:
                self.process_image(image_file)
        
        print("Batch processing Complete!")
        
        

    
        
        
