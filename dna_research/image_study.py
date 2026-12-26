import struct
import random
import os
import subprocess

def generate_bmp(filename, mode):
    width, height = 256, 256
    filepath = os.path.join("data", filename)
    with open(filepath, 'wb') as f:
        # BMP Header
        f.write(b'BM' + struct.pack('<I', 54 + width*height*3) + b'\x00\x00\x00\x00\x36\x00\x00\x00')
        # DIB Header
        f.write(struct.pack('<IiiHHIIIIII', 40, width, height, 1, 24, 0, width*height*3, 0, 0, 0, 0))
        
        data = bytearray()
        for y in range(height):
            for x in range(width):
                if mode == "solid":
                    data.extend([0, 0, 0])
                elif mode == "stripes":
                    val = 255 if (x // 10) % 2 == 0 else 0
                    data.extend([val, val, val])
                elif mode == "gradient":
                    data.extend([x % 256, y % 256, (x+y) % 256])
                elif mode == "noise_50":
                    if random.random() < 0.5:
                        data.extend([0, 0, 0])
                    else:
                        data.extend([random.randint(0,255), random.randint(0,255), random.randint(0,255)])
                elif mode == "noise_100":
                    data.extend([random.randint(0,255), random.randint(0,255), random.randint(0,255)])
        f.write(data)

def run_study():
    images = [
        ("img1_solid.bmp", "solid"),
        ("img2_stripes.bmp", "stripes"),
        ("img3_gradient.bmp", "gradient"),
        ("img4_noise50.bmp", "noise_50"),
        ("img5_noise100.bmp", "noise_100")
    ]
    
    print("# Image Compression & Lossless Verification Report\n")
    print("| Image Type | Original (Bytes) | DNA-LZ77 V6 (Bytes) | Ratio | Decompressed (Bytes) | Match? |")
    print("|------------|------------------|---------------------|-------|----------------------|--------|")
    
    for filename, mode in images:
        generate_bmp(filename, mode)
        filepath = os.path.join("data", filename)
        comp_path = filepath + ".dna"
        decomp_path = filepath + ".decomp.bmp"
        
        orig_size = os.path.getsize(filepath)
        
        # Compress
        subprocess.run(["./algo_v6_lz_elias.exe", "-c", filepath, comp_path], check=True, capture_output=True)
        comp_size = os.path.getsize(comp_path)
        
        # Decompress
        subprocess.run(["./algo_v6_lz_elias.exe", "-d", comp_path, decomp_path], check=True, capture_output=True)
        
        # Verify
        with open(filepath, "rb") as f: orig_data = f.read()
        with open(decomp_path, "rb") as f: decomp_data = f.read()
        
        # Trim padding if any
        decomp_data = decomp_data[:orig_size]
        
        match = "[YES]" if orig_data == decomp_data else "[NO]"
        ratio = (comp_size / orig_size) * 100
        
        print(f"| {mode:<10} | {orig_size:<16} | {comp_size:<19} | {ratio:>5.1f}% | {len(decomp_data):<20} | {match} |")
        
if __name__ == "__main__":
    run_study()
