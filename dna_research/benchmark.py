import os
import time
import zlib
import bz2
import lzma
import math
import subprocess
from collections import Counter

CORPUS_DIR = "corpus"
V5_EXE = "algo_v5_lz.exe"

def calculate_entropy(data: bytes) -> float:
    if not data: return 0.0
    counts = Counter(data)
    entropy = 0.0
    for count in counts.values():
        p = count / len(data)
        entropy -= p * math.log2(p)
    return entropy

def run_benchmarks():
    print("# Compression Benchmarks: Canterbury Corpus")
    print("This benchmark compares standard algorithms against our DNA-LZ77 on standard academic datasets.")
    print("\n| File | Size (Bytes) | Entropy (bits/byte) | zlib Size | bz2 Size | lzma Size | DNA-LZ77 Size | DNA-LZ77 Ratio | DNA-LZ77 Time (s) |")
    print("|------|--------------|---------------------|-----------|----------|-----------|---------------|----------------|-------------------|")
    
    files = [f for f in os.listdir(CORPUS_DIR) if os.path.isfile(os.path.join(CORPUS_DIR, f)) and f != "cantrbry.tar.gz"]
    
    total_orig = 0
    total_dna = 0
    
    for f in sorted(files):
        filepath = os.path.join(CORPUS_DIR, f)
        with open(filepath, "rb") as file:
            data = file.read()
            
        orig_size = len(data)
        if orig_size == 0: continue
        total_orig += orig_size
        
        entropy = calculate_entropy(data)
        
        # Standard Compressors
        zlib_sz = len(zlib.compress(data))
        bz2_sz = len(bz2.compress(data))
        lzma_sz = len(lzma.compress(data))
        
        # DNA-LZ77 V5 (C++)
        out_path = filepath + ".dna"
        t0 = time.time()
        
        try:
            result = subprocess.run([f"./{V5_EXE}", filepath, out_path], capture_output=True, text=True, check=True)
            dna_sz = os.path.getsize(out_path)
            os.remove(out_path) # Clean up
        except subprocess.CalledProcessError as e:
            print(f"Error running V5 on {f}: {e.stderr}")
            continue
            
        dna_time = time.time() - t0
        total_dna += dna_sz
        
        dna_ratio = (dna_sz / orig_size) * 100
        
        print(f"| `{f}` | {orig_size} | {entropy:.2f} | {zlib_sz} | {bz2_sz} | {lzma_sz} | **{dna_sz}** | {dna_ratio:.1f}% | {dna_time:.3f} |")
        
    avg_ratio = (total_dna / total_orig) * 100
    print(f"\n**Total Corpus Compression Ratio (DNA-LZ77):** {avg_ratio:.2f}%")

if __name__ == "__main__":
    run_benchmarks()
