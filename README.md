# DNArep — DNA Data Storage & Compression Experiments

Experiments in DNA-inspired data compression (LZ77 variants) and error-resilient DNA data storage using $\mathbb{Z}_4$ (integers modulo 4) Hamming(7,4) coding, interleaving, LFSR scrambling, and 2D parity outer codes.

> **Important Note on Scope & Claims**
>
> This repository is a **simulation and engineering implementation study** that combines established coding-theory techniques (Hamming codes, LFSR scrambling, interleaving, and 2D parity). Earlier drafts in `docs/` (notably `Q1_Research_Paper_Draft.md` and `research_paper.md`) contain preliminary framing and overstated novelty claims; see [`docs/honest_audit.md`](docs/honest_audit.md) for the audit of what held up and what did not. All error-resilience numbers come from synthetic substitution and burst-error simulations—not wet-lab DNA synthesis/sequencing, and without modeling insertions/deletions (indels).

## Repository Structure

```text
DNArep/
├── .gitignore
├── README.md
├── dna_research/
│   ├── algorithms/
│   │   ├── algo_v1_rle.py           # Run-length encoding baseline
│   │   ├── algo_v2_lz.py            # Python DNA-LZ77 prototype
│   │   ├── algo_v3_lz_fast.py       # Faster Python DNA-LZ77 variant
│   │   ├── algo_v5_lz.cpp           # C++ DNA-LZ77 implementation
│   │   ├── algo_v6_lz_elias.cpp     # C++ DNA-LZ77 with Elias-Gamma coding
│   │   ├── algo_v7_ab_test.cpp      # C++ A/B test (complement matching toggle)
│   │   └── dna_hamming.py           # Initial Z4 Hamming prototype
│   ├── corpus/                      # Canterbury Corpus benchmark files
│   ├── data/                        # Synthetic BMP/text/binary & E. coli datasets
│   │                                # (decompressed_uploads/ is gitignored)
│   ├── dna_storage_v2.py            # Main Z4 storage pipeline (Hamming + Interleaver + LFSR)
│   ├── dna_storage_system.py        # Earlier storage system script
│   ├── test_v3_outer_code.py        # V3 pipeline: 2D parity (16x16) outer + Z4 inner
│   ├── test_100_percent.py          # Tighter 2D parity (8x8) outer + Z4 inner test
│   ├── massive_benchmark.py         # 100-test matrix (1 KB–100 KB, 0.1%–5.0% noise)
│   ├── literature_comparison.py     # Density/noise check at 739 KB & 2.14 MB
│   ├── advanced_tests.py            # Homopolymer distribution & burst-error tests
│   ├── ecc_comparison.py            # Z4 Hamming vs binary Hamming(7,4)
│   ├── ab_test.py                   # Complement ON vs OFF A/B runner
│   ├── huffman_benchmark.py         # Huffman entropy coding benchmark
│   ├── genomic_test.py              # E. coli genome compression test
│   ├── image_study.py               # Synthetic BMP compression study
│   ├── test_real_images.py          # Real image script (references local uploads)
│   └── generate_report.py           # Regenerates benchmark_full_report.md
└── docs/                            # Session reports, audit, plans, and drafts
```

## Summary of Recorded Simulation Results

### 100-Test Benchmark (`massive_benchmark.py`, Z₄ Hamming + LFSR, 1 KB–100 KB)
- **Throughput (unoptimized Python):** ~97.8 KB/s encode, ~98.2 KB/s decode (4,025 KB total)
- **Density:** `1.143 bits/nt` (fixed 175.0% overhead vs raw 2.0 bits/nt)

| Error Rate | Avg Mutations | Avg Byte Errors | Correction Rate |
| :---: | :---: | :---: | :---: |
| 0.1% | 284.5 | 0.8 | 99.7% |
| 0.5% | 1,437.8 | 18.4 | 98.7% |
| 1.0% | 2,902.2 | 77.6 | 97.3% |
| 2.0% | 5,816.4 | 306.1 | 94.7% |
| 5.0% | 14,452.6 | 1,670.2 | 88.4% |

Full test-by-test log: [`docs/benchmark_full_report.md`](docs/benchmark_full_report.md).

### Layered Outer + Inner Code (739 KB, 0.5% substitution noise)
| Configuration | Density | Mutations | Inner Errors | Final Errors | Recovery |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Inner only (`literature_comparison.py`) | 1.143 bits/nt | 26,329 | 323 | 323 | 99.957% |
| Inner + 16×16 2D parity (`test_v3_outer_code.py`) | 1.016 bits/nt | 29,693 | 411 | 59 | 99.9922% |
| Inner + 8×8 2D parity (`test_100_percent.py`) | 0.914 bits/nt | 33,455 | 438 | 14 | 99.99815% |

For comparison against published literature values (note: Goldman 2013 and Erlich 2017 are real wet-lab systems, whereas ours is simulated): Goldman et al. (2013) reported 0.83 bits/nt, Grass et al. (2015) reported 0.87 bits/nt, and Erlich & Zielinski (2017) reported 1.57 bits/nt.

### Homopolymer Reduction (`advanced_tests.py`, 500 KB, LFSR Scrambler)
| Run Length | Raw DNA Count | Scrambled DNA Count | Reduction |
| :---: | :---: | :---: | :---: |
| 7 | 4,889 | 549 | 88.8% |
| 8 | 2,231 | 141 | 93.7% |
| 9 | 831 | 31 | 96.3% |
| 10 | 212 | 10 | 95.3% |
| 11 | 92 | 4 | 95.7% |

### Burst Error Simulation (`advanced_tests.py`, 10 KB, Interleaving Depth = 16)
| Continuous Bases Destroyed | Bytes Lost |
| :---: | :---: |
| 10 | 0 |
| 16 | 0 |
| 20 | 1 |
| 32 | 4 |
| 50 | 4 |

## Running Locally

All Python scripts run from `dna_research/` using the Python 3 standard library:

```bash
cd dna_research
python massive_benchmark.py
python literature_comparison.py
python test_v3_outer_code.py
python test_100_percent.py
python advanced_tests.py
```

Compiled `.exe` binaries are excluded via `.gitignore`. To run the C++ LZ77 benchmark/A-B scripts, compile them first (e.g., with `g++`):

```bash
cd dna_research
g++ -O2 algorithms/algo_v5_lz.cpp -o algo_v5_lz.exe
g++ -O2 algorithms/algo_v6_lz_elias.cpp -o algo_v6_lz_elias.exe
g++ -O2 algorithms/algo_v7_ab_test.cpp -o algo_v7_ab.exe
```

## Documentation (`docs/`)
- [`benchmark_full_report.md`](docs/benchmark_full_report.md) — Raw 100-test benchmark log
- [`honest_audit.md`](docs/honest_audit.md) — Audit of earlier claims and terminology fixes ($\mathbb{Z}_4$, not `GF(4)`)
- [`theoretical_foundation.md`](docs/theoretical_foundation.md) — Mathematical notes for $\mathbb{Z}_4$ Hamming and LFSR scrambling
- [`innovation_visualization.md`](docs/innovation_visualization.md) — Mermaid architecture diagrams
- [`image_study_report.md`](docs/image_study_report.md) — DNA-LZ77 V6 synthetic & uploaded image compression results
- [`experiment_log.md`](docs/experiment_log.md) — Early experiment notes
- [`research_paper.md`](docs/research_paper.md) & [`Q1_Research_Paper_Draft.md`](docs/Q1_Research_Paper_Draft.md) — Preliminary paper drafts (note disclaimer above)
- [`research_directions.md`](docs/research_directions.md), [`implementation_plan.md`](docs/implementation_plan.md), [`task.md`](docs/task.md), [`walkthrough.md`](docs/walkthrough.md) — Project planning and history
