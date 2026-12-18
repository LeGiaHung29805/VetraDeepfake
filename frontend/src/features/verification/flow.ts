import type { Session } from '../../shared/context'

export const questions = {
  pressure: {
    topic: 'Thúc ép chuyển tiền',
    why: 'Khi bị giục chuyển tiền, bạn có ít thời gian để kiểm tra người đang gọi. Mình muốn biết bạn có bị thúc ép không.',
    text: 'Người đó có giục bạn chuyển tiền ngay không?',
    yes: 'Có thúc ép chuyển tiền',
    no: 'Không thúc ép chuyển tiền',
  },
  mismatch: {
    topic: 'Tên người nhận',
    why: 'Tên người nhận giúp bạn đối chiếu tài khoản với người cần nhận tiền. Nếu khác tên, hãy hỏi lại qua một kênh bạn tin cậy.',
    text: 'Tên người nhận tiền có khác tên người bạn định chuyển cho không?',
    yes: 'Tên người nhận khác',
    no: 'Tên người nhận trùng khớp',
  },
  callback: {
    topic: 'Gọi lại xác minh',
    why: 'Gọi lại số đã lưu giúp bạn kiểm tra yêu cầu với đúng người, kể cả khi giọng nói trong video nghe rất quen.',
    text: 'Bạn đã gọi lại qua số đã lưu để xác minh yêu cầu chưa?',
    yes: 'Đã gọi lại qua số đã lưu',
    no: 'Chưa gọi lại qua số đã lưu',
  },
  fee: {
    topic: 'Đóng phí trước',
    why: 'Yêu cầu trả phí trước có thể không đến từ đơn vị quản lý tài khoản. Bạn có thể đối chiếu với hướng dẫn trên ứng dụng chính thức.',
    text: 'Họ có yêu cầu bạn đóng phí trước để lấy lại tài khoản không?',
    yes: 'Có yêu cầu trả phí trước',
    no: 'Không yêu cầu trả phí trước',
  },
  source: {
    topic: 'Bài đăng gốc',
    why: 'Bài đăng gốc có thể cho biết tác giả đã dùng AI hoặc chỉnh sửa đoạn nào.',
    text: 'Bạn có tìm thấy bài đăng gốc của tác giả không?',
    yes: 'Đã tìm thấy bài đăng gốc',
    no: 'Chưa tìm thấy bài đăng gốc',
  },
  dubbed: {
    topic: 'Lồng tiếng',
    why: 'Lồng tiếng có thể khiến khẩu hình và lời nói lệch nhau. Chỉ riêng độ lệch này chưa đủ để kết luận video bị giả mạo.',
    text: 'Bản bạn xem có được lồng tiếng không?',
    yes: 'Đã lồng tiếng',
    no: 'Không lồng tiếng',
  },
}
export type Key = keyof typeof questions
export type Choice = 'Có' | 'Không' | 'Chưa rõ' | 'Bỏ qua'
export type Answer = { key: Key; value: Choice }
export type Phase = 'ask' | 'check' | 'done'
const routes: Record<string, Key[]> = {
  '01': ['pressure', 'mismatch', 'callback'],
  '02': ['source'],
  '10': ['dubbed', 'source'],
  '14': ['fee', 'pressure'],
}
export function next(id: string, answers: Answer[]) {
  if (answers.some((a) => a.value === 'Có' && ['pressure', 'mismatch', 'fee'].includes(a.key)))
    return
  return routes[id]?.find((k) => !answers.some((a) => a.key === k))
}
export function summary(a: Answer) {
  const q = questions[a.key]
  if (a.value === 'Bỏ qua') return q.text + ' — Bỏ qua'
  return a.value === 'Chưa rõ' ? q.text + ' — Chưa rõ' : a.value === 'Có' ? q.yes : q.no
}
// Interpret only the active question. Never retain the user's raw text.
export function interpret(text: string, key: Key): Choice | undefined {
  const s = text
    .toLocaleLowerCase('vi')
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .replace(/đ/g, 'd')
    .replace(/[.,!]+$/, '')
    .trim()
  if (/\d|otp|mat khau|\?|nhung|hoac|hinh nhu|co le|khong phai/.test(s)) return
  if (
    ['khong ro', 'chua ro', 'khong biet', 'toi khong biet', 'khong chac', 'chua biet'].includes(s)
  )
    return 'Chưa rõ'
  if (['khong', 'khong co', 'khong a', 'chua', 'khong he'].includes(s)) return 'Không'
  if (['co', 'dung', 'co a', 'dung roi', 'vang'].includes(s)) return 'Có'
  const patterns: Record<Key, RegExp> = {
    pressure:
      /^(?:ho |nguoi do |chi ay )?(?:co )?(?:giuc|thuc|ep|bao|yeu cau)(?: toi| minh)? chuyen(?: tien)? (?:ngay|gap)$/,
    mismatch: /^ten (?:nguoi )?nhan (?:tien )?khac$/,
    callback: /^(?:toi |minh )?(?:da )?goi lai(?: qua so da luu)?(?: roi)?$/,
    fee: /^(?:ho )?(?:yeu cau )?(?:dong|tra) phi truoc$/,
    source: /^(?:toi )?(?:da )?tim thay bai (?:dang )?goc$/,
    dubbed: /^(?:phim |video |ban nay )?(?:da |co |duoc )?long tieng$/,
  }
  if (patterns[key].test(s)) return 'Có'
  if (key === 'pressure' && /^(?:ho )?khong (?:he )?giuc(?: chuyen tien)?$/.test(s)) return 'Không'
  if (key === 'callback' && /^(?:toi )?chua goi lai$/.test(s)) return 'Không'
}
export function assess(item: Session, feeObserved = false) {
  const { scenario: s, answers } = item
  const yes = (key: Key) => answers.some((a) => a.key === key && a.value === 'Có')
  const high = (why: string, tip: string) => ({ level: 'Cao', tone: 'high', why, tip })
  if (s.id === '03')
    return high(
      'Người gọi yêu cầu bạn đọc mã OTP. Mã này có thể dùng để xác nhận truy cập tài khoản.',
      s.reason,
    )
  if (s.id === '08')
    return {
      level: 'Chưa đủ dữ kiện',
      tone: 'unknown',
      why: 'Không nghe rõ lời nói nên chưa biết người gửi muốn bạn làm gì.',
      tip: s.reason,
    }
  if (s.id === '01' || s.id === '14') {
    if (yes('pressure'))
      return high(
        'Yêu cầu chuyển tiền đi kèm sức ép phải làm ngay, khiến bạn khó có thời gian xác minh.',
        s.id === '01'
          ? 'Tạm dừng chuyển tiền. Gọi lại qua số đã lưu và xác nhận đúng người nhận.'
          : s.reason,
      )
    if (yes('mismatch'))
      return high(
        'Tên người nhận khác với người bạn định chuyển tiền cho.',
        'Tạm dừng giao dịch. Kiểm tra lại thông tin qua một kênh độc lập.',
      )
    if (feeObserved || yes('fee'))
      return high(
        'Người hỗ trợ yêu cầu bạn trả tiền trước để khôi phục tài khoản.',
        'Chưa trả phí. Hãy mở ứng dụng chính thức và tìm mục khôi phục tài khoản.',
      )
    return {
      level: 'Trung bình',
      tone: 'medium',
      why:
        s.id === '14'
          ? 'Người gọi đề cập đến phí giữ lượt. Chưa có căn cứ xác nhận đây là quy trình chính thức.'
          : yes('callback')
            ? 'Bạn đã gọi lại, nhưng cuộc gọi chưa xác nhận đúng tài khoản nhận tiền.'
            : 'Có lời nhờ chuyển tiền và chưa xác minh độc lập được người nhận.',
      tip: s.reason,
    }
  }
  return yes('source')
    ? {
        level: 'Thấp',
        tone: 'low',
        why: 'Bạn tìm thấy nguồn gốc và đoạn mẫu không có yêu cầu chuyển tiền hay cung cấp mã. Điều này không bảo đảm toàn bộ video đáng tin.',
        tip: s.reason,
      }
    : {
        level: 'Chưa đủ dữ kiện',
        tone: 'unknown',
        why: yes('dubbed')
          ? 'Lồng tiếng có thể giải thích độ lệch, nhưng nguồn đăng vẫn chưa được xác minh.'
          : 'Đoạn mẫu không yêu cầu giao dịch. Cần thêm nguồn gốc để đánh giá ngữ cảnh.',
        tip: s.reason,
      }
}
