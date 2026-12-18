export interface SupportItem {
  name: string
  status: 'supported' | 'planned'
  note?: string
}

export interface SupportGroup {
  category: string
  items: SupportItem[]
}

export const compatibility: SupportGroup[] = [
  {
    category: 'Hosts',
    items: [
      { name: 'Codex', status: 'supported', note: 'Native skills and CLI launch' },
      { name: 'Claude Code', status: 'supported', note: 'Native skills and CLI launch' },
      { name: 'Gemini CLI', status: 'supported', note: 'Native skills and CLI launch' },
      { name: 'Cursor', status: 'supported', note: 'Native skills and Agent CLI launch' },
    ],
  },
  {
    category: 'Languages',
    items: [
      { name: 'Python', status: 'supported' },
      { name: 'Rust', status: 'supported' },
      { name: 'TypeScript', status: 'supported' },
      { name: 'Go', status: 'supported' },
      { name: 'C++', status: 'planned' },
      { name: 'Java', status: 'planned' },
      { name: 'C#', status: 'planned' },
    ],
  },
  {
    category: 'Version control',
    items: [
      { name: 'Git', status: 'supported' },
      { name: 'GitHub', status: 'supported' },
      { name: 'GitLab', status: 'planned' },
      { name: 'Bitbucket', status: 'planned' },
    ],
  },
  {
    category: 'Platforms',
    items: [
      { name: 'macOS', status: 'supported' },
      { name: 'Linux', status: 'supported' },
      { name: 'Windows', status: 'planned' },
    ],
  },
]
