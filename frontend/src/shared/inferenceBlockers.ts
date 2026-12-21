/** Operator-only explanations. Never display arbitrary backend values or paths. */
const explanations: Record<string, string> = {
  INFERENCE_CONFIG_MISSING: 'Chưa có cấu hình suy luận riêng.',
  INFERENCE_CONFIG_INVALID: 'Cấu hình hoặc dữ liệu phê duyệt cần được kiểm tra.',
  INFERENCE_RESOURCES_UNAVAILABLE: 'Kho tạm chưa đủ dung lượng hoặc chưa đọc, ghi, xóa được.',
  BUNDLE_STORAGE_UNAVAILABLE: 'Chưa truy cập được kho gói mô hình.',
  MISSING_BUNDLE: 'Chưa chọn gói mô hình cho môi trường này.',
  BUNDLE_REVOKED: 'Phê duyệt gói đã hết hạn hoặc bị rút.',
  BUNDLE_NOT_APPROVED: 'Gói chưa có phê duyệt phù hợp.',
  BUNDLE_APPROVAL_MISMATCH: 'Thông tin gói không khớp phạm vi phê duyệt.',
  BUNDLE_ENVIRONMENT_MISMATCH: 'Gói không đúng môi trường đang kiểm tra.',
  BUNDLE_INVALID: 'Dữ liệu gói cần được kiểm tra lại.',
  BUNDLE_PATH_INVALID: 'Tệp của gói chưa đáp ứng điều kiện lưu trữ.',
  BUNDLE_HASH_MISMATCH: 'Nội dung gói không khớp bản đã được duyệt.',
  BUNDLE_ARTIFACT_INVALID: 'Thành phần của gói bị thiếu hoặc không khớp bản đã được duyệt.',
  HANDOFF_APPROVAL_MISSING: 'Chưa có biên bản bàn giao được duyệt.',
  HANDOFF_REPORT_MISMATCH: 'Biên bản bàn giao không khớp bản duyệt.',
  SELECTION_MISMATCH: 'Danh sách mô hình không khớp biên bản bàn giao.',
  FUSION_HANDOFF_MISMATCH: 'Cấu hình hợp nhất không khớp biên bản bàn giao.',
  PAIRED_HANDOFF_MISMATCH: 'Bản đối chiếu cặp mô hình cần được kiểm tra lại.',
}

export function inferenceBlockers(reasons: readonly string[]): string[] {
  return [
    ...new Set(
      reasons
        // Runtime is already shown separately in the status card.
        .filter((code) => code !== 'INFERENCE_RUNTIME_NOT_INTEGRATED')
        .map((code) =>
          Object.hasOwn(explanations, code)
            ? explanations[code]
            : 'Một điều kiện của gói chưa đạt; cần kiểm tra lại trước khi dùng.',
        ),
    ),
  ]
}
