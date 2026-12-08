# 研究会情報の毎週の更新（クラウドの定期実行が読む手順書）

このリポジトリは折井 一歩の研究サイト（Hugo、https://ippo0127.github.io/）。
週に1回、専門に関係する研究会・ワークショップ・スクール・セミナーシリーズを調べ、`data/events.yaml` を更新して公開する。

## 対象

TQFT，CFT，一般化対称性（higher-form，non-invertible，categorical，SymTFT），時間反転・鏡映対称性（向き付け不可能多様体，anomaly），トポロジカル相（エニオン，モジュラーテンソル圏），低次元トポロジー・量子トポロジーが主要なテーマの，

- 研究会・ワークショップ・学会（kind: conference / workshop）
- スクール・集中講義（kind: school）
- 部外者も参加できる定期的なセミナーシリーズ（kind: seminar。個々の講演ではなくシリーズ自体）

世界中が対象だが，日本の研究所（Kavli IPMU，京大基研・数理研，理研 iTHEMS，OIST，KEK など）の情報は特に拾う。
弦理論・数理物理の大きな定例の研究会やスクールは，上のテーマが扱われうるので入れる（例：Strings，Eurostrings，String-Math，ICMP，Iberian Strings，場の理論と弦理論（基研），CERN Winter School on Supergravity, Strings and Gauge Theory，ICTP Spring School on Superstring Theory）。弦理論でも，現象論・宇宙論・重力の観測が主題の研究会は入れない。

公式ページがまだなくても，日程と場所が信頼できる一覧（String Theory Wiki https://stringwiki.github.io/conferences/ など）で分かる大きな研究会は入れてよい。そのときは url にその一覧のページを書き，note の最後に "No official website yet; dates from the String Theory Wiki."，note_ja の最後に「公式ページはまだなく，日程は String Theory Wiki による．」と書く。公式ページが出たら url と note を差し替える。日程が一覧にも書かれていないもの（2026年12月8日時点の ICMP 2027，場の理論と弦理論 2027 など）は載せない。

## 手順

1. `data/events.yaml` を読み，今ある項目を把握する。
2. WebSearch で新しい情報を探す（例：「workshop generalized symmetries 2027」「TQFT school 2027」「categorical symmetries conference」「YITP workshop 2027」「Simons Center workshop 2027 symmetries」など。毎回少しずつ言い回しを変える）。
3. 候補ごとに **公式ページを WebFetch で開き**，タイトル・日程・場所をそこで確かめる。公式ページがない大きな研究会は，上の「信頼できる一覧」で日程を確かめる。どこにも日程が書かれていないものは載せない。日付を推測で書いてはいけない。
4. 既存の項目も，日程や締切が変わっていないか公式ページで確かめ，`checked` を今日の日付にする。中止になったものは消す。終わった研究会は表示から自動で消えるので，ファイルからは終了から 1 か月以上たったものだけ消す。
5. `hugo --logLevel warn --destination /tmp/site-check` でビルドが通ることを確かめる（hugo が無ければ省略してよい）。
6. `data/events.yaml` の変更だけを commit して `main` に push する。commit メッセージは `Update events (<追加数> added, <更新数> updated, <削除数> removed)`。変更がなければ何もしない。
   - push がぶつかったら `git pull --rebase` してからもう一度 push する。

## data/events.yaml の書き方

開始日の順に並べる（seminar は末尾にまとめる）。キー：

```yaml
- title: 公式のタイトル
  kind: conference | workshop | school | seminar
  start: 2027-03-02        # seminar では省略
  end: 2027-03-06          # 1日だけなら省略
  place: Kyoto, Japan      # "City, Country"，オンラインは Online，ハイブリッドは "Kyoto, Japan / Online"
  place_ja: 京都（日本）    # 日本語ページ用。"京都（日本）"，"オンライン"，"京都（日本）／オンライン" の形
  url: 公式ページ
  deadline: 2027-01-15     # 参加登録・応募の締切が公式ページにあるときだけ
  deadline_note: registration | application | abstract | support   # support = 旅費支援の申請
  note: One short English sentence about what the event covers.
  note_ja: 同じ内容の自然な日本語の一文（「，」「．」で区切る）．
  checked: 2026-12-08      # 公式ページで最後に確かめた日
```
