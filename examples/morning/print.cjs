const { chromium } = require('playwright-core')
const assert = require('node:assert/strict')
const {execFileSync} = require('node:child_process')
const url = require('node:url').pathToFileURL(require('node:path').resolve('index.html'))
;(async () => {
  const browser = await chromium.launch({executablePath: process.env.CHROME || '/usr/bin/google-chrome'})
  try {
    const page = await browser.newPage({viewport:{width:390,height:844}})
    page.setDefaultTimeout(5000)
    await page.goto(url.href+'#show-1-0')
    assert.match(await page.locator('.ticket').first().innerText(), /Sold out/)
    assert.equal(await page.locator('.save').count(),1)
    await page.click('[data-save="1-1"]')
    await page.keyboard.press('Escape')
    await page.reload()
    await page.click('#saved')
    function check(text) {
      for(const phrase of ['Borrowed Light','Sat 15 · 10:15 pm · The Annex',
          'Ends 11:22 pm · Fort Worth time','No ticket has been reserved.'])
        assert.ok(text.includes(phrase),phrase)
    }
    check(await page.innerText('body'))
    await page.pdf({path:'saturday.pdf'})
    const text=execFileSync('pdftotext',['saturday.pdf','-'],{encoding:'utf8'})
    check(text)
    console.log(browser.version(),text)
  } finally { await browser.close() }
})().catch(e=>{console.error(e);process.exitCode=1})
