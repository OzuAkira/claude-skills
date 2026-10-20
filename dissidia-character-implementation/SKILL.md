---
name: dissidia-character-implementation
description: Dissidia-oo-likeに新しいプレイヤーキャラ(味方)を1体追加するときの、要件確認→チケット分割→Blenderでのモデル・モーション・エフェクト素材作成→Unityへの組み込み→エフェクト実装→レビュー→クローズまでの通し手順と、サムライ(#198)・魔導士(#233)で実際に踏んだ落とし穴。「<キャラ名>の実装」「新キャラの3Dモデル/モーション/エフェクトを作って」「<キャラ>をUnityに組み込んで」「<キャラ>の技のエフェクトを付けて」など、プレイヤーキャラ1体分のアセット制作や組み込みに関わる作業では必ずこのスキルを使うこと。Blender操作そのものの規約は`blender-unity-asset`、チケット工程は`dissidia-ticket-workflow`を併用する。
---

# Dissidia-oo-like 新プレイヤーキャラの実装手順

プレイヤーキャラ1体を「Notionのキャラ情報」から「戦闘で入場・待機・技・被弾・戦闘不能・エフェクトが動く状態」まで持っていく通し手順。
実績はサムライ(親#198、2026-10-11〜14)と魔導士(親#233、2026-10-18)の2体。盗賊(親#249)は2026-10-19時点で進行中で、このスキルの手順の3例目にあたる。

役割分担:
- **このスキル**: 工程の順番、各工程で何を作るか、流用元のファイル、過去の落とし穴
- **`blender-unity-asset`**: Blender MCPの接続、モデリング・リグ・モーションの一般規約、FBX書き出しスクリプト`export_unity_fbx.py`
- **`dissidia-ticket-workflow`**: Unity側PBIのA/Bフロー(設計→実装→PR→レビュー→クローズ)
- **`git-worktree-parallel-sessions`** / **`spec-documents-design`**: worktreeの割り当て、設計書の書き方
- リポジトリの`CLAUDE.md`: コミット・PR・コンパイル確認・議事録のルール(このスキルと食い違ったら`CLAUDE.md`を優先する)

詳しい資料は`references/`に分けてある。
- `references/blender-scripts.md`: `C:/Users/ozu12/blender/Dissidia-like/scripts/`の各スクリプトの役割と使い方、ボーン対応表
- `references/unity-assets.md`: FBXの`.meta`(クリップ・イベント)、AnimatorController、プレハブ、エフェクトのアセット構成の実例
- `references/past-characters.md`: サムライ・魔導士・盗賊のチケット番号・PR・成果物の対応表

## 全体の流れ

```mermaid
flowchart TD
    P1[1. 要件確認<br/>キャラDB と ユーザーへの質問] --> P2[2. チケット作成<br/>親と工程ごとの子]
    P2 --> P3[3. Blender モデル]
    P3 --> P3R{ユーザーレビュー<br/>静止画}
    P3R -->|直す| P3
    P3R -->|OK| P4[4. モーション]
    P4 --> P4R{ユーザーレビュー<br/>動画}
    P4R -->|直す| P4
    P4R -->|OK| P5[5. エフェクト素材<br/>プロトタイプ動画]
    P4R -->|OK| P6[6. Unity 組み込み<br/>Bフロー]
    P5 --> P7[7. エフェクト実装<br/>新しい仕組みが要るならAフロー]
    P6 --> P7
    P7 --> P8[8. 実機検証]
    P8 --> P9[9. クローズ]
```

魔導士では「6. 組み込み」と「5. エフェクト素材」を並行して進め、組み込みのPRを先にマージした。エフェクトの実装(7)は組み込み済みのプレハブ・FBXに手を足す形になる。

## 1. 要件確認

1. Notionの「キャラクター」DB(`collection://1ff5414b-c8b7-807c-911c-000b28dea2a0`)で対象キャラのページを`notion-fetch`する。プロパティは`性別`・`コンセプト`(例: 盗賊=`dffoo-バルフレア`)・`アビリティ`・`バフ`・`デバフ`・`特殊パラメータ`と、本文の一言の説明。アビリティは関連先のページまで開いて、単体/全体・物理/魔法・属性・近接/遠距離を確認する。
2. ゲーム内のデータを確認する。プレイヤーキャラは`Assets/Project/Addressable/CharacterData/Player/PlayerData*.asset`(サムライ=`PlayerData`、魔術師=`PlayerData 1`、盗賊=`PlayerData 2`、騎士=`3`、白魔導士=`4`、ボルテージャー=`5`)、技は`Assets/Project/Addressable/BattleData/Abilities/Players/<キャラ>/`。技の`AttackCount`(OnHitの数になる)・`Target`(0=単体、1=全体)・`MotionStateName`(未設定なら`Test_Ability`)を控える。
   - **`*.asset`はGit LFS管理**(`.gitattributes`)。`git show origin/develop:<path>`ではLFSのポインタしか出ないので、作業ツリーのファイルを読む。
3. DBに無い見た目の情報は、作り始める前にユーザーに聞く。盗賊(#247)で聞いた項目: **武器(種類・数・持つ手)、髪(色・長さ・形)、目の色、体格**。服装は参考画像をもらった(盗賊は「参考画像の真ん中」)。属性があれば武器や小物の差し色に入れる(盗賊は水属性なので銃に青い石)。
4. 技の動きの方向性も早めに確かめる。特に**敵に近づくか(近接)、その場から撃つか(遠距離)**で、Unity側に新しい仕組みが要るかが変わる(サムライは近接で移動の仕組み#208、魔導士は遠距離で「敵の位置に出すエフェクト」#236が必要になった)。
5. 技の付随効果(トラップ・バフの奪取など)の処理がまだゲームに無い場合は、仕様をユーザーに確認し、エフェクトのPBIに含めるか別PBIにするかを決めてもらう(魔導士はトラップ攻撃をエフェクトのPBI #236に含めた。ユーザー判断)。

## 2. チケット作成

`CLAUDE.md`の「Notion チケット管理」と`dissidia-ticket-workflow`に従う。キャラ1体ぶんの典型構成(魔導士#233):

| チケット | 分類 | フロー | git | 中身 |
|---|---|---|---|---|
| `<キャラ>(<英名>)の実装` | 親チケット | — | なし | 子チケットの一覧とPR番号だけを書く |
| `<キャラ>の3Dモデル・モーション・エフェクト素材作成` | 3Dモデリング・モーション作成 | — | なし | Blender作業。進捗チェックリストとレビューページのURLを書く |
| `<キャラ>のモデル・モーション組み込み` | PBI | B | `ticket/<実装ID>` | FBX・Controller・プレハブ・PlayerData・MotionStateName |
| `<キャラ>のエフェクト(と付随処理)` | PBI | 新しい仕組みが要ればA、素材の追加だけならB | 同上 | エフェクトのアセットとAnimationEvent、必要ならC#の仕組み |
| 被弾・戦闘不能の再生 | PBI | A | 同上 | **魔導士の#237で全キャラ共通の仕組みとして実装済み**。次からはモーションを作ってプレハブに付けるだけ |

- 親チケットは「親チケットテンプレート」を明示的に選ぶ(デフォルトはPBIテンプレート。`NOTION_REFERENCE.md`)。
- Blender作業のチケットは分類`3Dモデリング・モーション作成`のテンプレート(本文は「完了の定義」「進捗を書く」)から作る。盗賊のチケット(#247・#250)には`タグ=人間用`が付いている。このテンプレートには「AIとの対話議事録」子ページが無い(#250で確認)。テンプレートの所在・タグの意味は`NOTION_REFERENCE.md`に未記載(未確認)。
- Blender作業は**モデルとモーションを1チケットにまとめる**(魔導士#234の形。2026-10-19ユーザー指示)。盗賊はモデル(#247)とモーション(#250)を分けてしまったが、これは標準にしない。
- Blender作業はgitブランチもPRも無い(.blendはリポジトリ外)。進捗はチケット本文のチェックリストに書き、レビュー用のArtifactのURLもそこへ貼る。
- 組み込みのPBIの子に「実装」→(マージ後)「設計」の順で子チケットを作る(Bフロー)。エフェクトでAフローなら「設計」→「実装」。
- 既定キャラ・既存キャラ側にもモーションの追加が要るとき(#239)は、分類`3Dモデリング・モーション作成`で別チケットにし、`関連チケット`で結ぶ。

## 3. Blenderでのモデル作成

前提とMCPの使い方は`blender-unity-asset`の「作業開始時のチェック」に従う。作業ファイルは`C:/Users/ozu12/blender/Dissidia-like/<英名>.blend`。

### 土台にするリグ

**`mage.blend`のリグを土台にする**(盗賊#247で採用)。`character.blend`のリグと同じ27本(`Bone`・`Bone.001`…の連番)だが、`mage.blend`では整備が済んでいる。

| | character.blend | mage.blend(推奨の土台) |
|---|---|---|
| アーマチュア名 | `Armature` | `Rig` |
| 原点 | 足元より上(location z=1.6) | 足元(z=0) |
| 姿勢 | — | Tポーズ |

- 正面は-Y。ボーンの親子は**平坦**(腰・胸・頭・鎖骨・上腕・腿がすべてルート`Bone.001`の直下)で、胸を回しても頭や腕が付いてこない。ポーズは`character_damage_down.py`の`PARENT`(論理階層)でFKを解いて`pose_bone.matrix`へ代入する方式で付ける(→ 4章)。
- 武器は**手のボーンの子に専用ボーンを1本足す**: 魔導士`Staff`(親`Bone.008.L`=左手)、盗賊`Gun`(親`Bone.008.R`=右手、握りから銃口=-Y)。サムライは`character.blend`由来で`Katana`(親`Saya`)・`Saya`(親`Bone`=腰)・`KatanaGrip`(親`Bone.008.R`)の3本で、抜刀/納刀をCopy Transformsで切り替える(`katana_build.py`)。持ち替えが無い武器なら1本で足りる。
- 既存27本の名前と親子は変えない(Unity側のボーンのパスとモーションの流用が壊れる)。#239でユーザーから「ルートボーンを消してもいい」と言われたが、全モーションとUnityのパスに響くので残した。

### 組み方

- **生成スクリプトで組む**のが実績のある方法。`scripts/thief_build.py`(最新・推奨の雛形)をコピーして作る。中身: `mage.blend`を開いて メッシュ・アクション・NLA・`Staff`を消す → 武器ボーンを足す → `Builder`クラス(bmeshで`box`/`tube`/`ellipsoid`/`strap`)で部品を組む → 別名で保存(`mage.blend`自体は保存しない)。
  - 実行: `"C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b C:/Users/ozu12/blender/Dissidia-like/mage.blend --python scripts/<英名>_build.py -- C:/Users/ozu12/blender/Dissidia-like/<英名>.blend`
- 見た目の規約: ローポリ・フラットシェーディング(`use_smooth = False`)。**各部品は頂点グループで1本のボーンに100%で付ける**(リジッド。`Builder._tag`)。マテリアルはBlender側で色分けのみ(Principled BSDFのBase Color)。
- メッシュは`Body`(頭・髪・服・手足)、`Gear`(ベルト・ポーチなど)、武器(`Gun`など)のように数個に分ける。魔導士は`Body`1つ(4,852三角形)、盗賊は`Body`1,368+`Gear`1,224+`Gun`380、サムライは5部品で約1,600。`blender-unity-asset`の目安は5k三角形以下。
- 寸法: 身長は約9〜9.3(サムライ約9、魔導士約9.3。リグの寸法に従う。`blender-unity-asset`の「1.6〜2.0m」は既存キャラの実寸と合っていない)。

### レビュー

- 正面・横・背面・斜めの静止画を描き出し、HTMLのレビューページ(claude.aiのArtifact)にまとめてユーザーに見せる(盗賊: `https://claude.ai/artifact/FjeWHH7iw5Zj2iVZdSuuqt`)。静止画用の専用スクリプトは`scripts/`に無く、都度書いた(未確認。盗賊はスクラッチで作ったとみられる)。
- 直しの指摘は生成スクリプトのパラメータで直して全体を作り直す。手作業のGUI編集を混ぜると再生成できなくなる。
- OKが出たらチケットのチェックリストを埋め、Blender作業チケットを(モデルだけのチケットなら)完了にする。

## 4. モーション

### 作るアクション

| アクション名(=Unityのステート名) | 長さ(60fps) | 内容 |
|---|---|---|
| `Neutral` | 0〜60、ループ | 構え。最初と最後を同じポーズに |
| `JumpIn` | 0〜60 | 入場。**跳び上がりは`Rig`オブジェクトのz**にキーを打つ(魔導士・盗賊の方式。盗賊は`(0,0)(8,0)(28,2.7)(44,0)(60,0)`) |
| 技ごとに1つ | 技による(魔導士183/160/297f) | 名前はPascalCaseの英名で、そのまま`MotionStateName`になる |
| `Damaged` | 0〜30 | 被弾。0fと30fは`Neutral`と同じ姿勢 |
| `Down` | 0〜90 | 戦闘不能。60f以降は仰向けで背中を地面に着ける |

- 1アクション=1クリップ。試作のアクションは消し、残すものは`use_fake_user = True`。
- 技のモーションでは**Rigオブジェクトもルートボーン(`Bone.001`)も水平移動させない**(上下の沈み込みとその場の回転のみ)。敵への移動はUnity側(`OnApproachTarget`、D-147)でやる(`shippu.py`ほか冒頭のdocstring)。
- 攻撃の後に1秒(60f)の間を入れ、`OnMotionEnd`はその末尾に置く(D-156。サムライは#230で後から60f延ばしてやり直した)。最初から間を含めて作る。
- 攻撃回数が加護などで変わる技は、同じテイクから別クリップ・別ステートとして切り出す(D-142。サムライの`Hyoizan_Wind`/`Hyoizan_Water`)。

### 作り方

- ポーズはスクリプトで作る。新キャラは`scripts/knight_pose.py`+`knight_motions.py`の組(体幹はFK、武器を持つ腕は武器の位置から2ボーンIKで逆算し、キーの間はポーズの値で補間してIKを解き直す)を雛形にするのが最新(騎士#259。`thief_pose.py`の改良版で、腕の逆回り・肘の回り込み・前腕のねじれの不具合を直してある。`references/blender-scripts.md`)。サムライは「パラメータにキー→毎フレームIKで解いてFKへ焼き込む」方式(`hasso.py`・`shippu.py`・`suijin.py`・`hyoizan.py`)。
- `Damaged`・`Down`は**ポーズ定義を流用する**: `character_motions.py`(定義)+`character_damage_down.py`(FKヘルパー)+`lying_ground.py`(仰向けの接地)。キャラごとの差し替えだけを書いた薄いスクリプトを作る(`mage_damage_down.py`・`samurai_damage_down.py`が実例)。差し替えるもの:
  - `RIG_NAME`(`Rig`)
  - 腕の土台を、そのキャラの`Neutral`の0fの構えにする(つなぎ目で腕が跳ばない)
  - 武器ボーンは持ったまま、**全キーで基準姿勢を打つ**(打たないと直前のアクションの値が残る)
  - 接地を測るメッシュから武器を除く(杖の先が最下点になって高さを取り違えた)
  - `lying_ground.install(g, DOWN, body, arm_x)`の`arm_x`(仰向けで手が地面にちょうど着く上腕の角度。既定キャラ26、サムライ38)をキャラごとに測る
- 長いローブなど裾がルートに付いているキャラは、仰向けでルートごと全身を倒す(魔導士。`mage_damage_down.py`の後半)。

### NLAとファイルの保存

- 生成・レビュー用スクリプトは冒頭で全NLAトラックをミュートしてから作業する。**保存する前にミュートを戻す**: `Neutral`・`JumpIn`は有効、それ以外はミュート(`character_damage_down_v2.py`末尾・`thief_motions.py`末尾)。
- アクションを作り直すと、同名のNLAストリップの中身が空になる。作り直した後に`strip.action`を差し直す(`character_damage_down_v2.py`)。
- 大きく作り変える前は`.blend`のコピーを残す(例: `mage_before_damage.blend`、`samurai_before_239.blend`)。
- ヘッドレスで`.blend`を書き換えるときは、同じファイルをGUIのBlenderで開いていないか確認する(`blender-unity-asset`のハマりどころ)。

### レビュー

- `scripts/damage_review_render.py`(汎用版。`Rig`/`Armature`を自動判定)で、モーションごとに正面・真横の2方向のmp4(30fps。60fpsを1フレームおきに描いて同じ速さにする)と要所のコマの静止画を書き出す。`.blend`は保存しない。
  - `blender -b <英名>.blend --python scripts/damage_review_render.py -- <出力フォルダ> [モーション名...]`
- 動画をArtifactのレビューページに載せてユーザーに見せる(魔導士: `https://claude.ai/artifact/8vNuWfaUWBHavgj8DM9irB`)。**最初から正面と真横の両方を出す**(#239で「真横からも見たい」と言われて追加した)。
- `Down`は仰向けの後に**背中が地面から浮いていないか**を真横で必ず見る。#239で既定キャラが約0.85、サムライが約0.28浮いていた(脚が下向きのままで踵が最下点になっていた)。`lying_ground.py`で60f以降は脚を伸ばし、腰・胸・頭のボーンの頂点だけで接地させて直した。地面の高さは**`Neutral`の0fの最下点**で測る(最初のキーで測ると直前のポーズを拾った)。

## 5. エフェクト素材(Blender)

- キャラごとに`C:/Users/ozu12/blender/Dissidia-like/effects/<英名>/`を作り、`effects_<英名>.blend`・`textures/`・`export/`・`preview/`・`README.md`を置く(魔導士の構成。サムライだけは`effects/`直下)。
- 生成スクリプト`scripts/fx_<英名>_build.py`を`fx_mage_build.py`から作る。物理演算は使わず、形とテクスチャで見せる。
  - テクスチャは**白**で作り、色はUnityで付ける。連番は`*_Sheet4x4.png`(16コマ)。メッシュの端のフェードは**頂点カラーのアルファ**に入れる。
  - 寸法はキャラの身長と、味方(z=5)から敵(z=50)までの距離約45に合わせる。稲妻のように伸ばす素材は長さ45で作り、Unity側でZスケールで合わせる。
  - 全体攻撃で敵の列に出すものは、幅固定の1枚ではなく部品(幅10)にする(D-162。最初に幅70の1枚で作り、レビューで部品化した)。
  - **`fx_mage_build.py`は冒頭で`read_factory_settings`を呼ぶので、必ずヘッドレス(`blender -b --factory-startup --python ...`)で実行する。** 起動中のBlenderで実行するとアドオンも初期化され、MCPサーバーが止まる(`effects/mage/README.md`)。
- `README.md`に、ファイルごとの「内容・原点・向き」の表と、**技ごとの「フレーム・出すもの・付け先」の表**を書く。付け先が「敵の位置」になるものは太字にし、Unity側に仕組みが要るかをここで判断する(魔導士はこの表で#236のAフローが決まった)。
- 確認: `fx_mage_assets_render.py`(素材1つずつの静止画。身長の板を横に置く)、`fx_mage_preview.py`(技ごとの組み合わせの静止画)、`fx_mage_video.py`(モーションにエフェクトを載せたプロトタイプ動画。**Unityでの組み方の見本を兼ねる**)。動画をレビューページに追加してユーザーに見せる。
  - プロトタイプでは敵を箱で代用する。Blenderのxは Unityのxと向きが逆(Unityの敵スロットx=30はBlenderのx=-30)。

## 6. Unityへの組み込み(Bフロー、コード変更なし)

`dissidia-ticket-workflow`のBフローで進める。worktreeを割り当て、`ticket/<実装ID>`で作業する。実績: サムライ#202(PR #193)、魔導士#238(PR #202)。どちらもC#の変更は無い(B2.5のテストも対象外)。
手で全部作らず、**一回限りのEditorスクリプトをUnityのバッチモード(`-executeMethod`)で動かして生成し、スクリプトはコミットしない**(#202・#225・#246)。

1. **FBXの書き出し**: `blender-unity-asset`の`export_unity_fbx.py`で、割り当てたworktreeの`Assets/Project/3dModel/origin/<英名>.fbx`へ書き出す(`dry_run`で`clips`と`triangles`を確認してから)。
2. **インポート設定**(`<英名>.fbx.meta`): Generic(`animationType: 2`)、`bakeAxisConversion: 0`。`clipAnimations`に全アクションを切り出し、`Neutral`だけ`loopTime: 1`。
3. **AnimationEvent**(同じ`.meta`の`events`):
   - 技のクリップに`OnHit`を**`AttackCount`と同じ数だけ**置き、末尾に`OnMotionEnd`を1つ。多段ヒットは当たる瞬間から数フレーム間隔で並べる(魔導士ThunderClaymore 112f・118f、Meteor 240/248/256f)。
   - `OnMotionEnd`は実績上どのクリップも**最終フレームの1つ手前**に置いてある(Earthquake 160fのクリップで159f=0.99375、ShippuGiri 240fで239f)。ちょうど1.0に置いた例は無い(1.0で発火しない問題があったかは未確認)。
   - 近接で敵の前へ移動する技は`OnApproachTarget`(float引数=移動秒数。D-147)。
   - `time`は**クリップ長に対する0〜1の割合**(フレーム番号ではない。112f/183f=0.612)。
   - `Neutral`・`JumpIn`・`Damaged`・`Down`にはイベントを置かない。
4. **AnimatorController**: `Assets/Project/Animation/<英名>/<英名>.controller`。既定ステートは`JumpIn`。`JumpIn`・各技・`Damaged`から`Neutral`へ、`exitTime 1`・`duration 0`・`hasExitTime`の遷移。`Down`は遷移なし(倒れたまま)。
5. **プレハブ**: `Assets/Project/3dModel/Players/<英名>.prefab`。ルート(空)→子`model`(FBXのインスタンス、名前を`model`に変える)。`model`にAnimator(上のController)と`EntryMotion_ChildView`・`AbilityMotion_ChildView`・`AbilityEffect_ChildView`・`HitReaction_ChildView`を付ける。
   - **`model`のローカルY = -5.38**(原点が足元のモデルの場合)。スロット(ルート)は足元より約5.38上にあり、床の上面がy=-5.38(D-157・D-163)。魔導士は-5.38。サムライは-5.32のまま(#230で合わせた値)。
6. **データの設定**: `PlayerData*.asset`の`ModelPrefab`にプレハブ、各技の`MotionStateName`にステート名(`Test_Ability`から変える)。
7. **確認**: `CLAUDE.md`の手順でコンパイルエラーが無いことを確かめ、バッチモードで静止画を描き出して立つ高さ・向き・技のポーズを見る(#238)。その後ユーザーに割り当てたworktreeのEditorで実機確認を頼む。
8. PRを出し、マージ後に設計チケットを作って組み込み内容をSpec-Documentsへ書き起こす(魔導士は#244、Spec-Documents PR #55)。

各ファイルの中身の実例は`references/unity-assets.md`。

## 7. エフェクトの実装

### 仕組みはもうある

技のエフェクトは`Assets/Project/Scripts/Battle/Views/AbilityEffect_ChildView.cs`が、クリップ上のAnimationEventで生成し、`OnMotionEnd`でまとめて破棄する(D-150)。

| イベント | 置き場所 | 引数 | 用途 |
|---|---|---|---|
| `OnPlayEffect` | 使い手の子(付け先) | Object=プレハブ、String=`model`からの相対パス(空なら`model`) | 武器にまとう・手元・足元の魔法陣 |
| `OnPlayEffectAtTargets` | 対象ごとに、地面の高さ・使い手から対象への向き | Object=プレハブ | 対象の足元に出す・上から落とす |
| `OnPlayEffectToTargets` | 付け先から対象へ、距離に合わせて+Zに伸ばす | Object=プレハブ(`EffectReach`必須)、String=付け先のパス | 稲妻・地割れ |
| `OnPlayEffectAcrossTargets` | 対象の列の後ろに部品を並べる | Object=部品のプレハブ(`EffectRow`必須) | 全体攻撃の列 |

- 付け先は**名前ではなく相対パス**で書く(例: `Rig/Bone.001/Bone.005.L/Bone.006.L/Bone.008.L/Staff/Orb`)。FBXの中で武器のボーンとメッシュが同名になるため(#225でサムライの`Katana`が取り違えられ、パス方式に変えた)。
- 武器の先など、ボーンの途中にエフェクトを出すときは、プレハブ内でボーンの子に空のGameObjectを足して付け先にする(魔導士の`Orb`。宝玉の位置と杖を突いた所はバッチモードで測った)。
- 敵の位置に出すものは`FieldCharacter_ParentView._effectGroundHeight`(既定-5.38)の高さに置かれる(D-163)。
- 加護の状態で常時出すオーラは`BuffAura_ChildView`(D-151・D-152。サムライのみ)。
- トラップの演出は`TrapEffect_View`(D-159)。
- 上の4種類で足りない出し方(敵のボーンに付いていく、技の後も残るなど)が要るときだけ、Aフローで仕組みを足す(D-150・D-161の「覆すなら」)。足りるなら素材の追加だけなのでBフローでよい(未確認。盗賊で初めて該当する見込み)。

### アセットの作り方(魔導士#246の方式)

- 置き場所: `Assets/Project/Effects/<英名>/{Meshes,Textures,Materials,Prefabs,Animations}`。
- メッシュ: Blenderの`export/FX_*.fbx`をそのまま取り込む(`bakeAxisConversion: 1`、`materialImportMode: 0`、`importAnimation: 0`)。
- マテリアル: Legacyのパーティクルシェーダー(ビルトインの`fileID: 200`。岩だけ`203`)。テクスチャは`_MainTex`、色は`_TintColor`。
- プレハブ: ルート(空)に**レガシーの`Animation`コンポーネント**(`playAutomatically`)を付け、子にMeshRenderer。アニメーションクリップ(`m_Legacy: 1`、60fps)で`material._TintColor.*`(出し入れ)と`material._MainTex_ST.*`(テクスチャの流れ)とTransformを動かす。タイミングはBlenderのプロトタイプ動画(`fx_mage_video.py`)に合わせる。
- **FX_*.fbxのメッシュはUnity上で-Zを向いて入る。プレハブの子をY軸180°回して合わせる**(#246でバッチモードの静止画を見て気づいた)。
- 伸ばす・並べるプレハブには`EffectReach`(`_length`=素材の長さ、`_dropToGround`)・`EffectRow`を付ける。
- サムライ(#225)はParticleSystem(Render Mode=Mesh、Texture Sheet Animation)で作った。魔導士はメッシュ+レガシーAnimationに変えた(#246「設計との差分」)。どちらにするかは**技の動き方で選ぶ**(2026-10-19ユーザー指示。強いこだわりは無い):
  - サムライのように**自分が動いて斬りかかる技**(エフェクトが体や武器に付いて一緒に動く)→ ParticleSystem
  - 魔導士のように**自分は動かず離れた所へ攻撃する技**(敵の位置に出す・敵の列に並べる)→ メッシュ+レガシーAnimation
- 命名: `FX_<技の頭文字>_<中身>`(魔導士: `FX_MC_*`=サンダークレイモア、`FX_ME_*`=アースクエイク、`FX_MM_*`=メテオ、`FX_Trap_*`)。マテリアルは`M_FX_<キャラ>_<中身>`。
- イベントの追加は`<英名>.fbx.meta`の各クリップの`events`へ(実例は`references/unity-assets.md`)。

### 地面とシーン

- `battle-1`の床(Cube)の上面はy=-5.38にしてある(#246で-12.16から上げた)。新キャラの足元が床から浮く・沈むときは、床ではなくプレハブの`model`のYで直す(D-157)。

## 8. レビューと検証

- Blender段階: 3章・4章・5章のとおり、ArtifactのレビューページでユーザーのOKをもらってから次へ進む。動画は正面と真横の両方。
- Unity段階:
  - コンパイル確認は`CLAUDE.md`のEditor.logの手順。
  - バッチモードの静止画で、立つ高さ(足裏が床の上面)・正面の向き・技のポーズ・エフェクトの位置と向きを先に自分で見る。
  - ユーザーに実機確認を頼むときは、worktree名と、確認してほしい場面(入場、待機、各技、被弾、戦闘不能、全体攻撃で敵が1体と複数体のとき)を書く。
  - EditModeテストは、developにも既に失敗しているものがある(14件。#245の作業中に同じテストをdevelopで流して、既存の失敗であることを確認済み)。新しく増えた失敗が無いかだけを見る。
- 自動レビューはPRコメントに`@review`で起動する。指摘への対応は1指摘1コミット・スレッドへの返信(`CLAUDE.md`)。

## 9. クローズ

- 各PRのマージ後は`CLAUDE.md`の手順(fetch・develop・ブランチ削除・Notionの完了・PRリンク・議事録)と、`dissidia-ticket-workflow`のA13〜A16/B10〜B16(worktreeの返却、設計の書き起こし、変更履歴DB)を行う。
- Blender作業チケットの本文の進捗に、書き出したFBXのPR番号と、レビューページのURLを残す(#234の書き方)。
- 親チケットの本文の「子チケット」に、子ごとのPR番号を並べてから完了にする(#233の書き方)。
- 次のキャラで使える汎用スクリプトを作ったら`scripts/`に置き、このスキルの`references/blender-scripts.md`に1行足す。

## よくある落とし穴(まとめ)

| 症状 | 原因 | 直し方 | 出典 |
|---|---|---|---|
| Unityでモデルの原点が腰の高さになり、足元に出すエフェクトが腰から出る | `Rig`オブジェクトが足裏より上にあった | 原点を足元へ(`blender-unity-asset`の手順)。最初から`mage.blend`のリグを使う | #223/#230 |
| 原点を下げたら右手と武器が数ユニットずれた | 接続ボーンに移動を`+=`で二重にかけた | 元の値を覚えて絶対値で代入 | #230 |
| `Down`で仰向けの背中が浮く | 脚が下向きのままで踵が最下点 | `lying_ground.py` | #239 |
| `Down`の接地の高さがずれる | 最初のキーで測って直前のポーズを拾った | `Neutral`の0fで測る | #239 |
| 被弾・戦闘不能で武器が手から離れる/前のアクションの値が残る | 武器ボーンにキーを打っていない | 全キーで基準姿勢を打つ | `mage_damage_down.py` |
| 杖の先で地面の高さを取り違える | 接地の計測に武器を含めた | 武器を除いたメッシュで測る | `mage_damage_down.py` |
| 起動中のBlenderでMCPが止まった | `read_factory_settings`を含むスクリプトをGUIで実行 | `-b --factory-startup`で実行 | `effects/mage/README.md` |
| `OnPlayEffect`が刀のメッシュに付いた | 付け先を名前で引いた(ボーンとメッシュが同名) | 相対パスで指定 | #225 |
| エフェクトが後ろ向きに出る | FX_*.fbxのメッシュが-Z向き | プレハブの子をY180°回す | #246 |
| 地割れ・衝撃の輪が宙に浮く | スロット(ルート)が足元より約5.4上 | `_effectGroundHeight`(-5.38)に置く | #246、D-163 |
| 既定キャラのクリップを足したら床下に沈んだ | 旧`character.fbx`はArmatureのスケール100・ボーン位置1/100 | 取り出したクリップを旧単位に換算(`.anim`として追加) | #239 |
| 攻撃後すぐ瞬間移動で戻って見える | クリップの末尾に間が無い | アクションの末尾を60f延ばし、`OnMotionEnd`を末尾へ | #230、D-156 |
| キーの間で腕や剣が急に速く動く・逆回りする | 四元数の符号が隣のキーと逆/キーごとにIKで逆算した腕のねじれ・肘の位置が大きく違う | 符号を前のキーにそろえ、キーの間をポーズの値で補間してIKを解き直す(`knight_pose.py`の`densify`)。動きの速さは剣先・手の1フレームの移動量を全フレーム測って確かめる | #259 |
| 両手で頭上に構えると肘が体の後ろへ回り込む | 肘の向きの目安が下・外・後ろのまま | 頭上で振る間は肘を外・前へ向ける | #259 |
| 回転技で顔がねじれる | 頭を体の向きの逆へ一定割合戻していた | 頭は体と一緒に回す | #259 |
| 武器の構えで刀身が顔・頭にめり込む | 体が厚いのに握る位置を体の近くに置いた | 握る位置を顔から十分に離す。顔のまわりに寄せた静止画で確かめる | #259 |
| `git show`でアセットの中身が読めない | `*.asset`はGit LFS | 作業ツリーのファイルを読む | `.gitattributes` |
