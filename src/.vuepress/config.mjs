import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { themeDefault } from '@vuepress/theme-default'
import { viteBundler } from '@vuepress/bundler-vite'
import { defineUserConfig } from 'vuepress'

// GitHub Pages serves the site at https://<user>.github.io/<repo>/.
// Set VUEPRESS_BASE=/<repo>/ in GitHub Actions; default to root for local dev.
const base = process.env.VUEPRESS_BASE || '/'

// Build per-directory sidebars so prev/next (pager) points to adjacent posts.
const HERE = path.dirname(fileURLToPath(import.meta.url))
const SRC_DIR = path.resolve(HERE, '..')
const DATE_RE = /(20\d{2}-\d{2}-\d{2})/
function buildDirSidebar(dirName) {
    const dir = path.join(SRC_DIR, dirName)
    let files = []
    try {
        files = fs.readdirSync(dir).filter(
            (f) => f.endsWith('.md') && f !== 'README.md'
        )
    } catch { /* directory missing */ }
    const dateOf = (f) => {
        const m = f.match(DATE_RE)
        return m ? m[1] : ''
    }
    files.sort((a, b) => dateOf(b).localeCompare(dateOf(a)) || b.localeCompare(a))
    return [
        { text: '归档导航', collapsed: false, items: [...ARCHIVE_NAV] },
        {
            text: dirName,
            collapsed: false,
            items: files.map((f) => {
                const title = f.slice(0, -3)
                return { text: title, link: '/' + dirName + '/' + title + '.html' }
            }),
        },
    ]
}
const ARCHIVE_NAV = [
    { text: '日报归档', link: '/二次元日报/' },
    { text: '周报归档', link: '/二次元周报/' },
    { text: '月报归档', link: '/二次元月报/' },
    { text: '年报归档', link: '/二次元年报/' },
]
const dirSidebar = {
    '/二次元日报/': buildDirSidebar('二次元日报'),
    '/二次元周报/': buildDirSidebar('二次元周报'),
    '/二次元月报/': buildDirSidebar('二次元月报'),
    '/二次元年报/': buildDirSidebar('二次元年报'),
}

export default defineUserConfig({
  base,
  lang: 'zh-CN',
  head: [
    ['link', { rel: 'icon', href: '/favicon.ico' }],
  ],
  title: '卖萌社',
  description: '每日二次元资讯归档',
  bundler: viteBundler(),
  theme: themeDefault({
    // 页脚 Contributors 链接统一指向个人站点
    themePlugins: {
      git: {
        contributors: {
          transform: (contributors) =>
            contributors.map((contributor) => ({
              ...contributor,
              url: "https://www.maimengshe.com",
            })),
        },
      },
    },
    // 页面底部文案中文化
    docFooter: { prev: '上一页', next: '下一页' },
    lastUpdated: { text: '最后更新' },
    contributorsText: '贡献者',
    nav: [
      { text: '首页', link: '/' },
      { text: '日报归档', link: '/二次元日报/' },
      { text: '周报归档', link: '/二次元周报/' },
      { text: '月报归档', link: '/二次元月报/' },
      { text: '年报归档', link: '/二次元年报/' },
      { text: '播客', link: 'https://maimengshe.podcast.xyz' },
    ],
    sidebar: {
      '/': [
        { text: '首页', link: '/' },
        { text: '归档导航', collapsed: false, items: [...ARCHIVE_NAV] },
      ],
      ...dirSidebar,
    },
  }),
})
