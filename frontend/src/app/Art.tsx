import { memo } from 'react'
export const Wave = memo(function Wave() {
  return (
    <svg
      className="wave"
      aria-hidden="true"
      viewBox="0 0 1600 250"
      preserveAspectRatio="none"
      fill="none"
    >
      <defs>
        <linearGradient id="tide">
          <stop stopColor="#53cca8" />
          <stop offset=".33" stopColor="#009881" />
          <stop offset=".75" stopColor="#53c9aa" />
          <stop offset="1" stopColor="#1eb49e" />
        </linearGradient>
      </defs>
      {Array.from({ length: 39 }, (_, i) => {
        const t = i / 38
        return (
          <path
            key={i}
            stroke="url(#tide)"
            opacity={0.23 + t * 0.32}
            strokeWidth=".85"
            d={`M -50 ${20 + 158 * t} C 130 ${188 - 187 * t} 230 ${228 - 64 * t} 402 ${144 + 48 * t} S 624 ${54 + 216 * t} 833 ${155 - 118 * t} S 1200 ${350 - 151 * t} 1400 ${133 + 69 * t} S 1590 ${12 + 163 * t} 1690 ${15 + 120 * t}`}
          />
        )
      })}
    </svg>
  )
})
export function Logo() {
  return (
    <svg
      width="42"
      height="42"
      viewBox="0 0 42 42"
      fill="none"
      aria-hidden="true"
      stroke="currentColor"
      strokeWidth="4.4"
      strokeLinecap="round"
    >
      <path d="M4 15l7 14M11 11l10 21 14-26M22 12l2 4M32 26l6-11" />
    </svg>
  )
}
export function DocumentArt() {
  return (
    <svg viewBox="0 0 126 94" width="122" height="91" aria-hidden="true">
      <g transform="rotate(-16 62 62)" fill="#b4e9d9" stroke="#65bfaa">
        <rect x="20" y="17" width="60" height="70" rx="9" />
        <path d="M29 34h35M29 41h28" />
      </g>
      <g transform="rotate(11 68 48)">
        <path
          d="M45 5H83L101 23V68Q101 76 93 76H45Q37 76 37 68V13Q37 5 45 5"
          fill="white"
          stroke="#65bfaa"
          strokeWidth="1.7"
        />
        <path d="M82 6V17Q82 24 89 24H101" fill="#d3f3e8" stroke="#65bfaa" strokeWidth="1.6" />
        <text x="48" y="49" fontSize="17" fontWeight="700" fill="#147b68">
          {'{ }'}
        </text>
      </g>
      <rect x="53" y="56" width="53" height="25" rx="6" fill="#087965" />
      <text x="60" y="73" fontSize="13" fontWeight="700" fill="white">
        JSON
      </text>
      <path
        d="M14 8v12M8 14h12M111 33v10M106 38h10"
        stroke="#48bca2"
        strokeWidth="2.5"
        strokeLinecap="round"
      />
    </svg>
  )
}
