# Tìm chuỗi con thủ công (dùng cho tìm kiếm sản phẩm theo tên)

def contains(h, nd):
    last = 0
    for _ in nd:
        last += 1
    total = 0
    for _ in h:
        total += 1
    i = 0
    while i + last <= total:
        j = 0
        while j < last and h[i + j] == nd[j]:
            j += 1
        if j == last:
            return True
        i += 1
    return False
