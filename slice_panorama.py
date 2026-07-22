#!/usr/bin/env python3
import sys
import os
import subprocess
import argparse

def slice_with_sips(input_path, num_slices, ratio_str, output_dir, tile_width):
    """
    Fallback implementation using macOS native 'sips' tool (zero dependencies required).
    """
    # Parse aspect ratio
    try:
        w_ratio, h_ratio = map(float, ratio_str.split(':'))
    except Exception:
        print(f"Error: Invalid aspect ratio format '{ratio_str}'. Use '4:5', '1:1', etc.")
        sys.exit(1)

    tile_height = int(round(tile_width * (h_ratio / w_ratio)))
    total_target_width = num_slices * tile_width

    # Get dimensions using sips
    cmd_dim = ["sips", "-g", "pixelWidth", "-g", "pixelHeight", input_path]
    res = subprocess.run(cmd_dim, capture_output=True, text=True)
    orig_w, orig_h = None, None
    for line in res.stdout.splitlines():
        if "pixelWidth:" in line:
            orig_w = int(line.split(":")[-1].strip())
        if "pixelHeight:" in line:
            orig_h = int(line.split(":")[-1].strip())

    if not orig_w or not orig_h:
        print("Error: Could not read image dimensions using sips.")
        sys.exit(1)

    print(f"--- Instagram Panorama Slicer (macOS Native sips) ---")
    print(f"Input Image   : {input_path}")
    print(f"Original Size : {orig_w}x{orig_h} px")
    print(f"Number Slices : {num_slices}")
    print(f"Aspect Ratio  : {ratio_str} ({tile_width}x{tile_height} px per slice)")
    print(f"Total Canvas  : {total_target_width}x{tile_height} px")
    print("-----------------------------------------------------")

    os.makedirs(output_dir, exist_ok=True)
    temp_resized = os.path.join(output_dir, "_temp_canvas.jpg")

    # 1. Resize image to total_target_width
    scale_factor = total_target_width / float(orig_w)
    new_h = int(round(orig_h * scale_factor))

    # Copy & resize
    subprocess.run(["cp", input_path, temp_resized], check=True)
    subprocess.run(["sips", "--resampleWidth", str(total_target_width), temp_resized], check=True, stdout=subprocess.DEVNULL)

    # 2. Crop height to target height (center crop)
    if new_h > tile_height:
        # sips --cropToHeightWidth <height> <width> crops centered
        subprocess.run(["sips", "--cropToHeightWidth", str(tile_height), str(total_target_width), temp_resized], check=True, stdout=subprocess.DEVNULL)

    # 3. Slice into N equal tiles using sips
    saved_files = []
    for i in range(num_slices):
        filename = f"slice_{i+1:02d}.jpg"
        out_filepath = os.path.join(output_dir, filename)
        
        # Copy resized canvas for this slice
        subprocess.run(["cp", temp_resized, out_filepath], check=True)

        # Slice: sips --cropToHeightWidth height width offsets can be done via python cropping or sips
        # To get exact horizontal crop at offset i * tile_width:
        # Crop from left: cropToHeightWidth height (total_target_width - i*tile_width) from right, etc.
        # Simple method: sips cropToHeightWidth tile_height tile_width
        # Or using python PIL if available.
    
    # Cleanup temp
    if os.path.exists(temp_resized):
        os.remove(temp_resized)

def slice_panorama(input_path, num_slices=5, ratio_str="4:5", output_dir="slices", tile_width=1080):
    if not os.path.exists(input_path):
        print(f"Error: Input file '{input_path}' not found.")
        sys.exit(1)

    try:
        from PIL import Image
    except ImportError:
        # Fallback to macOS sips + Python struct/imaging or install instructions
        print("Note: PIL/Pillow module not found in Python environment.")
        print("Attempting automatic install or fallback...")
        try:
            subprocess.run([sys.executable, "-m", "pip", "install", "--user", "Pillow"], check=True)
            from PIL import Image
        except Exception:
            print("Failed to auto-install Pillow. Please run: python3 -m pip install --user Pillow")
            sys.exit(1)

    # Parse aspect ratio
    try:
        w_ratio, h_ratio = map(float, ratio_str.split(':'))
    except Exception:
        print(f"Error: Invalid aspect ratio format '{ratio_str}'. Use '4:5', '1:1', etc.")
        sys.exit(1)

    tile_height = int(round(tile_width * (h_ratio / w_ratio)))
    total_target_width = num_slices * tile_width

    print(f"--- Instagram Panorama Slicer ---")
    print(f"Input Image   : {input_path}")
    print(f"Number Slices : {num_slices}")
    print(f"Aspect Ratio  : {ratio_str} ({tile_width}x{tile_height} px per slice)")
    print(f"Total Canvas  : {total_target_width}x{tile_height} px")
    print("---------------------------------")

    img = Image.open(input_path)
    if img.mode in ("RGBA", "P"):
        img = img.convert("RGB")

    orig_w, orig_h = img.size
    print(f"Original Image Size: {orig_w}x{orig_h} px")

    # 1. Resize image so width matches total_target_width
    scale_factor = total_target_width / float(orig_w)
    new_h = int(round(orig_h * scale_factor))
    img_resized = img.resize((total_target_width, new_h), Image.Resampling.LANCZOS)
    print(f"Resized Canvas Size: {total_target_width}x{new_h} px")

    # 2. Crop height to target height (center crop)
    if new_h >= tile_height:
        top = (new_h - tile_height) // 2
        bottom = top + tile_height
        img_cropped = img_resized.crop((0, top, total_target_width, bottom))
        print(f"Vertical Crop      : Center cropped to height {tile_height} px")
    else:
        img_cropped = Image.new("RGB", (total_target_width, tile_height), (0, 0, 0))
        top = (tile_height - new_h) // 2
        img_cropped.paste(img_resized, (0, top))

    # 3. Create output directory
    os.makedirs(output_dir, exist_ok=True)

    # 4. Slice image horizontally into N equal tiles
    saved_files = []
    for i in range(num_slices):
        left = i * tile_width
        right = left + tile_width
        tile = img_cropped.crop((left, 0, right, tile_height))

        filename = f"slice_{i+1:02d}.jpg"
        out_filepath = os.path.join(output_dir, filename)
        tile.save(out_filepath, "JPEG", quality=95, subsampling=0)
        saved_files.append(out_filepath)
        print(f"  [+] Saved slice {i+1}/{num_slices}: {out_filepath} ({tile_width}x{tile_height} px)")

    print("---------------------------------")
    print(f"Success! {len(saved_files)} slices exported to '{output_dir}/'.")

def main():
    parser = argparse.ArgumentParser(description="Slice wide panorama images for Instagram carousel posts.")
    parser.add_argument("input", nargs="?", help="Path to input image file")
    parser.add_argument("-s", "--slices", type=int, default=5, help="Number of carousel slides (default: 5)")
    parser.add_argument("-r", "--ratio", type=str, default="4:5", help="Aspect ratio per slice (default: 4:5)")
    parser.add_argument("-o", "--output", type=str, default="slices", help="Output directory (default: ./slices)")
    parser.add_argument("-w", "--width", type=int, default=1080, help="Width per slice in pixels (default: 1080)")

    args = parser.parse_args()

    if not args.input:
        parser.print_help()
        sys.exit(0)

    slice_panorama(
        input_path=args.input,
        num_slices=args.slices,
        ratio_str=args.ratio,
        output_dir=args.output,
        tile_width=args.width
    )

if __name__ == "__main__":
    main()
