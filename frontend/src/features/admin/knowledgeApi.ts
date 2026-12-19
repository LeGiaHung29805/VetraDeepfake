import type { User } from '../../shared/api'
export { call, ApiError } from '../../shared/api'
export const W = '/web/api/v1/admin'
export const A = '/api/v1/admin'
export type Staff = User & { capabilities: string[] }
export type Source = {
  source_id: string
  rights_ref: string
  scope: string
  provider_allowed: boolean
  expires_at: string
  feed_id: string
  version: number
  enabled: boolean
}
export type Draft = {
  source_id: string
  document_id: string
  revision_hash: string
  topic: string
  title: string
  redacted_text: string
  required_facts: string[]
  excluded_facts: string[]
  negative_case: string
  expires_at: string
  aliases: string[]
  alias_fact: string | null
  positive_case: string | null
  question_fact: string | null
  question: string | null
}
export type Card = {
  card_id: string
  version: number
  state: string
  topic: string
  source_id: string
  expires_at: string
  draft: Draft | null
  test_ref: string | null
  privacy_checked: boolean
  is_author: boolean
  available: boolean
  test_passed: boolean
}
export type Release = {
  release_id: string
  manifest_hash: string
  question_bank_version: string
  index_version: string
  published_at: string
  active: boolean
}
export type Document = {
  document_id: string
  source_id: string
  revision_hash: string
  external_id: string
  redacted_text: string
  privacy_state: string
}
export type Build = {
  expected_current: string
  card_ids: string[]
  manifest_hash: string
  question_bank_hash: string
  index_hash: string
  test_ref: string
  expires_at: string
}
export type Report = {
  passed: boolean
  checks: string[]
  test_ref: string
  card_id: string
  version: number
}
export type Workspace = {
  sources: Source[]
  cards: Card[]
  documents: Document[]
  releases: Release[]
  jobs: {
    job_id: string
    state: string
    received: number
    duplicate: number
    quarantined: number
  }[]
  feedback: {
    event_id: string
    version: number
    target: string
    reason: string
    review_state: string
  }[]
  topics: { topic_code: string; count: number; evidence_group: string }[]
  current: string
  head_version: number
  truncated: boolean
  connectors: { id: string; label: string }[]
  generated_at: string
}
