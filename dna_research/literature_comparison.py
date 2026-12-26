import os
import time
from dna_storage_v2 import DNAStorageCodec, mutate_dna

def run_literature_comparison():
    print("================================================================")
    print("LITERATURE COMPARISON BENCHMARK: Z4 ALGORITHM VS PUBLISHED PAPERS")
    print("================================================================\n")
    
    # Target conditions from published papers
    tests = [
        {"name": "Goldman 2013 (Nature)", "size": 739 * 1024, "pub_density": 0.83},
        {"name": "Erlich 2017 (Science)", "size": int(2.14 * 1024 * 1024), "pub_density": 1.57}
    ]
    
    error_rate = 0.005 # 0.5% mutation rate simulates standard Illumina sequencing errors
    codec = DNAStorageCodec('hamming', scramble=True)
    
    for test in tests:
        print(f"--- Simulating {test['name']} Conditions ---")
        size = test["size"]
        print(f"Target Data Size: {size / 1024 / 1024:.3f} MB")
        
        # 1. Generate data matching the exact size of the published paper
        data = os.urandom(size)
        
        # 2. Encode
        t0 = time.perf_counter()
        dna = codec.encode(data)
        t1 = time.perf_counter()
        
        # 3. Simulate Sequencing/Synthesis noise (0.5%)
        mutated_dna, mut_count = mutate_dna(dna, error_rate)
        
        # 4. Decode
        t2 = time.perf_counter()
        recovered = codec.decode(mutated_dna, size)
        t3 = time.perf_counter()
        
        # 5. Measure
        byte_errors = sum(1 for a, b in zip(data, recovered) if a != b)
        density = (size * 8) / len(dna)
        
        # Print Results
        print(f"-> Encoding Time: {t1-t0:.2f} seconds")
        print(f"-> Decoding Time: {t3-t2:.2f} seconds")
        print(f"-> Total DNA Length: {len(dna):,} nucleotides")
        print(f"-> Biological Mutations Survived: {mut_count:,}")
        print(f"-> Data Loss: {byte_errors} bytes")
        
        print(f"\n[COMPARISON]")
        print(f"Published Density: {test['pub_density']} bits/nt")
        print(f"Our Algorithm Density: {density:.3f} bits/nt")
        if density > test["pub_density"]:
            print(f"Result: WE BEAT THEIR DENSITY by {((density - test['pub_density']) / test['pub_density']) * 100:.1f}%")
        else:
            print(f"Result: They beat our density.")
        print("\n")

if __name__ == '__main__':
    run_literature_comparison()
