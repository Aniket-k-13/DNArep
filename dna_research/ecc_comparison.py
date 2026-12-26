"""
Fix 4: Fair Error Correction Comparison
Compare our Z4 Hamming against standard binary Hamming(7,4) and simple CRC.
Use the same mutation simulation on all approaches.
"""
import random
import os

# ---- Our Z4 Hamming (existing code) ----
def z4_encode_block(d1, d2, d3, d4):
    p1 = (4 - (d1 + d2 + d4) % 4) % 4
    p2 = (4 - (d1 + d3 + d4) % 4) % 4
    p3 = (4 - (d2 + d3 + d4) % 4) % 4
    return [p1, p2, d1, p3, d2, d3, d4]

Z4_SYNDROME_MAP = {}
for ep in range(7):
    for ev in [1, 2, 3]:
        tb = [0]*7; tb[ep] = ev
        s1 = (tb[0]+tb[2]+tb[4]+tb[6]) % 4
        s2 = (tb[1]+tb[2]+tb[5]+tb[6]) % 4
        s3 = (tb[3]+tb[4]+tb[5]+tb[6]) % 4
        Z4_SYNDROME_MAP[(s1,s2,s3)] = (ep, ev)

def z4_decode_block(block):
    s1 = (block[0]+block[2]+block[4]+block[6]) % 4
    s2 = (block[1]+block[2]+block[5]+block[6]) % 4
    s3 = (block[3]+block[4]+block[5]+block[6]) % 4
    syn = (s1,s2,s3)
    if syn != (0,0,0) and syn in Z4_SYNDROME_MAP:
        ep, ev = Z4_SYNDROME_MAP[syn]
        block[ep] = (block[ep] - ev) % 4
    return [block[2], block[4], block[5], block[6]]

def z4_encode(data: bytes) -> list:
    symbols = []
    for byte in data:
        symbols.extend([(byte>>6)&3, (byte>>4)&3, (byte>>2)&3, byte&3])
    encoded = []
    for i in range(0, len(symbols), 4):
        chunk = symbols[i:i+4]
        while len(chunk) < 4: chunk.append(0)
        encoded.extend(z4_encode_block(*chunk))
    return encoded

def z4_decode(encoded: list, orig_len: int) -> bytes:
    result = []
    for i in range(0, len(encoded), 7):
        chunk = encoded[i:i+7]
        if len(chunk) < 7: break
        d = z4_decode_block(chunk)
        byte = (d[0]<<6) | (d[1]<<4) | (d[2]<<2) | d[3]
        result.append(byte)
    return bytes(result[:orig_len])

# ---- Standard Binary Hamming(7,4) over GF(2) ----
def bin_encode_block(d1, d2, d3, d4):
    p1 = d1 ^ d2 ^ d4
    p2 = d1 ^ d3 ^ d4
    p3 = d2 ^ d3 ^ d4
    return [p1, p2, d1, p3, d2, d3, d4]

def bin_decode_block(block):
    s1 = block[0] ^ block[2] ^ block[4] ^ block[6]
    s2 = block[1] ^ block[2] ^ block[5] ^ block[6]
    s3 = block[3] ^ block[4] ^ block[5] ^ block[6]
    pos = s1 * 1 + s2 * 2 + s3 * 4
    if pos > 0:
        block[pos - 1] ^= 1
    return [block[2], block[4], block[5], block[6]]

def bin_encode(data: bytes) -> list:
    bits = []
    for byte in data:
        for i in range(7, -1, -1):
            bits.append((byte >> i) & 1)
    encoded = []
    for i in range(0, len(bits), 4):
        chunk = bits[i:i+4]
        while len(chunk) < 4: chunk.append(0)
        encoded.extend(bin_encode_block(*chunk))
    return encoded

def bin_decode(encoded: list, orig_len: int) -> bytes:
    bits = []
    for i in range(0, len(encoded), 7):
        chunk = encoded[i:i+7]
        if len(chunk) < 7: break
        d = bin_decode_block(chunk)
        bits.extend(d)
    result = []
    for i in range(0, len(bits), 8):
        chunk = bits[i:i+8]
        if len(chunk) < 8: break
        byte = 0
        for b in chunk:
            byte = (byte << 1) | b
        result.append(byte)
    return bytes(result[:orig_len])

def mutate_symbols(symbols, rate, max_val):
    mutated = list(symbols)
    count = 0
    for i in range(len(mutated)):
        if random.random() < rate:
            old = mutated[i]
            choices = [v for v in range(max_val) if v != old]
            mutated[i] = random.choice(choices)
            count += 1
    return mutated, count

def run_comparison():
    random.seed(42)
    
    # Test data
    test_data = os.urandom(10000)  # 10KB random data
    orig_len = len(test_data)
    
    print("# Fair Error Correction Comparison")
    print(f"# Test data: {orig_len} bytes of random data\n")
    
    # Encode with both methods
    z4_encoded = z4_encode(test_data)
    bin_encoded = bin_encode(test_data)
    
    z4_overhead = len(z4_encoded) * 2 / 8  # 2 bits per Z4 symbol
    bin_overhead = len(bin_encoded) / 8     # 1 bit per binary symbol
    
    print(f"Z4 Hamming:     {orig_len} bytes -> {z4_overhead:.0f} bytes ({z4_overhead/orig_len*100:.1f}% of original)")
    print(f"Binary Hamming: {orig_len} bytes -> {bin_overhead:.0f} bytes ({bin_overhead/orig_len*100:.1f}% of original)")
    print(f"Raw (no ECC):   {orig_len} bytes -> {orig_len} bytes (100%)\n")
    
    rates = [0.0, 0.001, 0.005, 0.01, 0.02, 0.05]
    
    print("| Error Rate | Z4 Hamming Recovery | Binary Hamming Recovery | Raw (No ECC) |")
    print("|------------|---------------------|------------------------|--------------|")
    
    for rate in rates:
        # Z4 Hamming test (symbols are 0-3)
        z4_mut, z4_count = mutate_symbols(z4_encoded, rate, 4)
        z4_recovered = z4_decode(z4_mut, orig_len)
        z4_ok = z4_recovered == test_data
        
        # Binary Hamming test (symbols are 0-1)
        bin_mut, bin_count = mutate_symbols(bin_encoded, rate, 2)
        bin_recovered = bin_decode(bin_mut, orig_len)
        bin_ok = bin_recovered == test_data
        
        # Raw data test (just flip bits)
        raw_bits = []
        for byte in test_data:
            for i in range(7, -1, -1):
                raw_bits.append((byte >> i) & 1)
        raw_mut, raw_count = mutate_symbols(raw_bits, rate, 2)
        raw_bytes = []
        for i in range(0, len(raw_mut), 8):
            chunk = raw_mut[i:i+8]
            if len(chunk) < 8: break
            byte = 0
            for b in chunk: byte = (byte << 1) | b
            raw_bytes.append(byte)
        raw_recovered = bytes(raw_bytes[:orig_len])
        raw_ok = raw_recovered == test_data
        
        # Count byte-level errors
        z4_errs = sum(1 for a,b in zip(z4_recovered, test_data) if a!=b)
        bin_errs = sum(1 for a,b in zip(bin_recovered, test_data) if a!=b)
        raw_errs = sum(1 for a,b in zip(raw_recovered, test_data) if a!=b)
        
        z4_status = "PERFECT" if z4_ok else f"CORRUPTED ({z4_errs} byte errors)"
        bin_status = "PERFECT" if bin_ok else f"CORRUPTED ({bin_errs} byte errors)"
        raw_status = "PERFECT" if raw_ok else f"CORRUPTED ({raw_errs} byte errors)"
        
        print(f"| {rate*100:.1f}% ({z4_count}/{bin_count}/{raw_count} muts) | {z4_status} | {bin_status} | {raw_status} |")

    print("\n## Key Observations")
    print(f"- Z4 Hamming overhead: {z4_overhead/orig_len*100:.1f}% (encodes 4 data symbols into 7)")
    print(f"- Binary Hamming overhead: {bin_overhead/orig_len*100:.1f}% (encodes 4 data bits into 7)")
    print("- Both correct single errors per block")
    print("- Z4 operates on quaternary symbols (natural for DNA channels)")
    print("- Binary Hamming operates on bits (standard for digital channels)")

if __name__ == "__main__":
    run_comparison()
