import os
import subprocess

CORPUS_DIR = "corpus"
V7_EXE = "./algo_v7_ab.exe"

def run_ab_test():
    files = [f for f in os.listdir(CORPUS_DIR) 
             if os.path.isfile(os.path.join(CORPUS_DIR, f)) and f != "cantrbry.tar.gz"]
    
    print("# A/B TEST: Reverse Complement ON vs OFF")
    print("# This is the critical experiment to prove biological matching adds value.\n")
    print("| File | Original | Comp ON Size | Comp ON % | Exact | Complement | Comp OFF Size | Comp OFF % | Exact | Diff |")
    print("|------|----------|-------------|-----------|-------|------------|---------------|------------|-------|------|")
    
    total_on = 0
    total_off = 0
    total_orig = 0
    total_comp_matches = 0
    
    for f in sorted(files):
        filepath = os.path.join(CORPUS_DIR, f)
        
        # Run WITH complement
        r_on = subprocess.run([V7_EXE, filepath, "--complement"], capture_output=True, text=True)
        parts_on = r_on.stdout.strip().split("|")
        orig = int(parts_on[0])
        on_size = int(parts_on[1])
        on_ratio = float(parts_on[2])
        on_exact = int(parts_on[3])
        on_comp = int(parts_on[4])
        
        # Run WITHOUT complement
        r_off = subprocess.run([V7_EXE, filepath, "--no-complement"], capture_output=True, text=True)
        parts_off = r_off.stdout.strip().split("|")
        off_size = int(parts_off[1])
        off_ratio = float(parts_off[2])
        off_exact = int(parts_off[3])
        
        total_on += on_size
        total_off += off_size
        total_orig += orig
        total_comp_matches += on_comp
        
        diff = off_ratio - on_ratio
        sign = "+" if diff > 0 else ""
        
        print(f"| `{f}` | {orig} | {on_size} | {on_ratio:.1f}% | {on_exact} | **{on_comp}** | {off_size} | {off_ratio:.1f}% | {off_exact} | {sign}{diff:.2f}% |")
    
    on_total_ratio = total_on / total_orig * 100
    off_total_ratio = total_off / total_orig * 100
    
    print(f"\n**Totals:**")
    print(f"- Complement ON:  {total_on} bytes ({on_total_ratio:.2f}%)")
    print(f"- Complement OFF: {total_off} bytes ({off_total_ratio:.2f}%)")
    print(f"- Difference:     {off_total_ratio - on_total_ratio:.2f}% improvement from complement")
    print(f"- Total complement matches found: {total_comp_matches}")
    
    if total_comp_matches == 0:
        print("\n** VERDICT: Complement search found ZERO matches. The biological feature adds NOTHING on general text data.**")
    elif off_total_ratio - on_total_ratio < 0.5:
        print(f"\n** VERDICT: Complement search found {total_comp_matches} matches but improvement is negligible (<0.5%). The feature has minimal practical value on general text data.**")
    else:
        print(f"\n** VERDICT: Complement search provides {off_total_ratio - on_total_ratio:.2f}% improvement with {total_comp_matches} complement matches. The biological feature has measurable value.**")

if __name__ == "__main__":
    run_ab_test()
