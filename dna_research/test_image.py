import os
import time
import zlib
import bz2
import lzma
import subprocess
import math
from collections import Counter

V5_EXE = "algorithms/algo_v5_lz.exe" # Actually in dna_research directory, so just algo_v5_lz.exe

def calculate_entropy(data: bytes) -> float:
    if not data: return 0.0
    counts = Counter(data)
    entropy = 0.0
    for count in counts.values():
        p = count / len(data)
        entropy -= p * math.log2(p)
    return entropy

def test_img():
    filepath = "data/black_image.bmp"
    with open(filepath, "rb") as f:
        data = f.read()
        
    orig_size = len(data)
    entropy = calculate_entropy(data)
    
    zlib_sz = len(zlib.compress(data))
    bz2_sz = len(bz2.compress(data))
    lzma_sz = len(lzma.compress(data))
    
    out_path = filepath + ".dna"
    t0 = time.time()
    subprocess.run([f"./algo_v5_lz.exe", filepath, out_path], capture_output=True, text=True, check=True)
    dna_time = time.time() - t0
    dna_sz = os.path.getsize(out_path)
    os.remove(out_path)
    
    print("\n# Unstructured Image Compression Test (Uncompressed BMP)")
    print(f"File Size: {orig_size} bytes")
    print(f"Data Entropy: {entropy:.2f} bits/byte")
    print("-" * 50)
    print(f"zlib Size:       {zlib_sz} bytes ({(zlib_sz/orig_size)*100:.1f}%)")
    print(f"bz2 Size:        {bz2_sz} bytes ({(bz2_sz/orig_size)*100:.1f}%)")
    print(f"lzma Size:       {lzma_sz} bytes ({(lzma_sz/orig_size)*100:.1f}%)")
    print(f"DNA-LZ77 Size:   {dna_sz} bytes ({(dna_sz/orig_size)*100:.1f}%)")
    print(f"DNA-LZ77 Time:   {dna_time:.3f} s")

if __name__ == "__main__":
    test_img()
