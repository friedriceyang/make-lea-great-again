// Node.js 18+ • ESM • No network or third-party dependencies.
import { readFileSync, statSync, writeFileSync } from 'node:fs'
import { analyze } from './logic.mjs'

const usage = 'node agent.mjs summary|brief <snapshot.json>  OR  node agent.mjs html <snapshot.json> <new-file.html>'
function run([command, input, output, ...extra]) {
  if (!input || !['summary', 'brief', 'html'].includes(command) ||
      (command === 'html') !== Boolean(output) || extra.length) throw Error(usage)
  const stat = statSync(input)
  if (!stat.isFile() || stat.size > 15_000_000) throw Error('请输入不超过 15 MB 的快照文件')
  const snapshot = JSON.parse(readFileSync(input, 'utf8').replace(/^\uFEFF/, ''))
  const {summary, brief} = analyze(snapshot)
  if (command === 'summary') return console.log(JSON.stringify(summary))
  if (command === 'brief') return console.log(brief)
  if (!/\.html$/i.test(output)) throw Error('输出文件须使用 .html 扩展名')
  const template = readFileSync(new URL('./index.html', import.meta.url), 'utf8')
  const marker = '<!-- LEA_DATA -->'
  if (template.split(marker).length !== 2) throw Error('请使用原版 index.html 模板')
  // Keep JSON inert even if a title contains </script> or a replacement pattern.
  const payload = JSON.stringify(snapshot).replaceAll('<', '\\u003c')
  const html = template.replace(marker, () => '<script type="application/json" id="lea-snapshot">' + payload + '</script>')
  writeFileSync(output, html, {flag:'wx', mode:0o600})
  console.error('已生成含完整快照的本地文件，请勿公开上传。')
}
try {
  run(process.argv.slice(2))
} catch (error) {
  console.error(error instanceof SyntaxError ? '快照 JSON 格式无效' : error.message)
  process.exitCode = 1
}
