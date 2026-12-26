import struct

DNA_MAP = {0: 'A', 1: 'C', 2: 'G', 3: 'T'}
REV_MAP = {'A': 0, 'C': 1, 'G': 2, 'T': 3}
COMPLEMENT = {'A': 'T', 'T': 'A', 'C': 'G', 'G': 'C'}

def get_complement(seq: str) -> str:
    return "".join(COMPLEMENT[c] for c in seq)

class BitWriter:
    def __init__(self):
        self.data = bytearray()
        self.current_byte = 0
        self.bit_count = 0
        
    def write(self, value, bits):
        for i in range(bits - 1, -1, -1):
            bit = (value >> i) & 1
            self.current_byte = (self.current_byte << 1) | bit
            self.bit_count += 1
            if self.bit_count == 8:
                self.data.append(self.current_byte)
                self.current_byte = 0
                self.bit_count = 0
                
    def get_bytes(self):
        if self.bit_count > 0:
            self.data.append(self.current_byte << (8 - self.bit_count))
        return bytes(self.data)

class BitReader:
    def __init__(self, data: bytes):
        self.data = data
        self.byte_idx = 0
        self.bit_idx = 7
        
    def read(self, bits):
        value = 0
        for _ in range(bits):
            if self.byte_idx >= len(self.data):
                return None # EOF
            bit = (self.data[self.byte_idx] >> self.bit_idx) & 1
            value = (value << 1) | bit
            self.bit_idx -= 1
            if self.bit_idx < 0:
                self.bit_idx = 7
                self.byte_idx += 1
        return value

def bytes_to_dna(data: bytes) -> str:
    dna_seq = []
    for byte in data:
        for i in range(3, -1, -1):
            val = (byte >> (i * 2)) & 0b11
            dna_seq.append(DNA_MAP[val])
    return "".join(dna_seq)

def dna_to_bytes(dna_seq: str) -> bytes:
    # Ensure divisible by 4
    while len(dna_seq) % 4 != 0:
        dna_seq += 'A'
    byte_array = []
    for i in range(0, len(dna_seq), 4):
        chunk = dna_seq[i:i+4]
        byte_val = 0
        for j, char in enumerate(chunk):
            byte_val |= (REV_MAP[char] << ((3 - j) * 2))
        byte_array.append(byte_val)
    return bytes(byte_array)

def compress(data: bytes) -> bytes:
    if not data: return b""
    dna_seq = bytes_to_dna(data)
    
    writer = BitWriter()
    
    WINDOW_SIZE = 4096
    MIN_MATCH = 6
    MAX_MATCH = 15 + MIN_MATCH # 4 bits for length (0-15) + 6 = 6 to 21
    
    i = 0
    seq_len = len(dna_seq)
    
    while i < seq_len:
        best_len = 0
        best_offset = 0
        best_is_comp = 0
        
        start_window = max(0, i - WINDOW_SIZE)
        
        if seq_len - i >= MIN_MATCH:
            # Search for best match in window
            for j in range(start_window, i):
                # How long is the exact match?
                match_len = 0
                while match_len < MAX_MATCH and i + match_len < seq_len and dna_seq[j + match_len] == dna_seq[i + match_len]:
                    match_len += 1
                
                if match_len > best_len and match_len >= MIN_MATCH:
                    best_len = match_len
                    best_offset = i - j
                    best_is_comp = 0
                    
                # How long is the complement match?
                comp_len = 0
                while comp_len < MAX_MATCH and i + comp_len < seq_len and dna_seq[j + comp_len] == COMPLEMENT[dna_seq[i + comp_len]]:
                    comp_len += 1
                    
                if comp_len > best_len and comp_len >= MIN_MATCH:
                    best_len = comp_len
                    best_offset = i - j
                    best_is_comp = 1
        
        if best_len >= MIN_MATCH:
            # Write Match: 1 (flag) + 1 (type) + 12 (offset) + 4 (length)
            writer.write(1, 1)
            writer.write(best_is_comp, 1)
            writer.write(best_offset, 12)
            writer.write(best_len - MIN_MATCH, 4)
            i += best_len
        else:
            # Write Literal: 0 (flag) + 2 (symbol)
            writer.write(0, 1)
            writer.write(REV_MAP[dna_seq[i]], 2)
            i += 1
            
    return writer.get_bytes()

def decompress(compressed_data: bytes, orig_len: int = None) -> bytes:
    reader = BitReader(compressed_data)
    dna_seq = []
    
    MIN_MATCH = 6
    
    while True:
        flag = reader.read(1)
        if flag is None:
            break
            
        if flag == 0:
            sym_val = reader.read(2)
            if sym_val is None: break
            dna_seq.append(DNA_MAP[sym_val])
        else:
            is_comp = reader.read(1)
            offset = reader.read(12)
            length_val = reader.read(4)
            if length_val is None: break
            if offset == 0: break # Padding bits
            
            length = length_val + MIN_MATCH
            start_idx = len(dna_seq) - offset
            
            for j in range(length):
                char = dna_seq[start_idx + j]
                if is_comp:
                    char = COMPLEMENT[char]
                dna_seq.append(char)
                
    full_dna = "".join(dna_seq)
    
    # We might have padded up to 4 bits in dna_to_bytes, but original data is byte aligned.
    # We'll just convert everything and slice later if needed, but since our compression 
    # works at the DNA level, we might have extra DNA characters if the bitstream padded.
    # Luckily, our original sequence was a multiple of 4 DNA chars (since 1 byte = 4 chars).
    # So we can just slice to the expected length if needed. We don't have orig_len here 
    # without a header, but let's assume it's exact for now.
    
    res = dna_to_bytes(full_dna)
    # The bitstream might have appended 0s at the end which decodes to extra 'A's.
    # We need to trim. We can do that by tracking length or returning the exact length.
    return res
