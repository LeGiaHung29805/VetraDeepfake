import { useId } from 'react'
import {
  ShieldAlert,
  ShieldCheck,
  ShieldQuestionMark,
  HelpCircle,
  ScanLine,
  PenLine,
  Check,
  Hand,
  Sparkles,
} from 'lucide-react'
import './vee.css'

const symbols = {
  ready: Sparkles,
  ask: HelpCircle,
  writing: PenLine,
  confirm: Check,
  thinking: ScanLine,
  check: Check,
  high: Hand,
  medium: ShieldAlert,
  low: ShieldCheck,
  unknown: ShieldQuestionMark,
}
export type Pose = keyof typeof symbols

export function Vee({ state }: { state: Pose }) {
  const id = useId()
  const paint = (name: string) => 'url(#' + id + name + ')'
  const Badge = symbols[state]
  const serious = ['high', 'medium', 'thinking'].includes(state)
  const unsure = ['ask', 'unknown', 'confirm'].includes(state)
  const sides = ['', 'translate(240 0) scale(-1 1)']
  return (
    <div className={'vee ' + state} aria-hidden="true">
      <svg className="portrait" viewBox="0 0 240 240">
        <defs>
          {[
            ['fur', '#897063', '#473532'],
            ['cream', '#fff3d9', '#ebba8f'],
            ['scarf', '#ffad45', '#cf4911'],
            ['iris', '#6f3109', '#ffb224'],
            ['chest', '#57413a', '#342622'],
            ['ear', '#ffa453', '#b24e22'],
          ].map(([name, light, dark]) => (
            <linearGradient key={name} id={id + name} x1="0" y1="0" x2=".2" y2="1">
              <stop stopColor={light} />
              <stop offset="1" stopColor={dark} />
            </linearGradient>
          ))}
        </defs>
        <g className="breath">
          <path d="M44 253Q56 189 91 177H149Q188 198 196 253" fill={paint('chest')} />
          <path
            d="M83 190L80 225L92 217L104 250H139L155 215L161 223L153 189"
            fill={paint('cream')}
          />
          <path
            className="scarf-tail"
            d="M80 183Q48 185 26 220L51 216L48 225Q85 214 94 191"
            fill={paint('scarf')}
          />
          <path d="M66 176Q53 188 80 201L128 226Q162 211 177 186L168 170Z" fill={paint('scarf')} />
          <path d="M69 183Q114 208 171 182Q127 218 69 183" fill="#ffb763" />
        </g>
        <g className="body">
          {sides.map((mirror, i) => (
            <g key={i} transform={mirror}>
              <g className={'ear ear-' + i}>
                <path
                  fill="#392925"
                  d="M49 46Q32 31 41 18Q42 29 48 30Q41 14 53 7Q48 25 67 38L63 50Z"
                />
                <path fill={paint('chest')} d="M41 103Q28 72 49 33Q83 38 100 68Z" />
                <path fill={paint('ear')} d="M49 95Q39 74 53 44Q79 52 86 73Z" />
                <path fill={paint('cream')} d="M55 88L51 75L59 77L50 64L66 68L57 55Q83 62 83 77Z" />
              </g>
            </g>
          ))}
          <path
            fill={paint('fur')}
            d="M120 49C71 49 47 80 39 114Q34 128 16 128Q20 139 34 144L24 151Q34 158 43 158L40 169Q64 185 88 181Q120 202 152 181Q177 185 200 169L197 158Q206 158 216 151L206 144Q220 139 224 128Q206 128 201 114C193 80 169 49 120 49"
          />
          <path d="M94 59L107 58L120 71L132 56L143 58L120 88Z" fill="#fff1d4" />
          {sides.map((mirror, i) => (
            <g key={i} transform={mirror}>
              <path
                d="M39 138Q52 123 70 133L53 137L49 146L67 141Q55 147 52 160Q45 151 50 136Z"
                fill="#e38237"
              />
              <path
                d="M59 111Q82 74 106 102L116 133Q98 160 63 142Q83 140 59 111"
                fill={paint('cream')}
              />
              <g className="eye">
                <path d="M60 112Q83 93 106 113Q111 148 77 135Q64 129 60 112" fill="#fff9ec" />
                <g className="gaze">
                  <ellipse
                    cx="88"
                    cy="120"
                    rx="15"
                    ry="18"
                    fill={paint('iris')}
                    stroke="#5e3018"
                    strokeWidth="2"
                  />
                  <ellipse cx="89" cy="118" rx="9.6" ry="14" fill="#2b1712" />
                  <circle cx="94" cy="111" r="4" fill="white" />
                  <circle cx="83" cy="126" r="1.8" fill="#fff5cb" />
                </g>
                <path
                  d="M106 115Q85 96 65 115Q68 127 80 136Q65 130 59 116L51 108Q59 111 66 106Q94 92 106 115"
                  fill="#36211b"
                />
              </g>
              <path
                className="brow"
                d={
                  serious
                    ? 'M65 86Q86 75 105 96Q83 86 65 86'
                    : unsure && i === 0
                      ? 'M66 89Q77 72 99 81Q81 80 66 89'
                      : 'M66 94Q86 75 102 92Q86 85 66 94'
                }
                fill="#35241e"
              />
            </g>
          ))}
          <path
            d="M120 133Q99 128 72 136Q55 141 52 160L62 157Q61 180 101 184Q120 195 139 184Q179 180 178 157L188 160Q185 141 168 136Q141 128 120 133"
            fill={paint('cream')}
          />
          {sides.map((mirror, i) => (
            <g key={i} transform={mirror}>
              <path d="M91 148Q72 147 61 155Q72 144 91 148" fill="#583928" />
              <path d="M97 145Q117 130 120 151Q101 174 88 160Q84 152 97 145" fill="#ffefd3" />
            </g>
          ))}
          <path d="M120 145V154" stroke="#452921" strokeWidth="2.5" />
          <path d="M109 140Q120 135 131 140Q132 146 120 151Q108 146 109 140" fill="#93491f" />
          <path d="M113 141L121 140" stroke="#ffc484" strokeWidth="2.5" strokeLinecap="round" />
          <g className="mouth">
            {unsure ? (
              <ellipse cx="120" cy="162" rx="5" ry="5.5" fill="#552b21" />
            ) : (
              <path
                d={
                  serious
                    ? 'M105 160Q113 161 120 155Q127 161 135 160'
                    : 'M101 156Q108 166 120 155Q132 166 139 156'
                }
                fill="none"
                stroke="#462621"
                strokeWidth="3"
                strokeLinecap="round"
              />
            )}
          </g>
        </g>
        {['high', 'thinking', 'ready', 'check'].includes(state) && (
          <g className="paw">
            <path
              d="M178 240L148 204Q138 185 153 175Q168 164 182 181L213 225"
              fill={paint('fur')}
            />
            <path d="M148 203L182 183L188 191L154 211Z" fill={paint('scarf')} />
            <path
              d="M144 189Q128 178 138 168Q137 155 149 155Q157 145 166 153Q179 151 180 164Q192 173 177 189Q160 202 144 189"
              fill={paint('cream')}
              stroke="#ae734d"
              strokeWidth="2"
            />
            <g fill="#a45b39">
              <ellipse cx="159" cy="180" rx="11" ry="8" />
              {[145, 158, 171].map((x, i) => (
                <ellipse key={x} cx={x} cy={i === 1 ? 160 : 165} rx="4.5" ry="5.5" />
              ))}
            </g>
          </g>
        )}
      </svg>
      <div className="shield">
        <Badge />
      </div>
    </div>
  )
}
