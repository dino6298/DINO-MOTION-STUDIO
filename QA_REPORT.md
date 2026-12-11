# QA audit — 1.0 RC

## Milestone
| Milestone | Kết quả triển khai |
|---|---|
| 0.3 | Tách engine, data model version 3, 5 track độc lập, migration v0.2 |
| 0.4 | SVG editor, zoom/pan/snap, anchor, Bézier, path control, graph |
| 0.5 | 100 preset variants, Counter/Countdown/Typewriter |
| 0.6 | Multi-layer, parenting preview, stagger, assets |
| 0.7 | Expression compiler và JSX apply/bake với preflight |
| 0.8 | Quick/Design/Expert, JSON, IndexedDB recovery, Undo/Redo 100 |
| 0.9 | Node parity tests, Chromium smoke, stress |
| 1.0 RC | ZIP offline, tài liệu, BAT và local server tùy chọn |

## Kết quả thực tế
- Node.js: 9 nhóm kiểm tra; 105,020 phép đối chiếu scalar/string, max absolute numeric difference 9.49e-10. Đây là phép so sánh logic preview và code sinh ra chạy qua JS Function với AE globals giả lập, không phải runtime AE. Vì cùng thuật toán, test tập trung vào compilation / timing / mode, không phải xác nhận mọi mô hình vật lý độc lập.
- Chromium: 28 nhóm thao tác đạt, 0 page errors ghi nhận. HTML/CSS/JS được inline vào page.set_content; truy cập localhost bị ERR_BLOCKED_BY_ADMINISTRATOR.
- Stress: 30 layer, 5100 keyframe. Load/render DOM ban đầu 109.7 ms; draw median 1.90 ms, p95 8.60 ms (30 lần gọi draw khi không playback, gồm path/handle; không gồm toàn bộ paint/composite). Node engine 0.0335 ms/frame với 1000 lần đánh giá 30 layer. Không suy ra FPS thật từ các số này.
- Không có kiểm thử trực tiếp AE, Windows, clipboard trên file://, IndexedDB origin thực tế hay thiết bị thật. BAT và PowerShell chưa chạy trong Linux. JSX kiểm tra cú pháp Node và điều kiện export; các API ExtendScript phải xác minh bằng AE.

## Phạm vi chưa đạt stable
- Test người dùng dưới 60 giây, playback 60 FPS, UI <50 ms end-to-end, 4K rendering và cross-browser Windows chưa xác nhận.
- Parent local coordinate conversion được kiểm tra bằng mock; chưa kiểm chứng hình học parent/anchor AE. Auto orient dùng hướng tăng của path, không quay đầu trên ping-pong, responsive non-uniform scaling có thể làm khác góc chuyển động.
- Reverse Hold bị từ chối. Native bake chỉ xấp xỉ giữa frame; không xuất native Bézier. Source Text chưa có arbitrary keyframe track. Graph actual value chỉ X đối với vector.
- Hệ thống preset 10×10, không có hover animation. Không có full UI EN/VI, work area, multi-select, arc-length, 3D/AI/extension.
- Kiểm thử hồi quy trước stable: run trên Windows Chrome/Edge, verify recovery after restart, copy/paste; import AEP disposable với các layer có/không parent, compare valueAtTime từng frame, kiểm tra JSX apply và bake, user onboarding.

## Chạy lại test
`node tests/engine.test.js`

`python tests/smoke.py` (Python Playwright + Chromium; có thể đặt env CHROMIUM bằng đường dẫn executable).

Raw results trong thư mục tests.
