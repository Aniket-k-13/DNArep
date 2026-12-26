DNA_MAP = {0: 'A', 1: 'C', 2: 'G', 3: 'T'}
REV_MAP = {'A': 0, 'C': 1, 'G': 2, 'T': 3}

# Parity check matrix for Hamming(7,4) over Z_4
# H = [ 1 0 0 1 1 0 1 ]
#     [ 0 1 0 1 0 1 1 ]
#     [ 0 0 1 0 1 1 1 ]
# Let message be [p1, p2, d1, p3, d2, d3, d4]
# p1 = -(d1 + d2 + d4) % 4
# p2 = -(d1 + d3 + d4) % 4
# p3 = -(d2 + d3 + d4) % 4

def encode_block(d1, d2, d3, d4):
    p1 = (4 - (d1 + d2 + d4) % 4) % 4
    p2 = (4 - (d1 + d3 + d4) % 4) % 4
    p3 = (4 - (d2 + d3 + d4) % 4) % 4
    return [p1, p2, d1, p3, d2, d3, d4]

# Precompute syndrome to error mapping
SYNDROME_MAP = {}
for err_pos in range(7):
    for err_val in [1, 2, 3]:
        test_block = [0] * 7
        test_block[err_pos] = err_val
        
        s1 = (test_block[0] + test_block[2] + test_block[4] + test_block[6]) % 4
        s2 = (test_block[1] + test_block[2] + test_block[5] + test_block[6]) % 4
        s3 = (test_block[3] + test_block[4] + test_block[5] + test_block[6]) % 4
        
        syndrome = (s1, s2, s3)
        SYNDROME_MAP[syndrome] = (err_pos, err_val)

def decode_block(block):
    """Corrects up to 1 error in the block and returns data [d1, d2, d3, d4]"""
    s1 = (block[0] + block[2] + block[4] + block[6]) % 4
    s2 = (block[1] + block[2] + block[5] + block[6]) % 4
    s3 = (block[3] + block[4] + block[5] + block[6]) % 4
    
    syndrome = (s1, s2, s3)
    
    if syndrome != (0, 0, 0):
        if syndrome in SYNDROME_MAP:
            err_pos, err_val = SYNDROME_MAP[syndrome]
            block[err_pos] = (block[err_pos] - err_val) % 4
        # If syndrome not in map, multiple errors occurred. We can't fix them.
            
    return [block[2], block[4], block[5], block[6]]

def encode(data: bytes) -> str:
    """Converts bytes to a DNA sequence with Hamming(7,4) error correction."""
    dna_seq = []
    for byte in data:
        # 1 byte = 4 bases
        d1 = (byte >> 6) & 3
        d2 = (byte >> 4) & 3
        d3 = (byte >> 2) & 3
        d4 = byte & 3
        
        block = encode_block(d1, d2, d3, d4)
        dna_seq.extend(DNA_MAP[b] for b in block)
        
    return "".join(dna_seq)

def decode(dna_seq: str) -> bytes:
    """Decodes DNA sequence back to bytes, correcting single-base mutations."""
    byte_array = []
    
    for i in range(0, len(dna_seq), 7):
        chunk = dna_seq[i:i+7]
        if len(chunk) < 7: break # Incomplete block
        
        block = [REV_MAP[c] for c in chunk]
        d1, d2, d3, d4 = decode_block(block)
        
        byte = (d1 << 6) | (d2 << 4) | (d3 << 2) | d4
        byte_array.append(byte)
        
    return bytes(byte_array)
