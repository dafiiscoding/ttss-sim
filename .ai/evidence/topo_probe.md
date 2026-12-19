# Phép đo ánh xạ CPU ảo WSL → nhân thật (2026-12-18)

Câu hỏi: `lscpu` trong WSL báo 4 CPU = 2 nhân × 2 luồng (siblings 0-1, 2-3). Có thật vậy không?

Cách đo: `topo_probe.c` — 12 chuỗi nhân+cộng số thực độc lập trong thanh ghi
(`gcc -O2 -fno-tree-vectorize`, objdump: 12 `mulsd %xmm`, không toán hạng bộ nhớ).
~7,2 tỷ phép FP / 0,79 s ≈ 9,1 G phép/s ≈ 2 phép/chu kỳ ở 4,5–5 GHz → ép kín 2 cổng FP
(suy ra từ xung giả định, không đọc được xung trong VM). Siêu phân luồng cùng nhân phải chia
cổng → mỗi tiến trình ~1,6 s. Ghim bằng `taskset -c`.

Kết quả (giây mỗi tiến trình, 3 lượt):

| Cấu hình | lượt 1 | lượt 2 | lượt 3 |
|---|---|---|---|
| solo cpu0 / cpu1 / cpu3 | 0,787 0,803 | 0,814 | 0,821 |
| cpu0+cpu1 ("cùng nhân") | 0,916 0,917 | 1,041 1,038 | 0,888 0,890 |
| cpu0+cpu2 ("khác nhân") | 0,944 0,947 | 1,007 1,003 | 0,854 0,854 |
| cpu2+cpu3 ("cùng nhân") | 0,903 0,906 | 0,967 0,970 | 0,841 0,843 |
| cả 4 | 1,08 1,12 1,00 0,96 | 0,97 0,99 0,95 1,04 | 0,92 1,12 1,12 1,00 |

Kết luận (verified trong phạm vi lần đo này): cặp "cùng nhân" không chậm hơn cặp "khác nhân"
→ 4 CPU ảo đang chạy trên 4 nhân thật riêng; nhãn 2×2 là topology Hyper-V trình bày.
Chậm 10–30% khi chạy cùng lúc: suy luận = hạ xung (1 nhân 5,0 GHz, mọi nhân ~4,3 GHz).
Giới hạn: đo 18/12, benchmark đo 17/12; Windows có thể xếp khác giữa hai lần. Số A2 3,1–3,7×
khớp với 4 nhân thật.
