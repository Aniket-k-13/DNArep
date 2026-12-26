import os
import subprocess
import shutil

def run_real_image_test():
    image_paths = [
        r"C:\Users\anike\.gemini\antigravity\brain\828411a2-71e5-43b4-a951-2fc974c0b405\.user_uploaded\media_1787323258255.jpg",
        r"C:\Users\anike\.gemini\antigravity\brain\828411a2-71e5-43b4-a951-2fc974c0b405\.user_uploaded\media_1787323258349.jpg",
        r"C:\Users\anike\.gemini\antigravity\brain\828411a2-71e5-43b4-a951-2fc974c0b405\.user_uploaded\media_1787323258359.jpg",
        r"C:\Users\anike\.gemini\antigravity\brain\828411a2-71e5-43b4-a951-2fc974c0b405\.user_uploaded\media_1787323258371.jpg",
        r"C:\Users\anike\.gemini\antigravity\brain\828411a2-71e5-43b4-a951-2fc974c0b405\.user_uploaded\media_1787323258401.png"
    ]
    
    print("# Real-World Image Compression Test (JPEG/PNG)\n")
    print("| Image File | Format | Original (Bytes) | zlib | bz2 | lzma | DNA-LZ77 V6 |")
    print("|------------|--------|------------------|------|-----|------|-------------|")
    
    os.makedirs("data/decompressed_uploads", exist_ok=True)
    
    import zlib
    import bz2
    import lzma
    
    for i, path in enumerate(image_paths):
        filename = os.path.basename(path)
        ext = filename.split(".")[-1].upper()
        name = f"Image_{i+1}"
        
        comp_path = f"data/{filename}.dna"
        decomp_path = f"data/decompressed_uploads/{filename}"
        
        orig_size = os.path.getsize(path)
        
        with open(path, "rb") as f: orig_data = f.read()
        
        # Standard compressors
        zlib_sz = len(zlib.compress(orig_data))
        bz2_sz = len(bz2.compress(orig_data))
        lzma_sz = len(lzma.compress(orig_data))
        
        # Compress
        subprocess.run(["./algo_v6_lz_elias.exe", "-c", path, comp_path], check=True, capture_output=True)
        comp_size = os.path.getsize(comp_path)
        
        # Decompress
        subprocess.run(["./algo_v6_lz_elias.exe", "-d", comp_path, decomp_path], check=True, capture_output=True)
        
        with open(decomp_path, "rb") as f: decomp_data = f.read()
        decomp_data = decomp_data[:orig_size]
        with open(decomp_path, "wb") as f: f.write(decomp_data)
        
        z_ratio = (zlib_sz / orig_size) * 100
        b_ratio = (bz2_sz / orig_size) * 100
        l_ratio = (lzma_sz / orig_size) * 100
        dna_ratio = (comp_size / orig_size) * 100
        
        print(f"| {name:<10} | {ext:<6} | {orig_size:<16} | {z_ratio:.1f}% | {b_ratio:.1f}% | {l_ratio:.1f}% | {dna_ratio:.1f}% |")

        os.remove(comp_path)

if __name__ == "__main__":
    run_real_image_test()
