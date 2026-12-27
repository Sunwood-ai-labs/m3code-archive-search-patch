<div align="center">

<p><img src="assets/readme/header.svg" width="100%" alt="M3 Code Archive Search" /></p>

<h1>M3 Code Archive Search Patch</h1>

<p>Find archived conversations in regular search and open them without restoring them.</p>

<p>
  <a href="https://github.com/Sunwood-ai-labs/m3code-archive-search-patch/actions/workflows/ci.yml"><img src="https://github.com/Sunwood-ai-labs/m3code-archive-search-patch/actions/workflows/ci.yml/badge.svg?branch=main" alt="CI" /></a>
  <a href="https://github.com/MiaAI-Lab/m3code/tree/b04a1049af3a1d33ac37f7da6d01d90894575278"><img src="https://img.shields.io/badge/M3_Code-b04a1049-6456b4" alt="M3 Code b04a1049" /></a>
  <a href="https://github.com/Sunwood-ai-labs/m3code-archive-search-patch/blob/main/LICENSE"><img src="https://img.shields.io/badge/License-MIT-24774d" alt="MIT License" /></a>
</p>

<p>
  <a href="README.md"><img src="https://img.shields.io/badge/English-39345e?style=for-the-badge" alt="English" /></a>
  <a href="README.ja.md"><img src="https://img.shields.io/badge/%E6%97%A5%E6%9C%AC%E8%AA%9E-6456b4?style=for-the-badge" alt="日本語" /></a>
</p>

</div>

## 🔎 What changes?

Forgot the title of the thread where you chose a setting? Search for a term such as `cache_dir` from the conversation. The sidebar and command palette label archived results. Clearing the query brings back the regular list.

**Consider who can search.** Agents with thread search access can also receive archived titles and message excerpts. Deleted threads and deleted projects stay excluded. Existing search token and result limits still apply.

| Surface | Required patch |
| --- | --- |
| Server, web, phone browsers and desktop | [archive-search.patch](patches/archive-search.patch) |
| Self-built native iOS and Android apps | Also apply [native.patch](patches/native.patch) |

## 🧰 Check compatibility

This unofficial source patch targets [one revision of MiaAI-Lab/m3code](https://github.com/MiaAI-Lab/m3code/tree/b04a1049af3a1d33ac37f7da6d01d90894575278). Use Git and Python 3.10 or newer. Building also requires the upstream development toolchain. Start in a fresh directory.

```sh
git clone https://github.com/Sunwood-ai-labs/m3code-archive-search-patch.git
git -c core.longpaths=true clone --no-checkout https://github.com/MiaAI-Lab/m3code.git m3code
git -C m3code config core.longpaths true
git -C m3code switch --detach b04a1049af3a1d33ac37f7da6d01d90894575278
cd m3code-archive-search-patch
python patch.py check ../m3code
```

Expect `check OK (13 files, b04a1049)`. For the native app as well, append `--mobile` to **each** check, apply and revert command. That variant covers 22 files.

## 🛠️ Apply and build

```sh
python patch.py apply ../m3code
git -C ../m3code diff --stat
cd ../m3code
vp i
vp run build:desktop
vp run start:desktop
```

Prepare Vite+ and the build tools in the [upstream instructions](https://github.com/MiaAI-Lab/m3code/blob/b04a1049af3a1d33ac37f7da6d01d90894575278/README.md). This revision specifies Node.js 26.13.1 and pnpm 12.14.0. For a web server only, replace the last two commands with `vp run --filter t3 build` and `vp run start`.

Finish active tasks and quit the old instance before starting the patched copy. Other installations and store apps remain unchanged. Native users must also build [apps/mobile](https://github.com/MiaAI-Lab/m3code/tree/b04a1049af3a1d33ac37f7da6d01d90894575278/apps/mobile) separately.

## 🧪 Verify in the app

1. Create a test conversation titled “Trip planning” with `archiveprobe731` in its body.
2. Archive it and confirm it leaves the regular list.
3. Search separately for “Trip planning” and `archiveprobe731`. Both should return the same conversation.
4. Open the result, clear search and confirm the conversation remains in the archive.

If only the title matches, check that the server was rebuilt and restarted from the same checkout.

## ↩️ Revert

Run from the patch directory, then rebuild and restart as above.

```sh
python patch.py revert ../m3code
```

The tool checks file contents and staged changes. On a mismatch, save your edits separately and use a clean copy. The tool leaves the conversation database and Git index untouched.

## 🧩 Tests and license

```sh
python scripts/lint_readme_polish.py --repo .
python scripts/test_patch.py ../m3code
```

CI checks both variants on temporary copies of the pinned commit, including conflicts and byte-for-byte restoration. It does not launch the app or test a physical device.

[MIT](LICENSE) · T3 Tools Inc. · MiaAI-Lab · Sunwood-ai-labs
