# Phân tích và thiết kế `loc_don.py`

## 1. Input/Output và các trường hợp biên

| Hàm | Input | Output thường | Trường hợp biên |
|---|---|---|---|
| `is_cancelled(status)` | `status` bất kỳ, thường là chuỗi | `True` nếu sau `strip().upper()` là `CANCELLED`, ngược lại `False` | Xử lý được khoảng trắng và khác hoa/thường |
| `remove_cancelled(orders)` | `list[tuple[str, str]]` | Sửa chính list và trả số đơn đã xóa | Không có đơn hủy trả `0`; toàn bộ hủy thì list thành `[]` |
| `keep_last(orders, k)` | list bất kỳ và số nguyên `k` | Sửa chính list, giữ đúng thứ tự `k` phần tử cuối, trả số phần tử bỏ | `k >= n`: giữ nguyên, trả `0`; `k <= 0`: xóa hết, trả `n` |
| `cleanup_message(orders, k)` | list đơn và `k` | Chuỗi thống kê đúng định dạng | Kết hợp đúng mọi trường hợp biên của hai hàm trên |

Mọi thao tác đều giữ danh tính list: nếu `original = orders` trước lời gọi thì sau lời gọi `original is orders` vẫn là `True`.

## 2. Vì sao cách cũ bỏ sót đơn hủy liền nhau?

Giả sử list là `[A, X(hủy), Y(hủy), B]`. Vòng lặp duyệt chỉ số `j` và gọi `orders.remove(orders[j])` khi gặp hủy:

1. `j = 1`: xóa `X`, list còn `[A, Y(hủy), B]`.
2. Vòng lặp tăng `j` lên `2`; phần tử ở chỉ số 2 lúc này là `B`, nên `Y` bị bỏ qua.

Ngoài sai kết quả, mỗi `remove` phải tìm lại phần tử và dồn các phần tử phía sau. Nếu có nhiều đơn hủy, tổng số tham chiếu phải dịch có thể là `O(n²)`, không phù hợp với 200.000 đơn.

## 3. Thiết kế `remove_cancelled`

Dùng hai chỉ số:

- `read`: duyệt từng phần tử ban đầu từ trái sang phải đúng một lần.
- `write`: vị trí tiếp theo để ghi một đơn không hủy.

Nếu đơn tại `read` không hủy, ghi nó vào `orders[write]` rồi tăng `write`. Nếu là đơn hủy, chỉ tăng `read`. Sau vòng lặp, `write` là số đơn còn lại; số xóa là `n - write`; dùng `del orders[write:]` để bỏ phần thừa ở đuôi.

Chạy tay với `[A, X(hủy), Y(hủy), B]`:

| `read` | `write` trước | Hành động | List sau hành động |
|---:|---:|---|---|
| 0 | 0 | ghi `A` vào 0 | `[A, X, Y, B]` |
| 1 | 1 | bỏ qua `X` | `[A, X, Y, B]` |
| 2 | 1 | ghi `B` vào 1 | `[A, B, Y, B]` |

Kết thúc `write = 2`, xóa phần thừa từ vị trí 2, được `[A, B]`, số xóa là `2`. Việc ghi đè chỉ diễn ra sau khi phần tử nguồn đã được đọc, nên không làm mất dữ liệu chưa duyệt.

## 4. Thiết kế `keep_last`

Với `n > k > 0`, phần tử đầu cần giữ là `start = n - k`. Lấy lát cắt nguồn `orders[start:]` trước, rồi gán vào `orders[:k]` và xóa `orders[k:]`. Vế phải được tạo trước phép gán nên vùng nguồn không bị ghi đè; thứ tự vẫn là thứ tự cũ của `k` đơn cuối.

Lệnh `del orders[k:]` xóa phần thừa ở đuôi. Đây là `O(n-k)` thao tác nội bộ trong trường hợp xấu nhất; phép sao chép `k` phần tử là `O(k)`, nên tổng thể vẫn là `O(n)`.

## 5. Vì sao không dùng list comprehension gán lại?

Cách `orders = [o for o in orders if not is_cancelled(o[1])]` chỉ đổi biến cục bộ `orders` sang một list mới. List mà màn hình hoặc bộ đếm đang giữ vẫn là list cũ, nên kiểm tra `original is orders` ở bên ngoài sẽ không phản ánh dữ liệu đã dọn. Cách đúng là ghi đè các phần tử trong cùng list rồi cắt phần thừa bằng `del`.

## 6. Bộ dữ liệu thử và kết quả

| Dữ liệu | Kết quả tính trước | Kết quả chạy thật |
|---|---|---|
| `[('A','DONE'), ('B','CANCELLED'), ('C','DONE')]` | Xóa `1`, còn A/C | Đúng: xóa `1`, còn A/C |
| `[('A','DONE'), ('B','DONE')]` | Xóa `0`, list giữ nguyên | Đúng: xóa `0`, list giữ nguyên |
| `[('A','CANCELLED'), ('B',' cancelled ')]` | Xóa `2`, list rỗng | Đúng: xóa `2`, list rỗng |
| `[1,2,3,4]`, `k=2` | Bỏ `2`, còn `[3,4]` | Đúng: bỏ `2`, còn `[3,4]` |
| `[1,2]`, `k=5` | Bỏ `0`, còn `[1,2]` | Đúng: bỏ `0`, còn `[1,2]` |
| `[1,2]`, `k=0` | Bỏ `2`, list rỗng | Đúng: bỏ `2`, list rỗng |
| Hai biến cùng trỏ list | `same is orders == True` | Đúng: `True` |
| 200.000 đơn, `k=1000` | Xóa `66667`, bỏ `132333`, còn `1000`, đầu `GF198500` | Đúng theo kịch bản chạy thử |

## 7. Độ phức tạp

Gọi `n` là số đơn ban đầu.

| Giải pháp | Thời gian | Bộ nhớ phụ | Ghi chú |
|---|---:|---:|---|
| Bản cũ: duyệt + `remove` | `O(n²)` xấu nhất | `O(1)` phụ | Có thể bỏ sót phần tử liền nhau |
| `remove_cancelled` | `O(n)` | `O(1)` phụ | Mỗi đơn được đọc một lần và ghi tối đa một lần |
| `keep_last` | `O(n)` | `O(k)` do lát cắt nguồn | `del` phần đuôi cộng với sao chép `k` phần tử vẫn là `O(n)` |
| `cleanup_message` | `O(n)` | `O(k)` | Chạy tuần tự hai bước |

Không gọi `remove`, `pop` hoặc `insert` trong hai hàm dọn; vì vậy không phát sinh các lần tìm kiếm và dồn mảng lặp lại.
