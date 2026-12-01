# Phân tích và thiết kế: sinh mã quà tặng

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `clean_chars(chars)` | `chars`: `str` (hoặc iterable chứa ký tự) | `list[str]` gồm các ký tự in hoa, không khoảng trắng, không trùng, xếp tăng dần (VD: `"AB12"` → `['1', '2', 'A', 'B']`) | **Bẫy 1** (`" b a 1 a "`): `['1', 'A', 'B']`<br>**Rỗng** (`""`, `"   "`): `[]` |
| `count_codes(chars, length)` | `chars`: `str` / `list[str]`<br>`length`: `int` | `int`: số mã dài `length` không có 2 ký tự cạnh nhau giống nhau (VD: `("AB12", 3)` → `36`) | **Bẫy 1** (`" b a 1 a "`, `2`): `6`<br>**Bẫy 2** (`length == 0`): `1`; (`length < 0` hoặc `chars` rỗng với `length > 0`): `0`<br>**Bẫy 3** (`"7"`, `3`): `0`<br>**Bẫy 4** (`"0123456789"`, `12`): `313810596090` |
| `generate_codes(chars, length)` | `chars`: `str` / `list[str]`<br>`length`: `int` | `list[str]`: toàn bộ mã dài `length`, xếp tăng dần theo thứ tự từ điển (VD: `("AB12", 2)` → `['12', '1A', ..., 'BA']`) | **Bẫy 1** (`" b a 1 a "`, `2`): `['1A', '1B', 'A1', 'AB', 'B1', 'BA']`<br>**Bẫy 2** (`length == 0`): `[""]`; (`length < 0` hoặc `chars` rỗng với `length > 0`): `[]`<br>**Bẫy 3** (`"7"`, `3`): `[]`<br>**Bẫy 5** (`0 <= length <= 4`): khớp số lượng với `count_codes` và tăng dần |
| `codes_message(chars, length)` | `chars`: `str` / `list[str]`<br>`length`: `int` | `str`: `"Đã sinh {tổng} mã, ví dụ: {mã1, mã2, mã3}"` (tối đa 3 mã đầu) | **Bẫy 1** (`" b a 1 a "`, `2`): `"Đã sinh 6 mã, ví dụ: 1A, 1B, A1"`<br>**Bẫy 2** (`""` hoặc `length <= 0`): `"Cấu hình mã không hợp lệ."`<br>**Bẫy 3** (`"7"`, `3`): `"Không sinh được mã nào với cấu hình này."`<br>**Bẫy 4** (`"0123456789"`, `12`): `"Có 313810596090 mã, vượt giới hạn 100000 mã mỗi lần sinh."` |

---

## 2. Ba câu hỏi kiểm tra; độ sâu call stack; hàm viết bằng vòng lặp

| Hàm đệ quy | Trường hợp cơ sở | Phần ghép (bước đệ quy) | Tiến về cơ sở | Độ sâu lớn nhất |
|---|---|---|---|---|
| `count_codes` (`_count`) | `length < 0` → `0`<br>`length == 0` → `1`<br>`num_chars == 0` → `0`<br>`length == 1` → `num_chars` | `(num_chars - 1) * _count(num_chars, length - 1)` | Mỗi lần gọi giảm `length` đi `1` cho đến khi chạm `1` | `L` frame trong `_count` (`L + 1` nếu tính cả `count_codes`). VD: `L = 12` là 12–13 frame, rất nhỏ so với giới hạn ~1000 của Python |
| `generate_codes` (`_generate`) | `length < 0` → `[]`<br>`length == 0` → `[""]`<br>`not cleaned` → `[]` | Lấy `shorter_codes = _generate(cleaned, length - 1)`, với mỗi `code` ghép thêm từng `ch` trong `cleaned` sao cho `code == ""` hoặc `code[-1] != ch` | Mỗi lần gọi giảm `length` đi `1` cho đến khi chạm `0` | `L + 1` frame trong `_generate`. Khi sinh qua `codes_message` với giới hạn 100.000 mã và $n \ge 2$, độ dài hợp lệ thường nhỏ ($L \le 17$), stack luôn an toàn |

**Vì sao `clean_chars` và `codes_message` không dùng đệ quy:**
- `clean_chars`: chỉ lọc khoảng trắng, đổi hoa, khử trùng và sắp xếp trên một tập ký tự có sẵn; dùng set comprehension + `sorted()` ngắn gọn, dễ đọc và không tốn chi phí call stack.
- `codes_message`: chỉ kiểm tra điều kiện rẽ nhánh và định dạng chuỗi thông báo, không có cấu trúc bài toán con lặp lại.

---

## 3. Công thức đệ quy cho số mã; liệt kê tay độ dài 2

Gọi $n$ là số ký tự phân biệt sau khi làm sạch (`len(clean_chars(chars))`) và $C(n, L)$ là số mã hợp lệ độ dài $L$:

$$
C(n, L) = \begin{cases}
1 & \text{nếu } L = 0 \\
0 & \text{nếu } L < 0 \text{ hoặc } (n = 0 \text{ và } L \ge 1) \\
n & \text{nếu } L = 1 \text{ và } n \ge 1 \\
(n - 1) \cdot C(n, L - 1) & \text{nếu } L \ge 2 \text{ và } n \ge 1
\end{cases}
$$

**Giải thích:** Với $L \ge 2$, mỗi mã hợp lệ dài $L - 1$ có đúng 1 ký tự cuối. Khi thêm ký tự thứ $L$, ta chỉ cần chọn 1 ký tự khác với ký tự cuối đó, nên có đúng $n - 1$ lựa chọn cho mỗi mã dài $L - 1$.

**Kiểm tra với `"AB12"` (sau làm sạch là `['1', '2', 'A', 'B']`, $n = 4$):**
- **Độ dài 1:** $C(4, 1) = 4$ (`1`, `2`, `A`, `B`).
- **Độ dài 2 (liệt kê tay):**
  - Bắt đầu bằng `1`: `12`, `1A`, `1B` (3 mã)
  - Bắt đầu bằng `2`: `21`, `2A`, `2B` (3 mã)
  - Bắt đầu bằng `A`: `A1`, `A2`, `AB` (3 mã)
  - Bắt đầu bằng `B`: `B1`, `B2`, `BA` (3 mã)
  - Tổng: **12 mã**. Theo công thức: $C(4, 2) = (4 - 1) \times C(4, 1) = 3 \times 4 = 12$ (khớp).
- **Độ dài 3:** Theo công thức: $C(4, 3) = (4 - 1) \times C(4, 2) = 3 \times 12 = 36$ (khớp kết quả chạy thử).

---

## 4. Quá trình `generate_codes("AB1", 2)`; vì sao thứ tự tăng dần

Làm sạch `"AB1"` thu được `cleaned = ['1', 'A', 'B']`.

```text
_generate(['1', 'A', 'B'], 0)
  └── [""]
        │  nối từng ký tự trong ['1', 'A', 'B']
        ▼
_generate(['1', 'A', 'B'], 1)
  └── ["1", "A", "B"]
        │  với mỗi mã, nối ch trong ['1', 'A', 'B'] sao cho ch != mã[-1]
        ├── "1" ──▶ bỏ '1', nối 'A' -> "1A", nối 'B' -> "1B"
        ├── "A" ──▶ nối '1' -> "A1", bỏ 'A', nối 'B' -> "AB"
        └── "B" ──▶ nối '1' -> "B1", nối 'A' -> "BA", bỏ 'B'
        ▼
Kết quả: ['1A', '1B', 'A1', 'AB', 'B1', 'BA']
```

**Vì sao kết quả tự động tăng dần theo thứ tự từ điển:**
1. Kết quả của độ dài $L - 1$ đã xếp tăng dần (đúng từ cơ sở `L = 0` và duy trì qua mỗi bước quy nạp).
2. Với hai tiền tố khác nhau $p_1 < p_2$ cùng độ dài $L - 1$, chúng đã khác nhau ở một vị trí trước đó nên khi nối thêm bất kỳ ký tự nào, $p_1 + c_1 < p_2 + c_2$ luôn đúng.
3. Với cùng một tiền tố $p$, vòng lặp bên trong duyệt `ch` theo đúng thứ tự tăng dần của `cleaned`, nên các mã mở rộng từ $p$ cũng tự động tăng dần.

---

## 5. Độ phức tạp

Gọi $n$ là số ký tự phân biệt sau khi làm sạch và $L$ là độ dài mã ($L \ge 1$, $n \ge 2$).

| Hàm | Thời gian | Bộ nhớ |
|---|---|---|
| `count_codes` | $O(L)$ *(nếu tính cả `clean_chars` trên chuỗi vào dài $m$: $O(m \log m + L)$)* | $O(L)$ cho call stack |
| `generate_codes` | $O(L \cdot n(n - 1)^{L - 1})$ *(cận trên $O(L \cdot n^L)$)* | $O(L \cdot n(n - 1)^{L - 1})$ để lưu danh sách mã kết quả + $O(L)$ call stack |

*(Trường hợp đặc biệt: nếu $n = 0$ hoặc $L = 0$ thì `generate_codes` chỉ tốn $O(1)$; nếu $n = 1$ và $L \ge 2$ thì dừng ở $L = 2$ với kết quả rỗng nên tốn $O(L)$ cho lời gọi đệ quy.)*

**Vì sao đếm trước khi sinh (`codes_message` gọi `count_codes` trước):**
`count_codes` chỉ thực hiện $L$ phép nhân nên chạy tức thì với chi phí $O(L)$, không tạo danh sách mã trong RAM. Nhờ đó, hệ thống phát hiện ngay các cấu hình quá lớn (như `"0123456789"` độ dài `12` có `313.810.596.090` mã) để từ chối an toàn, tránh việc gọi `generate_codes` gây tràn bộ nhớ và treo máy.

---

## Nghiên cứu mở rộng

**`itertools.product`:**
- **Sinh ra gì:** Tích Đề-các (mọi bộ `tuple` độ dài `repeat`) từ các phần tử của bộ ký tự đầu vào, bao gồm cả các bộ có hai ký tự đứng cạnh nhau giống nhau (tổng cộng $n^L$ bộ).
- **Theo thứ tự nào:** Thứ tự từ điển dựa trên thứ tự phần tử trong `iterable` đầu vào (phần tử cuối cùng thay đổi nhanh nhất).
- **Vì sao trả về từng bộ một (iterator) thay vì cả list:** Để tiết kiệm bộ nhớ ($O(L)$ thay vì $O(L \cdot n^L)$), cho phép xử lý dữ liệu lớn theo kiểu luồng (lazy evaluation) hoặc dừng sớm mà không phải cấp phát toàn bộ `list` trong RAM.

**Kết quả thực nghiệm bằng `nghien_cuu.py` (bộ `"0123456789"`, lặp 5 lần lấy trung bình):**

| Độ dài | Số mã | Giống nhau? | `generate_codes` (giây) | `product + lọc` (giây) | Số bộ `product` xét |
|---|---|---|---|---|---|
| 3 | 810 | Có (`True`) | 0.000380 | 0.002348 | 1.000 *(đệ quy: 1.010 lượt ghép)* |
| 4 | 7.290 | Có (`True`) | 0.002098 | 0.017642 | 10.000 *(đệ quy: 9.110 lượt ghép)* |
| 5 | 65.610 | Có (`True`) | 0.027363 | 0.208196 | 100.000 *(đệ quy: 82.010 lượt ghép)* |

**Phiên bản Python và máy đo:** Python 3.15.2, Windows 10, CPU Intel64 Family 6 Model 78 Stepping 3 (GenuineIntel).

**Cách chọn cho hệ thống và lý do:**
Chọn **`generate_codes` (đệ quy theo độ dài)** vì:
1. **Nhanh hơn rõ rệt** (nhanh hơn khoảng 6–8 lần trong phép đo thực tế): không tốn công tạo `tuple` không hợp lệ rồi mới lọc bỏ, cũng không phải chạy `all(...)` và `"".join(...)` trên từng bộ.
2. **Tránh sinh thừa với bộ ký tự ít:** Ví dụ với `"AB"` độ dài 10, `product` phải xét $2^{10} = 1.024$ bộ, còn đệ quy chỉ duy trì đúng 2 mã ở mỗi tầng; với 1 ký tự độ dài $\ge 2$, đệ quy trả rỗng ngay mà không lãng phí công sức.
3. Đáp ứng yêu cầu tự triển khai thuật toán của bài toán mà không phụ thuộc `itertools`.

**Nguồn đã đọc:**

1. Python Software Foundation — `itertools.product` documentation: https://docs.python.org/3/library/itertools.html#itertools.product
2. Python Software Foundation — `timeit` documentation: https://docs.python.org/3/library/timeit.html
