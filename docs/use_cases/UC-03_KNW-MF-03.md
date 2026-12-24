# UC-03 — Tìm và đọc tri thức nội bộ (`KNW-MF-03`)

## 1. Thông tin định danh & Truy vết

| Thuộc tính | Nội dung |
| :--- | :--- |
| **Mã Use Case** | `UC-03` |
| **Tên Use Case** | Tìm và đọc tri thức nội bộ |
| **Ánh xạ yêu cầu** | `KNW-MF-03` · `KNW-FR-03` · `KNW-RQ-CORE-03` · `KNW-AC-03` |
| **Tài liệu đối chiếu** | `Knowledge/REQUIREMENTS.md` · `docs/SRS.md` · `docs/ROLE_MATRIX.md` · `docs/DATA_DICTIONARY.md` · `docs/SWD.md` |
| **Người phụ trách** | Thủy Nguyễn (`@thuyntt515094-tech`) — Jira `OD-16` |
| **Actor chính (Primary)** | `Reader` (`group_knowledge_reader`) *(cũng áp dụng cho `Author`, `Editor / Approver`, `Manager` do kế thừa quyền)* |
| **Actor phụ (Secondary)** | `Odoo Knowledge System` (`erp_knowledge_student`) |
| **Kích hoạt (Trigger)** | Người đọc nhập từ khóa hoặc chọn bộ lọc danh mục/phạm vi để tìm kiếm và mở xem bài tri thức nội bộ. |
| **Tiền điều kiện (Preconditions)** | 1. Người dùng đã đăng nhập với nhóm quyền tối thiểu `Reader` (`group_knowledge_reader`) trong đúng ngữ cảnh `company_id` hợp lệ.<br>2. Hệ thống có các bài viết (`erp.knowledge.article`) đã được công bố (`published`) kèm phiên bản hiện hành (`current`). |
| **Hậu điều kiện (Postconditions)** | - **Thành công:** Trả về danh sách và nội dung phiên bản `current` đúng phạm vi quyền (`Company` / `Department` / `Private` của chính chủ sở hữu); ghi nhận `erp.knowledge.audit.log` nếu là thao tác nhạy cảm hoặc gửi phản hồi chất lượng (`UC-S3`).<br>- **Không có kết quả / Bị chặn:** Không làm lộ metadata, tiêu đề, số lượng hay đoạn trích của bài ngoài quyền; không tự cấp quyền xem/tải tệp nguồn đính kèm. |

---

## 2. Sơ đồ Use Case & Swimlanes

- **Sơ đồ Use Case tổng quan:** Xem [`USE_CASE_OVERVIEW.png`](../diagrams/USE_CASE_OVERVIEW.png) (`UC-03` liên kết `<<include>>` với `UC-S1` kiểm tra ACL/Multi-company/quyền nguồn độc lập và `<<extend>>` với `UC-S3` gửi phản hồi chất lượng bài viết).
- **Sơ đồ Swimlane chi tiết (Draw.io):** [`SWIMLANE_KNW-MF-03.drawio`](../diagrams/SWIMLANE_KNW-MF-03.drawio)
- **Các làn sử dụng (trái → phải):** `Reader` \| `Odoo Knowledge System`

![Swimlane KNW-MF-03](../diagrams/SWIMLANE_KNW-MF-03.png)

---

## 3. Luồng chính (Main Flow / Basic Flow)

Luồng mô tả trường hợp chuẩn người đọc tìm kiếm bằng từ khóa/bộ lọc, mở đọc phiên bản `current` hợp lệ và có thể gửi phản hồi chất lượng:

1. **[Reader]** Mở phân hệ Tri thức nội bộ, nhập từ khóa tìm kiếm và/hoặc chọn bộ lọc (chủ đề, thẻ, phòng ban, phạm vi).
2. **[Odoo Knowledge System]** Thực thi kiểm tra phía máy chủ (`UC-S1` — Server-side Validation):
   - Xác thực nhóm quyền `Reader` và ngữ cảnh `company_id` hiện hành (chặn `Portal`/`Public`).
   - Áp dụng Record Rules để lọc **chỉ** các bài `published` (phiên bản `current`) thuộc phạm vi người dùng được phép đọc (`Company`, `Department` của user, hoặc `Private` do chính user sở hữu).
   - Loại bỏ hoàn toàn bài `draft`, `pending_review`, `rejected`, `archived` khỏi kết quả tìm kiếm mặc định.
3. **[Odoo Knowledge System]** Kiểm tra kết quả khớp điều kiện lọc và quyền truy cập; nếu có dữ liệu, hiển thị danh sách kết quả (tiêu đề, tóm tắt, phạm vi, ngày cập nhật phiên bản `current`).
4. **[Reader]** Chọn một bài viết từ danh sách kết quả để mở xem chi tiết.
5. **[Odoo Knowledge System]** Kiểm tra lại quyền phía máy chủ (atomic read check) đối với `article_id`, `version_id = current`, `company_id` và **kiểm tra độc lập quyền truy cập** đối với từng nguồn tham khảo / tệp đính kèm (`erp.knowledge.reference` / `ir.attachment`).
6. **[Odoo Knowledge System]** Hiển thị nội dung đầy đủ của phiên bản `current` cùng metadata nguồn tham khảo mà người dùng có quyền xem; ẩn hoặc đánh dấu hạn chế quyền đối với nguồn riêng tư.
7. **[Reader]** Đọc nội dung tri thức để áp dụng vào công việc *(có thể mở rộng sang nhánh `A2 / UC-S3` để gửi phản hồi chất lượng nếu cần)*.

---

## 4. Luồng thay thế (Alternative Flows)

### A1 — Không có kết quả phù hợp *(Rẽ từ Bước 3)*
1. **Điều kiện rẽ nhánh:** Không tồn tại bài viết `published` nào khớp từ khóa/bộ lọc trong phạm vi quyền của người đọc.
2. **Xử lý hệ thống:** Hiển thị thông báo không tìm thấy kết quả phù hợp và gợi ý đổi từ khóa/bỏ bộ lọc; **tuyệt đối không** gợi ý hay tiết lộ bài viết ngoài quyền/khác công ty/bài nháp.
3. **Kết quả / Điểm hội tụ:** Kết thúc lượt tìm kiếm hoặc quay lại Bước 1 để nhập truy vấn mới.

### A2 — Gửi phản hồi chất lượng bài viết *(Rẽ từ Bước 7 · Tham chiếu `UC-S3`)*
1. **Điều kiện rẽ nhánh:** Người đọc phát hiện nội dung lỗi thời, thiếu rõ ràng hoặc cần bổ sung nguồn nên chọn **Gửi phản hồi** trên bài đang xem.
2. **Xử lý hệ thống:**
   - **[Reader]** Nhập nội dung phản hồi/góp ý và nhấn gửi.
   - **[Odoo Knowledge System]** Kiểm tra lại quyền đọc bài hợp lệ, lưu bản ghi phản hồi gắn với `article_id` và `version_id = current`, ghi `erp.knowledge.audit.log` (nếu cấu hình) và hiển thị xác nhận đã tiếp nhận phản hồi cho tác giả/biên tập viên xử lý.
3. **Kết quả / Điểm hội tụ:** Phản hồi được lưu an toàn; phiên bản `current` không bị thay đổi trực tiếp.

---

## 5. Luồng ngoại lệ & Ca lỗi bắt buộc (Exception Flows)

### E1 — Không có quyền truy cập bài viết hoặc truy cập sai `company_id` *(Rẽ từ Bước 5 · Tham chiếu `UC-S1`)*
1. **Tình huống lỗi:** Người dùng truy cập trực tiếp qua URL/ID hoặc gọi RPC vào bài `Private` của người khác, bài khác `Department`/`Company`, bài `draft`/`pending_review`, hoặc tài khoản `Portal`/`Public`.
2. **Xử lý hệ thống:** Chặn truy cập ở phía server/ORM (`403 Access Denied`), trả thông báo chung không tiết lộ tiêu đề hay sự tồn tại của bài viết; không dùng `sudo()` để lách quyền.
3. **Trạng thái & Truy vết:** Không trả nội dung; ghi `erp.knowledge.audit.log` cho các lần truy cập trái phép nhạy cảm.

### E2 — Nguồn tham khảo hoặc tệp đính kèm không còn quyền truy cập / bị hạn chế *(Rẽ từ Bước 5–6 · Tham chiếu `UC-S1`)*
1. **Tình huống lỗi:** Bài viết `published` có liên kết đến hồ sơ nguồn hoặc `ir.attachment` riêng tư mà người đọc không có quyền đọc độc lập.
2. **Xử lý hệ thống:** **Không** tự động mở rộng quyền xem/tải tệp nguồn theo quyền đọc bài viết; hiển thị nội dung bài bình thường nhưng ẩn liên kết tải về/trích đoạn nguồn bị hạn chế và báo trạng thái nguồn không khả dụng theo quyền hiện tại.
3. **Trạng thái & Truy vết:** Bảo toàn nguyên vẹn ACL của nguồn tham khảo gốc.

---

## 6. Ràng buộc Dữ liệu, Model & Bảo mật liên quan

- **Models Odoo 19 tham gia:** `erp.knowledge.article`, `erp.knowledge.article.version`, `erp.knowledge.reference`, `erp.knowledge.audit.log` *(khớp `docs/DATA_DICTIONARY.md`)*.
- **Trạng thái hiển thị:** Chỉ trả về `article.state = 'published'` và `version.state = 'current'` cho luồng đọc thông thường (`Reader`).
- **Quy tắc bảo mật & phân quyền bắt buộc:** *(khớp `docs/ROLE_MATRIX.md`)*
  1. Không dùng `sudo()` để bỏ qua ACL hoặc Record Rules khi tìm kiếm và mở bài.
  2. Cách ly tuyệt đối `company_id` (Multi-company) và không rò rỉ metadata bài ngoài quyền qua bộ lọc hay thông báo lỗi.
  3. Quyền đọc bài viết **không** tự động cấp quyền đọc/tải tài liệu hoặc hồ sơ nguồn tham khảo (`erp.knowledge.reference` / `ir.attachment`).
  4. Không cho phép `Portal`/`Public` truy cập phân hệ tri thức nội bộ.

---

## 7. Tiêu chí chấp nhận & Kiểm chứng (`KNW-AC-03`)

**Tiêu chí gốc (`KNW-AC-03`):** *Người đọc chỉ tìm và đọc được đúng phiên bản hiện hành đã công bố trong phạm vi quyền được cấp, không rò rỉ bài nháp/riêng tư/khác công ty và không tự mở rộng quyền nguồn đính kèm.*

| Mã kiểm thử | Tình huống kiểm chứng | Nhánh tương ứng | Kết quả mong đợi |
| :--- | :--- | :---: | :--- |
| `TC-MF03-01` | `Reader` tìm kiếm bài `published` thuộc đúng `Company` / `Department` | Main Flow | Trả về đúng danh sách và nội dung phiên bản `current` |
| `TC-MF03-02` | `Reader` tìm từ khóa chỉ có trong bài `draft` hoặc `Private` của người khác | `A1` | Không hiển thị trong kết quả; trả thông báo không tìm thấy |
| `TC-MF03-03` | Truy cập trực tiếp URL/ID bài khác `company_id` hoặc bài `pending_review` | `E1` | Chặn phía server (`403`), không lộ tiêu đề/metadata |
| `TC-MF03-04` | Đọc bài `published` có liên kết nguồn/tệp đính kèm riêng tư | `E2` | Đọc được bài nhưng không tự cấp quyền xem/tải nguồn riêng tư |
| `TC-MF03-05` | `Reader` gửi phản hồi chất lượng trên bài đang đọc | `A2` (`UC-S3`) | Lưu phản hồi gắn đúng `version_id = current`, không sửa nội dung bài |