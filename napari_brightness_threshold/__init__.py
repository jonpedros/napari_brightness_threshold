import numpy as np
import napari
from magicgui import magic_factory

def on_init(widget):
    widget()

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
    if image is None or viewer is None:
        return
        
    # Prevent recursive execution
    if image.name.endswith("_thresholded"):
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

    # 3. Thresholding
    cutoff = np.maximum(0, inverted - (255.0 - threshold))

    # 4. Normalization
    if cutoff.max() > 0:
        normalized = (cutoff / cutoff.max()) * 255.0
    else:
        normalized = cutoff

    result_data = normalized.astype(np.uint8)
    layer_name = f"{image.name}_thresholded"

    # --- Identify DLC layer ---
    dlc_layer = None
    for layer in viewer.layers:
        if isinstance(layer, napari.layers.Points):
            if "header" in layer.metadata or layer.name.startswith("CollectedData_"):
                dlc_layer = layer
                break

    # --- FIX: Safely inherit metadata, but exclude "dlc" ---
    # We copy the source metadata so DLC doesn't crash on insertion, 
    # but we drop the "dlc" dict so it doesn't trigger DLC's delayed layer-scrambling timer.
    safe_metadata = {}
    if image.metadata:
        for k, v in image.metadata.items():
            if k != "dlc": 
                safe_metadata[k] = v
                
    if "root" not in safe_metadata:
        safe_metadata["root"] = ""

    # --- Update or Create our Threshold Layer ---
    if layer_name in viewer.layers:
        viewer.layers[layer_name].data = result_data
    else:
        new_layer = viewer.add_image(
            result_data, 
            name=layer_name,
            opacity=1.0,
            metadata=safe_metadata
        )
        
        # --- Explicit Layer Ordering ---
        try:
            new_index = viewer.layers.index(new_layer)
            
            if dlc_layer:
                dlc_index = viewer.layers.index(dlc_layer)
                # This moves the threshold image exactly to the DLC layer's spot,
                # popping the DLC layer up one position to sit directly on top.
                if new_index != dlc_index:
                    viewer.layers.move(new_index, dlc_index)
        except ValueError:
            pass
            
    # --- Restore Safe Selection ---
    if dlc_layer:
        viewer.layers.selection.active = dlc_layer