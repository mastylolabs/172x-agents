import assert from 'node:assert/strict'
import test from 'node:test'
import { createElement } from 'react'
import { renderToStaticMarkup } from 'react-dom/server'
import { MemoryRouter } from 'react-router'
import { createServer } from 'vite'

test('the Forge homepage renders featured specialist links from the generated catalog', async () => {
  const server = await createServer({ server: { middlewareMode: true, ws: false } })
  try {
    const { default: Home } = await server.ssrLoadModule('/src/pages/Home.tsx')
    const html = renderToStaticMarkup(createElement(MemoryRouter, null, createElement(Home)))
    const featured = html.split('Featured specialists')[1]?.split('Ready to forge')[0]

    assert.ok(featured)
    const links = Array.from(featured.matchAll(/href="\/agents\/([^"]+)"/g), (match) => match[1])
    assert.deepEqual(links, ['engineer', 'system-architect', 'verifier'])
  } finally {
    await server.close()
  }
})
