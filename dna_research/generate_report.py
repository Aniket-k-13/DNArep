import os
import time
from dna_storage_v2 import DNAStorageCodec, mutate_dna

artifact_path = r'C:\Users\anike\.gemini\antigravity\brain\828411a2-71e5-43b4-a951-2fc974c0b405\benchmark_full_report.md'

data_sizes = [1024, 10240, 51200, 102400]
error_rates = [0.001, 0.005, 0.01, 0.02, 0.05]
iterations = 5

codec = DNAStorageCodec('hamming', scramble=True)
results = []
test_id = 1

for size in data_sizes:
    for er in error_rates:
        for _ in range(iterations):
            data = os.urandom(size)
            
            t0 = time.perf_counter()
            dna = codec.encode(data)
            t1 = time.perf_counter()
            
            mutated_dna, mut_count = mutate_dna(dna, er)
            
            t2 = time.perf_counter()
            recovered = codec.decode(mutated_dna, size)
            t3 = time.perf_counter()
            
            byte_errors = sum(1 for a, b in zip(data, recovered) if a != b)
            
            results.append({
                'id': test_id, 'size': size, 'er': er, 
                'enc': (t1-t0)*1000, 'dec': (t3-t2)*1000, 
                'mut': mut_count, 'err': byte_errors
            })
            test_id += 1

md = ['# Comprehensive 100-Test Benchmark Report: Z4 DNA Storage System\n\n']

md.append('## 1. Methodology\n')
md.append('**What data was used?**\n')
md.append('We used completely randomized binary data (`os.urandom`). This perfectly simulates encrypted or highly-compressed computer files, which have maximum Shannon entropy. This is the hardest possible data to store because there are no natural patterns to exploit.\n\n')
md.append('**How was it done?**\n')
md.append('1. **Scale:** We tested 4 different file sizes: 1 KB, 10 KB, 50 KB, and 100 KB.\n')
md.append('2. **Noise:** We subjected the DNA to 5 different biological mutation rates: 0.1%, 0.5%, 1.0%, 2.0%, and 5.0%.\n')
md.append('3. **Repetition:** To ensure statistical accuracy, every single combination of Size + Error Rate was tested **5 independent times**.\n')
md.append('4. **System Config:** Every test used our full pipeline: Layer 1 (Z4 Map) + Layer 2 (Z4 Hamming 7,4) + Layer 3 (LFSR Scrambler).\n\n')

md.append('## 2. Test-by-Test Raw Data Log\n')
md.append('Below is the exact output of every single test run during the benchmark. \n\n')
md.append('| Test ID | Data Size (Bytes) | Error Rate | Mutations Injected | Data Loss (Byte Errors) | Encode Time (ms) | Decode Time (ms) |\n')
md.append('|---------|-------------------|------------|--------------------|-------------------------|------------------|------------------|\n')

for r in results:
    md.append(f"| {r['id']} | {r['size']} | {r['er']*100:.1f}% | {r['mut']} | {r['err']} | {r['enc']:.2f} | {r['dec']:.2f} |\n")

with open(artifact_path, 'w', encoding='utf-8') as f:
    f.writelines(md)

print('Successfully generated full report artifact.')
