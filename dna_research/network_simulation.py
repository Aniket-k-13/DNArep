import os
import random
import time
from algorithms import algo_v3_lz_fast, dna_hamming

def mutate_dna(dna_seq: str, mutation_rate: float) -> str:
    """Randomly mutates bases in the DNA sequence based on a probability."""
    bases = ['A', 'C', 'G', 'T']
    mutated = []
    mutations = 0
    for base in dna_seq:
        if random.random() < mutation_rate:
            # Mutate to a different base
            other_bases = [b for b in bases if b != base]
            mutated.append(random.choice(other_bases))
            mutations += 1
        else:
            mutated.append(base)
    return "".join(mutated), mutations

def run_transmission_test():
    filepath = "data/english.txt"
    with open(filepath, "rb") as f:
        original_data = f.read()
        
    print(f"Original Data Size: {len(original_data)} bytes")
    
    # 1. Compress
    compressed = algo_v3_lz_fast.compress(original_data)
    print(f"Compressed Size:    {len(compressed)} bytes ({len(compressed)/len(original_data)*100:.1f}%)")
    
    # 2. Add DNA Error Correction (Transmission Payload)
    t0 = time.time()
    transmission_dna = dna_hamming.encode(compressed)
    print(f"Transmission DNA length: {len(transmission_dna)} bases")
    
    rates = [0.0, 0.0001, 0.0005, 0.001, 0.005, 0.01]
    print("\n--- Network Simulation Results ---")
    print(f"{'Error Rate':<12} | {'Mutations':<10} | {'DNA-Hamming Recovery'}")
    print("-" * 50)
    
    for rate in rates:
        received_dna, num_mutations = mutate_dna(transmission_dna, rate)
        
        recovered_compressed = dna_hamming.decode(received_dna)
        
        if recovered_compressed == compressed:
            status = "100% PERFECT"
        else:
            status = "CORRUPTED (Multiple errors in block)"
            
        print(f"{rate*100:>8.3f}%   | {num_mutations:<10} | {status}")

if __name__ == "__main__":
    run_transmission_test()
