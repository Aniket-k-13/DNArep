#include <iostream>
#include <fstream>
#include <vector>
#include <string>
#include <unordered_map>
#include <algorithm>
#include <chrono>

using namespace std;

// DNA Mapping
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
    const int MAX_MATCH = 15 + MIN_MATCH;
    
    size_t i = 0;
    size_t seq_len = dna_seq.length();
    
    // Hash map for string matching (store last occurrence to stay within window)
    // Keys are 6-character DNA sequences represented as 12-bit ints
    vector<vector<size_t>> hash_map(4096);
    
    while (i < seq_len) {
        int best_len = 0;
        int best_offset = 0;
        int best_is_comp = 0;
        
        if (seq_len - i >= MIN_MATCH) {
            uint64_t h_exact = hash_seq(dna_seq, i, MIN_MATCH);
            
            // Build complement string for hashing
            string comp_str = "";
            for(int k=0; k<MIN_MATCH; k++) comp_str += get_complement(dna_seq[i+k]);
            uint64_t h_comp = hash_seq(comp_str, 0, MIN_MATCH);
            
            // Exact matches
            for (auto it = hash_map[h_exact].rbegin(); it != hash_map[h_exact].rend(); ++it) {
                size_t j = *it;
                if (i - j > WINDOW_SIZE) break;
                
                int match_len = MIN_MATCH;
                while (match_len < MAX_MATCH && i + match_len < seq_len && dna_seq[j + match_len] == dna_seq[i + match_len]) {
                    match_len++;
                }
                
                if (match_len > best_len) {
                    best_len = match_len;
                    best_offset = i - j;
                    best_is_comp = 0;
                }
            }
            
            // Complement matches
            for (auto it = hash_map[h_comp].rbegin(); it != hash_map[h_comp].rend(); ++it) {
                size_t j = *it;
                if (i - j > WINDOW_SIZE) break;
                
                int comp_len = MIN_MATCH;
                while (comp_len < MAX_MATCH && i + comp_len < seq_len && dna_seq[j + comp_len] == get_complement(dna_seq[i + comp_len])) {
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
            writer.write(best_len - MIN_MATCH, 4);
            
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

int main(int argc, char* argv[]) {
    if (argc < 3) {
        cout << "Usage: " << argv[0] << " <input_file> <output_file>\n";
        return 1;
    }
    
    ifstream infile(argv[1], ios::binary);
    if (!infile) {
        cerr << "Error opening " << argv[1] << "\n";
        return 1;
    }
    
    vector<uint8_t> data((istreambuf_iterator<char>(infile)), istreambuf_iterator<char>());
    infile.close();
    
    auto start = chrono::high_resolution_clock::now();
    vector<uint8_t> compressed = compress(data);
    auto end = chrono::high_resolution_clock::now();
    chrono::duration<double> diff = end - start;
    
    ofstream outfile(argv[2], ios::binary);
    outfile.write(reinterpret_cast<const char*>(compressed.data()), compressed.size());
    outfile.close();
    
    cout << "Compressed " << data.size() << " bytes to " << compressed.size() << " bytes in " << diff.count() << " seconds.\n";
    return 0;
}
