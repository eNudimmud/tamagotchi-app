using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.Animations;
using UnityEngine;

namespace Apot.EditorTools
{
    /// <summary>
    /// Builds / updates Assets/Apot/Animations/Apot_Animator.controller for Apot's autonomous life and
    /// configures the import of Bender's animation FBXs (Humanoid, avatar copied from
    /// Apot_Tripo35_Rigged_Emotions.fbx, loop + in-place root bake).
    ///
    /// Expected clips (file name OR take name, tolerant match): Apot_Idle_Breathing, Apot_Walk_InPlace,
    /// Apot_Sit_Idle, Apot_LookAround_Curious.
    /// Parameters: float Speed (m/s), bool IsSitting, trigger LookAround.
    ///
    /// Conventions from scenario-unity-animation: idle is its own state; in-place clips driven by script
    /// speed; idle bakes rotation, Y and XZ; transitions ordered, short cross-fades; controller rebuilt
    /// in place so its GUID is kept. Missing clips are tolerated (state created without motion, warning).
    /// </summary>
    public static class ApotAnimatorSetup
    {
        public const string ControllerDir = "Assets/Apot/Animations";
        public const string ControllerPath = ControllerDir + "/Apot_Animator.controller";
        public const string ClipsDir = "Assets/Apot/Art/Apot_v1/Animations";
        public const string CharacterFbx = "Assets/Apot/Art/Apot_v1/Apot_Tripo35_Rigged_Emotions.fbx";

        public const string ClipIdle = "Apot_Idle_Breathing";
        public const string ClipWalk = "Apot_Walk_InPlace";
        public const string ClipSit = "Apot_Sit_Idle";
        public const string ClipLook = "Apot_LookAround_Curious";

        public const string ParamSpeed = "Speed";
        public const string ParamIsSitting = "IsSitting";
        public const string ParamLookAround = "LookAround";

        public const string StateIdle = "Idle";
        public const string StateWalk = "Walk";
        public const string StateSit = "Sit";
        public const string StateLook = "LookAround";

        // Walk starts above this speed (m/s); agent speed is 0.75 m/s.
        public const float WalkThreshold = 0.08f;

        private enum ClipRole { Idle, Locomotion, OneShot }

        [MenuItem("Apot/Autonomous v1/Setup Animator + Clips")]
        public static void SetupAll()
        {
            ConfigureClipImports();
            BuildController();
            AssetDatabase.SaveAssets();
        }

        // ------------------------------------------------------------------ import

        /// <summary>Configure every FBX in ClipsDir. Returns the number of FBX processed.</summary>
        public static int ConfigureClipImports()
        {
            if (!AssetDatabase.IsValidFolder(ClipsDir))
            {
                Debug.LogWarning($"[ApotAnimator] Clip folder {ClipsDir} not found yet (Bender's FBX not delivered); import setup skipped.");
                return 0;
            }

            Avatar sourceAvatar = AssetDatabase.LoadAllAssetsAtPath(CharacterFbx).OfType<Avatar>().FirstOrDefault();
            if (sourceAvatar == null || !sourceAvatar.isValid || !sourceAvatar.isHuman)
                Debug.LogWarning($"[ApotAnimator] Humanoid Avatar not found in {CharacterFbx}; clips will create their own avatar.");

            int count = 0;
            foreach (var guid in AssetDatabase.FindAssets("t:Model", new[] { ClipsDir }))
            {
                string path = AssetDatabase.GUIDToAssetPath(guid);
                if (!path.EndsWith(".fbx", StringComparison.OrdinalIgnoreCase)) continue;
                if (ConfigureClipImport(path, sourceAvatar)) count++;
            }
            Debug.Log($"[ApotAnimator] Clip FBX configured: {count}");
            return count;
        }

        public static bool ConfigureClipImport(string path, Avatar sourceAvatar)
        {
            var mi = AssetImporter.GetAtPath(path) as ModelImporter;
            if (mi == null) return false;

            bool dirty = false;
            if (mi.animationType != ModelImporterAnimationType.Human) { mi.animationType = ModelImporterAnimationType.Human; dirty = true; }
            if (sourceAvatar != null && sourceAvatar.isValid && sourceAvatar.isHuman)
            {
                if (mi.avatarSetup != ModelImporterAvatarSetup.CopyFromOther) { mi.avatarSetup = ModelImporterAvatarSetup.CopyFromOther; dirty = true; }
                if (mi.sourceAvatar != sourceAvatar) { mi.sourceAvatar = sourceAvatar; dirty = true; }
            }
            else if (mi.avatarSetup != ModelImporterAvatarSetup.CreateFromThisModel)
            {
                mi.avatarSetup = ModelImporterAvatarSetup.CreateFromThisModel; dirty = true;
            }
            // Bender's animation-only FBX has the Hips parented to a root named after the file, not "Armature",
            // so Copy From Other fails ("Copied Avatar Rig Configuration mis-match") and no clip is generated.
            // Fall back to Create From This Model: same 49-bone hierarchy, Humanoid mapping from bone names.
            if (mi.avatarSetup == ModelImporterAvatarSetup.CopyFromOther && (HasCopiedAvatarMismatch(path) || mi.sourceAvatar != null))
            {
                Debug.LogWarning("[ApotAnimator] " + path + ": copied avatar rig mismatch; switching to Create From This Model.");
                mi.avatarSetup = ModelImporterAvatarSetup.CreateFromThisModel;
                mi.sourceAvatar = null;
                dirty = true;
            }
            if (!mi.importAnimation) { mi.importAnimation = true; dirty = true; }

            var clips = mi.clipAnimations != null && mi.clipAnimations.Length > 0 ? mi.clipAnimations : mi.defaultClipAnimations;
            string file = Path.GetFileNameWithoutExtension(path);
            for (int i = 0; i < clips.Length; i++)
            {
                var c = clips[i];
                ClipRole role = RoleOf(file, c.name);
                bool loop = role != ClipRole.OneShot;
                if (c.loopTime != loop) { c.loopTime = loop; dirty = true; }
                if (c.loopPose != loop) { c.loopPose = loop; dirty = true; }

                // In-place: bake rotation, Y and XZ into the pose for every role (agent drives the transform).
                if (!c.lockRootRotation) { c.lockRootRotation = true; dirty = true; }
                if (!c.lockRootHeightY) { c.lockRootHeightY = true; dirty = true; }
                if (!c.lockRootPositionXZ) { c.lockRootPositionXZ = true; dirty = true; }
                if (!c.keepOriginalOrientation) { c.keepOriginalOrientation = true; dirty = true; }
                if (!c.keepOriginalPositionY) { c.keepOriginalPositionY = true; dirty = true; }
                if (!c.keepOriginalPositionXZ) { c.keepOriginalPositionXZ = true; dirty = true; }
                if (c.heightFromFeet) { c.heightFromFeet = false; dirty = true; }
                clips[i] = c;
            }
            if (dirty || mi.clipAnimations == null || mi.clipAnimations.Length == 0)
            {
                mi.clipAnimations = clips;
                mi.SaveAndReimport();
            }

            var avatar = AssetDatabase.LoadAllAssetsAtPath(path).OfType<Avatar>().FirstOrDefault();
            Debug.Log($"[ApotAnimator] {path}: human={mi.animationType == ModelImporterAnimationType.Human} avatarSetup={mi.avatarSetup} " +
                      $"avatarValid={(avatar != null && avatar.isValid)} avatarHuman={(avatar != null && avatar.isHuman)} clips={clips.Length}");
            return true;
        }

        private static bool HasCopiedAvatarMismatch(string path)
        {
            var avatar = AssetDatabase.LoadAllAssetsAtPath(path).OfType<Avatar>().FirstOrDefault();
            return !(avatar != null && avatar.isValid && avatar.isHuman);
        }

        private static ClipRole RoleOf(string file, string clip)
        {
            string k = Normalize(file + " " + clip);
            if (k.Contains("lookaround")) return ClipRole.OneShot;
            if (k.Contains("walk")) return ClipRole.Locomotion;
            return ClipRole.Idle; // idle breathing, sit idle: looping
        }

        private static string Normalize(string s)
        {
            var sb = new System.Text.StringBuilder(s.Length);
            foreach (char c in s)
            {
                if (char.IsLetterOrDigit(c)) sb.Append(char.ToLowerInvariant(c));
            }
            return sb.ToString();
        }

        // ------------------------------------------------------------------ clips lookup

        /// <summary>Find a clip whose take name or FBX file name matches the expected name (tolerant).</summary>
        public static AnimationClip FindClip(string expected)
        {
            if (!AssetDatabase.IsValidFolder(ClipsDir)) return null;
            string want = Normalize(expected);
            AnimationClip fallback = null;
            foreach (var guid in AssetDatabase.FindAssets("t:AnimationClip", new[] { ClipsDir }))
            {
                string path = AssetDatabase.GUIDToAssetPath(guid);
                string file = Normalize(Path.GetFileNameWithoutExtension(path));
                foreach (var clip in AssetDatabase.LoadAllAssetsAtPath(path).OfType<AnimationClip>())
                {
                    if (clip.name.StartsWith("__preview__", StringComparison.Ordinal)) continue;
                    if (Normalize(clip.name) == want) return clip;
                    if (fallback == null && file == want) fallback = clip;
                }
            }
            if (fallback == null)
            {
                // loose contains match (e.g. "Armature|Apot_Idle_Breathing")
                foreach (var guid in AssetDatabase.FindAssets("t:AnimationClip", new[] { ClipsDir }))
                {
                    string path = AssetDatabase.GUIDToAssetPath(guid);
                    foreach (var clip in AssetDatabase.LoadAllAssetsAtPath(path).OfType<AnimationClip>())
                    {
                        if (clip.name.StartsWith("__preview__", StringComparison.Ordinal)) continue;
                        if (Normalize(clip.name).Contains(want)) return clip;
                    }
                }
            }
            return fallback;
        }

        // ------------------------------------------------------------------ controller

        public static AnimatorController BuildController()
        {
            EnsureFolder(ControllerDir);
            var ac = AssetDatabase.LoadAssetAtPath<AnimatorController>(ControllerPath);
            if (ac == null) ac = AnimatorController.CreateAnimatorControllerAtPath(ControllerPath);

            // Clear in place (GUID kept).
            foreach (var sub in AssetDatabase.LoadAllAssetsAtPath(ControllerPath))
            {
                if (sub == null || sub == ac) continue;
                if (sub is AnimatorStateMachine || sub is AnimatorState || sub is AnimatorStateTransition ||
                    sub is AnimatorTransition || sub is BlendTree)
                    UnityEngine.Object.DestroyImmediate(sub, true);
            }
            ac.parameters = Array.Empty<AnimatorControllerParameter>();
            ac.layers = Array.Empty<AnimatorControllerLayer>();

            ac.AddParameter(ParamSpeed, AnimatorControllerParameterType.Float);
            ac.AddParameter(ParamIsSitting, AnimatorControllerParameterType.Bool);
            ac.AddParameter(ParamLookAround, AnimatorControllerParameterType.Trigger);
            ac.AddLayer("Base Layer");

            var layers = ac.layers;
            var sm = layers[0].stateMachine;
            sm.name = "Base Layer";

            var idleClip = FindClip(ClipIdle);
            var walkClip = FindClip(ClipWalk);
            var sitClip = FindClip(ClipSit);
            var lookClip = FindClip(ClipLook);

            var idle = sm.AddState(StateIdle, new Vector3(300, 0, 0));
            var walk = sm.AddState(StateWalk, new Vector3(300, 120, 0));
            var sit = sm.AddState(StateSit, new Vector3(600, 0, 0));
            var look = sm.AddState(StateLook, new Vector3(0, 0, 0));
            idle.motion = idleClip;
            walk.motion = walkClip;
            sit.motion = sitClip;
            look.motion = lookClip;
            idle.writeDefaultValues = true;
            sm.defaultState = idle;
            layers[0].stateMachine = sm;
            ac.layers = layers;

            // Idle <-> Walk on Speed (gameplay units, m/s), no exit time.
            var toWalk = idle.AddTransition(walk);
            toWalk.hasExitTime = false; toWalk.hasFixedDuration = true; toWalk.duration = 0.20f;
            toWalk.AddCondition(AnimatorConditionMode.Greater, WalkThreshold, ParamSpeed);
            toWalk.AddCondition(AnimatorConditionMode.IfNot, 0f, ParamIsSitting);

            var toIdle = walk.AddTransition(idle);
            toIdle.hasExitTime = false; toIdle.hasFixedDuration = true; toIdle.duration = 0.25f;
            toIdle.AddCondition(AnimatorConditionMode.Less, WalkThreshold, ParamSpeed);

            // Sit from Idle or Walk.
            var idleToSit = idle.AddTransition(sit);
            idleToSit.hasExitTime = false; idleToSit.hasFixedDuration = true; idleToSit.duration = 0.35f;
            idleToSit.AddCondition(AnimatorConditionMode.If, 0f, ParamIsSitting);

            var walkToSit = walk.AddTransition(sit);
            walkToSit.hasExitTime = false; walkToSit.hasFixedDuration = true; walkToSit.duration = 0.35f;
            walkToSit.AddCondition(AnimatorConditionMode.If, 0f, ParamIsSitting);

            var sitToIdle = sit.AddTransition(idle);
            sitToIdle.hasExitTime = false; sitToIdle.hasFixedDuration = true; sitToIdle.duration = 0.40f;
            sitToIdle.AddCondition(AnimatorConditionMode.IfNot, 0f, ParamIsSitting);

            // LookAround curious: one-shot from Idle, returns after the clip.
            var idleToLook = idle.AddTransition(look);
            idleToLook.hasExitTime = false; idleToLook.hasFixedDuration = true; idleToLook.duration = 0.25f;
            idleToLook.AddCondition(AnimatorConditionMode.If, 0f, ParamLookAround);
            idleToLook.AddCondition(AnimatorConditionMode.IfNot, 0f, ParamIsSitting);

            var lookToIdle = look.AddTransition(idle);
            lookToIdle.hasExitTime = true; lookToIdle.exitTime = 0.90f; lookToIdle.hasFixedDuration = true; lookToIdle.duration = 0.25f;

            var lookToWalk = look.AddTransition(walk);
            lookToWalk.hasExitTime = false; lookToWalk.hasFixedDuration = true; lookToWalk.duration = 0.20f;
            lookToWalk.AddCondition(AnimatorConditionMode.Greater, WalkThreshold, ParamSpeed);

            EditorUtility.SetDirty(ac);
            AssetDatabase.SaveAssets();

            var missing = new List<string>();
            if (idleClip == null) missing.Add(ClipIdle);
            if (walkClip == null) missing.Add(ClipWalk);
            if (sitClip == null) missing.Add(ClipSit);
            if (lookClip == null) missing.Add(ClipLook);
            if (missing.Count > 0)
                Debug.LogWarning("[ApotAnimator] Controller written with missing clips (states left empty, re-run after import): " + string.Join(", ", missing));
            Debug.Log($"[ApotAnimator] Controller ready: {ControllerPath} states=4 params=Speed,IsSitting,LookAround missingClips={missing.Count}");
            return ac;
        }

        private static void EnsureFolder(string path)
        {
            if (AssetDatabase.IsValidFolder(path)) return;
            string parent = Path.GetDirectoryName(path)?.Replace('\\', '/');
            string leaf = Path.GetFileName(path);
            if (!string.IsNullOrEmpty(parent) && !AssetDatabase.IsValidFolder(parent)) EnsureFolder(parent);
            AssetDatabase.CreateFolder(parent, leaf);
        }
    }
}
