// Add the title to hero.svg and write ../assets/hero.jpg.
// Needs Playwright with Chromium, and the Montserrat font installed.
// If Playwright lives in another project: PLAYWRIGHT_FROM=/path/to/project/ node render.mjs
import { createRequire } from 'module';
import { fileURLToPath } from 'url';
import fs from 'fs';

const here = f => fileURLToPath(new URL(f, import.meta.url));
const from = process.env.PLAYWRIGHT_FROM;
const { chromium } = createRequire(from ? from.replace(/\/?$/, '/') : import.meta.url)('playwright');

const css = `body{margin:0;background:#000}.f{position:relative;width:1920px;height:700px;overflow:hidden;font-family:Montserrat;color:#fff}
img{position:absolute;left:0;width:1920px}.t{position:absolute;left:110px;top:0;height:700px;display:flex;flex-direction:column;justify-content:center}
h1{margin:0;font-weight:300;font-size:92px;line-height:104px;letter-spacing:.1em;text-transform:uppercase}h1 b{font-weight:700}
i{display:block;width:110px;height:5px;background:linear-gradient(90deg,#ff4b48,#5cc4ff);margin:34px 0 30px}
p{margin:0;font-size:35px;line-height:50px;font-weight:500;color:#dcebff}`;
const svg = 'data:image/svg+xml;base64,' + fs.readFileSync(here('hero.svg')).toString('base64');

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1920, height: 700 } });
await page.setContent(`<style>${css}</style><div class=f><img style="top:0" src="${svg}"><div class=t><h1>Andrew<br><b>Dempsey</b></h1><i></i><p>Drop me anywhere. I'll get curious,<br>adapt fast, and figure it out.</p></div></div>`);
await page.waitForTimeout(700);
await page.screenshot({ path: process.argv[2] ?? here('../assets/hero.jpg'), type: 'jpeg', quality: 92 });
await browser.close();
