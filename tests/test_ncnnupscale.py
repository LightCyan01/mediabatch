import numpy as np
from PIL import Image

from mediabatch.core.ncnnupscale import NcnnUpscale


def test_runs_single_input_output_ncnn_model(tmp_path):
    param_path = tmp_path / "identity.param"
    param_path.write_text(
        "7767517\n2 2\nInput in 0 1 in0\nReLU relu 1 1 in0 out0 0=0\n",
        encoding="utf-8",
    )
    param_path.with_suffix(".bin").write_bytes(b"")

    image = Image.new("RGB", (2, 1))
    image.putdata([(10, 20, 30), (40, 50, 60)])

    for model_path in (param_path, param_path.with_suffix(".bin")):
        output = NcnnUpscale(model_path).run(image)
        assert np.array_equal(np.asarray(output), np.asarray(image))
