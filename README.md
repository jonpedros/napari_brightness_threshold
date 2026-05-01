# napari-brightness-threshold

A custom [napari](https://napari.org/) plugin to apply an adjustable brightness threshold to images.

This plugin converts images to grayscale, inverts them, applies a user-defined threshold, and normalizes the contrast so surviving features are highly visible.

## Installation

You can install this plugin locally via pip:

```bash
git clone [https://github.com/YOUR-USERNAME/napari-brightness-threshold.git](https://github.com/jonpedros/napari-brightness-threshold.git)
cd napari-brightness-threshold
pip install -e .
```

## Usage

1. Open napari.
2. Load an image layer.
3. Open the plugin from the **Plugins > Brightness Threshold** menu.
4. Adjust the slider to apply the threshold effect on the fly. A new layer will be created automatically.