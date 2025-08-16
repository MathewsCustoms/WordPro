import itertools
import string
import multiprocessing as mp
import argparse
from tqdm import tqdm
import os

# ----- Helper Functions -----
def to_leet(word):
    leet_map = str.maketrans({
        'a': '4', 'e': '3', 'i': '1',
        'o': '0', 's': '5', 't': '7'
    })
    return word.lower().translate(leet_map)

def generate_variants(word):
    variants = [
        word,
        word.lower(),
        word.upper(),
        word.capitalize(),
        word[0].lower() + word[1:],
        ''.join(w.capitalize() for w in word.split()),  # CamelCase
        to_leet(word)
    ]
    return list(set(variants))

def is_likely_password(s):
    has_upper = any(c.isupper() for c in s)
    has_lower = any(c.islower() for c in s)
    has_digit = any(c.isdigit() for c in s)
    no_repeats = not (s.count(s[0]) == len(s))
    return has_upper and has_lower and has_digit and no_repeats

def count_total_combos(variants, total_length, charset):
    total = 0
    for variant in variants:
        pad_len = total_length - len(variant)
        if pad_len <= 0:
            total += 1
            continue
        total_combos = len(charset) ** pad_len
        total += total_combos  # EndPad
        total += total_combos * (total_length - len(variant))  # Shifts
    return total

# ----- Worker Process -----
def generate_worker(task_data):
    variant, total_length, charset = task_data
    pad_len = total_length - len(variant)
    results = []

    if pad_len <= 0:
        if is_likely_password(variant):
            results.append(variant + "\n")
        return results

    # EndPad
    for combo in itertools.product(charset, repeat=pad_len):
        new_str = variant + ''.join(combo)
        if is_likely_password(new_str):
            results.append(new_str + "\n")

    # Shifts
    for shift_pos in range(1, total_length - len(variant) + 1):
        for combo in itertools.product(charset, repeat=pad_len):
            combo_str = ''.join(combo)
            shifted = combo_str[:shift_pos] + variant + combo_str[shift_pos:]
            if is_likely_password(shifted):
                results.append(shifted + "\n")

    return results

# ----- Writer Process -----
def writer_process(queue, filename, total_count):
    with open(filename, "w", encoding="utf-8") as f, tqdm(total=total_count, desc="Generating", unit="combo") as pbar:
        while True:
            batch = queue.get()
            if batch is None:  # Shutdown signal
                break
            for line in batch:
                f.write(line)
            pbar.update(len(batch))

# ----- Main -----
def main():
    parser = argparse.ArgumentParser(description="Password Variant Generator with optional GPU")
    parser.add_argument("--use-gpu", action="store_true", help="Enable GPU acceleration (if available)")
    parser.add_argument("--processes", type=int, default=max(1, os.cpu_count() // 2), help="Number of CPU processes to use")
    args = parser.parse_args()

    word = input("Enter a word: ").strip()
    total_length = int(input("Enter total length: ").strip())

    charset_choice = input("Choose charset: (1) Letters+Digits (2) Letters+Digits+Symbols: ").strip()
    if charset_choice == "2":
        charset = string.ascii_letters + string.digits + "!@#$%^&*"
    else:
        charset = string.ascii_letters + string.digits

    variants = generate_variants(word)
    total_combos = count_total_combos(variants, total_length, charset)

    task_data = [(variant, total_length, charset) for variant in variants]

    queue = mp.Queue(maxsize=10)

    # Start writer process
    writer = mp.Process(target=writer_process, args=(queue, "output.txt", total_combos))
    writer.start()

    # Start worker pool
    with mp.Pool(processes=args.processes) as pool:
        for batch in pool.imap_unordered(generate_worker, task_data):
            queue.put(batch)

    # Stop writer process
    queue.put(None)
    writer.join()

    print("Likely password combinations saved to output.txt")

if __name__ == "__main__":
    main()

