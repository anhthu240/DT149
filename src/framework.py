"""Content INHERITED from Harel & Carmeli (2025), DOI 10.1093/cybsec/tyaf021.

Kept separate from DT149's own logic so the report can point to one place for
"what comes from the paper". English text is quoted verbatim from Table 2
(Routine row, p. 5) and Table 1 (p. 3); Vietnamese text is DT149's short
paraphrase for the dashboard. Nothing here is computed.
"""

from __future__ import annotations

PAPER = {
    "citation": "Harel, Y. & Carmeli, A. (2025). A strategic cybersecurity oversight framework: a board's imperative. Journal of Cybersecurity, tyaf021.",
    "doi": "10.1093/cybsec/tyaf021",
}

STEPS = ("Scanning", "Interpretation", "Action")
STEP_VI = {"Scanning": "Thu thập", "Interpretation": "Diễn giải", "Action": "Hành động"}
PHASES = ("Routine", "Under Attack", "Recovery")
PHASE_VI = {"Routine": "Thường nhật", "Under Attack": "Đang bị tấn công", "Recovery": "Phục hồi"}
ROLES = ("Controlling & Monitoring", "Advising & Guidance")
ROLE_VI = {"Controlling & Monitoring": "Kiểm soát & Giám sát", "Advising & Guidance": "Tư vấn & Định hướng"}

# Table 1 (p. 3): board roles across the threat life cycle (summarised).
TABLE1 = {
    ("Controlling & Monitoring", "Routine"): "Rà soát security posture, compliance, controls; đánh giá phân bổ nguồn lực.",
    ("Controlling & Monitoring", "Under Attack"): "Giám sát phản ứng khủng hoảng; đánh giá rủi ro pháp lý, uy tín; đảm bảo tuân thủ quy trình.",
    ("Controlling & Monitoring", "Recovery"): "Đánh giá post-incident review; giám sát thực hiện bài học; trách nhiệm giải trình dài hạn.",
    ("Advising & Guidance", "Routine"): "Định hướng chiến lược an ninh mạng và risk appetite; hỗ trợ governance frameworks.",
    ("Advising & Guidance", "Under Attack"): "Tư vấn quyết định quan trọng (tắt hệ thống, ransom); định hướng truyền thông stakeholder.",
    ("Advising & Guidance", "Recovery"): "Định hình chiến lược resilience và đầu tư; hỗ trợ chính sách, hợp tác ngành.",
}

# Table 2, Routine row (p. 5), quoted verbatim + DT149 operationalisation.
TABLE2_ROUTINE = {
    "Scanning": {
        "practice": "Identifying key assets and important business processes and the corresponding threats and attack scenarios.",
        "inquiries": [
            "What organizational assets and processes (e.g. customer data and intellectual property) are most critical or valuable to our business?",
        ],
        "short_vi": "Xác định tài sản quan trọng và mối đe dọa đi kèm.",
        "questions_vi": ["Tài sản nào quan trọng nhất với tổ chức?"],
        "dt149": "Quét Nmap → danh sách dịch vụ đang mở (Technical Findings).",
    },
    "Interpretation": {
        "practice": "Determining the strategic approach to potential cyber threats and their potential impact and implications on key organizational objectives and assets.",
        "inquiries": [
            "What factors can lead to the deterioration of critical organizational assets and processes, and how might they be affected?",
            "What assets can the organization afford to lose, and which assets are considered irreplaceable?",
        ],
        "short_vi": "Đánh giá mối đe dọa ảnh hưởng thế nào tới tài sản và mục tiêu.",
        "questions_vi": ["Điều gì có thể làm hỏng tài sản quan trọng?",
                         "Tài sản nào mất được, tài sản nào không thể thay thế?"],
        "dt149": "KPI so với ngưỡng chấp nhận rủi ro + tác động kinh doanh + bối cảnh tài sản.",
    },
    "Action": {
        "practice": "Crafting strategic guidance and setting priorities for enacting the cybersecurity defense approach.",
        "inquiries": [
            "What should be the balance between detecting efforts and preparing an action plan?",
            "How to prepare the organization—by relying on internal efforts (e.g. devoting resources to prevention), external resources (e.g. insurance cover), or both (and determining the balance of efforts).",
        ],
        "short_vi": "Đưa ra định hướng và thứ tự ưu tiên phòng thủ.",
        "questions_vi": ["Ưu tiên phát hiện hay chuẩn bị kế hoạch ứng phó?",
                         "Tự phòng ngừa, dùng nguồn ngoài (bảo hiểm), hay cả hai?"],
        "dt149": "Chọn O1/O2/O3 theo ngưỡng chấp nhận rủi ro (chỉ tư vấn, không thực thi).",
    },
}

# Limitations acknowledged by the authors (p. 9) vs. gaps identified by DT149.
LIMITATIONS_PAPER = [
    ("L1", "Khung chuẩn tắc, chưa được kiểm định thực nghiệm."),
    ("L2", "Case lấy từ dữ liệu thứ cấp công khai."),
    ("L3", "Khó quan sát quyết định thật của board (bảo mật)."),
]
GAPS_DT149 = [
    ("L4", "Không có KPI, công thức, ngưỡng hay thang đo cho scanning/interpretation/action/risk appetite."),
    ("L5", "Thủ tục phân tích case không đủ chi tiết để tái lập."),
    ("L6", "Thiên lệch chọn mẫu về các sự cố lớn, nổi tiếng."),
    ("L7", "Không chỉ cách chuyển technical evidence thành thông tin cấp board (→ Evidence Traceability)."),
    ("L8", "Điều chỉnh xuyên văn hóa chỉ ở mức đề xuất."),
]
