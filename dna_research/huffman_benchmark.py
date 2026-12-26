"""
Fix 2: Add Huffman entropy coding as a secondary pass.
Pipeline: Binary -> DNA-LZ77 V6 compress -> Huffman encode -> Output
This addresses the biggest weakness: raw 3-bit literals wasting space.
"""
import os
import zlib
import bz2
import lzma
import subprocess
import heapq
from collections import Counter

CORPUS_DIR = "corpus"

# ---- Huffman Implementation ----
class HuffNode:
    def __init__(self, byte=None, freq=0, left=None, right=None):
        self.byte = byte
        self.freq = freq
        self.left = left
        self.right = right
    def __lt__(self, other):
        return self.freq < other.freq

def build_huffman_tree(data: bytes):
    freq = Counter(data)
    heap = [HuffNode(byte=b, freq=f) for b, f in freq.items()]
    heapq.heapify(heap)
    if len(heap) == 1:
        # Edge case: only one unique byte
        heap.append(HuffNode(byte=256, freq=0))
    while len(heap) > 1:
        left = heapq.heappop(heap)
        right = heapq.heappop(heap)
        merged = HuffNode(freq=left.freq + right.freq, left=left, right=right)
        heapq.heappush(heap, merged)
    return heap[0]

def build_codes(node, prefix="", codes=None):
    if codes is None:
        codes = {}
    if node.byte is not None:
        codes[node.byte] = prefix if prefix else "0"
    else:
        if node.left:  build_codes(node.left, prefix + "0", codes)
        if node.right: build_codes(node.right, prefix + "1", codes)
    return codes

def huffman_compress(data: bytes) -> bytes:
    if not data:
        return b""
    tree = build_huffman_tree(data)
    codes = build_codes(tree)
    
    # Encode the data
    bitstring = "".join(codes[b] for b in data)
    
    # Pad to byte boundary
    pad_len = (8 - len(bitstring) % 8) % 8
    bitstring += "0" * pad_len
    
    # Convert to bytes
    result = bytearray()
    # Store: number of unique symbols, then (byte, code_length, code_bits) for each
    # Simple serialization: store frequency table so decoder can rebuild tree
    freq = Counter(data)
    # Header: 2 bytes for num_symbols, then for each: 1 byte symbol + 4 bytes freq
    num_symbols = len(freq)
    result.extend(num_symbols.to_bytes(2, 'big'))
    for byte_val, count in freq.items():
        result.append(byte_val)
        result.extend(count.to_bytes(4, 'big'))
    # Store original length and pad length
    result.extend(len(data).to_bytes(4, 'big'))
    result.append(pad_len)
    
    # Store encoded bits
    for i in range(0, len(bitstring), 8):
        chunk = bitstring[i:i+8]
        result.append(int(chunk, 2))
    
    return bytes(result)

def run_huffman_benchmark():
    files = [f for f in os.listdir(CORPUS_DIR)
             if os.path.isfile(os.path.join(CORPUS_DIR, f)) and f != "cantrbry.tar.gz"]

    print("# Benchmark: DNA-LZ77 + Huffman vs Standard Algorithms")
    print("# Pipeline: Binary -> DNA-LZ77 V6 -> Huffman\n")
    print("| File | Original | zlib | bz2 | lzma | DNA-LZ77 raw | DNA-LZ77+Huffman | DNA+Huff % |")
    print("|------|----------|------|-----|------|-------------|-----------------|------------|")

    total_orig = 0
    total_zlib = 0
    total_bz2 = 0
    total_lzma = 0
    total_dna_raw = 0
    total_dna_huff = 0

    for f in sorted(files):
        filepath = os.path.join(CORPUS_DIR, f)
        with open(filepath, "rb") as fh:
            data = fh.read()

        orig = len(data)
        total_orig += orig

        z = len(zlib.compress(data))
        b = len(bz2.compress(data))
        l = len(lzma.compress(data))
        total_zlib += z
        total_bz2 += b
        total_lzma += l

        # DNA-LZ77 raw
        out_path = filepath + ".dna"
        subprocess.run(["./algo_v6_lz_elias.exe", "-c", filepath, out_path], 
                       capture_output=True, check=True)
        with open(out_path, "rb") as fh:
            dna_raw = fh.read()
        os.remove(out_path)
        total_dna_raw += len(dna_raw)

        # DNA-LZ77 + Huffman
        dna_huff = huffman_compress(dna_raw)
        total_dna_huff += len(dna_huff)

        dna_huff_pct = len(dna_huff) / orig * 100

        print(f"| `{f}` | {orig} | {z} | {b} | {l} | {len(dna_raw)} | {len(dna_huff)} | {dna_huff_pct:.1f}% |")

    print(f"\n**Totals ({total_orig} bytes):**")
    print(f"- zlib:             {total_zlib} ({total_zlib/total_orig*100:.1f}%)")
    print(f"- bz2:              {total_bz2} ({total_bz2/total_orig*100:.1f}%)")
    print(f"- lzma:             {total_lzma} ({total_lzma/total_orig*100:.1f}%)")
    print(f"- DNA-LZ77 raw:     {total_dna_raw} ({total_dna_raw/total_orig*100:.1f}%)")
    print(f"- DNA-LZ77+Huffman: {total_dna_huff} ({total_dna_huff/total_orig*100:.1f}%)")

if __name__ == "__main__":
    run_huffman_benchmark()
