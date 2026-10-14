---
name: blender-unity-asset
description: Blender MCP(mcp-for-blender、ツール名`mcp__blender__*`)でBlenderを操作し、Dissidia-oo-like用の3Dモデル・リグ・モーションを作ってUnity向けFBXとして`Assets/Project/3dModel/origin/`へ書き出すまでの手順と規約。「モデルを作って」「モーション/アニメーションを付けて」「Blenderで〜」「FBXを書き出して」「敵キャラ/プレイヤーキャラの3Dを用意して」など、Blenderでのアセット制作やUnityへの取り込みが絡む作業では必ずこのスキルを使うこと。
---

# Blender MCPでのモデル・モーション制作(Dissidia-oo-like)

BlenderをMCP経由で操作してモデルとモーションを作り、付属のエクスポートスクリプトでUnityに渡す。
Claudeが「コードで組む → `look`で目視確認 → 直す」のループを回し、最後の見た目の判断はユーザーが行う。

## 前提(PCごとのセットアップ)

| 項目 | 内容 |
|---|---|
| Blender | 5.2(`C:\Program Files\Blender Foundation\Blender 5.2\`)。4.3も入っているが、アドオンは5.2にだけ入れてある |
| MCPサーバー | `mcp-for-blender`(コミュニティ版、旧ahujasid/blender-mcp)。`claude mcp add --scope user blender -e DISABLE_TELEMETRY=true -- <uvx.exeのフルパス> mcp-for-blender`でユーザースコープに登録する |
| アドオン | `uvx mcp-for-blender install-addon --addons-dir "%APPDATA%\Blender Foundation\Blender\5.2\scripts\addons"`で入れてから有効化する。Auto-Startが既定でONなので、**Blenderを起動するだけで`localhost:9876`のサーバーが立ち上がる** |
| uv | `C:\Users\<user>\.local\bin\uvx.exe`。PowerShell 5.1は`--`を食べるので、`claude mcp add`はBashから実行する |

アドオンの更新は`uvx mcp-for-blender@latest update`で行う。別PCで初めて使うときは上記を1回行う(`setup`サブコマンドはClaude Desktopなど他のクライアントの設定まで書き換えるので使わない)。

## 作業開始時のチェック

1. `mcp__blender__get_addon_status`で接続を確認する。失敗したら「Blender 5.2を起動してください」とユーザーに頼む(Claudeから勝手に起動・終了しない。ユーザーが作業中のことがある)。
   - MCPツールがセッションに読み込まれていない(登録直後でClaude Code未再起動など)が、Blenderは起動している場合は、`python scripts/blender_socket_exec.py <script.py>`で起動中のBlenderへ直接コードを送れる。ユーザーが開いているファイルをそのまま編集できるので、ヘッドレスでの直接書き換えより優先する。
2. **`execute_blender_code`は認証もサンドボックスも無く、Blender内で任意のPythonを実行する。** 破壊的な操作(全削除・ファイル上書き)の前には必ず`bpy.ops.wm.save_mainfile()`で保存する。
3. 作業用の.blendは**リポジトリ外の`C:/Users/<user>/blender/Dissidia-like/<name>.blend`**に保存する(既存の`character.blend`・`samurai.blend`・`bat.blend`・`lion.blend`もここにある)。エフェクトのように1キャラに属さない素材は、同じフォルダの下にサブフォルダを切る(例: `effects/`)。
   - .blendはgitで管理しないので、大きく作り変える前は同じフォルダにコピーを残す(例: `samurai_before_230.blend`)。
   - .blendがリポジトリ外にあるため、書き出し先は.blendの位置からは決まらない。**エクスポート時は毎回、作業中のリポジトリ(またはworktree)の`Assets/Project/3dModel/origin`を`out_dir`に指定する**(下の「書き出し」参照)。worktreeを取り違えると別のworktreeへ書き出してしまうので注意する。
   - `Assets/`配下に.blendを置くと、Unityが自前でBlenderを起動して取り込もうとするので置かない。

## モデリング規約

- 単位はメートル。シーンのUnit Scaleは1.0。キャラクターの身長は1.6〜2.0m程度を目安にする。
- 原点は足元の中心(0,0,0)、Z-up。**正面は-Y**(Blenderのフロントビュー(テンキー1)で顔が見える向き)。エクスポート時の軸設定と組み合わさって、Unityの+Zを向く。チケット#167のようにプレハブ側で向きを補正する必要がなくなる。
  - **アーマチュアがあるモデルでは、FBXの原点はシーンの原点ではなく`Rig`オブジェクトの原点になる。** メッシュを足元に置いても、`Rig`オブジェクトが足元より上にあると、Unityではその高さが原点になる。`Rig`オブジェクトの位置も足元の中心に置き、メッシュの最下点(足裏)が`Rig`の原点の高さに来るようにする。
  - 2026-10-14(チケット#223/#230)、samurai.blendの`Rig`が足裏より約5.3上にあったため、Unityでモデルの原点が腰の高さになり、足元を原点に作ったオーラ・技の風が腰の高さから出た。直し方は「リグ」節の「作った後にリグ全体の原点をずらすとき」を参照。
  - 書き出した後は、FBXをBlenderへ読み込み直して(`bpy.ops.import_scene.fbx`)、メッシュの最下点がほぼ0になっているかを確かめる。向きの確認には使えない(「よくあるハマりどころ」参照)が、原点の高さの確認には使える。
  - 既存のキャラ(既定の味方・敵)は原点が腰付近にある。原点を足元に直したキャラと立つ高さを揃えるときは、シーンのスロット座標ではなく、キャラのプレハブの子`model`の位置で吸収する(スロット座標は全キャラ共通のため。Spec-Documentsの設計判断D-157)。
- メッシュはスケール・回転を適用(`bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)`)してから書き出す。エクスポートスクリプトは未適用の場合に警告を返す。
- オブジェクト名: メッシュ=`Body`(複数ある場合は`Body_Head`のように部位名を付ける)、アーマチュア=`Rig`。アーマチュアは1ファイルにつき1つまで。
- ポリゴン数は、既存のローポリ寄りの見た目に合わせる。目安としてキャラクターは5k三角形以下とし、エクスポート結果の`triangles`で確認する。
- マテリアルはBlender側では最小限(色分け程度)に留め、最終的な見た目はUnity側のマテリアルで作る。

## モデルの作り方(どれを使うかはチケットの要件次第)

1. **プリミティブ+モディファイア(既定)**: 立方体・円柱などを`execute_blender_code`で配置し、Mirror/Subdivision/Bevelなどで形を整える。1回のコード実行は「頭を作る」「腕を作る」程度の小さな単位にし、毎回`look`で確認する。
2. **AI生成**: `mcp__blender__generate_3d`(Tripo/Hunyuan3D/Hyper3D Rodin)を使う。各サービスのAPIキーが必要で、課金が発生する場合があるため、使う前にユーザーに確認する。生成後はDecimateでポリゴン数を減らし、原点と向きを規約に合わせる。
3. **既存アセット**: 背景の小物なら`search_assets`/`import_asset`(Poly HavenはAPIキー不要)で探す。ライセンス(Poly HavenはCC0)をチケットに記録する。

## リグ

- **味方キャラクターは、新しくボーンを組まず、`character.blend` のリグを土台にする。** 「こんな感じの味方キャラを作って」と頼まれたら、まず `character.blend` をコピーして新しいキャラの .blend を作り、そのリグに合わせてモデリング・モーションを作る。
  - 置き場所: `C:/Users/<user>/blender/Dissidia-like/character.blend`。コピーも同じフォルダに `<name>.blend` として置く
  - 中身: アーマチュア1つ(27本。名前は `Bone`・`Bone.001`・`Bone.004.L` のような連番)と、入場 `JumpIn`(0〜60)・構え `Neutral`(0〜60)の2アクション。60fps
  - 実例: `samurai.blend` はこのリグの27本をそのまま使い、刀用に `Katana`・`KatanaGrip`・`Saya` の3本を足しただけ。ボーン名・階層を変えないので、`JumpIn`・`Neutral` を土台に調整でき、Unity側のステート名(`JumpIn` など)もそのまま揃う
  - 武器などの追加ボーンは足してよいが、既存の27本の名前と親子関係は変えない
  - **コピーした直後に直すこと:** `character.blend` のアーマチュアは名前が `Armature`(規約は `Rig`)で、原点が足元より約4.1上にある。名前を `Rig` に変え、原点を足元へ移してから作り始める(手順は下の「作った後にリグ全体の原点をずらすとき」)。後から直すとモーション・エフェクト・Unity側の設定まで巻き込むので、最初に直す
- **敵キャラクターの土台は、まだ決まっていない。** 既存の敵(`bat.blend`・`lion.blend`)は体の形がそれぞれ違い、共通のリグは無い。敵を作るときは、どのリグを土台にするか(新しく組むか、既存の敵のものを流用するか)をユーザーに確認してから始める
- ボーンを新しく組む場合(敵、または土台の無いキャラ)は、`execute_blender_code`で`armature.edit_bones.new()`を使って組む。人型ならRoot → Hips → Spine → Chest → Neck → Headと、左右の腕・脚(`.L`/`.R`サフィックス)を用意する。
- 既存FBXに合わせてUnity側はGeneric rig(`animationType: 2`)で取り込む。Humanoidにする場合はチケットで明示されたときだけにする。
- スキニング: 有機的な形状は`parent_set(type='ARMATURE_AUTO')`(自動ウェイト)、メカ・ブロック的な形状はパーツごとに頂点グループを100%で割り当てる(リジッド)。ローポリのブロック形状は後者のほうが破綻しない。
- 変形しない補助ボーンは`use_deform = False`にする(エクスポート時は`use_armature_deform_only`で除外される)。
- 胴体系のボーンは親子でつなぐ(腰 → 胸 → 首・頭/肩・上腕)。どれかがルート直下にあると、腰を回したときにその部分だけ取り残されて体が裂ける。
- 武器のボーンは持ち手(柄頭 → 鍔)に置き、Y軸を刃の方向に向ける。持ち替え(納刀・抜刀など)は、手の子にした補助ボーンへの Copy Transforms と、その影響度のキーで切り替える。補助ボーンのレスト位置を逆算するときは、**Rigオブジェクトの変形が混ざらないようアーマチュア空間で計算し、NLAトラックはミュートしておく**。補助ボーンにキー以外のポーズ変形(手で動かした跡)が残っていると、その分ずれる。
- **作った後にリグ全体の原点をずらすとき(全ボーンのレスト位置をまとめて動かすとき)は、接続されたボーンに移動が二重にかかる。**
  - `use_connect = True` のボーンは、親の `tail` と子の `head` が同じ1点として連動している。編集モードで親の `tail` を動かすと、子の `head` も自動で同じだけ動く。
  - そのため `for eb in edit_bones: eb.head.z += d; eb.tail.z += d` のように全ボーンへ「足し算」で移動を入れると、親の `tail` を動かした時点で子の `head` が `d` 動き、さらに子自身の番で `d` が足されて、**接続された子の `head` だけが `2d` 動く。** ボーンの長さと向きが変わり、レスト姿勢が崩れる。
  - 崩れたレスト姿勢は、IKや Copy Transforms を通して全モーションの腕や武器の位置に響く。2026-10-14(チケット#230)、ルートボーンの位置は一致していたのに、右手と刀の位置が数ユニットずれた。ルートだけ見て確認すると見逃す。
  - 正しいやり方: **先に全ボーンの元の `head`/`tail`/`roll` を辞書に覚えてから、「元の値 + d」を絶対値で代入する。** 代入なら、親と子のどちらを先に処理しても同じ点に収まる。
  - リグの原点を足元へ下げる一連の手順(見た目の位置は変えない):

    ```python
    from mathutils import Matrix, Vector
    rig = bpy.data.objects["Rig"]
    meshes = [o for o in bpy.data.objects if o.type == "MESH" and o.parent == rig]
    feet_z = min((o.matrix_world @ v.co).z for o in meshes for v in o.data.vertices)
    d = rig.location.z - feet_z                     # Rigの原点から足裏までの距離
    shift = Matrix.Translation(Vector((0, 0, d)))

    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    original = {eb.name: (eb.head.copy(), eb.tail.copy(), eb.roll) for eb in rig.data.edit_bones}
    for eb in rig.data.edit_bones:
        head, tail, roll = original[eb.name]
        eb.head = head + Vector((0, 0, d))          # += で足さない(接続ボーンで二重になる)
        eb.tail = tail + Vector((0, 0, d))
        eb.roll = roll
    bpy.ops.object.mode_set(mode="OBJECT")

    for o in meshes:                                # 親がOBJECTの子メッシュは、親の逆行列で上げ分を打ち消す
        o.matrix_parent_inverse = shift @ o.matrix_parent_inverse
    rig.location.z -= d                             # 最後にRigの原点を足元へ下げる
    ```
  - ポーズのキーはボーンのレスト位置からの相対値なので、全ボーンを同じだけ動かしていればキーは直さなくてよい。Copy Transforms のようにアーマチュア空間で効くコンストレイントも影響を受けない。Child Of のように逆行列(`inverse_matrix`)を持つコンストレイントがある場合は、その逆行列も直す必要がある。
  - **やる前に .blend をコピーしてバックアップし、やった後は、動かす前の .blend と複数のアクション・フレームで主要ボーン(ルート・両手・武器)のワールド座標を比べ、一致することを確かめる。** レスト位置を目で見ただけでは崩れに気づけない。

## モーション

- **1アクション = 1 Unityクリップ。** アクション名がそのままクリップ名になる(エクスポートスクリプトが`Rig|`の接頭辞を外す)。既存の命名(`Default`、`Attack`、`JumpIn`など、PascalCase)に揃え、Animatorのステート名と合わせる。`|`と前後の空白は使えない。
- 作らないアクションが残っているとそれも書き出されるので、試作したアクションは削除する。残したいアクションには`use_fake_user = True`を付けて、保存時に消えないようにする。
- フレームレートは既存の .blend に合わせる(character 系は 60fps)。新規ファイルは`scene.render.fps = 60`にする。クリップの範囲は`action.use_frame_range = True`と`action.frame_start`/`frame_end`で明示する。
- ループするモーション(`Default`など)は、最初と最後のキーを同じポーズにする。ループ設定(Loop Time)はUnity側のインポート設定で行う。
- キーフレームはポーズボーンに対して`keyframe_insert`で打つ。格闘ゲーム的なメリハリが要るモーション(攻撃など)は、予備動作 → 素早い振り → 硬直 → 戻りの4段階でキーを置き、振りの区間は補間を`BEZIER`のまま間隔を詰めて速く見せる。
- 確認は`mcp__blender__look`のアニメーションストリップ(複数フレームの並び)で行う。ユーザーに見せる場合もこの画像を使う。

## 書き出し

付属のスクリプト`scripts/export_unity_fbx.py`(このSKILL.mdと同じディレクトリ配下)を`execute_blender_code`内で読み込んで実行する。

```python
exec(open(r"C:/Users/<user>/.claude/skills/blender-unity-asset/scripts/export_unity_fbx.py", encoding="utf-8").read())
bpy.ops.wm.save_mainfile()
out = r"C:/Users/<user>/gitclone/Dissidia-oo-like/.claude/worktrees/<worktree名>/Assets/Project/3dModel/origin"   # 作業中のworktree
print(export_unity_fbx("lion", out_dir=out, dry_run=True))   # まず検査だけ行う
print(export_unity_fbx("lion", out_dir=out))                 # 問題がなければ書き出す
```

- `out_dir`は必須(省略するとエラーになる)。作業中のチケットに割り当てたworktreeの`Assets/Project/3dModel/origin`を指定する。

- 戻り値の`errors`が空でなければ書き出されない。`warnings`は内容を確認し、意図したものでなければ直す。
- `clips`(名前とフレーム範囲)と`triangles`は、チケットの要件と照らし合わせる。
- ヘッドレスで実行する場合: `blender -b C:/Users/<user>/blender/Dissidia-like/lion.blend --python <script> -- --name lion --out-dir <worktree>/Assets/Project/3dModel/origin`。
- スクリプトが固定している設定(軸 -Z/Y、FBX_SCALE_ALL、リーフボーン無し、NLA経由のクリップ名、アーマチュアが無いモデルにだけApply Transform)の理由は、スクリプト冒頭のdocstringを参照。設定を変えたくなったら、まずそこを読む。

## Unity側

1. FBXを書き出すと、起動中のUnity Editorが自動でインポートする。`.meta`が生成されたことを確認する(生成されない場合はユーザーにEditorへフォーカスしてもらう)。
2. インポート設定: Rig = Generic、Animation タブでクリップ名とループ(Loop Time)を設定する。既存のFBXと同じく`bakeAxisConversion`はOFFのままでよい(アーマチュアがあるモデルは、ルートの子`Rig`に-90°のX回転が残るが、見た目は正しい)。
3. 配置は既存の構成に合わせる: モデルは`Assets/Project/3dModel/origin/<name>.fbx`、プレハブは`3dModel/Players/`または`3dModel/Enemies/`、AnimatorControllerとクリップは`Assets/Project/Animation/<name>/`。
4. C#に手を入れていなくても、`.meta`や新しいアセットを含めてコミットする。.blendはリポジトリ外(`C:/Users/<user>/blender/Dissidia-like/`)に置く運用なのでコミットしない。

## よくあるハマりどころ

- **Blender 4.4以降はアクションがスロット方式(レイヤードアクション)になっている。** `action.fcurves`は空になるので、F-Curveは`action.layers[].strips[].channelbags[].fcurves`から辿る。アクションを付け替えたときに`animation_data.action_slot`が外れることがある。
- Blenderを再インポートしてFBXを検証しても、軸変換が打ち消されてしまうので、Unity上の向きの確認にはならない。向きはUnityでプレハブを置いて確認する。
- **MCPが使えずヘッドレス(`blender -b`)で.blendを直接書き換えるときは、同じファイルをGUIのBlenderで開いていないか必ず確認する**(`Get-Process blender`のウィンドウタイトルで分かる)。開いたままだと、ユーザーがGUIで保存した時点でメモリ上の古い版に上書きされ、ヘッドレスでの変更が消える(2026-10-11、samurai.blendに刀を追加した直後に発生)。開いている場合は閉じてもらうか、編集後に「ファイル → 復帰」で読み込み直してもらう。
- MCPサーバーのプロセスは1つしか動かせない。複数のClaude Codeセッションから同時にBlenderを操作しない。
