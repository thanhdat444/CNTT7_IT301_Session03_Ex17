"""Nghiên cứu mở rộng: so sánh generate_codes (đệ quy) và itertools.product + lọc."""

import itertools
import platform
import sys
import timeit

from sinh_ma import clean_chars, generate_codes


def generate_with_product(chars, length):
    """Sinh mọi mã dài length bằng itertools.product rồi lọc các mã có hai ký tự cạnh nhau giống nhau."""
    cleaned = clean_chars(chars)
    if length < 0:
        return []
    if length == 0:
        return [""]
    if not cleaned:
        return []

    result = []
    for combo in itertools.product(cleaned, repeat=length):
        if all(combo[i] != combo[i + 1] for i in range(length - 1)):
            result.append("".join(combo))
    return result


def count_recursive_checks(num_chars, length):
    """Số lần kiểm tra ký tự nối thêm của generate_codes từ độ dài 1 đến length."""
    if length <= 0 or num_chars == 0:
        return 0
    total_checks = num_chars
    valid_prev = num_chars
    for _ in range(2, length + 1):
        total_checks += valid_prev * num_chars
        valid_prev *= num_chars - 1
    return total_checks


def main():
    chars = "0123456789"
    n = len(clean_chars(chars))
    lengths = [3, 4, 5]
    repeats = 5

    print(f"Python: {sys.version.split()[0]} | OS: {platform.system()} {platform.release()} | CPU: {platform.processor()}")
    print("-" * 92)
    print(f"{'Độ dài':>6} | {'Số mã':>8} | {'Giống nhau?':>11} | {'generate_codes (s)':>18} | {'product + lọc (s)':>17} | {'Số bộ product':>13} | {'Lượt xét đệ quy':>15}")
    print("-" * 92)

    for length in lengths:
        rec_codes = generate_codes(chars, length)
        prod_codes = generate_with_product(chars, length)
        same = rec_codes == prod_codes

        t_rec = timeit.timeit(lambda: generate_codes(chars, length), number=repeats) / repeats
        t_prod = timeit.timeit(lambda: generate_with_product(chars, length), number=repeats) / repeats

        num_product_tuples = n ** length
        num_rec_checks = count_recursive_checks(n, length)

        print(
            f"{length:>6} | {len(rec_codes):>8} | {str(same):>11} | "
            f"{t_rec:>18.6f} | {t_prod:>17.6f} | {num_product_tuples:>13} | {num_rec_checks:>15}"
        )


if __name__ == "__main__":
    main()
