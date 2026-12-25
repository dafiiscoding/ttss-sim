# AI_USAGE — Công khai việc sử dụng công cụ AI

> **Mô phỏng:** các dòng gán việc, review hay trao đổi cho từng thành viên trong file này là kịch bản dựng sẵn (xem `SIMULATION.md`), **không phải ghi chép việc họ đã làm**. Khi diễn tập, chỉ giữ dòng nào người đó đã làm thật và sửa cho đúng.

Mọi hoạt động AI hỗ trợ được phân loại theo 3 mức: (1) Trực tiếp hỗ trợ boilerplate/test mẫu; (2) Chỉ đề xuất kiến trúc/trade-off; (3) Bắt buộc kiểm chứng độc lập bằng build/test thật.

| Wave | Thành viên | Mức độ | Yêu cầu / Gợi ý AI | Phần tiếp nhận / bác bỏ | Cách kiểm chứng |
|---|---|---|---|---|---|
| Wave 1 (`P01`) | Đức | Mức 2 → Mức 1 | Thiết kế dữ liệu A1 & boilerplate `main.cpp`/`build.sh` | **Bác bỏ** lưu file `.txt` & `float`; chốt `mt19937`, `double`, kiểm CLI & probe thread | `build.sh`, `./build/test_a1`, `tests/test_a1_cli.py` |
| Wave 1 (`P02`) | Long | Mức 1 | Khung CLI `argparse` cho `scripts/gen_data.py` | Bổ sung chống ghi đè & kiểm duy nhất hash | 8/8 ca 4 vị trí x 2 thuật toán PASS |
| Wave 2 (`P03`) | An | Mức 2 → Mức 1 | Chọn thư viện băm & lõi A2 `seq` | **Bác bỏ** OpenSSL `-lcrypto`; chọn `Cra3z/hashlib 1.1.2` (MIT) | `build.sh`, `tests/test_a2.py` (`seq`) |
| Wave 3 (`P04`) | An | Mức 2 → Mức 3 | Cơ chế dừng sớm OpenMP & `--trace` | **Bác bỏ** `omp cancel`; chốt `atomic` + `critical(a2_result)` | `tests/test_a2.py` (`omp`, 3 scheduler, trace) |
| Wave 3 (`P05`) | Long | Mức 2 → Mức 1 | Runner 23 cột & script vẽ biểu đồ | **Bác bỏ** đổi stdout `a2` sang CSV; giữ `key=value`, thêm xác minh `target_pos` độc lập | `tests/test_bench.py`, `tests/test_plot_bench.py` |
| Wave 4 (`P06–P07`) | Long & An | Mức 3 | Kiểm chứng độc lập mã AI gợi ý ở Wave 2 | Long viết test biên bắt 4 lỗi thật (UTF-8 64B, >1 MiB, CR cuối file, timeout `nan`); An vá `unsigned char*` + `read_line` 1 MiB + CR + `parse_timeout` | `tests/test_a2.py` chuyển **FAIL → PASS 100%** |
| Wave 5 (`P10`) | Long (An review `a2`, Đức tag) | Mức 3 | AI rà soát `v1.0.0`, tự vá và đo lại (17–19/12): `alignas(64)`, trace fail-fast, runner xen kẽ, `summarize.py`/`plot_svg.py` | Người áp dụng phải tự đọc diff, chạy lại test và **tự đo** trước khi ghi số vào `TEST_REPORT.md`; không chép số của máy khác | `tests/test_a2.py` 9/9, `summarize.py --self-check`, so CSV tự đo với `results/2026-12-19/` |
| Wave 6 (`P11`) | Long (An review, Đức tag) | Mức 3 | Đồng bộ công cụ đo 12 CPU ext4 (`bench_p12.sh`, `check_p12.sh`, `bench_extra.py`, `exp_malloc.cpp`), `demo.sh`, `data/sample/mid_100.txt`; thêm alias `--repeats` và bỏ hardcode `--max-p 4` | Giữ nguyên bộ số đo thật `p12_20261220_194322/` và `extra_20261221_002631/` (kèm ghi rõ provenance); không sửa `manifest.sha256` gốc | `bash -n`, `py_compile`, `build.sh`, đủ bộ test, `demo.sh`, `exp_malloc`, `sha256sum -c` manifest extra 6/6 |
