# Facial Inpainting (FI) Tool

**Restore damaged or hidden parts of a face photo with deep learning.**

Upload a face photo and paint over the damaged area: a watermark, a stain, a scratch, a blur, or an object covering the face. The model then fills in that area with realistic facial detail that matches the rest of the face. It can produce several different results for the same mask, so you can choose the one that looks best.

[![Facial Inpainting demo: a stain over the eye removed](docs/demo_stain.png)](https://drive.google.com/file/d/1SivUBmYg6MendX8u1lfZ3PtCZr-MLKhs/view?usp=sharing)

▶️ **[Watch the demo video](https://drive.google.com/file/d/1SivUBmYg6MendX8u1lfZ3PtCZr-MLKhs/view?usp=sharing)**

## Examples

**Stain over the eye**: masked with the brush
![Stain: damaged, masked, restored](docs/example_stain.png)

**Pixelated / censored eyes**: masked with the brush
![Pixelated eyes: damaged, masked, restored](docs/example_pixelated.png)

**Blurred mouth**: masked with the rectangle tool
![Blurred mouth: damaged, masked, restored](docs/example_blur.png)

---

## How it works

1. **Upload and crop.** Load a face image. It fits into the crop box automatically, and you can drag, zoom or rotate it to frame the face.
2. **Mark the damage.** Paint over the area to restore with the brush, rectangle or circle tool. Undo, redo and clear are available.
3. **Fill.** The model rebuilds the masked area. More results appear in the **Solutions** panel, and earlier masks stay in **Mask History**.
4. **Download** the restored image or the mask.

## The model

The model is a deep generative network: an encoder-decoder trained together with a discriminator, the way a GAN is trained. It looks at the visible parts of a 256×256 face, learns what the missing area is likely to contain, and fills it so that it matches the rest of the face.

![Model architecture](docs/architecture.png)

The **generator** is made of three networks:

| Network | What it does |
|---|---|
| **Representation network** (encoder) | Takes the masked image and shrinks it 5 times through residual blocks, keeping the features of the parts that are still visible. |
| **Inference network** | Estimates a *latent distribution* (a range of possible contents) for the missing area from the visible pixels. Each sample from it gives a different but plausible result, which is where the **multiple solutions** come from. |
| **Generation network** (decoder) | Six residual decoder blocks enlarge the latent code back into a full face. A **short and long-term attention** layer copies matching detail from the visible face, such as skin tone, texture and the other eye, into the filled area. |

The **discriminator** is built from residual blocks plus an attention layer, with spectral normalization. The code uses two of them, one for each training path. It judges whether an image is a real face or a reconstruction. The generator and discriminator are trained together, so the results become harder and harder to tell apart from real photos.

**Training**
- **Data:** the [CelebA-HQ](https://mmlab.ie.cuhk.edu.hk/projects/CelebA.html) face dataset, with 202,599 images of 10,177 people. The images were upscaled with Progressive Growing of GANs.
- **Masks:** random free-form and rectangular masks over every part of the face (eyes, nose, mouth, cheeks), so the model learns what each part should look like.
- **Losses:** a GAN (adversarial) loss, a KL-divergence loss that shapes the latent distribution, and an appearance-matching loss that keeps the result close to the real face.

<p align="center"><img src="docs/training_masks.png" width="380" alt="Examples of training masks"></p>

<details>
<summary><b>Layer-level details</b></summary>

**Encoder, decoder and discriminator**
![Encoder, decoder and discriminator layers](docs/network_layers.png)

**Residual blocks**
![ResBlock architecture](docs/resblocks.png)

</details>

## Tech stack

| Part | Tools |
|---|---|
| Deep learning | PyTorch, torchvision |
| Image processing | OpenCV, Pillow, NumPy |
| Web app | Flask, jQuery and jQuery UI, Bootstrap, HTML5 Canvas |

## Project structure

```
├── Fi_model.py              # Loads encoder / generator / discriminators
├── Fill.py                  # Pre-processing, inference, post-processing
├── network_architecture/    # Encoder, Generator, Discriminator, Attention, ResBlocks
├── models/                  # Trained weights (*.pth, not in the repo)
├── web/
│   ├── FI_app.py            # Flask server (routes: /, /crop, /temp, /fill)
│   ├── templates/           # Home, crop and inpaint pages
│   └── static/              # JS (crop + canvas painting), CSS, images
└── temp/                    # Uploaded images, masks and results
```

## Run locally

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# put the trained weights (encoder.pth, generator.pth, ...) in models/

cd web
PYTHONPATH=.. flask --app FI_app run --port 5050
```

Open **http://127.0.0.1:5050**. Start the app from the `web/` folder, because it loads the model weights from `../models/`. On macOS, port 5000 is taken by AirPlay, which is why the command uses 5050.

## Tips for best results

- Use a front-facing face that fills most of the frame.
- Paint the mask a little past the edge of the damage, and cover all of it.
- Smaller, connected masks over the eyes, nose, mouth or a cheek give the most convincing results.
