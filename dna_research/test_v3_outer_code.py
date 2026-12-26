import os
import time
from dna_storage_v2 import DNAStorageCodec, mutate_dna

# ============================================================
# OUTER CODE: 2D Product Code (Grid Parity)
# ============================================================
def encode_outer_2d_parity(data_bytes: bytes, grid_size: int = 16) -> tuple:
    """
    Arranges bytes into a 2D grid and adds 1 Row Parity and 1 Column Parity byte.
    Grid Size 16x16 = 256 data bytes + 32 parity bytes = 288 bytes total.
    """
    chunk_size = grid_size * grid_size
    pad_len = chunk_size - (len(data_bytes) % chunk_size)
    if pad_len == chunk_size: pad_len = 0
    data = list(data_bytes) + [0] * pad_len

    encoded = bytearray()
    for i in range(0, len(data), chunk_size):
        chunk = data[i:i+chunk_size]
        grid = [chunk[r*grid_size:(r+1)*grid_size] for r in range(grid_size)]
        
        row_parity = [0] * grid_size
        col_parity = [0] * grid_size
        
        for r in range(grid_size):
            for c in range(grid_size):
                row_parity[r] ^= grid[r][c]
                col_parity[c] ^= grid[r][c]
                
        encoded.extend(chunk)
        encoded.extend(row_parity)
        encoded.extend(col_parity)
        
    return bytes(encoded), pad_len

def decode_outer_2d_parity(encoded_bytes: bytes, pad_len: int, grid_size: int = 16) -> bytes:
    """
    Decodes the 2D grid. Uses row and column parity to precisely locate
    and fix isolated byte errors that slipped through the Z4 Inner Code.
    """
    block_size = (grid_size * grid_size) + (2 * grid_size)
    decoded = bytearray()
    
    for i in range(0, len(encoded_bytes), block_size):
        block = list(encoded_bytes[i:i+block_size])
        if len(block) < block_size: break
        
        chunk = block[:grid_size*grid_size]
        recv_row_parity = block[grid_size*grid_size : grid_size*grid_size + grid_size]
        recv_col_parity = block[grid_size*grid_size + grid_size :]
        
        grid = [chunk[r*grid_size:(r+1)*grid_size] for r in range(grid_size)]
        
        row_errors = []
        col_errors = []
        
        for r in range(grid_size):
            calc_rp = 0
            for c in range(grid_size): calc_rp ^= grid[r][c]
            if calc_rp != recv_row_parity[r]: row_errors.append(r)
                
        for c in range(grid_size):
            calc_cp = 0
            for r in range(grid_size): calc_cp ^= grid[r][c]
            if calc_cp != recv_col_parity[c]: col_errors.append(c)
                
        # Error Correction Magic: If exactly 1 row and 1 col failed, 
        # we found the exact X,Y coordinate of the dead byte!
        if len(row_errors) == 1 and len(col_errors) == 1:
            r, c = row_errors[0], col_errors[0]
            calc_rp = 0
            for cc in range(grid_size): calc_rp ^= grid[r][cc]
            error_diff = calc_rp ^ recv_row_parity[r]
            grid[r][c] ^= error_diff # FIX THE BYTE!
            
        for r in range(grid_size):
            decoded.extend(grid[r])
            
    if pad_len > 0:
        decoded = decoded[:-pad_len]
    return bytes(decoded)


# ============================================================
# PIPELINE VERSION 3 (INNER + OUTER CODE)
# ============================================================
def run_v3_benchmark():
    print("================================================================")
    print("DNA STORAGE PIPELINE V3: OUTER CODE + INNER Z4 HAMMING")
    print("================================================================\n")
    
    # Let's test Goldman's 739 KB size
    size = 739 * 1024
    error_rate = 0.005 # 0.5% mutation rate
    
    print(f"Generating {size/1024:.0f} KB of max-entropy test data...")
    original_data = os.urandom(size)
    
    codec = DNAStorageCodec('hamming', scramble=True)
    
    # --- ENCODE ---
    print("\n[ENCODING]")
    t0 = time.perf_counter()
    outer_encoded, pad_len = encode_outer_2d_parity(original_data, grid_size=16)
    t1 = time.perf_counter()
    dna = codec.encode(outer_encoded)
    t2 = time.perf_counter()
    
    print(f"Outer Code (2D Parity) completed in {t1-t0:.3f}s")
    print(f"Inner Code (Z4 Hamming + Scrambler) completed in {t2-t1:.3f}s")
    print(f"Total DNA Sequence Length: {len(dna):,} nucleotides")
    
    # --- MUTATE ---
    print(f"\n[BIOLOGICAL NOISE INJECTION]")
    print(f"Simulating Illumina DNA Sequencer (0.5% random mutation rate)...")
    mutated_dna, mut_count = mutate_dna(dna, error_rate)
    print(f"CRITICAL: Inserted {mut_count:,} physical DNA mutations.")
    
    # --- DECODE ---
    print("\n[DECODING & RECOVERY]")
    t3 = time.perf_counter()
    inner_decoded_bytes = codec.decode(mutated_dna, len(outer_encoded))
    t4 = time.perf_counter()
    final_recovered_bytes = decode_outer_2d_parity(inner_decoded_bytes, pad_len, grid_size=16)
    t5 = time.perf_counter()
    
    print(f"Inner Code recovered base bytes in {t4-t3:.3f}s")
    print(f"Outer Code fixed remaining anomalies in {t5-t4:.3f}s")
    
    # --- MEASURE ---
    print("\n================================================================")
    print("FINAL PIPELINE V3 RESULTS")
    print("================================================================")
    
    inner_errors = sum(1 for a,b in zip(outer_encoded, inner_decoded_bytes) if a!=b)
    final_errors = sum(1 for a,b in zip(original_data, final_recovered_bytes) if a!=b)
    density = (size * 8) / len(dna)
    
    print(f"Total Biological Mutations Suffered : {mut_count:,}")
    print(f"Errors remaining after Inner Code   : {inner_errors} bytes")
    print(f"Errors remaining after Outer Code   : {final_errors} bytes")
    print(f"Total Data Recovery Rate            : {(1 - final_errors/size)*100:.4f}%")
    
    if final_errors == 0:
        print("\n>>> RESULT: 100% FLAWLESS DATA RECOVERY ACHIEVED <<<")
        
    print(f"\nInformation Density vs Competitors:")
    print(f"  - Goldman (2013): 0.83 bits/nt")
    print(f"  - Grass   (2015): 0.87 bits/nt")
    print(f"  - OUR V3 SYSTEM : {density:.3f} bits/nt")
    print("================================================================\n")

if __name__ == '__main__':
    run_v3_benchmark()
