"""Dissidia-oo-like 向けに、Blender のシーンを Unity 用 FBX として書き出す。

使い方(どちらも Blender 5.2 で動作確認済み):

  Blender MCP 経由(execute_blender_code):
      exec(open(r"<このファイルの絶対パス>", encoding="utf-8").read())
      print(export_unity_fbx("lion", out_dir=r"<worktree>/Assets/Project/3dModel/origin"))

  コマンドライン(ヘッドレス):
      blender -b <name>.blend --python export_unity_fbx.py -- --name lion --out-dir DIR [--dry-run]

書き出し規約:
  - 出力先(out_dir)は必須。作業中のリポジトリ(または worktree)の Assets/Project/3dModel/origin を毎回指定する。
    .blend はリポジトリ外(C:/Users/<user>/blender/Dissidia-like/)に置く運用のため、.blend の位置からは出力先を決められない。
    どの worktree へ書き出すかを取り違えないよう、既定値は持たせていない。
  - 軸: forward=-Z, up=Y。Blender で -Y 方向(フロントビューで手前)を向いたモデルが Unity の +Z を向く。
  - スケール: FBX_SCALE_ALL(Unity 側の File Scale が 1 になる)。
  - アーマチュアが無いモデルは Apply Transform(bake_space_transform) を使い、Unity 上の -90° 回転を消す。
    アーマチュアがある場合は Blender 側でも「アーマチュア/アニメーションで壊れる」と明記されているので使わない。
  - アニメーション: アーマチュアのボーンを動かすアクションを1アクション=1クリップで書き出す。
    素の bake_anim_use_all_actions だとクリップ名が "Rig|Attack" になるため、
    書き出し中だけ一時的な NLA トラックに積み替えて "Attack" のようなアクション名そのままのクリップにする。
"""

import os
import sys

import bpy
from mathutils import Matrix

DEFAULT_RELATIVE_OUT_DIR = os.path.join("Assets", "Project", "3dModel", "origin")
EXPORT_TYPES = {"MESH", "ARMATURE"}
TEMP_TRACK_PREFIX = "__unity_export__"


def _iter_fcurves(action):
    """Blender 4.4+ のレイヤードアクションと旧形式の両方から F-Curve を列挙する。"""
    layers = getattr(action, "layers", None)
    if layers:
        for layer in layers:
            for strip in layer.strips:
                for bag in getattr(strip, "channelbags", []):
                    yield from bag.fcurves
        return
    yield from getattr(action, "fcurves", [])


def _is_armature_action(action):
    return any(fc.data_path.startswith("pose.bones") for fc in _iter_fcurves(action))


def _validate(objects, armatures, actions):
    errors, warnings = [], []
    if len(armatures) > 1:
        errors.append(f"アーマチュアは1ファイル1つまで: {[a.name for a in armatures]}")
    scale_length = bpy.context.scene.unit_settings.scale_length
    if abs(scale_length - 1.0) > 1e-6:
        warnings.append(f"シーンの Unit Scale が {scale_length}(1.0 推奨)")
    for obj in objects:
        if obj.type == "MESH" and any(abs(s - 1.0) > 1e-4 for s in obj.scale):
            warnings.append(f"{obj.name}: スケール未適用 {tuple(round(s, 3) for s in obj.scale)}")
        if obj.type == "MESH" and any(abs(r) > 1e-4 for r in obj.rotation_euler) and obj.parent is None:
            warnings.append(f"{obj.name}: 回転未適用 {tuple(round(r, 3) for r in obj.rotation_euler)}")
    identity = Matrix.Identity(4)
    for arm in armatures:
        if any(abs(a - b) > 1e-4 for ra, rb in zip(arm.matrix_world, identity) for a, b in zip(ra, rb)):
            warnings.append(
                f"{arm.name}: アーマチュアの位置・回転・スケールが未適用。Unity で非一様スケールがあるとメッシュの形が"
                f"Blender とずれる(モリコーで頭が潰れた。2026-10-22 #303)。ボーンとメッシュへ適用してから書き出す")
    for obj in objects:
        # スキンメッシュ(アーマチュアモディファイア付き)は、Unity ではメッシュのノードの位置・回転が無視される。
        # オブジェクトの変換で位置や向きを調整してあっても FBX には出ないので、頂点へ焼き込む必要がある
        if obj.type == "MESH" and any(m.type == "ARMATURE" for m in obj.modifiers):
            basis = obj.matrix_basis
            if any(abs(a - b) > 1e-4 for ra, rb in zip(basis, identity) for a, b in zip(ra, rb)):
                warnings.append(
                    f"{obj.name}: スキンメッシュのオブジェクトに位置・回転・スケールが残っている。Unity では無視されるので、"
                    f"頂点へ適用する(data.transform(matrix_basis) のあと matrix_basis を単位行列に。2026-10-22 #303)")
    names = [a.name for a in actions]
    for name in names:
        if "|" in name or name != name.strip():
            errors.append(f"アクション名に '|' や前後の空白は使えない: '{name}'")
    if armatures and not actions:
        warnings.append("アーマチュアはあるが、ボーンを動かすアクションが1つも無い")
    return errors, warnings


def _scene_report(objects, actions):
    depsgraph = bpy.context.evaluated_depsgraph_get()
    tris = 0
    for obj in objects:
        if obj.type != "MESH":
            continue
        mesh = obj.evaluated_get(depsgraph).to_mesh()
        mesh.calc_loop_triangles()
        tris += len(mesh.loop_triangles)
        obj.evaluated_get(depsgraph).to_mesh_clear()
    clips = [
        {"name": a.name, "frames": [int(a.frame_range[0]), int(a.frame_range[1])]}
        for a in actions
    ]
    return {"objects": [o.name for o in objects], "triangles": tris, "clips": clips}


def export_unity_fbx(name, out_dir=None, dry_run=False):
    """シーン内の MESH/ARMATURE を <out_dir>/<name>.fbx に書き出し、結果を dict で返す。"""
    if out_dir is None:
        raise RuntimeError(f"out_dir を指定する(作業中のリポジトリまたは worktree の {DEFAULT_RELATIVE_OUT_DIR})")
    out_path = os.path.join(out_dir, f"{name}.fbx")

    objects = [o for o in bpy.context.scene.objects if o.type in EXPORT_TYPES and not o.hide_render]
    armatures = [o for o in objects if o.type == "ARMATURE"]
    actions = sorted((a for a in bpy.data.actions if _is_armature_action(a)), key=lambda a: a.name)

    errors, warnings = _validate(objects, armatures, actions)
    result = {"path": out_path, "errors": errors, "warnings": warnings, **_scene_report(objects, actions)}
    if errors or dry_run:
        result["exported"] = False
        return result

    os.makedirs(out_dir, exist_ok=True)
    rig = armatures[0] if armatures else None
    anim_data = rig.animation_data_create() if rig and actions else None
    saved = None
    if anim_data is not None:
        saved = {
            "action": anim_data.action,
            "slot": getattr(anim_data, "action_slot", None),
            "mute": [(t, t.mute) for t in anim_data.nla_tracks],
            "strip_names": [(s, s.name) for t in anim_data.nla_tracks for s in t.strips],
        }
        for track, _ in saved["mute"]:
            track.mute = True
        # ストリップ名は AnimData 内で一意になるよう自動で連番が付くため、
        # 既存ストリップがアクション名と同名だとクリップ名が "JumpIn.001" のようになる。書き出し中だけ退避する。
        for i, (strip, _) in enumerate(saved["strip_names"]):
            strip.name = f"{TEMP_TRACK_PREFIX}saved{i}"
        anim_data.action = None
        for action in actions:
            track = anim_data.nla_tracks.new()
            track.name = TEMP_TRACK_PREFIX + action.name
            strip = track.strips.new(action.name, int(action.frame_range[0]), action)
            strip.name = action.name
    try:
        bpy.ops.export_scene.fbx(
            filepath=out_path,
            use_selection=False,
            object_types=EXPORT_TYPES,
            apply_scale_options="FBX_SCALE_ALL",
            axis_forward="-Z",
            axis_up="Y",
            use_space_transform=True,
            bake_space_transform=rig is None,
            use_mesh_modifiers=True,
            mesh_smooth_type="FACE",
            add_leaf_bones=False,
            use_armature_deform_only=True,
            primary_bone_axis="Y",
            secondary_bone_axis="X",
            bake_anim=bool(actions),
            bake_anim_use_all_actions=False,
            bake_anim_use_nla_strips=bool(actions),
            bake_anim_force_startend_keying=True,
            bake_anim_simplify_factor=0.0,
            path_mode="AUTO",
        )
    finally:
        if anim_data is not None:
            for track in [t for t in anim_data.nla_tracks if t.name.startswith(TEMP_TRACK_PREFIX)]:
                anim_data.nla_tracks.remove(track)
            for track, mute in saved["mute"]:
                track.mute = mute
            for strip, name in saved["strip_names"]:
                strip.name = name
            anim_data.action = saved["action"]
            if saved["slot"] is not None:
                anim_data.action_slot = saved["slot"]
    result["exported"] = True
    return result


def _main(argv):
    import argparse
    import json

    parser = argparse.ArgumentParser(prog="export_unity_fbx")
    parser.add_argument("--name", required=True)
    parser.add_argument("--out-dir", required=True)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    result = export_unity_fbx(args.name, args.out_dir, args.dry_run)
    print("EXPORT_RESULT " + json.dumps(result, ensure_ascii=False))
    if result["errors"]:
        sys.exit(1)


if __name__ == "__main__":
    _main(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
