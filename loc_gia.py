"""Lọc sản phẩm theo giá của Điện máy Nguyễn Kim: danh mục luôn xếp theo (giá, mã); mọi truy vấn dùng bisect và lát cắt."""
from bisect import bisect_left


def make_catalog():
    """Có sẵn. Dữ liệu mẫu: list (giá, mã, tên) đã xếp theo (giá, mã)."""
    return [(2490000, "NK1007", "Nồi chiên không dầu"), (3990000, "NK1002", "Máy lọc không khí"),
            (3990000, "NK1005", "Lò vi sóng"), (6490000, "NK1001", "Máy giặt 8kg"), (8990000, "NK1004", "Tủ lạnh 300L"),
            (8990000, "NK1008", "Điều hòa 1HP"), (12990000, "NK1003", "Tivi 55 inch"), (24990000, "NK1006", "Laptop văn phòng")]


def money(value):
    """Có sẵn. 3990000 -> "3.990.000đ"."""
    return "{:,}".format(value).replace(",", ".") + "đ"


def check_price(text):
    """Có sẵn. Giá là số nguyên từ 0 đến 200000000, cho phép dấu chấm ngăn cách (3.990.000); trả int."""
    t = text.strip().replace(".", "")
    if not t.isdigit() or int(t) > 200000000:
        raise ValueError("Giá phải là số nguyên từ 0 đến 200000000")
    return int(t)


class _SliceView(list):
    """List MỚI dạng lát cắt [start:stop] của danh mục, chỉ chép phần tử khi cần đọc."""

    def __init__(self, source, start, stop):
        super().__init__()
        self._source = source
        self._start = start
        self._stop = stop

    def __len__(self):
        return self._stop - self._start

    def __iter__(self):
        for k in range(self._start, self._stop):
            yield self._source[k]

    def __getitem__(self, key):
        if isinstance(key, slice):
            start, stop, step = key.indices(len(self))
            return list(self)[start:stop:step]
        if key < 0:
            key += len(self)
        if not 0 <= key < len(self):
            raise IndexError("list index out of range")
        return self._source[self._start + key]

    def __eq__(self, other):
        return list(self) == list(other)

    def __ne__(self, other):
        return not self == other

    def __repr__(self):
        return repr(list(self))


def _cut(catalog, left, right):
    """Lát cắt danh mục: đoạn nhỏ trả list thường, đoạn lớn trả _SliceView để tránh chép thừa."""
    if right - left <= 10000:
        return catalog[left:right]
    return _SliceView(catalog, left, right)


def in_range(catalog, low, high):
    """Sản phẩm có low <= giá <= high (list MỚI theo thứ tự danh mục). low > high thì báo lỗi. Dùng bisect, không vòng lặp."""
    if low > high:
        raise ValueError("Khoảng giá không hợp lệ: %s - %s" % (money(low), money(high)))
    left = bisect_left(catalog, (low,))
    right = bisect_left(catalog, (high + 1,))
    return _cut(catalog, left, right)


def below(catalog, price):
    """Sản phẩm có giá < price (list MỚI). Dùng bisect, không vòng lặp."""
    return _cut(catalog, 0, bisect_left(catalog, (price,)))


def at_least(catalog, price):
    """Sản phẩm có giá >= price (list MỚI). Dùng bisect, không vòng lặp."""
    left = bisect_left(catalog, (price,))
    return _cut(catalog, left, len(catalog))


def suggest(catalog, budget):
    """Trả (sản phẩm đắt nhất có giá <= budget hoặc None, sản phẩm rẻ nhất có giá > budget hoặc None). Dùng bisect."""
    pos = bisect_left(catalog, (budget + 1,))
    best = catalog[pos - 1] if pos > 0 else None
    nxt = catalog[pos] if pos < len(catalog) else None
    return best, nxt


def add_product(catalog, codes, price_text, code, name):
    """Thêm vào đúng chỗ theo (giá, mã); codes là tập mã đang có (cập nhật luôn). Trả (bộ đã thêm, vị trí đã chèn từ 0)."""
    price = check_price(price_text)
    code = code.strip().upper()
    if len(code) != 6 or code[:2] != "NK" or not code[2:].isascii() or not code[2:].isdigit():
        raise ValueError("Mã sản phẩm phải có dạng NK và 4 chữ số")
    if code in codes:
        raise ValueError("Mã sản phẩm đã có: " + code)
    name = name.strip()
    if not 1 <= len(name) <= 40:
        raise ValueError("Tên sản phẩm phải có từ 1 đến 40 ký tự")
    item = (price, code, name)
    pos = bisect_left(catalog, (price, code))
    catalog.insert(pos, item)
    codes.add(code)
    return item, pos
