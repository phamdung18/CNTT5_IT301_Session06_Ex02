"""Dọn danh sách đơn GrabMerchant tại chỗ."""

import sys


if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def is_cancelled(status):
    """Có sẵn: nhận diện trạng thái hủy, không phụ thuộc hoa/thường."""
    return str(status).strip().upper() == "CANCELLED"


def remove_cancelled(orders):
    """Xóa tại chỗ mọi đơn hủy, giữ thứ tự đơn còn lại."""
    write = 0
    for read in range(len(orders)):
        if not is_cancelled(orders[read][1]):
            # Mỗi đơn còn lại được ghi tối đa một lần: O(n) thời gian.
            orders[write] = orders[read]
            write += 1

    removed = len(orders) - write
    del orders[write:]
    return removed


def keep_last(orders, k):
    """Giữ tại chỗ k đơn cuối, đúng thứ tự; trả về số đơn đã bỏ."""
    original_size = len(orders)
    if k <= 0:
        del orders[:]
        return original_size
    if k >= original_size:
        return 0

    start = original_size - k
    # Vế phải được tạo trước khi gán nên vùng nguồn không bị ghi đè.
    orders[:k] = orders[start:]
    del orders[k:]
    return original_size - k


def cleanup_message(orders, k):
    """Dọn đơn hủy, giữ k đơn mới nhất và trả về thông báo."""
    cancelled = remove_cancelled(orders)
    old = keep_last(orders, k)
    return f"Đã xóa {cancelled} đơn hủy, bỏ {old} đơn cũ, còn {len(orders)} đơn."


if __name__ == "__main__":
    orders = [
        ("GF1", "DONE"),
        ("GF2", "CANCELLED"),
        ("GF3", " cancelled "),
        ("GF4", "DONE"),
        ("GF5", "PENDING"),
        ("GF6", "Cancelled"),
        ("GF7", "DONE"),
    ]
    print("Xóa đơn hủy:", remove_cancelled(orders), "|", orders)
    print("Giữ 3 đơn mới nhất:", keep_last(orders, 3), "|", orders)
    same_orders = orders
    cleanup_message(orders, 3)
    print("Vẫn là cùng một list:", same_orders is orders)

    # Dữ liệu lớn: 66.667 đơn hủy, 133.333 đơn còn lại; sau đó giữ 1.000 đơn.
    large_orders = []
    for order_id in range(1, 200001):
        cancelled = order_id <= 66166 or 198501 <= order_id <= 199001
        status = "CANCELLED" if cancelled else "DONE"
        large_orders.append((f"GF{order_id}", status))
    message = cleanup_message(large_orders, 1000)
    print(message, "| đơn đầu:", large_orders[0][0])
