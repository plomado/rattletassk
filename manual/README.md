# Build the documentation

Use a separate Python environment. Run these commands from the repository root.

```sh
python3 -m venv /tmp/rt-manual
. /tmp/rt-manual/bin/activate
python3 -m pip install zensical==0.1.7 zensical-ui==0.0.46
python3 tools/manual.py /tmp/rt-site
```

Choose a new output path. The builder selects the introduction, README sections, session and review manuals, the next-shift example and the paired measurements. It verifies the rendered navigation and the local page and asset destinations. The generated site needs no remote scripts, fonts or analytics.

For a manual documentation release, review the output and copy only those generated files, including the empty `.nojekyll`, to the root of the dedicated `gh-pages` branch. Check the live manual, CSS and benchmark chart. This step is separate from a CLI release. No runtime installation is required for readers.

[Zensical getting started](https://zensical.org/docs/get-started/) · [GitHub Pages branch configuration](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)

## Test with a keyboard and a screen reader

In a temporary directory install the browser test dependencies with `npm install --ignore-scripts playwright-core axe-core@4.10.3 @guidepup/virtual-screen-reader@0.33.0 jsdom@24.1.3`. From that directory run the following with absolute paths to your checkout and generated site. Set CHROME to your Chrome executable if it is outside /usr/bin/google-chrome.

```sh
NODE_PATH="$PWD/node_modules" node "$checkout/tests/screen.cjs" "$site"
NODE_PATH="$PWD/node_modules" node "$checkout/tests/semantic.cjs" "$site"
```

Expect all 28 layouts to fit, no unnamed links, and both totals in the spoken table. Check screen.png and print.pdf in grayscale. Each value should identify its engine. Open a saved line bookmark and verify its ID still exists. Tab once from page load, press Enter and confirm focus reaches the main section. At 320 CSS pixels, tab to the benchmark table. Use the right arrow to reach the last column. Tab out and Shift+Tab back. Check that you see the focus outline. Read the second Sessions example and confirm it starts with the decoder. Return to Start here using only the keyboard.

The second test inspects the browser accessibility tree and runs axe on seven pages at two widths. Each row reports passed rule count, incomplete checks and violations. Investigate incomplete checks manually. Repeat with a daily screen reader user before claiming real-device support. The virtual reader only checks a simulated spoken transcript.
