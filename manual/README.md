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
