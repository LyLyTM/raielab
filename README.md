# raielab

Bảo mật mobile AI agent dưới kính hiển vi tổ hợp: một lab census exact tự
hình thức hoá từ abstract của
[arXiv:2612.40648](https://arxiv.org/abs/2612.40648) — *Security of Mobile
AI Agents: Threat Models, Attack Scenarios, and Defense-in-Depth*
(Li Shi, Shipei Qu, Xuangan Xiao, Chen Lu, nộp 24/12/2026).

Abstract nói: agent hệ thống trên smartphone thương mại 2026 đọc màn hình,
xem thông báo, truy cập clipboard, tiêm chạm và text xuyên ứng dụng — nối
mô hình xác suất thẳng vào actuator đặc quyền của hệ điều hành, trên thiết
bị chứa tin nhắn cá nhân, mã xác thực và tài khoản tài chính. Nhóm tác giả
đánh giá các triển khai thương mại chính (Huawei Celia, Doubao Phone
Assistant, Step Amoo, Apple Siri AI, Google Gemini Screen Automation...)
bằng reverse engineering và kiểm thử thiết bị. Prompt injection chỉ là một
mảnh: component cục bộ bị lộ, IPC không xác thực, shadow log plaintext, cửa
sổ đua giao diện (GUI-TOCTOU) và cách ly cloud multi-tenant hỏng đều tạo
đường tấn công thực tế; chiếm vòng điều khiển ngôn ngữ tự nhiên là thực thi
hành động đặc quyền xuyên ứng dụng thay kẻ tấn công (Remote AI Execution,
RAIE). Kiến trúc tham chiếu có 4 trust boundary (B1–B4), 5 mục tiêu bảo mật
(T1–T5), 7 kịch bản tấn công và 7 lớp phòng thủ (least-privilege, provenance
delimiter ngẫu nhiên, cách ly phần cứng, anonymous cloud metering...).

Lab này chỉ đọc abstract, **không tái lập** reverse engineering, kiểm thử
thiết bị hay bất kỳ số đo nào của bài gốc. Nó hình thức hoá phần tổ hợp mà
abstract chỉ tới — census exact bằng `Fraction` và liệt kê toàn bộ ở mọi
chỗ có thể. **Lưu ý:** abstract chỉ cho số lượng (4/5/7/7) và vài tên ví dụ;
các ma trận incidence scenario×defense và scenario×objective trong lab là
đồ chơi tự định nghĩa, không phải của bài gốc. Thư viện chuẩn thuần, không
phụ thuộc ngoài.

## Phát hiện chính

1. **Defense-in-depth không tự cộng dồn: chỉ 14/128 tổ hợp 7 lớp chặn đủ
   7 kịch bản, và tổ hợp nhỏ nhất cần 4 lớp.** Census toàn bộ 128 tập con
   defense trên ma trận đồ chơi: không tập 3 lớp nào chặn đủ; đúng 3 min
   cover kích thước 4. Ba lớp hẹp — anonymous cloud metering, log
   redaction, GUI confirmation — có mặt trong **mọi** min cover, vì mỗi
   lớp là defense duy nhất của một kịch bản (tenant isolation, shadow log,
   GUI-TOCTOU). Lớp nghe "trung tâm" nhất, provenance delimiters, không
   nằm trong min cover nào: nó bị GUI confirmation bao phủ. Bài học cấu
   trúc: độ phủ quyết định bởi kịch bản chỉ có một defense, không bởi
   defense mạnh nhất (lớp tốt nhất đơn lẻ cũng chỉ chặn 3/7).
2. **RAIE cần đúng hai họ capability, và ngân sách quyền nhỏ đã đủ mở
   cửa.** Với 8 capability (đọc màn hình/thông báo/clipboard, tiêm
   chạm/text, network, files, settings), RAIE khả thi khi có ít nhất một
   quyền đọc và một quyền tiêm: 168/256 = 21/32 tập quyền cho phép RAIE,
   tập tối thiểu chỉ 2 quyền (6 cặp). Cấp 7/8 quyền thì **mọi** tập đều
   cho phép RAIE (8/8); cấp 4 quyền ngẫu nhiên đã 50/70 ≈ 71% nguy hiểm.
   Least-privilege hiệu quả không phải "cấp ít" mà là "cắt hẳn một họ":
   bỏ cả hai quyền tiêm thì RAIE về đúng 0 bất kể cấp bao nhiêu quyền đọc.
3. **Lỗi chung nuốt trọn lợi ích của nhiều lớp.** Bảy lớp mỗi lớp hỏng
   độc lập 1/10: xác suất mọi lớp cùng hỏng là 10⁻⁷. Thêm xác suất lỗi
   chung q = 1/100 (cùng một model nền, cùng nhà cung cấp cloud, cùng bản
   cập nhật hỏng): xác suất sụp đổ thành ≈ 1,0% — gấp khoảng 100.000 lần.
   Defense-in-depth chỉ nhân xác suất khi các lớp thật sự độc lập; một
   điểm chung duy nhất biến 7 lớp thành 1 lớp.
4. **Provenance delimiter phải đủ dài mới là phòng thủ.** Delimiter ngẫu
   nhiên trên bảng 36 ký tự, kẻ tấn công thử 1000 lần: dài 2 ký tự bị đoán
   trúng 53,8%, dài 3 còn 2,12%, dài 4 còn 0,06%. Ngưỡng sắc nằm ở 3–4 ký
   tự cho ngân sách thử này; delimiter ngắn "cho có" tệ hơn không có, vì
   nó tạo cảm giác đã tách nguồn.
5. **Bốn trust boundary vẫn rò 1/5, và boundary đầu tiên gánh nhiều
   nhất.** Đường tấn công qua B1–B4 với xác suất bắt 1/2, 1/3, 1/4, 1/5:
   lọt qua hết đúng 1/5 = 20%. Bỏ B1 làm rò gấp đôi (2/5); bỏ B4 chỉ lên
   1/4. Thứ tự đầu tư theo marginal: củng cố boundary mạnh nhất trước,
   không dàn đều.
6. **Các kênh phụ đều có ngưỡng sinh nhật/hypergeometric sắc.** Pool
   cloud 100 slot: 12 tenant đã 49,68% xác suất trùng slot, 20 tenant là
   86,96% — cách ly multi-tenant hỏng theo kiểu sinh nhật, không tuyến
   tính. Shadow log 1000 dòng chứa 10 dòng bí mật: đọc 100 dòng ngẫu
   nhiên đã 65,31% chạm bí mật, đọc 200 dòng là 89,38% — plaintext log
   không cần đọc hết mới lộ. IPC: 20 component mỗi cái lộ với xác suất
   1/20 thì 64,15% có ít nhất một cửa mở. GUI-TOCTOU: swap giao diện đều
   trong cửa sổ, agent hành động tại 3/10 cửa sổ thì 30% swap đã kịp —
   confirmation dialog chỉ giúp nếu nó thật sự rút ngắn cửa sổ đua, không
   phải nếu nó chỉ thêm một cú chạm.
7. **Chi phí và độ phủ tách nhau: chặn đủ 7 kịch bản rẻ nhất tốn 7 đơn
   vị, không phải tổ hợp ít lớp nhất theo trực giác.** Biên Pareto
   (chi phí đồ chơi, kịch bản chặn): (0,0), (1,2), (2,3), (3,4), (4,5),
   (5,6), (7,7) — bước cuối từ 6 lên 7 kịch bản tốn 2 đơn vị, đắt nhất
   trên biên, vì kịch bản cuối luôn là kịch bản chỉ-một-defense. Objective
   T5 chỉ bị một kịch bản chạm tới (tenant isolation); 48/128 tập kịch
   bản chạm đủ 5 objective, tập nhỏ nhất cần 3 kịch bản.

## Chạy

```bash
python3 -m unittest discover -s tests   # 17 test
python3 benchmarks/bench.py             # 10 bảng census
```

## Cấu trúc

- `raielab/core.py` — census defense/capability/objective, min cover,
  Pareto chi phí, escape qua boundary, lỗi chung, delimiter, TOCTOU,
  tenant collision, shadow log, IPC exposure. Exact bằng `Fraction`.
- `tests/test_raielab.py` — 17 test đối chiếu số exact.
- `benchmarks/bench.py` — 10 bảng in toàn bộ phát hiện.

## English summary

Exact combinatorial lab formalized from the abstract of arXiv:2612.40648
(mobile AI agent security, RAIE). Only the abstract was read; the
incidence matrices are self-defined toys, not the paper's. Findings: only
14/128 subsets of 7 defenses block all 7 attack scenarios (minimum cover
4, the three narrow single-scenario defenses are in every minimum cover);
168/256 capability sets enable RAIE and cutting one capability family
kills it exactly; a 1% common-mode failure makes 7 layers collapse at
~1% instead of 10⁻⁷; provenance delimiters need length ≥4 against 1000
guesses; four trust boundaries still leak 1/5; tenant-slot collision hits
49.68% at 12 tenants in a pool of 100. Pure standard library, exact
`Fraction` arithmetic, 17 tests.
