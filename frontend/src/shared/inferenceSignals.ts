export type SignalReport = {
  schema_version: 'inference-signals/v1'
  request_id: string
  source: 'ILLUSTRATIVE' | 'TEST_ONLY' | 'MODEL'
  mode: 'B1' | 'B2' | 'B3' | 'NONE'
  status: 'OK' | 'DEGRADED' | 'ABSTAIN'
  p1: number | null
  channels: {
    channel: 'VISUAL' | 'AUDIO'
    status: 'OK' | 'DEGRADED' | 'MISSING' | 'NOT_RECORDED'
    model_version: string | null
    quality: number | null
    reason: string | null
  }[]
  fusion_state: 'AVAILABLE' | 'NOT_RECORDED' | 'NOT_APPLICABLE'
  fusion?: {
    variant: 'LOGISTIC' | 'GATED'
    g: number | null
    temperature: number
    sync_valid: false
  } | null
  missing_reasons: Record<string, string>
}

const reasons: Record<string, string> = {
  NO_FACE: 'Không có khuôn mặt dùng được.',
  NO_FRAMES: 'Không có khung hình dùng được.',
  NO_TRACK: 'Không có luồng âm thanh.',
  NO_VOICE: 'Không có giọng nói dùng được.',
  LOW_QUALITY: 'Chất lượng tín hiệu hạn chế.',
  MODEL_MEASUREMENTS_NOT_RECORDED: 'Chưa lưu kết quả mô hình cho kênh này.',
  FUSION_METADATA_NOT_RECORDED: 'Chưa lưu thông số hợp nhất; không tính lại từ điểm cũ.',
  XAI_NOT_AVAILABLE: 'Chưa có giải thích kỹ thuật được xác nhận.',
}
const modes: Record<SignalReport['mode'], string> = {
  B1: 'B1 · Chỉ hình ảnh, chưa có điểm hiệu chuẩn cho một kênh.',
  B2: 'B2 · Chỉ giọng nói, chưa có điểm hiệu chuẩn cho một kênh.',
  B3: 'B3 · Hình ảnh và giọng nói.',
  NONE: 'Không có tín hiệu kỹ thuật dùng được.',
}
const states: Record<string, string> = {
  OK: 'Đã có số đo',
  DEGRADED: 'Dùng với giới hạn',
  MISSING: 'Thiếu tín hiệu',
  NOT_RECORDED: 'Chưa lưu số đo',
}
const finiteQuality = (value: unknown) =>
  typeof value === 'number' && Number.isFinite(value) && value >= 0 && value <= 1
const reason = (code: string | null) =>
  code && Object.hasOwn(reasons, code) ? reasons[code] : 'Thông tin kỹ thuật này chưa sẵn sàng.'
const number = (value: number) =>
  value.toLocaleString('vi-VN', {
    maximumSignificantDigits: 6,
    notation:
      value !== 0 && (Math.abs(value) < 0.0001 || Math.abs(value) >= 100000)
        ? 'scientific'
        : 'standard',
  })

export function signalPresentation(input: SignalReport) {
  if (
    !input ||
    input.schema_version !== 'inference-signals/v1' ||
    !['ILLUSTRATIVE', 'TEST_ONLY', 'MODEL'].includes(input.source) ||
    !Object.hasOwn(modes, input.mode) ||
    !['OK', 'DEGRADED', 'ABSTAIN'].includes(input.status) ||
    (input.p1 !== null && !finiteQuality(input.p1)) ||
    (input.mode !== 'B3' && input.p1 !== null) ||
    (input.status === 'ABSTAIN' && input.p1 !== null) ||
    (input.mode === 'NONE' ? input.status !== 'ABSTAIN' : input.status === 'ABSTAIN') ||
    (['B1', 'B2'].includes(input.mode) && input.status !== 'DEGRADED') ||
    (input.mode === 'B3' && input.p1 === null) ||
    !['AVAILABLE', 'NOT_RECORDED', 'NOT_APPLICABLE'].includes(input.fusion_state) ||
    (input.mode === 'B3') === (input.fusion_state === 'NOT_APPLICABLE') ||
    (input.fusion_state === 'AVAILABLE'
      ? !input.fusion ||
        !['LOGISTIC', 'GATED'].includes(input.fusion.variant) ||
        !Number.isFinite(input.fusion.temperature) ||
        input.fusion.temperature <= 0 ||
        input.fusion.sync_valid !== false ||
        (input.fusion.variant === 'LOGISTIC'
          ? input.fusion.g !== null
          : !finiteQuality(input.fusion.g))
      : input.fusion != null) ||
    !Array.isArray(input.channels) ||
    input.channels.length !== 2 ||
    new Set(input.channels.map((c) => c?.channel)).size !== 2 ||
    !input.channels.every(
      (c) =>
        c &&
        ['VISUAL', 'AUDIO'].includes(c.channel) &&
        Object.hasOwn(states, c.status) &&
        (['MISSING', 'NOT_RECORDED'].includes(c.status)
          ? c.quality === null
          : finiteQuality(c.quality)),
    ) ||
    !input.missing_reasons ||
    typeof input.missing_reasons !== 'object' ||
    Array.isArray(input.missing_reasons)
  )
    throw new Error('Invalid stored signal summary')
  if (input.channels.every((c) => c.status !== 'NOT_RECORDED')) {
    const present = input.channels.filter((c) => c.status !== 'MISSING').map((c) => c.channel)
    const expected =
      present.length === 2
        ? 'B3'
        : present.length === 0
          ? 'NONE'
          : present[0] === 'VISUAL'
            ? 'B1'
            : 'B2'
    if (input.mode !== expected) throw new Error('Stored mode does not match channels')
  }
  const prefix =
    input.source === 'ILLUSTRATIVE'
      ? 'Điểm kỹ thuật mẫu '
      : input.source === 'TEST_ONLY'
        ? 'Điểm kiểm thử dựng '
        : 'Điểm kỹ thuật '
  return {
    mode: modes[input.mode],
    score:
      input.p1 === null
        ? 'Chưa có điểm kỹ thuật đã hiệu chuẩn.'
        : prefix + input.p1.toLocaleString('vi-VN', { maximumFractionDigits: 5 }),
    notice:
      input.source === 'ILLUSTRATIVE'
        ? 'Điểm minh họa theo kịch bản, không phải kết quả chạy mô hình thật.'
        : input.source === 'TEST_ONLY'
          ? 'Kết quả trên dữ liệu dựng để kiểm thử tích hợp.'
          : 'Kết quả kỹ thuật đã lưu theo phiên bản mô hình của hồ sơ.',
    channels: input.channels.map((c) => ({
      channel: c.channel,
      label: c.channel === 'VISUAL' ? 'Hình ảnh' : 'Giọng nói',
      status: states[c.status],
      quality: c.quality === null ? null : 'Chất lượng ' + Math.round(c.quality * 100) + '%',
      reason: c.reason === null ? null : reason(c.reason),
    })),
    fusion:
      input.fusion_state === 'AVAILABLE' && input.fusion
        ? {
            label:
              input.fusion.variant === 'LOGISTIC'
                ? 'Fusion M3 · Logistic'
                : 'Fusion M4 · Cổng chất lượng',
            temperature: 'Nhiệt độ hiệu chuẩn · ' + number(input.fusion.temperature),
            gate:
              input.fusion.g === null ? null : 'Hệ số g của hình ảnh · ' + number(input.fusion.g),
          }
        : null,
    notes: [
      ...(input.fusion_state === 'NOT_RECORDED'
        ? [reasons.FUSION_METADATA_NOT_RECORDED]
        : input.fusion_state === 'NOT_APPLICABLE'
          ? [
              input.mode === 'NONE'
                ? 'Không áp dụng Fusion vì không có tín hiệu dùng được.'
                : 'Không áp dụng Fusion khi chỉ có một kênh.',
            ]
          : []),
      ...new Set(
        Object.entries(input.missing_reasons)
          .filter(([key]) => !['visual', 'audio', 'fusion'].includes(key))
          .map(([, code]) => reason(code)),
      ),
    ],
  }
}
