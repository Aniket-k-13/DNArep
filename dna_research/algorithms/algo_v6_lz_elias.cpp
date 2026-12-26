#include <iostream>
#include <fstream>
#include <vector>
#include <string>
#include <unordered_map>
#include <algorithm>
#include <chrono>

using namespace std;

const char DNA_MAP[4] = {'A', 'C', 'G', 'T'};
int rev_map(char c) {
    if (c == 'A') return 0;
    if (c == 'C') return 1;
    if (c == 'G') return 2;
    if (c == 'T') return 3;
    return 0;
}
char get_complement(char c) {
    if (c == 'A') return 'T';
    if (c == 'T') return 'A';
    if (c == 'C') return 'G';
    if (c == 'G') return 'C';
    return c;
}

class BitWriter {
public:
    vector<uint8_t> data;
    uint8_t current_byte = 0;
    int bit_count = 0;

    void write(uint32_t value, int bits) {
        for (int i = bits - 1; i >= 0; --i) {
            uint8_t bit = (value >> i) & 1;
            current_byte = (current_byte << 1) | bit;
            bit_count++;
            if (bit_count == 8) {
                data.push_back(current_byte);
                current_byte = 0;
                bit_count = 0;
            }
        }
    }
    
    void write_elias_gamma(uint32_t n) {
        if (n == 0) return;
        int k = 0;
        uint32_t temp = n;
        while (temp > 1) {
            k++;
            temp >>= 1;
        }
        for (int i = 0; i < k; i++) write(0, 1);
        write(n, k + 1);
    }

    void flush() {
        if (bit_count > 0) {
            data.push_back(current_byte << (8 - bit_count));
            bit_count = 0;
        }
    }
};

class BitReader {
public:
    const vector<uint8_t>& data;
    size_t byte_idx = 0;
    int bit_idx = 7;

    BitReader(const vector<uint8_t>& d) : data(d) {}

    int read(int bits) {
        int value = 0;
        for (int i = 0; i < bits; ++i) {
            if (byte_idx >= data.size()) return -1;
            uint8_t bit = (data[byte_idx] >> bit_idx) & 1;
            value = (value << 1) | bit;
            bit_idx--;
            if (bit_idx < 0) {
                bit_idx = 7;
                byte_idx++;
            }
        }
        return value;
    }
};

string bytes_to_dna(const vector<uint8_t>& data) {
    string dna_seq = "";
    dna_seq.reserve(data.size() * 4);
    for (uint8_t byte : data) {
        for (int i = 3; i >= 0; --i) {
            int val = (byte >> (i * 2)) & 0b11;
            dna_seq += DNA_MAP[val];
        }
    }
    return dna_seq;
}

vector<uint8_t> dna_to_bytes(string dna_seq) {
    while (dna_seq.length() % 4 != 0) {
        dna_seq += 'A';
    }
    vector<uint8_t> byte_array;
    byte_array.reserve(dna_seq.length() / 4);
    for (size_t i = 0; i < dna_seq.length(); i += 4) {
        uint8_t byte_val = 0;
        for (int j = 0; j < 4; ++j) {
            byte_val |= (rev_map(dna_seq[i + j]) << ((3 - j) * 2));
        }
        byte_array.push_back(byte_val);
    }
    return byte_array;
}

uint64_t hash_seq(const string& seq, size_t pos, int len) {
    uint64_t h = 0;
    for (int i = 0; i < len; ++i) {
        h = (h << 2) | rev_map(seq[pos + i]);
    }
    return h;
}

vector<uint8_t> compress(const vector<uint8_t>& data) {
    if (data.empty()) return {};
    string dna_seq = bytes_to_dna(data);
    
    BitWriter writer;
    const int WINDOW_SIZE = 4095;
    const int MIN_MATCH = 6;
    
    size_t i = 0;
    size_t seq_len = dna_seq.length();
    
    vector<vector<size_t>> hash_map(4096);
    
    while (i < seq_len) {
        int best_len = 0;
        int best_offset = 0;
        int best_is_comp = 0;
        
        if (seq_len - i >= MIN_MATCH) {
            uint64_t h_exact = hash_seq(dna_seq, i, MIN_MATCH);
            
            string comp_str = "";
            for(int k=0; k<MIN_MATCH; k++) comp_str += get_complement(dna_seq[i+k]);
            uint64_t h_comp = hash_seq(comp_str, 0, MIN_MATCH);
            
            for (auto it = hash_map[h_exact].rbegin(); it != hash_map[h_exact].rend(); ++it) {
                size_t j = *it;
                if (i - j > WINDOW_SIZE) break;
                
                int match_len = MIN_MATCH;
                while (i + match_len < seq_len && dna_seq[j + match_len] == dna_seq[i + match_len]) {
                    match_len++;
                }
                
                if (match_len > best_len) {
                    best_len = match_len;
                    best_offset = i - j;
                    best_is_comp = 0;
                }
            }
            
            for (auto it = hash_map[h_comp].rbegin(); it != hash_map[h_comp].rend(); ++it) {
                size_t j = *it;
                if (i - j > WINDOW_SIZE) break;
                
                int comp_len = MIN_MATCH;
                while (i + comp_len < seq_len && dna_seq[j + comp_len] == get_complement(dna_seq[i + comp_len])) {
                    comp_len++;
                }
                
                if (comp_len > best_len) {
                    best_len = comp_len;
                    best_offset = i - j;
                    best_is_comp = 1;
                }
            }
        }
        
        if (best_len >= MIN_MATCH) {
            writer.write(1, 1);
            writer.write(best_is_comp, 1);
            writer.write(best_offset, 12);
            writer.write_elias_gamma(best_len - MIN_MATCH + 1);
            
            for (int k = 0; k < best_len; ++k) {
                if (i + k + MIN_MATCH <= seq_len) {
                    hash_map[hash_seq(dna_seq, i + k, MIN_MATCH)].push_back(i + k);
                }
            }
            i += best_len;
        } else {
            writer.write(0, 1);
            writer.write(rev_map(dna_seq[i]), 2);
            
            if (i + MIN_MATCH <= seq_len) {
                hash_map[hash_seq(dna_seq, i, MIN_MATCH)].push_back(i);
            }
            i++;
        }
    }
    writer.flush();
    return writer.data;
}

vector<uint8_t> decompress(const vector<uint8_t>& compressed_data) {
    if (compressed_data.empty()) return {};
    BitReader reader(compressed_data);
    string dna_seq = "";
    const int MIN_MATCH = 6;
    
    while (true) {
        int flag = reader.read(1);
        if (flag == -1) break;
        
        if (flag == 0) {
            int sym_val = reader.read(2);
            if (sym_val == -1) break;
            dna_seq += DNA_MAP[sym_val];
        } else {
            int is_comp = reader.read(1);
            int offset = reader.read(12);
            if (offset == -1) break;
            if (offset == 0) break; // End of file padding sometimes parses as 0 offset. Wait, offset is never 0 in my algorithm because best_offset = i - j, and j < i.
            
            int k = 0;
            while (true) {
                int b = reader.read(1);
                if (b == -1) goto end_decode;
                if (b == 1) break;
                k++;
            }
            int remainder = reader.read(k);
            if (remainder == -1) break;
            int n = (1 << k) | remainder;
            int length = n + MIN_MATCH - 1;
            
            size_t start_idx = dna_seq.length() - offset;
            for (int j = 0; j < length; ++j) {
                char c = dna_seq[start_idx + j];
                if (is_comp) c = get_complement(c);
                dna_seq += c;
            }
        }
    }
end_decode:
    return dna_to_bytes(dna_seq);
}

int main(int argc, char* argv[]) {
    if (argc < 4) {
        cout << "Usage: " << argv[0] << " <-c|-d> <input_file> <output_file>\n";
        return 1;
    }
    
    string mode = argv[1];
    ifstream infile(argv[2], ios::binary);
    if (!infile) return 1;
    vector<uint8_t> data((istreambuf_iterator<char>(infile)), istreambuf_iterator<char>());
    infile.close();
    
    vector<uint8_t> out_data;
    if (mode == "-c") {
        out_data = compress(data);
    } else if (mode == "-d") {
        out_data = decompress(data);
    }
    
    ofstream outfile(argv[3], ios::binary);
    outfile.write(reinterpret_cast<const char*>(out_data.data()), out_data.size());
    outfile.close();
    
    cout << "Processed " << data.size() << " bytes to " << out_data.size() << " bytes.\n";
    return 0;
}
