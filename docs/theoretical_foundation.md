# Theoretical Foundations of DNA-Inspired Data Algorithms (Corrected)

## 1. Quaternary Mapping (Binary to DNA)
Standard digital data operates in Base-2 (Binary). Biological DNA operates in Base-4 (Quaternary: Adenine, Cytosine, Guanine, Thymine). 

We define a bijective mapping from $\mathbb{Z}_2^2 \rightarrow \mathbb{Z}_4$:
*   $00 \rightarrow A (0)$
*   $01 \rightarrow C (1)$
*   $10 \rightarrow G (2)$
*   $11 \rightarrow T (3)$

A standard byte (8 bits) is represented as 4 DNA bases. This mapping preserves Shannon entropy — it does not inherently compress or expand data.

## 2. Biological Symmetry in LZ77 (Algorithm V3/V5/V6)
The classic LZ77 algorithm replaces repeated occurrences of data with references (offset, length) to an earlier copy in a sliding window buffer $H$ of size $W$.

**Our Modification: Complement Pattern Matching**
In addition to exact matches, our algorithm searches for the base-pair complement of the current string $S$, where $A \leftrightarrow T$ and $C \leftrightarrow G$. A 1-bit flag distinguishes exact from complement matches.

**What this actually does:** It doubles the number of candidate patterns checked at each buffer position (2 queries instead of 1). It does NOT double the dictionary size — the buffer remains size $W$.

**Experimental result:** A/B testing on the Canterbury Corpus showed this feature provides only **0.05% improvement** on general binary data. On real genomic data (E. coli), it found **zero matches** because we implement complement-only, not reverse-complement.

> **Important distinction:**
> - **Complement:** `ACGT` → `TGCA` (our implementation)
> - **Reverse complement:** `ACGT` → `ACGT` reversed = `TGCA` → complemented = `ACGT` (biological reality)
> 
> Real DNA antisense strands are reverse complements. Our algorithm does not reverse the string, which is why it fails on genomic data.

## 3. $\mathbb{Z}_4$ Hamming Error Correction (Algorithm V4)

> **Terminology correction:** Previous versions incorrectly called this "Hamming over $GF(4)$." $GF(4)$ is a Galois Field with different arithmetic. Our code operates over $\mathbb{Z}_4$ (integers modulo 4), which is a commutative ring, not a field.

For a data block of 4 symbols $D = [d_1, d_2, d_3, d_4]$ where $d_i \in \{0, 1, 2, 3\}$, we calculate 3 parity symbols:
*   $p_1 = (4 - (d_1 + d_2 + d_4) \bmod 4) \bmod 4$
*   $p_2 = (4 - (d_1 + d_3 + d_4) \bmod 4) \bmod 4$
*   $p_3 = (4 - (d_2 + d_3 + d_4) \bmod 4) \bmod 4$

The transmitted block is $T = [p_1, p_2, d_1, p_3, d_2, d_3, d_4]$.

**Syndrome Decoding:**
If the received block $R$ contains a single-symbol mutation, the syndrome vector $S = [s_1, s_2, s_3]$ uniquely identifies the error position and magnitude:
*   $s_1 = (r_1 + r_3 + r_5 + r_7) \bmod 4$
*   $s_2 = (r_2 + r_3 + r_6 + r_7) \bmod 4$
*   $s_3 = (r_4 + r_5 + r_6 + r_7) \bmod 4$

**Verified:** All 21 possible single-symbol errors (7 positions × 3 non-zero error magnitudes) produce unique syndromes. This was confirmed by exhaustive brute-force computation.

**Advantage over binary Hamming:** Both have identical 175% overhead (7 symbols per 4 data symbols). However, each $\mathbb{Z}_4$ block encodes 8 bits of data (4 symbols × 2 bits) versus 4 bits for binary Hamming. This means fewer blocks per byte, and therefore fewer opportunities for uncorrectable multi-error events within a single block.

## 4. Elias Gamma Coding (V5 → V6 Upgrade)
Algorithm V5 used a fixed 4-bit field for match lengths, capping the maximum match at $6 + 15 = 21$ symbols. This created an artificial compression ceiling on highly repetitive data.

V6 replaces this with Elias Gamma coding, a universal code representing integer $n \geq 1$ in $2\lfloor\log_2 n\rfloor + 1$ bits:
- $n = 1$: encoded as `1` (1 bit)
- $n = 2$: encoded as `010` (3 bits)
- $n = 100$: encoded as `00000001100100` (13 bits)
- $n = 100000$: encoded as approximately 33 bits

This allows encoding arbitrarily long repetitive sequences efficiently.

## 5. Shannon Entropy (Compression Limits)
The theoretical maximum compression limit is governed by Shannon entropy:
$$H(X) = - \sum_{i=1}^{n} P(x_i) \log_2 P(x_i)$$

Data with entropy approaching 8 bits/byte (e.g., encrypted files, compressed JPEGs) cannot be further compressed by any algorithm. Our algorithm's worst-case expansion ratio on such data is **150%** (each of 4 bases per byte costs 3 bits as a literal: $4 \times 3 = 12$ bits vs. the original 8 bits, giving $12/8 = 1.5$).
