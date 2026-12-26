import os
from algorithms import algo_v3_lz_fast

def test_v3():
    with open("data/repetitive.txt", "rb") as f:
        data = f.read()[:1000] # Test first 1000 bytes
    comp = algo_v3_lz_fast.compress(data)
    decomp = algo_v3_lz_fast.decompress(comp)[:len(data)]
    print(f"Original: {data}")
    print(f"Decomp:   {decomp}")
    print("Match:", data == decomp)

if __name__ == "__main__":
    test_v3()
