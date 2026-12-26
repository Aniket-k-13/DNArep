import struct

# DNA Mapping
# 00 -> A (0)
# 01 -> C (1)
# 10 -> G (2)
# 11 -> T (3)

DNA_MAP = {0: 'A', 1: 'C', 2: 'G', 3: 'T'}
REV_MAP = {'A': 0, 'C': 1, 'G': 2, 'T': 3}

def bytes_to_dna(data: bytes) -> str:
    """Convert raw bytes to a DNA sequence string."""
    dna_seq = []
    for byte in data:
        # Extract 4 2-bit pairs from the byte
        for i in range(3, -1, -1):
            val = (byte >> (i * 2)) & 0b11
            dna_seq.append(DNA_MAP[val])
    return "".join(dna_seq)

def dna_to_bytes(dna_seq: str) -> bytes:
    """Convert a DNA sequence string back to raw bytes."""
    byte_array = []
    for i in range(0, len(dna_seq), 4):
        chunk = dna_seq[i:i+4]
        byte_val = 0
        for j, char in enumerate(chunk):
            byte_val |= (REV_MAP[char] << ((3 - j) * 2))
        byte_array.append(byte_val)
    return bytes(byte_array)

def compress(data: bytes) -> bytes:
    """
    V1: DNA Run-Length Encoding.
    Converts to DNA, then compresses repeats.
    """
    if not data: return b""
    
    dna_seq = bytes_to_dna(data)
    compressed = bytearray()
    
    i = 0
    while i < len(dna_seq):
        char = dna_seq[i]
        count = 1
        while i + count < len(dna_seq) and dna_seq[i + count] == char and count < 255:
            count += 1
            
        compressed.append(count)
        compressed.append(REV_MAP[char])
        i += count
        
    return bytes(compressed)

def decompress(compressed_data: bytes) -> bytes:
    dna_seq = []
    for i in range(0, len(compressed_data), 2):
        count = compressed_data[i]
        symbol = DNA_MAP[compressed_data[i+1]]
        dna_seq.append(symbol * count)
        
    full_dna_seq = "".join(dna_seq)
    return dna_to_bytes(full_dna_seq)
