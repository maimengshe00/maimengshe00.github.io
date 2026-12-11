import { themeDefault } from '@vuepress/theme-default'
import { viteBundler } from '@vuepress/bundler-vite'
import { defineUserConfig } from 'vuepress'

// GitHub Pages serves the site at https://<user>.github.io/<repo>/.
// Set VUEPRESS_BASE=/<repo>/ in GitHub Actions; default to root for local dev.
const base = process.env.VUEPRESS_BASE || '/'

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
    nav: [
      { text: '首页', link: '/' },
      { text: '日报归档', link: '/二次元日报/' },
      { text: '周报归档', link: '/二次元周报/' },
      { text: '月报归档', link: '/二次元月报/' },
      { text: '播客', link: 'https://maimengshe.podcast.xyz' },
    ],
    sidebar: [
      { text: '首页', link: '/' },
      {
        text: '归档',
        items: [
          { text: '日报归档', link: '/二次元日报/' },
          { text: '周报归档', link: '/二次元周报/' },
          { text: '月报归档', link: '/二次元月报/' },
        ],
      },
    ],
  }),
})
