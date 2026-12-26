"""
Fix 3: Test on real genomic DNA data.
This is where reverse-complement matching should shine,
because real DNA genuinely contains reverse complement structures.
"""
import os
import subprocess
import zlib
import bz2
import lzma

V7_EXE = "./algo_v7_ab.exe"

def extract_raw_sequence(fasta_path):
    """Extract raw DNA bases from FASTA, stripping headers and newlines."""
    seq = []
    with open(fasta_path, 'r') as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('>'):
                continue
            seq.append(line.upper())
    return ''.join(seq)

def run_genomic_test():
    fasta_path = "data/ecoli_genome.fna"
    
    # Extract raw sequence and save as binary for our compressor
    raw_seq = extract_raw_sequence(fasta_path)
    print(f"E. coli genome: {len(raw_seq)} bases ({len(raw_seq)} characters)")
    
    # Save raw sequence as binary file
    raw_path = "data/ecoli_raw.bin"
    with open(raw_path, 'wb') as f:
        f.write(raw_seq.encode('ascii'))
    
    orig_size = os.path.getsize(raw_path)
    with open(raw_path, 'rb') as f:
        raw_data = f.read()
    
    # Standard compressors on the raw sequence
    z = len(zlib.compress(raw_data))
    b = len(bz2.compress(raw_data))
    l = len(lzma.compress(raw_data))
    
    print(f"\n# Genomic Data Compression Test (E. coli genome)")
    print(f"# File size: {orig_size} bytes\n")
    
    print(f"Standard compressors on raw FASTA sequence:")
    print(f"  zlib: {z} bytes ({z/orig_size*100:.1f}%)")
    print(f"  bz2:  {b} bytes ({b/orig_size*100:.1f}%)")
    print(f"  lzma: {l} bytes ({l/orig_size*100:.1f}%)")
    
    # DNA-LZ77 WITH complement
    r_on = subprocess.run([V7_EXE, raw_path, "--complement"], capture_output=True, text=True)
    parts_on = r_on.stdout.strip().split("|")
    on_size = int(parts_on[1])
    on_exact = int(parts_on[3])
    on_comp = int(parts_on[4])
    on_literals = int(parts_on[5])
    
    # DNA-LZ77 WITHOUT complement
    r_off = subprocess.run([V7_EXE, raw_path, "--no-complement"], capture_output=True, text=True)
    parts_off = r_off.stdout.strip().split("|")
    off_size = int(parts_off[1])
    off_exact = int(parts_off[3])
    off_literals = int(parts_off[5])
    
    print(f"\nDNA-LZ77 on genomic data:")
    print(f"  Complement ON:  {on_size} bytes ({on_size/orig_size*100:.1f}%)")
    print(f"    - Exact matches:      {on_exact}")
    print(f"    - Complement matches:  {on_comp}")
    print(f"    - Literals:            {on_literals}")
    print(f"  Complement OFF: {off_size} bytes ({off_size/orig_size*100:.1f}%)")
    print(f"    - Exact matches:      {off_exact}")
    print(f"    - Literals:            {off_literals}")
    
    diff = off_size - on_size
    diff_pct = diff / orig_size * 100
    print(f"\n  Improvement from complement: {diff} bytes ({diff_pct:.2f}%)")
    
    if on_comp > 0 and diff > 0:
        print(f"\n** VERDICT: On real genomic data, complement search found {on_comp} biological")
        print(f"   reverse-complement matches and saved {diff} bytes ({diff_pct:.2f}%).")
        print(f"   This is the domain where the algorithm is designed to work. **")
    elif on_comp > 0 and diff <= 0:
        print(f"\n** VERDICT: Found {on_comp} complement matches but no net improvement.")
        print(f"   The overhead of complement search negates the savings. **")
    else:
        print(f"\n** VERDICT: No complement matches found even in real DNA. **")

if __name__ == "__main__":
    run_genomic_test()
