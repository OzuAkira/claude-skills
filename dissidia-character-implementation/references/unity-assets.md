# Unity側のアセット構成(魔導士・サムライの実例)

確認元は`origin/develop`(2026-10-19、PR #206マージ後)。ローカルの`develop`が古いことがあるので、読む前に`git fetch`して`git show origin/develop:<path>`で見る(ただし`*.asset`はLFSなので作業ツリーで読む)。

## ファイルの置き場所

| 種類 | パス | 魔導士の実例 |
|---|---|---|
| モデル | `Assets/Project/3dModel/origin/<英名>.fbx` | `mage.fbx`(+`.meta`にクリップとイベント) |
| AnimatorController | `Assets/Project/Animation/<英名>/<英名>.controller` | `Animation/mage/mage.controller` |
| プレハブ | `Assets/Project/3dModel/Players/<英名>.prefab` | `mage.prefab` |
| キャラデータ | `Assets/Project/Addressable/CharacterData/Player/PlayerData*.asset` | `PlayerData 1`(魔術師)の`ModelPrefab` |
| 技 | `Assets/Project/Addressable/BattleData/Abilities/Players/<キャラ>/*.asset` | `Mage/1-サンダークレイモア.asset`の`MotionStateName: ThunderClaymore` |
| エフェクト | `Assets/Project/Effects/<英名>/{Meshes,Textures,Materials,Prefabs,Animations}` | `Effects/Mage/...` |

## `<英名>.fbx.meta`

- `animationType: 2`(Generic)、`bakeAxisConversion: 0`、`globalScale: 1`、`useFileScale: 1`、`resampleCurves: 1`、`optimizeGameObjects: 0`。
- `clipAnimations`: アクションごとに`name`・`firstFrame: 0`・`lastFrame`。`Neutral`だけ`loopTime: 1`。
- 魔導士のクリップとイベント(`time`はクリップ長に対する割合。フレーム=time×lastFrame):

| クリップ | 長さ | イベント |
|---|---|---|
| Neutral | 60 | なし(ループ) |
| JumpIn | 60 | なし |
| ThunderClaymore(単体2回) | 183 | 14f `OnPlayEffect`(宝玉の放電)、110f `OnPlayEffectToTargets`(稲妻)、112f `OnHit`+`OnPlayEffectAtTargets`(大剣)、118f `OnHit`、末尾 `OnMotionEnd` |
| Earthquake(全体1回) | 160 | 88f `OnPlayEffect`+`OnPlayEffectToTargets`(地割れ)、98f `OnPlayEffectAtTargets`、99f `OnHit`+`OnPlayEffectAcrossTargets`(岩の列)、159f `OnMotionEnd` |
| Meteor(全体3回) | 297 | 20f `OnPlayEffect`(足元の魔法陣)、200f `OnPlayEffectAtTargets`(隕石一式)、240/248/256f `OnHit`、末尾 `OnMotionEnd` |
| Damaged | 30 | なし |
| Down | 90 | なし |

イベント1件の書式(`OnPlayEffectToTargets`の例):

```yaml
      - time: 0.6010929
        functionName: OnPlayEffectToTargets
        data: Rig/Bone.001/Bone.005.L/Bone.006.L/Bone.008.L/Staff/Orb   # String引数=付け先の相対パス
        objectReferenceParameter: {fileID: 5127000852414794233, guid: bfa89944a3418fa4da27eebfb4ea4f63, type: 3}   # プレハブ
        floatParameter: 0
        intParameter: 0
        messageOptions: 0
```

- サムライ(`samurai.fbx.meta`)は近接なので、技の最初に`OnPlayEffect`(刀にまとう)、踏み込みに`OnApproachTarget`(float=秒数)、`OnHit`×攻撃回数、`OnMotionEnd`。加護で攻撃回数が変わる技は`ShippuGiri`/`ShippuGiri_Seiryu`のように同じテイクから2クリップ切り出す(D-142)。
- 受け手: `OnHit`・`OnApproachTarget`・`OnMotionEnd`は`AbilityMotion_ChildView`、`OnPlayEffect*`と`OnMotionEnd`は`AbilityEffect_ChildView`(同じGameObjectの全コンポーネントに届く)。

## AnimatorController(`mage.controller`)

- ステート: `JumpIn`(既定)・`Neutral`・各技・`Damaged`・`Down`。全ステート`WriteDefaultValues: 1`、`Motion`はFBX内のクリップ。
- 遷移: `JumpIn`・各技・`Damaged` → `Neutral`(`m_HasExitTime: 1`、`m_ExitTime: 1`、`m_TransitionDuration: 0`)。`Down`からの遷移は無い。
- `HitReaction_ChildView`はステート名`Damaged`/`Down`を固定で引き、`Animator.HasState`で無ければ何もしない。

## プレハブ(`mage.prefab`)

```
mage                         (空のルート。FieldCharacter_ParentViewがスロットに置く)
└─ model                     (mage.fbxのインスタンスを改名。localPosition y = -5.38)
     Animator(Controller = mage.controller)
     EntryMotion_ChildView
     AbilityMotion_ChildView
     AbilityEffect_ChildView
     HitReaction_ChildView
     └─ Rig/Bone.001/Bone.005.L/Bone.006.L/Bone.008.L/Staff
          └─ Orb             (追加した空のGameObject。localPosition (-0.2316, 4.63, -0.5318) = 宝玉の位置)
```

- サムライは`model`のy=-5.32、さらに`BuffAura_ChildView`と風・水のオーラの子を持つ(#225)。既定キャラ`character.prefab`は原点が腰付近のFBXなので`model`は0。
- `model`の高さは「足裏=床の上面(y=-5.38)」になるように合わせる。スロット座標(`_allySlotPositions`)は全キャラ共通なので触らない(D-157)。

## エフェクトのアセット(魔導士 #246)

- メッシュ`Meshes/FX_*.fbx`の`.meta`: `bakeAxisConversion: 1`、`materialImportMode: 0`、`importAnimation: 0`、`importCameras: 0`、`importLights: 0`。
- テクスチャ`Textures/T_*.png`: `alphaIsTransparency: 1`、`sRGBTexture: 1`、ミップマップあり。
- マテリアル`Materials/M_FX_Mage_*.mat`: ビルトインシェーダー`{fileID: 200, guid: 0000000000000000f000000000000000, type: 0}`(Legacyのパーティクル。名前はAdditiveと思われるが未確認)。岩だけ`fileID: 203`。`_MainTex`にテクスチャ、`_TintColor`に色(アルファ0で開始し、アニメーションで出す)。
- プレハブ`Prefabs/FX_*.prefab`の例(`FX_MC_ThunderCharge`):

```
FX_MC_ThunderCharge          (Animation: m_Animation = FX_MC_ThunderCharge.anim, m_PlayAutomatically: 1, m_WrapMode: 8)
└─ Charge                    (MeshRenderer + MeshFilter。localRotation (0,1,0,~0) = Y軸180°、scale 0.6)
```

- アニメーション`Animations/FX_*.anim`: `m_Legacy: 1`、`m_SampleRate: 60`。カーブは子のパス(`Charge`など)に対する`material._TintColor.r/g/b/a`・`material._MainTex_ST.x/y/z/w`、Transform。
- 付けるコンポーネントの実例:
  - `FX_MC_ThunderBolt`: `EffectReach`(`_length: 45`、`_dropToGround: 0`)。宝玉から対象のルートへまっすぐ伸びる
  - `FX_ME_GroundCrack`: `EffectReach`(`_length: 48`、`_dropToGround: 1`)。地面の高さで対象の足元へ水平に伸びる
  - `FX_ME_RockRowSeg`: `EffectRow`(`_segmentWidth: 10`、`_overlap: 1`、`_edgeMargin: 8`、`_backOffset: 4.5`、`_intervalSeconds: 0.033`)
  - `FX_Trap_Thunder`: `TrapEffect_View`(`_hitSeconds`=トラップの攻撃回数ぶん、`_endSeconds: 1.95`)。トラップのデバフアセット(`TrapDebuffDataAsset`)に演出プレハブとして設定
- サムライ(#225)は`Effects/Samurai/`に、ParticleSystem(Render Mode=Mesh、Texture Sheet Animation 4x4)のプレハブで作った(`M_FX_*.mat`)。

## シーン(`battle-1.unity`)

- `FieldCharacter_ParentView._effectGroundHeight = -5.38`(敵の位置に出すエフェクトとトラップの演出の高さ)。
- 床のCubeはy=-5.88で、上面がy=-5.38(#246で合わせた)。

## Editorスクリプトの運用

- FBXのインポート設定・Controller・プレハブ・マテリアル・エフェクトのプレハブとアニメーションは、一回限りのEditorスクリプトを書いてUnityのバッチモード(`-batchmode -projectPath <worktree> -executeMethod <Class.Method> -quit`)で生成した。スクリプトはコミットしない(#202・#225・#246)。
- 武器の先・杖を突いた所などの位置もバッチモードでボーンのワールド座標を測って決め、静止画を描き出して向き・高さを確認した(#246)。
- バッチモードは、同じプロジェクト(worktree)をEditorで開いている間は起動できない(Unityのプロジェクトロック)。開いているEditorとは別のworktreeで実行するか、ユーザーにEditorを閉じてもらう(過去のセッションでどう回避したかは未確認)。
