import { useEffect, useState, type RefObject } from 'react'

type VeePreferences = { questions: boolean; motion: boolean; remember: boolean }
const defaults: VeePreferences = { questions: true, motion: true, remember: false }
const key = 'vetra.ui.preferences'

export function useVeePreferences() {
  const [preferences, setPreferences] = useState(() => {
    try {
      const saved = JSON.parse(localStorage.getItem(key) ?? 'null')
      if (
        saved?.remember === true &&
        typeof saved.questions === 'boolean' &&
        typeof saved.motion === 'boolean'
      )
        return { questions: saved.questions, motion: saved.motion, remember: true }
    } catch {
      // Privacy settings can disable storage.
    }
    return defaults
  })
  useEffect(() => {
    try {
      if (preferences.remember) localStorage.setItem(key, JSON.stringify(preferences))
      else localStorage.removeItem(key)
    } catch {
      // Preferences still apply to the open page.
    }
  }, [preferences])
  return [preferences, setPreferences] as const
}

export function UserHelp({
  dialog,
  preferences,
  onChange,
}: {
  dialog: RefObject<HTMLDialogElement | null>
  preferences: VeePreferences
  onChange: (next: VeePreferences) => void
}) {
  return (
    <dialog className="user-help-dialog" ref={dialog} aria-labelledby="user-help-title">
      <h2 id="user-help-title">Trợ giúp và tùy chọn</h2>
      <details>
        <summary>Vee hỗ trợ gì?</summary>
        <p>
          Vee dùng lời nhắn trong tình huống mẫu và thông tin bạn xác nhận để gợi ý bước tiếp theo.
          Khi bằng chứng thiếu hoặc mâu thuẫn, hãy xin bản rõ hơn hoặc xác minh qua kênh độc lập.
        </p>
        <p>
          Video chọn trên máy chỉ được mở để xem trước. Bạn có thể dừng hỏi, sửa dữ kiện trước khi
          chốt, hoặc góp ý về từng đoạn trong hồ sơ.
        </p>
      </details>
      <fieldset>
        <legend>Cách dùng Vee</legend>
        <label>
          <input
            type="checkbox"
            checked={preferences.questions}
            onChange={(e) => onChange({ ...preferences, questions: e.target.checked })}
          />
          Vee hỏi thêm trong hồ sơ mới
        </label>
        <label>
          <input
            type="checkbox"
            checked={preferences.motion}
            onChange={(e) => onChange({ ...preferences, motion: e.target.checked })}
          />
          Hiện hoạt họa Vee
        </label>
        <label>
          <input
            type="checkbox"
            checked={preferences.remember}
            onChange={(e) => onChange({ ...preferences, remember: e.target.checked })}
          />
          Ghi nhớ tùy chọn trên trình duyệt này
        </label>
      </fieldset>
      <p>
        <small>
          Chỉ lưu các lựa chọn trên. Quyền chia sẻ video và hội thoại được đặt riêng trong từng hồ
          sơ.
        </small>
      </p>
      <button className="primary" onClick={() => dialog.current?.close()}>
        Đóng
      </button>
    </dialog>
  )
}
