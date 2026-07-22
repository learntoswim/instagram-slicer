# Instagram Panorama Slicer

A Python utility to slice wide panoramic photos into seamless multi-slide carousel posts for Instagram.

## Features

- **Seamless Carousels**: Automatically scales and center-crops wide images into equal seamless slides.
- **Customizable Slide Count**: Choose how many slides to break your panorama into (default: 5).
- **Aspect Ratio Options**: Supports standard Instagram aspect ratios like `4:5` (portrait, default) or `1:1` (square).
- **High Quality**: Exports high-resolution JPEGs (`1080px` width per slice by default with 95% quality).

---

## Prerequisites

- **Python 3.6+**
- **Pillow** (Python Imaging Library):
  ```bash
  python3 -m pip install Pillow
  ```

---

## Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/learntoswim/instagram-slicer.git
   cd instagram-slicer
   ```

2. Install dependencies:
   ```bash
   python3 -m pip install Pillow
   ```

---

## Usage

Run the script by providing the path to your panoramic image:

```bash
python3 slice_panorama.py <path_to_image> [options]
```

### Basic Example

Slice `panorama.jpg` into 5 slides (default aspect ratio `4:5`, exported to `./slices`):

```bash
python3 slice_panorama.py panorama.jpg
```

---

### Command-Line Options

| Flag | Short | Description | Default |
| --- | --- | --- | --- |
| `input` | | Path to input image file | *(Required)* |
| `--slices` | `-s` | Number of carousel slides | `5` |
| `--ratio` | `-r` | Aspect ratio per slice (e.g. `4:5`, `1:1`) | `4:5` |
| `--output` | `-o` | Output directory path | `./slices` |
| `--width` | `-w` | Width per slice in pixels | `1080` |
| `--help` | `-h` | Show help message and exit | |

---

### Advanced Examples

#### 1. Slice into 3 Slides with Square (1:1) Aspect Ratio
```bash
python3 slice_panorama.py photo.jpg -s 3 -r 1:1
```

#### 2. Export to a Custom Folder
```bash
python3 slice_panorama.py photo.jpg -s 4 -o ./my_instagram_post
```

#### 3. Custom High-Resolution Slices (1440px width)
```bash
python3 slice_panorama.py photo.jpg -s 5 -w 1440 -r 4:5
```

---

## Output

The script outputs ready-to-upload JPEG files named sequentially in the target directory:

```text
slices/
├── slice_01.jpg
├── slice_02.jpg
├── slice_03.jpg
├── slice_04.jpg
└── slice_05.jpg
```

Simply transfer these files to your phone and upload them to Instagram in order as a multi-photo carousel post!
