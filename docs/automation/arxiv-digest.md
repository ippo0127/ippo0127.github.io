# arXiv digest の毎日の更新（この Mac の定期実行が読む手順書）

このリポジトリは折井 一歩の研究サイト（Hugo、https://ippo0127.github.io/）。
平日の12時すぎ・15時すぎ・18時すぎの3回（arXiv の発表は10時ごろの予定だが，最近は遅れることが多いので12時から。後の回は，発表がさらに遅れた日や前の回が動かなかった日の取りこぼし用で，足すものがなければ何もしない）に，arXiv の新着からサイトの持ち主の専門に関係する論文を選んで `data/arxiv/<発表日>.json` に書き、公開する。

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

持ち主の専門は，TQFT・CFT・一般化対称性・時間反転対称性・低次元トポロジー。下の「中心」に当てはまる論文を選び，「周辺」のものは専門にはっきり近いときだけ入れる。

基準はやや厳しめにして，平均すると1日 10 本程度になるようにする。ただし**本数で決めない**。曜日（週末をはさむ日は多い）や偶然で該当が多い日は多く，少ない日は少なくてよい。本数を合わせるために足したり削ったりはしない。

中心（主題，または中心的な道具になっているもの）：

- 一般化対称性（higher-form，non-invertible，categorical，SymTFT，2-group，gauging，fusion category の作用）と anomaly（格子上の anomaly，anomaly inflow，η 不変量を含む）
- TQFT（Chern–Simons，Reshetikhin–Turaev，Turaev–Viro，Dijkgraaf–Witten，Crane–Yetter，高次圏からの構成，cobordism 仮説）
- 時間反転・鏡映対称性と向き付け不可能多様体（pin 構造，crosscap，unoriented TQFT・CFT，反ユニタリ対称性）
- トポロジカル相の理論（エニオン，トポロジカル秩序，SPT/SET，anyon condensation，gapped boundary，Levin–Wen・Walker–Wang，QCA，格子模型の圏論的対称性）
- 2 次元 CFT の構造（頂点作用素代数とテンソル圏，境界・欠陥・インターフェース，orbifold・gauging・fermionization，modular な性質，loop model など）
- 物理とつながる数学：モジュラーテンソル圏・fusion 圏・fusion 2-圏のうち対称性・TQFT・CFT と関わるもの（Lagrangian 代数，Drinfeld 中心，Witt 群，VOA との対応など），量子不変量と TQFT（体積予想，状態和）

周辺（専門にはっきり近いときだけ）：

- 物理との関わりが薄い低次元トポロジー（結び目ホモロジー，skein 加群，4 次元多様体）や，テンソル圏の純代数的な分類
- hep-th の数理物理（超対称局所化・指数，BPS・wall-crossing，可積分系，BV・ホモトピー代数，holomorphic/topological twist，ミラー対称性，行列模型，resurgence，作用素環的場の理論，散乱振幅の構造など）

入れないもの：宇宙論・重力波・ブラックホールの現象論・素粒子現象論（一般化対称性という言葉を使っていても主題が現象論のもの，composite Higgs など）・物性の材料計算・数値シミュレーション。
