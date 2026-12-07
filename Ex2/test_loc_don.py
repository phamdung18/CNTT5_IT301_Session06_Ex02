from loc_don import cleanup_message, keep_last, remove_cancelled


def test_remove_adjacent_cancelled_in_place():
    orders = [("GF1", "DONE"), ("GF2", "CANCELLED"), ("GF3", " cancelled "), ("GF4", "DONE")]
    original = orders
    assert remove_cancelled(orders) == 2
    assert orders is original
    assert orders == [("GF1", "DONE"), ("GF4", "DONE")]


def test_remove_no_cancelled_keeps_list():
    orders = [("GF1", "DONE")]
    assert remove_cancelled(orders) == 0
    assert orders == [("GF1", "DONE")]


def test_remove_all_cancelled():
    orders = [("GF1", "CANCELLED"), ("GF2", "Cancelled")]
    assert remove_cancelled(orders) == 2
    assert orders == []


def test_keep_last_normal_case_in_place():
    orders = [1, 2, 3, 4]
    original = orders
    assert keep_last(orders, 2) == 2
    assert orders is original
    assert orders == [3, 4]


def test_keep_last_boundary_values():
    orders = [1, 2]
    assert keep_last(orders, 5) == 0
    assert orders == [1, 2]
    assert keep_last(orders, 0) == 2
    assert orders == []


def test_cleanup_message():
    orders = [("GF1", "DONE"), ("GF2", "CANCELLED"), ("GF3", "DONE"), ("GF4", "DONE")]
    assert cleanup_message(orders, 2) == "Đã xóa 1 đơn hủy, bỏ 1 đơn cũ, còn 2 đơn."
    assert orders == [("GF3", "DONE"), ("GF4", "DONE")]


def test_large_cleanup_shape():
    orders = [(f"GF{i}", "CANCELLED" if i % 3 == 0 else "DONE") for i in range(1, 1001)]
    assert remove_cancelled(orders) == 333
    assert keep_last(orders, 10) == 657
    assert len(orders) == 10
