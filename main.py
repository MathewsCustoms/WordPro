import itertools
import string
from tqdm import tqdm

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
    return list(set(variants))  # Remove duplicates

def is_likely_password(s):
    # Basic password complexity check
    has_upper = any(c.isupper() for c in s)
    has_lower = any(c.islower() for c in s)
    has_digit = any(c.isdigit() for c in s)
    no_repeats = not (s.count(s[0]) == len(s))  # avoid all same char
    return has_upper and has_lower and has_digit and no_repeats

def count_total_combos(variants, total_length, charset):
    total = 0
    for variant in variants:
        pad_len = total_length - len(variant)
        if pad_len <= 0:
            total += 1
            continue
        total_combos = len(charset) ** pad_len
        # EndPad
        total += total_combos
        # Shifts
        total += total_combos * (total_length - len(variant))
    return total

def stream_all_to_file(variants, total_length, charset, file_handle):
    total = count_total_combos(variants, total_length, charset)
    with tqdm(total=total, desc="Generating", unit="combo") as pbar:
        for variant in variants:
            pad_len = total_length - len(variant)
            if pad_len <= 0:
                if is_likely_password(variant):
                    file_handle.write(variant + "\n")
                pbar.update(1)
                continue

            # EndPad
            for combo in itertools.product(charset, repeat=pad_len):
                new_str = variant + ''.join(combo)
                if is_likely_password(new_str):
                    file_handle.write(new_str + "\n")
                pbar.update(1)

            # Shifts
            for shift_pos in range(1, total_length - len(variant) + 1):
                for combo in itertools.product(charset, repeat=pad_len):
                    combo_str = ''.join(combo)
                    shifted = combo_str[:shift_pos] + variant + combo_str[shift_pos:]
                    if is_likely_password(shifted):
                        file_handle.write(shifted + "\n")
                    pbar.update(1)

def main():
    while True:
        word = input("Enter a word: ").strip()
        total_length = int(input("Enter total length: ").strip())

        charset_choice = input("Choose charset: (1) Letters+Digits (2) Letters+Digits+Symbols: ").strip()
        if charset_choice == "2":
            charset = string.ascii_letters + string.digits + "!@#$%^&*"
        else:
            charset = string.ascii_letters + string.digits

        variants = generate_variants(word)

        with open("output.txt", "w", encoding="utf-8") as f:
            stream_all_to_file(variants, total_length, charset, f)

        print("Likely password combinations saved to output.txt")

        restart = input("Start over? (y/n): ").strip().lower()
        if restart != 'y':
            break

if __name__ == "__main__":
    main()

