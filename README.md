# claude-skills

Claude Code のスキル置き場。**`~/.claude/skills/` そのものをこのリポジトリのワーキングツリーにして使う。**

元は `Dissidia-oo-like` リポジトリの `.claude/skills/` に置いていたが、スキルを1行直すだけで
あちらへPRを出してマージする必要があり、更新の手間が実態に合わなかったため切り出した。

## セットアップ（PCごとに1回）

`~/.claude/skills/` には Claude Code が管理する `synced/` が既にあるため、
**クローンではなく `git init` + `remote add` + `pull` で既存ディレクトリをリポジトリにする。**

```bash
cd ~/.claude/skills
git init
git remote add origin https://github.com/OzuAkira/claude-skills.git
git fetch origin
git checkout -t origin/main
```

`synced/` は `.gitignore` で除外済み。Claude Code 側が勝手に作るものなので触らない。

## 更新のしかた

```bash
# 1. SKILL.md を編集する（この場所が本番なので、保存した時点で次のセッションから効く）
# 2. コミットして push する
cd ~/.claude/skills
git add -A && git commit -m "..." && git push
```

**PRは不要。** レビューを通したい変更のときだけブランチを切る。

別のPCへ反映するときは `cd ~/.claude/skills && git pull`。

## 入っているスキル

| スキル | 用途 | 対象 |
|---|---|---|
| `dissidia-ticket-workflow` | Notionチケットに着手してからクローズするまでの工程（A/Bフロー） | Dissidia-oo-like専用 |
| `spec-documents-design` | Spec-Documentsリポジトリへの設計書の書き方（`システム/`・`設計判断/`） | Dissidia-oo-like専用 |
| `git-worktree-parallel-sessions` | worktreeロースターの割り当てと後片付け | Dissidia-oo-like専用 |
| `mermaid-diagrams` | Mermaid記法の構文とハマりどころ | 汎用 |
| `test-case-design` | C#/Unityのテスト観点の洗い出し | 汎用（Unity前提） |
| `blender-unity-asset` | Blender MCPでのモデル・モーション制作とUnity向けFBX書き出し（スクリプト同梱） | Dissidia-oo-like専用 |
| `session-role-orchestrator` | 取りまとめ役(親・現在Opus)。作業せず、チケットごとにPBI担当を立てて状況を整理する | 汎用 |
| `session-role-pbi-lead` | PBI担当(子・現在Sonnet)。要件理解→作業担当の起動→完了報告の照合とチケットのクローズ | 汎用 |
| `session-role-worker` | 作業担当(孫・現在Haiku)。全工程を1セッションで作業し、PRごとにレビュー用サブエージェントを通す | 汎用 |
| `session-role-reviewer` | レビュー担当(現在Opusのサブエージェント)。チケットだけを手がかりにレビューし、指摘をPRに残す | 汎用 |
| `dissidia-character-implementation` | プレイヤーキャラ1体の追加手順（要件確認→モデル・モーション・エフェクト素材→Unity組み込み→エフェクト実装→クローズ）と過去の落とし穴 | Dissidia-oo-like専用 |

## 注意

- **ここに置いたスキルは全プロジェクト共通になる。** Dissidia専用のものも他のリポジトリで作業中に候補として出る。
  スキルの `description` が絞り込みを担っているので実害は小さいが、プロジェクトをまたいで使い回せないスキルを増やすときは意識する。
- プロジェクト固有のスキルをそのプロジェクトだけに閉じたい場合は、従来どおり対象リポジトリの `.claude/skills/` に置く。
  両方に同名のスキルがある場合の優先順位は確認していない。
- `Dissidia-oo-like` 側の `CLAUDE.md` は、スキルの置き場所がここであることを前提に書かれている。
