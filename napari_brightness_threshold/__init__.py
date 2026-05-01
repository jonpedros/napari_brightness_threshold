import numpy as np
import napari
from magicgui import magic_factory

def on_init(widget):
    # Safely call the widget on load. If another plugin acts up,
    # it won't destroy our widget before it reaches the GUI.
    try:
        widget()
    except Exception as e:
        print(f"Ignored initial auto-run error: {e}")

@magic_factory(
    auto_call=True,
    threshold={"widget_type": "Slider", "min": 0, "max": 255},
    widget_init=on_init
)
def apply_threshold(
    viewer: napari.Viewer, 
    image: napari.layers.Image, 
    threshold: int = 25
):
    # Safety check: do nothing if no image is loaded yet
    if image is None or viewer is None:
        return
        
    im0 = image.data
    
    # 1. Grayscale Conversion
    if im0.ndim == 3 and im0.shape[-1] in (3, 4):
        im0 = np.mean(im0[..., :3], axis=-1).astype(np.uint8)
    else:
        im0 = im0.astype(np.uint8)

    # 2. Image Inversion
    im0_float = im0.astype(float)
    inverted = 255.0 - im0_float

    # 3. Thresholding (The Cutoff)
    cutoff = np.maximum(0, inverted - (255.0 - threshold))

    # 4. Normalization (Contrast Stretching)
    if cutoff.max() > 0:
        normalized = (cutoff / cutoff.max()) * 255.0
    else:
        normalized = cutoff

    result_data = normalized.astype(np.uint8)
    layer_name = f"{image.name}_thresholded"

    if layer_name in viewer.layers:
        # Just update the data (super fast, no new layer created)
        viewer.layers[layer_name].data = result_data
    else:
        # Create a new layer
        new_layer = napari.layers.Image(result_data, name=layer_name)
        
        # Calculate insertion index:
        # len=1 -> max(1, 0) = 1 (Top)
        # len=2 -> max(1, 1) = 1 (Second from top)
        # len=3 -> max(1, 2) = 2 (Second from top)
        insert_idx = max(1, len(viewer.layers) - 1)
        
        # Isolate the insertion step so aggressive third-party plugins 
        # (like DeepLabCut) don't crash our plugin!
        try:
            viewer.layers.insert(insert_idx, new_layer)
        except Exception:
            # We silently pass because the layer still gets inserted;
            # we just want to ignore DLC's traceback.
            pass