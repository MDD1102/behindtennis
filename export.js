// 把网站上的每张卡片导出为发布尺寸：小红书 1242×1656（3:4）、海外 1080×1350（4:5）。
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const SIZES = { xhs: [414, 552, 3], '4x5': [432, 540, 2.5] };
(async () => {
  const browser = await chromium.launch();
  fs.mkdirSync(path.join(__dirname, 'out'), { recursive: true });
  for (const [name, [width, height, scale]] of Object.entries(SIZES)) {
    const page = await browser.newPage({ viewport: { width, height }, deviceScaleFactor: scale, colorScheme: 'light' });
    await page.goto('file://' + path.join(__dirname, 'docs/index.html'));
    const ids = await page.$$eval('article', a => a.map(x => x.id));
    for (const id of ids) {
      await page.evaluate(([id, width, height]) => {
        document.body.classList.add('export');
        document.querySelectorAll('article').forEach(a => a.style.display = a.id === id ? 'flex' : 'none');
        // 版面固定，超高时只压缩图表高度（viewBox 保持比例、居中）
        const a = document.getElementById(id), svg = a.querySelector('svg');
        Object.assign(a.style, { width: width + 'px', minHeight: '0' });
        svg.style.height = '';
        const over = a.getBoundingClientRect().height - height;
        if (over > 0) {
          const h = svg.getBoundingClientRect().height - over;
          if (h < 150) throw new Error('放不下: ' + id);
          svg.style.height = h + 'px';
        }
        a.style.minHeight = height + 'px';
      }, [id, width, height]);
      await page.screenshot({ path: path.join(__dirname, 'out', `${id}-${name}.png`) });
    }
    await page.close();
  }
  await browser.close();
})();
