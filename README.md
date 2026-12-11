# DINO Motion Studio 1.0 RC (2026-12-11)

Release candidate cho ứng dụng thiết kế Expression 2D offline. Không phải bản stable đã xác nhận tương thích Adobe After Effects.

## Chạy trên Windows
1. Giải nén toàn bộ ZIP vào thư mục riêng (không mở BAT trực tiếp trong ZIP).
2. Nhấp START.bat để mở app/index.html bằng trình duyệt mặc định. Khuyến nghị Chrome hoặc Edge.
3. Nếu clipboard / autosave bị hạn chế trên file://, dùng START_LOCAL_SERVER.bat. Nó chạy PowerShell tích hợp Windows, chỉ phục vụ file tĩnh trên 127.0.0.1:8765; không cài thư viện, không gửi dữ liệu ra Internet. Cửa sổ server cần mở trong khi dùng app. Ctrl+C để dừng. ExecutionPolicy Bypass chỉ áp dụng cho tiến trình này; có thể kiểm tra serve.ps1 trước khi chạy. Nếu chính sách công ty chặn, dùng START.bat hoặc mở app/index.html thủ công.
4. Save JSON thường xuyên. Recovery lưu theo origin/browser/profile; file:// và localhost là hai nơi lưu khác nhau. Không xem recovery như backup dài hạn.

## Thao tác nhanh
- Quick: chọn preset, xem preview, copy Expression. Preset thay thế Transform track của layer được chọn và đặt motion quanh tâm comp (hoặc tâm parent); Undo để hoàn tác.
- Design: Add layer, chọn thời điểm, kéo object hoặc nhập X/Y. Một thay đổi tự ghi keyframe cho đúng thuộc tính. Mỗi layer có Position, Scale XY, Rotation, Opacity, Anchor offset. Nút ◆ thêm key. Kéo marker để đổi thời điểm; Copy/Paste và Reverse theo track. Hold reverse bị chặn vì không thể bảo toàn chính xác với mô hình hiện tại.
- Pen: chọn playhead trước, click canvas để thêm Position key. Curve segment tạo đường cubic giữa hai key; kéo điểm màu cyan để chỉnh control point. Auto orient dùng tiếp tuyến theo chiều tăng của path (không đảo 180° khi ping-pong). Snap làm tròn position theo lưới 20px. Shift khi rotate snap 15°. Pan/zoom và Fit.
- Graph: chọn track và đoạn kết thúc tại key đang chọn; chọn easing hoặc kéo hai tay nắm Bézier trong Value progress. Property value hiển thị X nếu vector, Property velocity là độ lớn vận tốc vector hoặc vận tốc có dấu của scalar. Speed progress là đạo hàm chuẩn hóa, không phải Speed Graph AE đầy đủ.
- Text: tạo Text layer, nhập text, chọn Counter/Countdown/Typewriter; Source Text xuất Expression tương ứng. Typewriter theo Unicode code point, không đảm bảo grapheme phức tạp. Preview font chỉ là minh họa; giữ kiểu chữ trong AE theo thiết lập layer.
- Multi-layer: Add, duplicate, hide, lock, reorder; Parent thay đổi hệ tọa độ, không giữ world pose tự động. Child Position đo từ anchor gốc (tâm thiết kế) của parent. Stagger đặt delay theo thứ tự layer. Null chỉ là đối tượng điều khiển minh họa.
- Assets: nhập PNG/JPEG/WebP/GIF tối đa 8 MB/file và 32 MB dữ liệu base64/project. GIF có thể chạy độc lập với timeline; không đồng bộ frame GIF với AE. Save project JSON chứa asset. Preset JSON chỉ lưu motion, không lưu ảnh.
- Phím tắt: Space, mũi tên trái/phải, K, Delete, Ctrl+Z, Ctrl+Shift+Z.

## Đưa sang After Effects
**Copy Expression:** tạo layer 2D, chọn property tương ứng, Alt+click stopwatch (Windows) / Option+click (macOS), dán code. Dùng JavaScript Expression Engine. Position/Scale không Separate Dimensions. Position absolute khớp tọa độ thiết kế khi comp đúng size; Relative start/end lấy pre-expression value làm mốc; Responsive tỷ lệ theo width/height comp. Anchor cộng offset vào anchor gốc, không thay đổi Position để bù trừ. Với parent, thiết lập parent đúng tên/cấu trúc, và áp dụng anchor track của parent nếu có. Chọn anchor gốc của đồ họa tương ứng tâm preview. Font, source size, visibility và thứ tự layer cần đặt riêng trong AE. Preview không render hiệu ứng AE hoặc motion blur.

**Export JSX:** chuẩn bị layer 2D có tên duy nhất, giống project; thiết lập parent link trước. Script không tự tạo footage/layer hoặc parent link. File > Scripts > Run Script File. Script preflight layer, property, 2D, khóa, parent, existing keys/expressions; từ chối nếu có nguy cơ ghi đè. Sau đó confirm, apply trong một Undo Group; nếu lỗi giữa chừng, dùng Undo. Save AEP trước khi chạy. JSX có thể ghi cả giá trị tĩnh của các transform.

**Bake JSX:** chỉ Absolute; lấy mẫu theo FPS project và một mẫu ở điểm kết thúc, tạo native keyframe tuyến tính. Đây là sampled bake, không tạo AE Bézier tangent gốc; có thể lệch subframe, hold/discontinuity và khi comp FPS khác. Delay/loop được bake trong duration đã thiết kế, không lặp vô hạn. Với Source Text tạo keyframe TextDocument. Hạn chế 200.000 mẫu. Chưa chạy thử trong AE.

## Kiến trúc
app/engine.js: data model, easing, sampling, compiler, validation, presets, migration v0.2, JSX.
app/ui.js: SVG editor, timeline, graph, UI, storage, project management.
app/style.css + app/index.html: giao diện không phụ thuộc thư viện; không request mạng.
tests/: unit/parity/stress Node.js và browser smoke Playwright. Node.js và Playwright chỉ cần khi chạy lại test, không cần cho người dùng.

## Trạng thái & giới hạn
Xem QA_REPORT.md và tests/*-results.json. Đã có 13 nhóm module ở mức RC, nhưng chưa nghiệm thu stable. Chưa kiểm thử After Effects thật, Windows BAT/PowerShell, IndexedDB recovery origin thực tế, clipboard file://, mobile thiết bị thật. Chưa có multi-select, work area, graph từng trục đầy đủ, arc-length constant speed, native Bézier export, full bilingual UI, hover preset animation, motion blur, 3D, AI, extension. 100 preset là 10 họ × 10 biến thể tham số, không phải 100 thuật toán riêng. Source Text dùng text effect timeline thay vì keyframe độc lập tùy ý. Giới hạn model 100 layer/20.000 keyframe; stress đã chạy 30 layer/5.100 keyframe. Không khẳng định 60 FPS thực tế. Không nên dùng để ghi đè project AE đang sản xuất mà chưa sao lưu.

## Nguồn kỹ thuật tham khảo
- Adobe Expression language: https://helpx.adobe.com/after-effects/desktop/work-with-expressions/expression-language-reference/expression-language-reference.html
- Adobe scripts: https://helpx.adobe.com/after-effects/desktop/automate-in-after-effects/automate-animation/scripts.html
- Adobe property scripting reference (community-maintained): https://ae-scripting.docsforadobe.dev/property/property/
