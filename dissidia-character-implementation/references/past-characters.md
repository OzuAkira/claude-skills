# 過去のキャラのチケット・PR・成果物

チケット番号はNotion「チケット管理」DBの`ID`。PRは特記なければ`team-Dissidia-oo-like/Dissidia-oo-like`、「Spec」は`team-Dissidia-oo-like/Spec-Documents`。

## 魔導士(mage / ゲーム内名「魔術師」)— 親 #233(2026-10-18 完了)

技: サンダークレイモア(単体2回、トラップのデバフ付与)・アースクエイク(全体1回)・EX-メテオ(全体3回)。遠距離から撃つ。

| チケット | 分類 | 中身 | 成果 |
|---|---|---|---|
| #234 3Dモデル・モーション・エフェクト素材作成 | 3Dモデリング・モーション作成 | モデル(約4.9k三角形、Staffボーン)・Neutral/JumpIn・技3つ・Damaged/Down・エフェクト素材 | `mage.blend`、`effects/mage/`、レビューページ `https://claude.ai/artifact/8vNuWfaUWBHavgj8DM9irB` |
| #235 モデル・モーション組み込み | PBI(B) | | |
| └ #238 実装 | 実装 | `mage.fbx`(7クリップ・OnHit/OnMotionEnd)・`mage.controller`・`mage.prefab`(model y=-5.38)・PlayerData 1・MotionStateName。コード変更なし | PR #202(worktree reimu) |
| └ #244 設計 | 設計 | 組み込み内容の書き起こし | Spec PR #55 |
| #236 エフェクトとトラップ攻撃 | PBI(A) | トラップの仕様はA1でユーザーに確認 | |
| └ 設計(トラップ) | 設計 | D-159・D-160 | Spec PR #53 |
| └ #242 設計(エフェクト) | 設計 | D-161・D-162 | Spec PR #54 |
| └ #245 実装(トラップ) | 実装 | `TrapExecutor`・`TrapDebuffDataAsset`・`TrapEffect_View`など。テスト先行 | PR #204 |
| └ #246 実装(エフェクト) | 実装 | `OnPlayEffectAtTargets`/`ToTargets`/`AcrossTargets`・`EffectReach`・`EffectRow`、素材の取り込み、Orb、床の高さ | PR #205(worktree remilia)、差分はD-163としてSpec PR #56 |
| #237 被弾・戦闘不能モーションの再生 | PBI(A) | 全キャラ共通 | |
| └ #240 設計 | 設計 | D-158 | |
| └ #243 実装 | 実装 | `HitReaction_ChildView`、`FieldCharacter_ParentView`が`OnHit`を購読 | PR #203 |
| #239(関連) 既定キャラとサムライの被弾・戦闘不能 | 3Dモデリング・モーション作成 | samurai.blendにDamaged/Down、character.blendのDown修正、`lying_ground.py`、旧character.fbxの単位に換算した`.anim` | PR #206(worktree flandre) |

## サムライ(samurai)— 親 #198(2026-10-14 完了)

技: 疾風斬り・水刃・憑依斬(青龍/濡鳥)。近接。加護(青龍・濡烏)で攻撃回数・使える技が変わる。
Blenderでのモデル・モーション作成の独立したチケットは親#198の子に無い(どのチケット・議事録で進めたかは未確認。`3Dモデリング・モーション作成`の分類は魔導士#234から使われている)。

| チケット | 中身 | 成果 |
|---|---|---|
| #200 モデル・モーション組み込み(PBI) → #202 実装 | samurai.fbx・controller・prefab・PlayerData・MotionStateName。一回限りのEditorスクリプトをバッチモードで実行 | PR #193、Spec PR #37 |
| #204 加護に応じた攻撃回数 → #207 | `BuffConditionalAbilityDataAsset`、`ShippuGiri_Seiryu`などの追加クリップ | PR #194 |
| #205 憑依斬の使用条件(バグ) → #210 | `RequiredBuffs`/`IsUsable`、グレー表示 | PR #195 |
| #208 モーション中の向き・移動 → #213 | `OnApproachTarget`、狙う相手 | PR #196 |
| #201 エフェクト(PBI) → 設計#224 → 実装#225 | `AbilityEffect_ChildView`(D-150)、`BuffAura_ChildView`(D-151・D-152)、付け先を相対パスに | PR #199、Spec PR #44・#48 |
| #223 末尾1秒の間と原点修正 → 設計#231 → 実装#230 | samurai.fbxの原点を足元へ、技の末尾+60f、prefabのmodel y=-5.32 | PR #200、D-156・D-157 |

## 盗賊(thief)— 親 #249(2026-10-19 進行中)

キャラDB: 男性、コンセプト`dffoo-バルフレア`(空賊)。技: スティールショット(単体2回)・アクアバレット(単体3回)・EX-ミラージュスワップ(全体3回)。すべて遠距離物理、水属性、長銃。データは`PlayerData 2`、技は`Abilities/Players/Thief/`(`MotionStateName`はまだ`Test_Ability`)。

| チケット | 中身 | 状況 |
|---|---|---|
| #247 3Dモデル作成(タグ: 人間用) | ユーザーに聞いた項目: 武器=長銃1丁、銀髪の短髪で前髪を流す、青い目、体格は標準、服は参考画像。`thief_build.py`で`mage.blend`のリグから生成 | 完了(レビュー `https://claude.ai/artifact/FjeWHH7iw5Zj2iVZdSuuqt`) |
| #250 モーション作成(タグ: 人間用) | `thief_pose.py`・`thief_motions.py` | 進行中 |
| 組み込み・エフェクト | 親の本文「工程ごとに子チケットを追加していく」 | 未作成 |

## 白魔導士(healmage)— 親 #275(2026-10-22 完了)

キャラDB: 「回復魔法使い」、女性、コンセプト`dffoo-エアリス`。技: 癒しの風(味方全体・回復とバフ)・ホワイトレーザー(単体3回・バフ解除+行動順遅延)・EX-聖なる祈り(敵全体3回+聖なる護り)。すべてその場から使う魔法、光属性、長い杖。データは`PlayerData 4`、技は`Abilities/Players/HealMage/`。ユーザーに聞いた項目: 武器=長い杖を両手で、髪=茶髪ロングの三つ編み(リボンなし)、服=エアリス風と白魔道士のローブを混ぜる。英名は`healmage`(技のフォルダ名に合わせた)。

| チケット | 中身 | 状況 |
|---|---|---|
| #276 3Dモデル・モーション・エフェクト素材作成 | `healmage_build.py`・`healmage_pose.py`・`healmage_motions.py`・`healmage_damage_down.py`・`fx_healmage_build.py`・`fx_healmage_video.py`。レビューを7回以上重ねた(下の落とし穴) | 完了 |
| #277 組み込み(PBI)→ 実装#290 → 設計#292 | `healmage.fbx`・controller・prefab・PlayerData 4・技のMotionStateName | PR #217、Spec PR #69 |
| #278 エフェクト(PBI)→ 実装#298 → 設計#301 | `Effects/Healmage/`(プレハブ12)、`Gem`・`LaserOrigin`。ホワイトレーザーのOnHitを光が集まった後へずらした | PR #219、Spec PR #70、D-194 |
| #299 行動順の不具合(PBI、バグ)→ 実装#300 → 設計#302 | エフェクトの実機検証で、`TurnOrderCalculator`の例外が見つかった(先頭の生存キャラがすでにしきい値のとき) | PR #218、Spec PR #71 |

この回で踏んだ落とし穴:
- **杖の握り方**: 杖のメッシュを手の甲を突き抜ける向き(+Z)に付けると、手の甲を外へ向けたとき杖が真横を向く。杖は拳の中を親指〜小指の向き(`+Y`)に通し、先端の輪の面は手の甲の向きにする(`healmage_build.py`の`Rod`)
- **ポーズの補間**: 両手持ちと片手持ちを切り替えるキーの間は、`right`の有無が違い補間できず、杖が横倒しや逆さまに振れた。`healmage_pose.py`の`_combine`で、形が合わないときは重みの大きい方の値を使う
- **スカート**: ルートに付けると仰向けで立ったまま残る。腰のボーンの別メッシュ`Skirt`にして、`Down`の接地の計測から外す
- **Unityのレガシー`Animation`**: 複数マテリアルのうち最初の1つの透明度しか動かせない。2つ以上のマテリアルを持つエフェクトは別メッシュに分ける(D-194)
- **プレハブの中を開いたまま`SampleAnimation`**: 骨の姿勢が上書きとして保存される。位置を測るときは別インスタンスで行う
- **エフェクトの実機検証で、エフェクトと無関係の不具合が出ることがある**(今回は`TurnOrderCalculator`)。バッチモードで取り出して再現し、別チケット(タグ「バグ」)にして、検証中は未コミットの修正で進める

## 関連する設計判断(Spec-Documents `設計判断/`)

| ID | ファイル | 要点 |
|---|---|---|
| D-141 | 戦闘開始.md | モデルは`CharacterStatus.ModelPrefab`として引き継ぐ |
| D-142 | アビリティ実行.md | 攻撃回数違いは同じテイクから別クリップ・別ステート |
| D-147〜D-149 | アビリティ実行.md | 移動はAnimationEvent(秒数)で指示、狙う相手、終了時に瞬間的に戻す |
| D-150 | アビリティ実行.md | エフェクトはAnimationEvent(プレハブと付け先)で出し、終了時にまとめて消す |
| D-151・D-152 | キャラクター状態表示.md | 加護のオーラ |
| D-156 | アビリティ実行.md | 攻撃後の間はクリップの末尾を延ばして作る |
| D-157 | 戦闘開始.md | モデルの原点は足元、高さの差はプレハブの`model`で吸収 |
| D-158 | アビリティ実行.md | 被弾/戦闘不能はViewがHPを見て決める |
| D-159・D-160 | 状態効果/トラップ.md | トラップの発動と計算 |
| D-161〜D-163 | アビリティ実行.md | 敵の位置に出すエフェクト、部品で並べる、地面の高さ |
