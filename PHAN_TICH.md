
# Phân tích và thiết kế: lọc sản phẩm theo giá Nguyễn Kim

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
| ----------- | ----------------------- | ---------------------------- | --------------------------- |
| 1. Xem danh mục | Không nhập | Mỗi sản phẩm một dòng `<số thứ tự từ 1>. <mã> \| <tên> \| <giá>đ` rồi `Có <n> sản phẩm` | Danh mục rỗng vẫn in `Có 0 sản phẩm` |
| 2. Lọc theo giá | Menu phụ `1`–`4`; giá nhập dạng chuỗi có thể có dấu chấm | `show_rows` danh sách lọc được rồi `Có <n> sản phẩm` | Giá sai: `Lỗi: Giá phải là số nguyên từ 0 đến 200000000`; `từ > đến`: `Lỗi: Khoảng giá không hợp lệ: <từ>đ - <đến>đ`; chọn khác 1–4: `Lỗi: Lựa chọn lọc phải từ 1 đến 4` |
| 3. Gợi ý theo ngân sách | Ngân sách (str) | `Vừa túi tiền nhất: <mã> \| <tên> \| <giá>đ` (đắt nhất ≤ ngân sách) và `Rẻ nhất vượt ngân sách: <...>` (rẻ nhất > ngân sách) | Không có sản phẩm phù hợp: in `không có` sau nhãn; ngân sách sai: `Lỗi: Giá phải là số nguyên từ 0 đến 200000000` |
| 4. Thêm sản phẩm | Giá (str), mã (str), tên (str) | `Đã thêm <mã> ở vị trí <i>` (vị trí tính từ 1) | Giá sai; mã sai: `Lỗi: Mã sản phẩm phải có dạng NK và 4 chữ số`; trùng mã: `Lỗi: Mã sản phẩm đã có: <mã>`; tên rỗng/quá 40: `Lỗi: Tên sản phẩm phải có từ 1 đến 40 ký tự` |
| 5. Thoát | Không nhập | `Danh mục có <n> sản phẩm. Tạm biệt!` | — |
| Menu chính | Lựa chọn (str) | `1`–`5` thực hiện chức năng | Khác `1`–`5`: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

## 2. Luồng chương trình và menu phụ

```
catalog = make_catalog()
codes = {mã của từng sản phẩm trong catalog}
lặp mãi:
    show_menu()
    chon = input("Chọn chức năng (1-5): ").strip()
    "1": show_rows(catalog)
    "2": filter_menu(catalog)
    "3": thử: budget = check_price(input(...)); best, nxt = suggest(catalog, budget)
             in "Vừa túi tiền nhất: ..." / "không có"
             in "Rẻ nhất vượt ngân sách: ..." / "không có"
         lỗi ValueError: in "Lỗi: ..."
    "4": thử: đọc giá, mã, tên; item, pos = add_product(catalog, codes, ...)
             in "Đã thêm <mã> ở vị trí <pos+1>"
         lỗi ValueError: in "Lỗi: ..."
    "5": in "Danh mục có <len(catalog)> sản phẩm. Tạm biệt!"; dừng
    khác: in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."

filter_menu(catalog):
    in 4 dòng: 1. Trong khoảng giá / 2. Dưới mức giá / 3. Từ mức giá trở lên / 4. Quay lại
    chon = input("Chọn cách lọc (1-4): ").strip()
    "4": quay lại menu chính
    khác 1..3: in "Lỗi: Lựa chọn lọc phải từ 1 đến 4"; quay lại
    "1": low = check_price("Giá từ: "); high = check_price("Giá đến: "); show_rows(in_range(...))
    "2": price = check_price("Giá: "); show_rows(below(catalog, price))
    "3": price = check_price("Giá: "); show_rows(at_least(catalog, price))
    mọi ValueError: in "Lỗi: ..."; quay lại menu chính
```

## 3. Mốc tìm cho bisect; bảng vị trí trên dữ liệu mẫu

Danh mục xếp theo `(giá, mã)`. Với `bisect_left(catalog, (x,))`: bộ một phần tử `(x,)` so với bộ ba `(giá, mã, tên)` theo từng phần tử: so phần tử đầu `x` với `giá`; nếu bằng nhau thì bộ `(x,)` **ngắn hơn** nên đứng trước mọi sản phẩm có giá `x`, bất kể mã. Vì vậy `bisect_left(catalog, (x,))` trả vị trí đầu tiên có giá ≥ x (mốc bắt đầu cụm giá x).

| Mốc tìm | Lệnh | Vị trí trả về trên dữ liệu mẫu |
| ----------- | ----------------------- | ----------------------- |
| 3.990.000 | `bisect_left(catalog, (3990000,))` | 1 (NK1002) |
| 4.000.000 | `bisect_left(catalog, (4000000,))` | 3 (NK1001, giá 6.490.000) |
| 8.990.000 | `bisect_left(catalog, (8990000,))` | 4 (NK1004) |
| 9.000.000 | `bisect_left(catalog, (9000000,))` | 6 (NK1003, giá 12.990.000) |

Các truy vấn: `in_range(low, high)` = `catalog[bisect_left((low,)) : bisect_left((high + 1,))]`; `below(price)` = `catalog[:bisect_left((price,))]`; `at_least(price)` = `catalog[bisect_left((price,)):]`; `suggest(budget)`: `pos = bisect_left((budget + 1,))`, đắt nhất ≤ budget là `catalog[pos - 1]` (nếu `pos > 0`), rẻ nhất > budget là `catalog[pos]` (nếu `pos < len`).

## 4. Mốc "giá đến + 1"

Vì giá là số nguyên nên `giá ≤ high` tương đương `giá < high + 1`, do đó mốc `bisect_left(catalog, (high + 1,))` là vị trí đầu tiên có giá ≥ high + 1, tức ngay sau mọi sản phẩm có giá bằng high. Lát cắt `[left : right]` nhờ vậy bao trọn cả sản phẩm đúng bằng `high`.

`bisect_right(catalog, (high,))` sai: `bisect_right` trả vị trí chèn sau các bộ bằng `(high,)`, nhưng mọi sản phẩm cùng giá `high` có bộ ba lớn hơn `(high,)` (vì bộ ba dài hơn), nên `bisect_right` dừng **trước** cả cụm giá high — làm mất toàn bộ sản phẩm có giá đúng bằng "giá đến".

## 5. Big-O

Tra cứu `in_range`, `below`, `at_least`, `suggest`: hai lần `bisect_left` tốn `O(log n)`; việc trả kết quả tốn `O(k)` nếu sao chép `k` phần tử (code trả lát cắt mới; với đoạn lớn dùng view `_SliceView` chỉ `O(1)` khi chỉ cần `len`, và vẫn đúng thứ tự phần tử khi đọc). `suggest` chỉ `O(log n)` vì không sao chép. Thêm sản phẩm: `bisect_left` `O(log n)` + `catalog.insert` `O(n)` dịch phần tử, tổng `O(n)`. Xem toàn danh mục `O(n)`.
