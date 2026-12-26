import os
import time
import zlib
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from algorithms import algo_v1_rle, algo_v3_lz_fast

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")

def run_experiment():
    files = ["repetitive.txt", "english.txt", "random.bin"]
    
    print(f"{'File':<15} | {'Orig':<10} | {'zlib(sz)':<10} | {'V1(sz)':<10} | {'V2(sz)':<10} | {'V2_Ratio':<10} | {'Time(s)'}")
    print("-" * 85)
    
    for filename in files:
        filepath = os.path.join(DATA_DIR, filename)
        if not os.path.exists(filepath):
            continue
            
        with open(filepath, "rb") as f:
            data = f.read()
            
        orig_size = len(data)
        
        # Test zlib
        zlib_compressed = zlib.compress(data)
        zlib_size = len(zlib_compressed)
        
        # Test DNA V1
        dna1_compressed = algo_v1_rle.compress(data)
        dna1_size = len(dna1_compressed)
        
        # Test DNA V3
        t0 = time.time()
        dna2_compressed = algo_v3_lz_fast.compress(data)
        dna2_time = time.time() - t0
        dna2_size = len(dna2_compressed)
        
        # Verify V3 Decompression
        dna2_decompressed = algo_v3_lz_fast.decompress(dna2_compressed)
        # trim padding if necessary
        dna2_decompressed = dna2_decompressed[:orig_size]
        
        if data != dna2_decompressed:
            print(f"FAILED on {filename}. Orig: {len(data)}, Decomp: {len(dna2_decompressed)}")
            break
        
        v2_ratio = (dna2_size / orig_size) * 100
        
        print(f"{filename:<15} | {orig_size:<10} | {zlib_size:<10} | {dna1_size:<10} | {dna2_size:<10} | {v2_ratio:>7.2f}% | {dna2_time:.2f}")

if __name__ == "__main__":
    run_experiment()
