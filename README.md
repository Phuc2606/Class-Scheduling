# Class Scheduling — Genetic Algorithm (Topic 3)

Mục tiêu: sinh lịch dạy cho các sections thỏa các ràng buộc (không xếp cùng timeslot cho cùng professor/room, không cùng/adjacent day cho 2 buổi của 1 section, giới hạn số section mỗi giảng viên, phù hợp kích thước phòng, ...). Dự án dùng Genetic Algorithm (GA) để tối ưu hóa.

Kết quả cuối cùng (thư mục `results/`):

- [results/fitness.png](results/fitness.png) — đồ thị fitness (best và avg) được lấy mẫu theo khoảng log.
- [results/final_schedule_readable.txt](results/final_schedule_readable.txt) — lịch dễ đọc (tên ngày, slot, phòng) và phần tóm tắt validation ở cuối.

Cây thư mục (ví dụ):

```
HW3/
├── main.py                    # entry point: chạy GA
├── ga_scheduler.py            # lõi GA (init, run, outputs)
├── fitness.py                 # hàm đánh giá (constraints + penalties)
├── data.py                    # generator dataset mẫu
├── utils.py                   # helper (day/slot formatting, pretty print)
├── operators/                 # selection/crossover/mutation
│   ├── selection.py
│   ├── crossover.py
│   └── mutation.py
├── results/                   # outputs (fitness plot + readable schedule)
│   ├── fitness.png
│   └── final_schedule_readable.txt
├── results_formatter.py       # ghi readable schedule
└── validator.py               # validate schedule
```

Yêu cầu môi trường

- Python 3.8+
- Thư viện: xem `requirements.txt` (ví dụ `numpy`, `matplotlib`). Cài bằng:

```bash
pip install -r requirements.txt
```

Chạy

```bash
python main.py
```

Sau khi chạy, kiểm tra `results/` để lấy `fitness.png` và `final_schedule_readable.txt`.
