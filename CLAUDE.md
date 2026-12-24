# 研究用サイト（Ippo Orii）

折井 一歩の個人研究サイト。Hugo で生成し、GitHub Pages（https://ippo0127.github.io/）で公開する。
英語版（`/`）と日本語版（`/ja/`）を同じリポジトリで管理している。

## どこを編集するか

| 更新内容 | 編集するファイル |
|---|---|
| 論文・Afterword（論文コメント） | `data/papers.yaml`（Afterword は各論文の `comment` / `comment_ja`。Research の論文一覧で「▸ Afterword」（日本語版は「▸ 後記」）を押すと開く。解説動画は `summary`。押すと動画・スライドのリンクが下に開く） |
| 講演 | `data/talks.yaml`（`selected:` = Selected talks / 主な講演、`other:` = Other talks / その他の口頭発表） |
| ポスター発表 | `data/posters.yaml` |
| 受賞 | `content/cv.en.md`, `content/cv.ja.md` の「Fellowships and Awards」/「フェローシップ・受賞」に1行で書き、`data/awards.yaml` にも足す（`data/awards.yaml` は一覧の控えで、サイトには自動で出ない。Research に一覧を出すときは `{{< awards >}}` を書く） |
| 開催地の日本語表記（Kyoto → 京都 など） | `data/places.yaml` |
| 自己紹介（About） | `content/_index.en.md`, `content/_index.ja.md` |
| 学位論文 | `data/theses.yaml` |
| Research ページの見出し | `content/research.en.md`, `content/research.ja.md` |
| 経歴（CV） | `content/cv.en.md`, `content/cv.ja.md` |
| スライドなどの PDF | `static/files/`（`static/files/a.pdf` → `/files/a.pdf` で公開される） |
| アニメーション付きスライドのページ | `static/slides/<YYYY-MM-会の短い名前>/`（`index.html`・`deck.pdf`・`deck.json`・動画。表示は共通の `static/slides/viewer.js` と同梱の PDF.js。講演の `animated:` に載せる。作り方は `~/Documents/論文/Möbius fusion algebra/slides/web_viewer/README.md`） |
| 論文の証明動画（HTML） | `static/movies/`（論文の `animations:` に載せる。元のファイルは `~/Documents/論文/<論文>/movies/site/`） |
| arXiv digest（平日に毎日、この Mac の定期実行が自動で追加） | `data/arxiv/<発表日>.json`（`scripts/arxiv_digest.py` が作る。選ぶ基準は `docs/automation/arxiv-digest.md`） |
| 研究会情報・セミナー講演（毎週、この Mac の定期実行が自動で更新） | `data/events.yaml`（書き方と基準は `docs/automation/events.md`） |
| 写真 | `static/images/profile.jpg` |
| メールアドレス・写真のパス | `hugo.toml` の `[params]` |
| 色・フォント・レイアウト | `assets/css/style.css`, `layouts/` |

- `data/*.yaml` の項目は英語版・日本語版の両方に自動で表示される。
- `content/` のページは言語ごとに別ファイルなので、**英語版と日本語版の両方を更新する**。訳文を作ったときはユーザーに確認してもらう。

## data/*.yaml の書き方

- ファイルに書いた順に表示される。新しい項目は先頭に足す。
- 日本語ページで表記を変えたい項目には `<キー>_ja` を足す（例: `event_ja: 信州大学物質基礎セミナー`）。なければ英語の表記が両方に出る。
- 日付は `YYYY-MM`（例: `2026-07`）。表示は英語版が "July 2026"、日本語版が「2026年7月」。
- arXiv 番号は必ず引用符で囲む（`arxiv: "2601.09067"`）。囲まないと数値として読まれ、ビルドがエラーで止まる。
- arXiv に出る前の論文は `arxiv` と `journal` を省略して載せる（"(in preparation)" / "(準備中)" と表示される）。番号が付いたら `arxiv` を足す。
- 資料のリンクは `slides` / `animated` / `draft` / `poster` / `video`（`animated` はスライドにアニメーションがある講演だけ。`slides` の PDF も必ず付ける）。日本語でした講演は `in_japanese: true`（英語ページにだけ "(Japanese)" と出る）。
- これからする講演は `upcoming: true` を付けて先に載せる（"(Upcoming)" / 「(予定)」と出る）。講演が終わったら `upcoming` を消し、スライドを足す。
- 使えるキーの一覧は各ファイルの先頭のコメントにある。

## 書式のルール（サイト全体で揃える）

- 講演・ポスターの1件は2行で，1行目が太字のタイトル，2行目が英語版は「会の名前, 場所, 年月 (資料)」、日本語版は「会の名前，場所，年月 (資料)」。受賞は1行目が賞の名前で，タイトルは2行目の年月の後ろに “…” で付く。学位論文は1行目が題名，2行目が「種類, 大学, 掲載先 (資料)」（`layouts/_shortcodes/theses.html`）。どれもテンプレート（`layouts/_partials/event-item.html`）が組み立てるので、data には各項目の中身だけを書く。
- 場所は国内なら都道府県名（`Kyoto`, `Miyagi`）、海外なら都市名（`Oxford`）だけ。オンラインは `Online`。日本語版では `data/places.yaml` の日本語名（京都，宮城，オンラインなど）で表示するので、新しい場所を使ったらそこにも足す（足し忘れるとビルド時に警告が出て、日本語版にも英語のまま表示される）。
- タイトルは sentence case（文頭と固有名詞だけ大文字）。論文タイトルは arXiv の表記どおりにする。
- 次元は `(2+1)D`。2人の名前が並ぶ用語は en dash でつなぐ（`Chern–Simons`, `Reshetikhin–Turaev`）。日本語の題の副題は `〜` で囲む。
- 論文の著者は `authors` に arXiv の並び順で全員（自分も）書く。著者は digest と同じく arXiv の著者検索（名前を `"..."` で囲んだ完全一致で、物理と数学の分野に絞る。`layouts/_partials/arxiv-author.html`。About の arXiv のリンクも同じ形）へのリンクになり、自分の名前（`hugo.toml` の `params.author`）は太字で出る。番号・`arXiv:` の表記・`Journal-ref:` などはテンプレートが付ける。掲載情報 `journal` は INSPIRE の書き方（`JHEP 08 (2026) 204`、`PTEP 2025, 123B02`）。
- 経歴（CV）は新しいものを上に書く。期間は英語版が `April 2024–March 2026`（en dash）、日本語版が `2024年4月〜2026年3月`。
- 日本語の文章は「，」「．」で区切る（論文コメントに合わせる）。ラベルの後ろは全角の「：」。
- 自己紹介は「**ラベル**: 内容」の形で1行ずつ書く（日本語版は「**ラベル**：内容」）。
- 資料の PDF は `static/files/` に `YYYY-MM-<会の短い名前>-slides.pdf`（原稿は `-draft.pdf`、ポスターは `-poster.pdf`）という名前で置き、data には `/files/<ファイル名>` と書く。Google Drive や研究会のサイトなど、外部の場所にだけ置くことはしない（スライド・原稿・ポスターはすべてここで管理する）。
- スライドの PDF は、`\uncover` や `\pause` で途中まで見せるページを除いた版を置く（各スライドの最後の状態だけ）。Beamer なら `\documentclass[handout]{beamer}` でコンパイルするか、`swift scripts/drop-overlay-pages.swift --write <出力フォルダ> <PDF>` で途中のページを取り除く。

## 数式

- LaTeX と同じく `$...$`（文中）と `$$...$$`（別行）で書くと、ビルド時に KaTeX で論文と同じ見た目に変換される。`content/*.md` の本文、`data/*.yaml` の `title`、Afterword（`comment` / `comment_ja`）で使える。
  - 例: `$H^3$`, `$\mathbb{Z}_2$`, `$8\times 10^{53}$`, `$S^1$`, `$\mathbb{RP}^2$`, `pin$^-$`
- `data/*.yaml` で数式を含むタイトルは `'...'`（シングルクォート）で囲む（`\` をそのまま書ける）。
- `\[...\]` や `\(...\)` は数式として扱わない（Afterword 中の `\[1805.02738\]` は角括弧を表示するための書き方）。
- `$` は数式以外に使わない。数式の書き間違い（未対応のコマンドや `$` の閉じ忘れ）があるとビルドがエラーで止まる。
- KaTeX の CSS とフォント（woff2）は `static/katex/` に同梱していて、数式のあるページだけ読み込む（`layouts/_partials/head.html`）。外部サービスには頼っていない。
- KaTeX のバージョン（今は 0.18.4）は Hugo 内蔵の KaTeX に揃える。Hugo を更新したら、Hugo の `internal/warpc/js/package.json` で KaTeX のバージョンを確認し、違っていれば `static/katex/` の CSS・フォントと `head.html` の `?v=` を同じバージョンに入れ替える。

## 確認と公開

1. `hugo --logLevel warn` で警告・エラーが出ないことを確認する。
2. `hugo server` → http://localhost:1313/（日本語版は /ja/）で、変更したページを英語・日本語の両方で見る。
3. `main` ブランチに push すると GitHub Actions（`.github/workflows/hugo.yml`）がビルドして公開する（1〜2分）。ユーザーに頼まれた変更は、確認を待たずに commit・push して公開まで済ませてよい（2026-10-15 にユーザーが了承）。AI が書いた訳文などは、公開後の報告で中身を示して確認してもらう。

- `static/googlecdaa93c59737885b.html` は Google Search Console の所有権確認用（2026-10-27 に大学の Google アカウントで登録。アドレスは `~/Documents/自分の情報/profile.md` にある。このリポジトリは公開なので、ここには書かない）。消すと確認が外れるので残す。卒業前に個人のアカウントもオーナーに加える必要がある。
- Hugo を更新したら、`.github/workflows/hugo.yml` の `HUGO_VERSION` を手元の `hugo version` に揃える。
- Claude デスクトップアプリのプレビュー（`.claude/launch.json` の `hugo`）が起動しないときは、macOS が hugo の「書類」フォルダへのアクセスを止めている。システム設定で hugo にアクセスを許可してもらうか、`hugo -d <一時フォルダ>` でビルドしたものを確認する。

## 構成

- サイトの柱は Research に加えて **Digest**（日本語版は「新着情報」）。メニューの Digest（`hugo.toml` で定義）を押すと **arXiv digest**（`/arxiv/`）が開き、ページ上部のタブで **研究会情報**（`/events/`）と切り替える（タブの順は front matter の `weight`）（2つのページの front matter の `tabs: digest` と `parent: digest`、表示は `layouts/page.html`）。arXiv のページは直近1週間（ふつうは平日5日分）を1日ずつ折りたたみで出す（最新の日だけ開く）。1本ずつの形は arXiv の新着一覧に寄せている（`layouts/_partials/arxiv-day.html`。Subjects の分野の正式名は `data/arxiv_categories.yaml`）。研究会情報のページは欄（研究会・長期プログラム・スクール・セミナー講演・セミナーシリーズ）ごとに折りたたみで、最初はすべて閉じている（`layouts/_shortcodes/events.html`、一覧の1行は `layouts/_partials/event-list.html`）。セミナー講演（日本の講演だけ）は日本語版にだけ出す。`/digest/` は `/arxiv/` に転送する。
- arXiv のタイトルの数式は `layouts/_partials/math-text-safe.html` で変換する（KaTeX が読めないときはビルドを止めずに元の文字列を出す）。研究会の日程の表示は `layouts/_partials/date-range.html`。

- Hugo v0.168。新しいテンプレート構成（`layouts/baseof.html`, `home.html`, `page.html`, `_partials/`, `_shortcodes/`）で、外部テーマは使っていない。
- Research ページのリストは shortcode（`{{< papers >}}`, `{{< theses >}}`, `{{< talks selected >}}`, `{{< posters >}}`, `{{< awards >}}`）が `data/` から作る。1件の表示形式は `layouts/_partials/event-item.html` と `layouts/_shortcodes/papers.html` で決まる。黒い帯は「論文」と「発表実績」の2つだけで，件数の少ない学位論文は「論文」の中のグレーの小見出しにしている（1件だけの黒い帯は浮いて見えるため）。受賞は1件だけなので CV に載せている（2026-12-24 に Research から移した）。ページ先頭の目次（Papers / Presentations。黒い帯と同じ2つだけ）は `content/research.*.md` の front matter の `jump:`（見出しの名前を変えたら `id` も直す。無い見出しを書くとビルド時に警告が出る）。
- ラベルの訳（Slides / スライド など）は `i18n/en.yaml`, `i18n/ja.yaml`。
- デザインは本人の Beamer スライドと LaTeX ポスターに合わせたモノクロ基調（`assets/css/style.css` の先頭に説明あり）。ページの見出しはスライドのフレームタイトル風のグレーの帯。本文の `##` 見出しごとに、`layouts/page.html` がポスターのブロックの黒い見出し帯を付ける（本文は枠で囲まず、帯と同じ幅いっぱいに置く。2026-12 に黒枠をやめた）。トップページは、ポスターの見出し部分のように名前と所属をヘッダーの太い罫線の間に置く（`layouts/_partials/header.html`）。その下の「Recent」（日本語版は「最近の研究」）は，`data/papers.yaml` の先頭の2本と `data/talks.yaml` の `selected` の先頭の1件を自動で出す（`layouts/_partials/recent.html`）。右には，その2本のうち `figure` のある最初の論文の図を，写真と同じ幅の枠で出す（帯の右端を Profile と揃えるため。スマホの幅では Profile と Recent の間に写真と図を横に並べる。新しい論文を足したら図も付ける。図の元の TikZ は `docs/figures/`）。
- 文字の大きさは画面の幅で3段階（スマホ 15px／タブレット 16px／PC 20px）。`assets/css/style.css` の先頭近くの `@media` で `html` の `font-size` を変えると全体が一緒に変わる。スマホでは余白（`--gutter`, `--pad`）も詰めている。
- フォントは arXiv の一覧と同じ Lucida Grande（Mac に入っている。無い環境では Helvetica / Arial）。日本語はゴシック体（ヒラギノ角ゴなど）。どれも端末にある書体で、外部のフォントサービスは使っていない。数式は KaTeX（Computer Modern）。以前は論文と同じ Latin Modern Roman（`static/fonts/` に同梱したまま）で、`assets/css/style.css` の `--font` / `--display` をコメントにある値に戻し、`body` の `font-size` を 1.125rem、スマホの `html` の `font-size` を 87.5%、`.katex` を 1em に戻せば元に戻る。
- Research の論文一覧は arXiv digest と同じ arXiv の新着一覧の形（`layouts/_shortcodes/papers.html`。番号は上から [1], [2], ...。先頭に arXiv の "Total of … entries" のように本数と内訳（published・preprint・in preparation。日本語版でも英語）を出す）。Animations・Journal-ref・Subjects（`categories`、digest と共通の `layouts/_partials/arxiv-subjects.html`）などの arXiv の欄は日本語版でも英語で出し、Afterword（日本語版は「後記」）と解説動画は枠のボタンで並べ、どちらも押すと下に灰色の箱が開く。Afterword は Markdown として描画する（`.RenderString`）。開閉は `assets/js/comments.js` で、Research ページにだけ読み込む。JavaScript が使えない環境では、Afterword は開いたまま表示される。特定の論文の Afterword を開いた状態で見せるリンクは `/research/#arxiv-<arXiv番号>`（日本語版は `/ja/research/#arxiv-<arXiv番号>`）。
- 数式の変換は、Markdown（Afterword を含む）が `layouts/_markup/render-passthrough.html`、`data/` のタイトルが `layouts/_partials/math-text.html`（どちらも Hugo の `transform.ToMath`）。
