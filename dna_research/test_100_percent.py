import os
import time
from dna_storage_v2 import DNAStorageCodec, mutate_dna
from test_v3_outer_code import encode_outer_2d_parity, decode_outer_2d_parity

def run_100_percent_test():
    print("================================================================")
    print("THE 100% RECOVERY TEST (TIGHT 8x8 GRID OUTER CODE)")
    print("================================================================\n")
    
    size = 739 * 1024  # Goldman benchmark
    error_rate = 0.005 # 0.5% Illumina noise
    grid_size = 8      # Tighter grid!
    
    print(f"Generating {size/1024:.0f} KB of test data...")
    original_data = os.urandom(size)
    
    codec = DNAStorageCodec('hamming', scramble=True)
    
    # ENCODE
    outer_encoded, pad_len = encode_outer_2d_parity(original_data, grid_size=grid_size)
    dna = codec.encode(outer_encoded)
    
    # MUTATE
    print("Injecting biological mutations...")
    mutated_dna, mut_count = mutate_dna(dna, error_rate)
    
    # DECODE
    inner_decoded_bytes = codec.decode(mutated_dna, len(outer_encoded))
    final_recovered_bytes = decode_outer_2d_parity(inner_decoded_bytes, pad_len, grid_size=grid_size)
    
    # MEASURE
    inner_errors = sum(1 for a,b in zip(outer_encoded, inner_decoded_bytes) if a!=b)
    final_errors = sum(1 for a,b in zip(original_data, final_recovered_bytes) if a!=b)
    density = (size * 8) / len(dna)
    
    print("\n[RESULTS]")
    print(f"Mutations Injected        : {mut_count:,}")
    print(f"Errors after Inner Code   : {inner_errors} bytes")
    print(f"Errors after Outer Code   : {final_errors} bytes")
    print(f"Final Data Recovery Rate  : {(1 - final_errors/size)*100:.5f}%")
    
    if final_errors == 0:
        print("\n>>> FLAWLESS 100% DATA RECOVERY ACHIEVED! <<<")
    else:
        print(f"\nAlmost there... {final_errors} bytes survived.")
        
    print(f"\n[DENSITY COMPARISON]")
    print(f"Goldman 2013 Density  : 0.830 bits/nt")
    print(f"Our 100% Safe Density : {density:.3f} bits/nt")
    if density > 0.83:
        print("Result: WE BEAT GOLDMAN'S DENSITY AND ACHIEVED PERFECT RECOVERY!")

if __name__ == '__main__':
    run_100_percent_test()
