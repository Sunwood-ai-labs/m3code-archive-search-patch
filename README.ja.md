<div align="center">

<p><img src="assets/readme/header-ja.svg" width="100%" alt="M3 Code アーカイブ検索" /></p>

<h1>M3 Code アーカイブ検索パッチ</h1>

<p>アーカイブした会話を、いつもの検索欄から探せます。開いてもアーカイブは解除されません。</p>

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

## 🔎 何が変わる？

以前の会話で決めた設定を探すとき、タイトルを忘れていても、本文に書いた `cache_dir` などの語で検索できます。サイドバーとコマンドパレットでは、該当する会話に「アーカイブ済み」と表示します。検索欄を空にすると通常の一覧に戻ります。

**検索できる人の範囲に注意してください。** スレッド検索を使えるエージェントにも、アーカイブ済みのタイトルや本文の抜粋が返ります。削除した会話と削除済みプロジェクトは対象外です。既存の検索語の長さや結果件数の制限は変わりません。

| 利用環境 | 必要な差分 |
| --- | --- |
| サーバー、Web、スマホのブラウザ、デスクトップ | [archive-search.patch](patches/archive-search.patch) |
| ネイティブのiOS・Androidアプリを自分でビルドする場合 | 上記に加えて [native.patch](patches/native.patch) |

## 🧰 適用前の確認

[MiaAI-Lab/m3code のこのコミット](https://github.com/MiaAI-Lab/m3code/tree/b04a1049af3a1d33ac37f7da6d01d90894575278)専用の非公式ソースパッチです。Git と Python 3.10 以上を使います。ビルドには別途、上流の開発環境が必要です。以下は新しい作業フォルダで実行してください。

```sh
git clone https://github.com/Sunwood-ai-labs/m3code-archive-search-patch.git
git -c core.longpaths=true clone --no-checkout https://github.com/MiaAI-Lab/m3code.git m3code
git -C m3code config core.longpaths true
git -C m3code switch --detach b04a1049af3a1d33ac37f7da6d01d90894575278
cd m3code-archive-search-patch
python patch.py check ../m3code
```

正常なら `check OK (13 files, b04a1049)` と表示されます。ネイティブ版も含める場合は、確認・適用・取り消しのすべてのコマンド末尾に `--mobile` を付けます。対象は22ファイルです。

## 🛠️ 適用とビルド

```sh
python patch.py apply ../m3code
git -C ../m3code diff --stat
cd ../m3code
vp i
vp run build:desktop
vp run start:desktop
```

[上流の手順](https://github.com/MiaAI-Lab/m3code/blob/b04a1049af3a1d33ac37f7da6d01d90894575278/README.md)に沿って Vite+ とビルド環境を準備してください。対象版は Node.js 26.13.1 と pnpm 12.14.0 を指定しています。Webサーバーだけを使う場合は末尾の2行を `vp run --filter t3 build` と `vp run start` に置き換えます。

実行中の作業が終わってから旧アプリを終了し、パッチを当てたコピーを起動してください。別のインストール先やストア配布版は更新されません。ネイティブ版は [apps/mobile](https://github.com/MiaAI-Lab/m3code/tree/b04a1049af3a1d33ac37f7da6d01d90894575278/apps/mobile) も別途ビルドします。

## 🧪 動作確認

1. テスト用の会話を作り、タイトルを「旅行の準備」、本文を `archiveprobe731` にします。
2. アーカイブして通常一覧から消えたことを確認します。
3. 「旅行の準備」と `archiveprobe731` を別々に検索し、どちらでも同じ会話が見つかるか確認します。
4. 結果を開き、検索を消してもアーカイブ済みの一覧に残るか確認します。

タイトルだけ見つかるときは、サーバーも同じ版で再ビルドし、再起動したか確認してください。

## ↩️ 取り消し

パッチのフォルダで実行し、上と同じ手順で再ビルド・再起動します。

```sh
python patch.py revert ../m3code
```

ツールは対象ファイルの内容とステージ状態を確認します。差分が競合する場合は、変更を別途保存してからクリーンなコピーで試してください。ツールが会話のデータベースやGitのステージを書き換えることはありません。

## 🧩 テストとライセンス

```sh
python scripts/lint_readme_polish.py --repo .
python scripts/test_patch.py ../m3code
```

CIは対象コミットの一時コピーで両構成の適用・競合拒否・取り消しを確認します。アプリの起動や実機操作は含みません。

[MIT](LICENSE) · T3 Tools Inc. · MiaAI-Lab · Sunwood-ai-labs
