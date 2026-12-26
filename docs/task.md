## Task List: Option A — DNA Data Storage ECC System

### Phase 1: Extended Error Correction Codes
- [x] Implement Z₄ Hamming(7,4) with proper syndrome decoding
- [x] Implement interleaved Z₄ Hamming (fixed interleave/de-interleave logic)
- [x] Benchmark: Z₄ Hamming vs Interleaved vs No-ECC vs Binary Hamming
- [x] Test at mutation rates 0.5%–10% (averaged over 5 trials each)
- **Result: Z₄ Hamming is the best performer. 97.4% error reduction at 0.5% mutation. 2-3× better than binary Hamming.**

### Phase 2: Biological Constraint Handling
- [x] Implement LFSR-based scrambler for homopolymer prevention
- [x] Measure homopolymer reduction (15 → 9 bases, 40% improvement)
- [x] Verify zero density penalty (scramble adds no extra symbols)
- **Result: Scrambler works. Max homopolymer 15→9 with zero overhead.**

### Phase 3: Complete Pipeline
- [x] Build: Binary → Z₄ → ECC → Scramble → DNA
- [x] Build decoder: DNA → Descramble → ECC decode → Z₄ → Binary
- [x] Verify lossless round-trip at 0% mutation
- **Result: Pipeline is fully lossless at 0% mutation for all configurations.**

### Phase 4: Benchmarking Against Published Systems
- [x] Compare density against Goldman 2013 (0.83 bits/nt) — **we win: 1.14**
- [x] Compare density against Grass 2015 (0.87 bits/nt) — **we win: 1.14**
- [x] Compare density against Erlich 2017 (1.57 bits/nt) — **we lose: 1.14**
- [x] Document honest comparison with strengths AND weaknesses

### Phase 5: Paper
- [x] Write final paper with all real data and honest framing
