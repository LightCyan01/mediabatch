from pathlib import Path

import ncnn
import numpy as np
from PIL import Image


class NcnnUpscale:
    def __init__(self, model_path: Path):
        param_path = model_path.with_suffix(".param")
        bin_path = model_path.with_suffix(".bin")
        if not param_path.is_file():
            raise FileNotFoundError(f"NCNN graph file '{param_path}' does not exist.")
        if not bin_path.is_file():
            raise FileNotFoundError(f"NCNN weights file '{bin_path}' does not exist.")

        self.net = ncnn.Net()
        if self.net.load_param(str(param_path)) != 0:
            raise ValueError(f"Could not load NCNN graph '{param_path}'.")
        if self.net.load_model(str(bin_path)) != 0:
            raise ValueError(f"Could not load NCNN weights '{bin_path}'.")

        inputs = self.net.input_names()
        outputs = self.net.output_names()
        if len(inputs) != 1 or len(outputs) != 1:
            raise ValueError(
                "Only single-input, single-output NCNN models are supported."
            )
        self.input_name = inputs[0]
        self.output_name = outputs[0]

    def run(self, image: Image.Image) -> Image.Image:
        # ponytail: conventional RGB full-frame SR; add profiles/tiling when needed.
        pixels = np.ascontiguousarray(image.convert("RGB"), dtype=np.uint8)
        input_mat = ncnn.Mat.from_pixels(
            pixels,
            ncnn.Mat.PixelType.PIXEL_RGB,
            image.width,
            image.height,
        )
        input_mat.substract_mean_normalize([], [1 / 255.0] * 3)

        extractor = self.net.create_extractor()
        if extractor.input(self.input_name, input_mat) != 0:
            raise RuntimeError(f"Could not set NCNN input '{self.input_name}'.")
        status, output_mat = extractor.extract(self.output_name)
        if status != 0:
            raise RuntimeError(f"Could not extract NCNN output '{self.output_name}'.")

        output = np.asarray(output_mat)
        if output.ndim != 3 or output.shape[0] != 3:
            raise ValueError(f"Expected 3-channel NCNN output, got shape {output.shape}.")
        output = np.clip(output.transpose(1, 2, 0) * 255, 0, 255).round()
        return Image.fromarray(output.astype(np.uint8))
