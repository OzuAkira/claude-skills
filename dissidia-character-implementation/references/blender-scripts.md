# Blenderの作業ファイルとスクリプト

置き場所: `C:/Users/ozu12/blender/Dissidia-like/`(リポジトリ外。gitで管理しない)。
Blender: `C:/Program Files/Blender Foundation/Blender 5.2/blender.exe`。ヘッドレスは `blender -b <file.blend> --python <script.py> -- <引数>`。
スクリプトはどれも冒頭のdocstring/コメントに使い方が書いてある。迷ったらまずそこを読む。

## .blend(2026-10-19時点の中身。ヘッドレスで読み取って確認)

| ファイル | アーマチュア | 位置z | ボーン | メッシュ(三角形) | アクション(フレーム) | NLA |
|---|---|---|---|---|---|---|
| `character.blend` | `Armature` | 1.6 | 27 | `Cube*`・`Sphere*`の小部品多数 | Neutral 60・JumpIn 60・Damaged 30・Down 90 | Neutral・JumpIn有効、Damaged・Downミュート |
| `samurai.blend` | `Rig` | -3.027 | 30(+`Katana`・`Saya`・`KatanaGrip`) | Body 400・Armor 384・Helmet 608・Katana 118・Saya 68 | Neutral 60・JumpIn 60・ShippuGiri 240・Suijin 180・Hyoizan 300・Damaged 30・Down 90 | Neutral有効、JumpInミュート |
| `mage.blend` | `Rig` | 0 | 28(+`Staff`) | Body 4,852 | Neutral 60・JumpIn 60・ThunderClaymore 183・Earthquake 160・Meteor 297・Damaged 30・Down 90 | Neutral有効、JumpInミュート |
| `thief.blend` | `Rig` | 0 | 28(+`Gun`) | Body 1,368・Gear 1,224・Rifle 380 | Neutral 60・JumpIn 60・SteelShot 150・AquaBullet 165・MirageSwap 245・Damaged 30・Down 90 | Neutral・JumpIn有効、ほかはミュート |
| `knight.blend` | `Rig` | 0 | 28(+`Sword`) | Body 1,974・Armor 2,616・Greatsword 268 | Neutral 60・JumpIn 60・KaitenGiri 180・Kabutowari 196・Cyclone 232・Damaged 30・Down 90・CoverIn 30・CoverGuard 60・CoverHit 30・CoverOut 30 | Neutral・JumpIn有効、ほかはミュート |

- `samurai.blend`の`Rig`の位置z=-3.027は、#230でリグの原点を足元へ動かした結果(`blender-unity-asset`の手順で`rig.location.z -= d`)。
- NLAのミュート状態はファイルごとに揃っていない(上表)。スクリプトのコメント(`character_damage_down_v2.py`・`thief_motions.py`)は「Neutral・JumpInを有効、それ以外はミュート」で、FBX書き出しスクリプトは書き出し中だけNLAを積み替えて元に戻すので、書き出し結果には影響しない。
- バックアップ: `*_before_<チケット番号>.blend`・`*_<工程>_done.blend`の形で同じフォルダに残している。

## ボーン対応表(27本の共通リグ)

`character_damage_down.py`の`B`。親子はBlender上では平坦なので、ポーズは下の論理階層`PARENT`でFKを解く。

| 意味 | ボーン | 論理上の親 |
|---|---|---|
| 全身のルート(足元) | `Bone.001` | — |
| 腰 | `Bone` | root |
| 胸 | `Bone.003` | spine |
| 首〜頭 | `Bone.008` | chest |
| 長さ0の補助 | `Bone.007` | chest |
| 鎖骨 L/R | `Bone.004.L` / `.R` | chest |
| 上腕 | `Bone.005.L` / `.R` | 鎖骨 |
| 前腕 | `Bone.006.L` / `.R` | 上腕 |
| 手 | `Bone.008.L` / `.R` | 前腕 |
| 指 1・2 | `Bone.009.*`・`Bone.012.*` | 手・指1 |
| 親指 1・2 | `Bone.010.*`・`Bone.011.*` | 手・親指1 |
| 腿 | `Bone.004.L.001` / `.R.001` | root |
| 脛 | `Bone.005.L.001` / `.R.001` | 腿 |
| 足 | `Bone.006.L.001` / `.R.001` | 脛 |

回転の軸(キャラは-Yを向いて立つ): X+ = 前へお辞儀 / X- = 仰け反る、Y+ = 左(+X側)へ傾く、Z+ = 左回りのひねり。
`base_pose()`は腕を78°下ろした立ち姿(`ARM_DOWN`)を土台にする。

## スクリプト一覧(`scripts/`)

### モデル

| スクリプト | 対象 | 内容 |
|---|---|---|
| `knight_build.py` | 騎士 | `thief_build.py`と同じ作り。大剣は右手の子の`Sword`ボーン、メッシュは`Greatsword`。**刃の幅は右前腕の向き(-X)にそろえる**(普通の握り方。手の甲の向き(Z)にそろえると、手首をまっすぐにしたとき剣の腹が正面を向かない)。体や手足に沿って曲げた板(`curved_plate`)で鎧を組む(楕円体を切った殻は球に見えた) |
| `healmage_build.py` | 白魔導士 | `thief_build.py`の杖版。`Body`/`Skirt`(腰のボーンに付ける)/`Gear`/`Rod`。左手の子に`Staff`ボーン(握りから小指の側`+Y`へ。杖は拳の中を親指〜小指の向きに通る)。`-- <出力.blend>` |
| `thief_build.py` | 盗賊 | **新キャラの雛形に使う。** `mage.blend`を開き、メッシュ・アクション・NLA・`Staff`を消して`Gun`ボーンを右手の子に追加、`Builder`(bmesh)で`Body`/`Gear`/`Gun`を組み、各部品を1ボーン100%で付けてフラットシェーディングにし、別名で保存。`-- <出力.blend>` |
| `samurai_build.py` | サムライ | `character.blend`のアーマチュアを`Rig`に改名して流用し、`Body`/`Armor`/`Helmet`を組む(旧方式。リグの原点修正前) |
| `katana_build.py` | サムライ | 刀と鞘のボーン・メッシュを追加し、抜刀/納刀をCopy Transformsで切り替えられるようにする |

### モーション

| スクリプト | 対象 | 内容 |
|---|---|---|
| `knight_pose.py` | 騎士 | **新キャラのポーズの雛形に使う(`thief_pose.py`の改良版)。** 武器の位置・向きから2ボーンIKで腕を逆算するのに加えて、(1) 手の位置に合わせて鎖骨を自動で上げ・前へ出す`auto_clav`、(2) 前腕のひねりを手の回転のツイスト成分にそろえる、(3) `straight_wrist`(手首を曲げず剣を手に従わせる)、(4) `sagittal`(縦に振る剣の刃の向きを真上で反転させない)、(5) キーを打つとき四元数の符号を前のキーにそろえる、(6) `densify`: キーの間をボーンの回転ではなくポーズの値(手の位置・剣の向き・体の向き)でキャットマル-ロム補間し、2フレームおきにIKを解き直す。(5)(6)が無いと、キーの間で腕と剣が逆回りして急に速く見えた |
| `healmage_pose.py`・`healmage_motions.py` | 白魔導士 | `knight_pose.py`の杖版(杖を持つ主の手は左手)。`straight_wrist`(手首を前腕の延長に置く)・`arm_ext`(肘を伸ばし切る)・`wrist_bend`(手の甲の向きを変えずに手首を曲げて杖を腕の向きへ寄せる)を足した。`densify`の補間は、`right`の有無が違うキーの間では重みの大きい方の値を使う(両手持ち⇔片手持ちの持ち替えで杖が振れない)。`healmage_damage_down.py`は`knight_damage_down.py`の杖版 |
| `fx_healmage_build.py`・`fx_healmage_video.py` | 白魔導士 | `fx_thief_build.py`・`fx_thief_video.py`と同じ作り。素材は`effects/healmage/`(README参照)。光線は帯と芯を別メッシュにする(D-194)。動画は`FX_STILLS="60,90"`で確認用の静止画だけ出せる |
| `knight_motions.py` | 騎士 | Neutral(頭の後ろに担ぐ)/JumpIn/KaitenGiri/Kabutowari/Cyclone/Cover*を作る。`-- [save] [動作名...]`。回転は`spin_keys`(90°ごとにキー)、向きの値は回転の後も続けた数にする(945°→-95°のように飛ばすと逆回り)。両手持ちで頭を体の向きの逆へ戻さない(回転で顔がねじれた)。担ぐ構え⇔両手持ちの間は頭上へ持ち上げる`lifted`を挟む |
| `knight_damage_down.py` | 騎士 | `thief_damage_down.py`と同じ。仰向けの手首の向きは、刀身が体に触れず平らに寝る組み合わせを総当たりで選んだ(X -90°・Y 45°) |
| `thief_pose.py` | 盗賊 | ポーズ組み立てのヘルパー。体幹・脚は`character_damage_down.py`と同じFK、銃を持つ腕は銃の位置・向きから2ボーンIKで逆算 |
| `thief_motions.py` | 盗賊 | Neutral/JumpIn/SteelShot/AquaBullet/MirageSwapを作る。`-- [save] [動作名...]`。JumpInの跳躍は`Rig`のz(`obj_z`) |
| `hasso.py` | サムライ | Neutralを八相の構えに作り替える。刀の位置を先に決め、手を逆算。IKで合わせてFKへ焼き込む |
| `shippu.py`・`suijin.py`・`hyoizan.py` | サムライ | 技のアクション。パラメータ(刀の位置・向き、ひねり、足)にキーを打ち、毎フレームIKで解いてFKへ焼く。Rigにもルートボーンにも水平移動のキーを打たない |
| `character_damage_down.py` | 共通ヘルパー | `B`・`PARENT`・`ORDER`・`base_pose`・`apply_pose`・`ground_pose`・`make_action`(4.4以降のスロット方式に対応)・`push_to_nla` |
| `character_motions.py` | 共通の定義 | `DAMAGED`(30f)・`DOWN`(90f)のポーズ定義と`build()` |
| `lying_ground.py` | 共通 | `Down`の60f以降で脚を伸ばし、腰・胸・頭の頂点の最下点を地面に合わせる。`install(g, DOWN, body_objects, arm_x)`。地面の高さは`Neutral`の0fの最下点 |
| `character_damage_down.py` → `character_damage_down_v2.py` | 既定キャラ | v2が現行。`lying_ground`を入れて作り直し、NLAのストリップを差し直し、ミュートを戻して`save`で保存 |
| `samurai_damage_down.py` | サムライ | 構えを土台に、刀を握ったまま。`-- save` |
| `mage_damage_down.py` | 魔導士 | 左腕の土台を杖を持つ構えに、杖は持ったまま全キーで基準姿勢、接地は杖を除いて測る。仰向けはルートごと倒す(ローブの裾対策)。起動中のBlenderで`exec` |

### レビュー用の描き出し(.blendは保存しない)

| スクリプト | 内容 |
|---|---|
| `damage_review_render.py` | 汎用版(`Rig`/`Armature`を自動判定)。モーションごとに`<名前>_front.mp4`・`<名前>_side.mp4`(30fps)と要所のコマ。`-- <出力フォルダ> [モーション名...]` |
| `mage_review_render.py` | 上の元になった魔導士専用版 |

### エフェクト

| スクリプト | 内容 |
|---|---|
| `fx_build.py` | サムライのエフェクト素材(`effects/`直下に出力)。`blender -b --python fx_build.py` |
| `fx_video.py` | サムライの状態(オーラなし/風/水)×モーションのプレビュー動画 |
| `fx_mage_build.py` | 魔導士のエフェクト素材(`effects/mage/`)。**`-b --factory-startup`で実行**(冒頭で`read_factory_settings`) |
| `fx_mage_assets_render.py` | 素材1つずつの静止画(身長9.3の板を横に置く) |
| `fx_mage_preview.py` | 技ごとの組み合わせの静止画(`effects/mage/preview/`) |
| `fx_mage_video.py` | モーションにエフェクトを載せたプロトタイプ動画。Unityでの組み方・タイミングの見本 |

## 注意

- 一部のスクリプト(`hasso.py`・`shippu.py`など)は`SCRATCH`に過去セッションのスクラッチパッドのパスを直書きしている。流用するときは今のセッションのパスに直す。
- `character_damage_down.py`の`GROUND_Z = -1.249`は古い固定値。リグの位置を動かした後はずれるので、`lying_ground.py`の方式(Neutralの0fで測る)を使う。
- エフェクト素材の詳細(ファイルごとの原点・向き、技ごとのフレーム)は`effects/README.md`(サムライ)・`effects/mage/README.md`(魔導士)。
