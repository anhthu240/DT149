# Kiểm chứng init/ingest trên DB thử nghiệm (2026-12-14T15:51:18+00:00)

- Server: `(localdb)\DT149Test` · Database: `DT149_TEST_SYNC` (đã xóa sau khi kiểm: True)
- Policy: 1.2-nmap-service-alias

| Kiểm tra | Kết quả |
|---|---|
| commands_succeeded | ĐẠT |
| idempotent_state | ĐẠT |
| no_duplicate_evidence | ĐẠT |
| db_matches_policy | ĐẠT |
| sql_kpis_equal_xml | ĐẠT |
| sql_risk_equals_xml | ĐẠT |
| sql_digest_equals_xml_digest | ĐẠT |
| legacy_state_flagged_before_sync | ĐẠT |
| legacy_replay_equals_real_db | ĐẠT |

- Trạng thái mô phỏng DB thật trước đồng bộ (policy 1.0): {'KPI-1': 3.0, 'KPI-2': 91.67}; số lệch phát hiện: 4
- KPI tính từ XML: {'KPI-1': 6.0, 'KPI-2': 91.67}
- KPI lưu trong DB thử nghiệm: {'KPI-1': 6.0, 'KPI-2': 91.67}
- Số finding trong DB: 24
