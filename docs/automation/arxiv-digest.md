# arXiv digest の毎日の更新（クラウドの定期実行が読む手順書）

このリポジトリは折井 一歩の研究サイト（Hugo、https://ippo0127.github.io/）。
平日に1回、arXiv の新着からサイトの持ち主の専門に関係する論文を選んで `data/arxiv/<発表日>.json` に書き、公開する。

## 手順

1. `python3 scripts/arxiv_digest.py fetch-week` を実行する。
   - arXiv の過去1週間の一覧（hep-th, math-ph, math.QA, math.GT, math.CT, math.AT, cond-mat.str-el）から、`data/arxiv/` にまだない発表日の新着と cross-list を集め、日ごとに表示する。定期実行が抜けた日もこれで埋まる。
   - 「every announcement day of the past week already has a digest」と出たら、もう済んでいるので何もせずに終える。
   - arXiv に接続できない（ネットワークのエラーなど）ときは、何も書かずに終える。推測で論文を書いてはいけない。
2. 発表日ごとに、一覧のタイトルとアブストラクトを読み、下の「選ぶ基準」に当てはまる論文の arXiv 番号を選ぶ。
3. 発表日ごとに `python3 scripts/arxiv_digest.py write --date <発表日> <番号> <番号> ...` を実行する。タイトルと著者は arXiv のデータがそのまま書かれるので、自分で書き換えない。該当がない日は番号なしで実行する。
4. `hugo --logLevel warn --destination /tmp/site-check` でビルドが通ることを確かめる（hugo が無ければ省略してよい）。
5. `data/arxiv/` の変更だけを commit して `main` に push する。commit メッセージは `arXiv digest for <発表日> (<本数> papers)`（複数の日を書いたときは `arXiv digest for <最初の日>–<最後の日>`）。push すると GitHub Actions がサイトを公開する。
   - push が他の変更とぶつかったら `git pull --rebase` してからもう一度 push する。
   - `data/arxiv/` 以外のファイルは変えない。

## 選ぶ基準

持ち主の専門は、TQFT・CFT・一般化対称性・時間反転対称性・低次元トポロジー。次のどれかが論文の主題、またはその中心的な道具になっているものを選ぶ。

- TQFT（Chern–Simons，Reshetikhin–Turaev，Turaev–Viro，Dijkgraaf–Witten，cobordism 仮説，TQFT の構成や不変量）
- CFT（特に 2 次元 CFT，頂点作用素代数，Verlinde 公式，境界・欠陥，modular bootstrap，minimal model，Liouville，KZ など。ブートストラップの数値計算や AdS/CFT が主題のものは，対称性やトポロジーとの関わりが薄ければ除く）
- 一般化対称性（higher-form，non-invertible，categorical，SymTFT，anomaly，gauging，fusion category の作用）
- 時間反転対称性・鏡映対称性・向き付け不可能多様体（pin 構造，crosscap，unoriented TQFT，反ユニタリ対称性）
- トポロジカル相（エニオン，モジュラーテンソル圏，トポロジカル秩序，SPT/SET，anyon condensation，Levin–Wen，トーリックコード，格子模型の圏論的対称性）
- 低次元トポロジー（3・4 次元多様体の不変量，結び目，量子トポロジー，写像類群）と，それに使われる量子代数・テンソル圏
- hep-th の中で数理物理的に興味深いもの（頂点作用素代数・カイラル代数，超対称局所化などの厳密な計算，BPS 状態・wall-crossing，代数的な構造をもつ可積分系，弦の場の理論・ホモトピー代数・BV 形式，holomorphic/topological twist，ミラー対称性・幾何学的エンジニアリング，行列模型・topological recursion，resurgence，代数的場の量子論・作用素環，場の量子論の数学的に厳密な扱い，散乱振幅の代数・幾何的構造 など）

迷うものは入れてよいが，宇宙論・重力波・ブラックホールの現象論・素粒子現象論・物性の材料計算・数値シミュレーションが主題のものは入れない。目安は 1 日 10〜30 本。
