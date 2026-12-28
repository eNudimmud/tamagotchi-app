using System;
using System.IO;
using System.Linq;
using Apot.Autonomous;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace Apot.EditorTools
{
    /// <summary>
    /// QA captures for autonomous life v1: Apot posed by sampling Bender's clips with AnimationClip.SampleAnimation
    /// (no T-pose). Opens Grenier_v39_URP, never bakes lightmaps, never saves the scene (poses are discarded on close).
    /// Output: $APOT_SHOTS_DIR (default /tmp/urp_v39_autonomous_v1_shots).
    /// </summary>
    public static class ApotAutonomousQA
    {
        private const string ScenePath = "Assets/Apot/Scenes/Grenier_v39_URP.unity";

        [MenuItem("Apot/Autonomous v1/Capture QA shots")]
        public static void CaptureQA()
        {
            string dir = Environment.GetEnvironmentVariable("APOT_SHOTS_DIR");
            if (string.IsNullOrEmpty(dir)) dir = "/tmp/urp_v39_autonomous_v1_shots";
            Directory.CreateDirectory(dir);

            var scene = EditorSceneManager.OpenScene(ScenePath, OpenSceneMode.Single);
            var apot = GameObject.Find("Apot");
            if (apot == null) { Debug.LogError("[ApotQA] Scene instance 'Apot' not found."); return; }

            var idle = ApotAnimatorSetup.FindClip(ApotAnimatorSetup.ClipIdle);
            var walk = ApotAnimatorSetup.FindClip(ApotAnimatorSetup.ClipWalk);
            var sit = ApotAnimatorSetup.FindClip(ApotAnimatorSetup.ClipSit);
            var look = ApotAnimatorSetup.FindClip(ApotAnimatorSetup.ClipLook);
            foreach (var c in new[] { idle, walk, sit, look })
                if (c != null) Debug.Log($"[ApotQA] clip {c.name} length={c.length:F2}s fps={c.frameRate} human={c.isHumanMotion} legacy={c.legacy}");
            if (idle == null || walk == null || sit == null || look == null)
                Debug.LogWarning($"[ApotQA] missing clips idle={idle != null} walk={walk != null} sit={sit != null} look={look != null}");

            var animator = apot.GetComponentInChildren<Animator>(true);
            Debug.Log($"[ApotQA] Animator present={animator != null} controller={(animator != null && animator.runtimeAnimatorController != null ? animator.runtimeAnimatorController.name : "none")} avatarHuman={(animator != null && animator.avatar != null && animator.avatar.isHuman)}");

            Vector3 startPos = apot.transform.position;
            Quaternion startRot = apot.transform.rotation;
            var face = apot.GetComponent<ApotFacialController>();

            var camGo = new GameObject("QA_AutonomousV1_Cam");
            var cam = camGo.AddComponent<Camera>();
            cam.nearClipPlane = 0.05f;
            cam.farClipPlane = 60f;
            cam.allowHDR = true;
            var uac = cam.GetUniversalAdditionalCameraData();
            if (uac != null)
            {
                uac.renderPostProcessing = true;
                uac.antialiasing = AntialiasingMode.SubpixelMorphologicalAntiAliasing;
                uac.antialiasingQuality = AntialiasingQuality.High;
            }

            try
            {
                // 1. Idle breathing, salon, from the entry side.
                ResetApot(apot, startPos, startRot);
                Sample(apot, idle, 0.5f);
                LogPose(apot, "idle");
                cam.fieldOfView = 40f;
                Vector3 p = apot.transform.position;
                TakeShot(cam, dir, "01_apot_idle_salon", p + new Vector3(1.35f, 0.95f, -0.25f), p + Vector3.up * 0.5f);

                // 2. Sit idle on the floor cushion.
                var cushion = FindSpot("Sit_FloorCushion");
                Vector3 sitPos = cushion != null ? cushion.ApproachPosition : new Vector3(-5.25f, 0f, -0.40f);
                apot.transform.position = sitPos;
                if (cushion != null)
                {
                    Vector3 d = cushion.GetFacingDirection(sitPos);
                    apot.transform.rotation = Quaternion.LookRotation(d, Vector3.up);
                }
                Sample(apot, sit, 0.5f);
                LogPose(apot, "sit");
                cam.fieldOfView = 38f;
                Vector3 sp = apot.transform.position;
                Vector3 fwd = apot.transform.forward;
                Vector3 right = apot.transform.right;
                TakeShot(cam, dir, "02_apot_sit_cushion", sp + fwd * 1.25f + right * 0.75f + Vector3.up * 0.75f, sp + Vector3.up * 0.35f);

                // 3. LookAround curious close-up.
                ResetApot(apot, startPos, startRot);
                Sample(apot, look, 0.45f);
                LogPose(apot, "lookaround");
                if (face != null) { face.Initialize(); face.SetExpression(ApotExpression.Curious); face.SnapExpression(); }
                cam.fieldOfView = 30f;
                Vector3 lp = apot.transform.position;
                Vector3 lf = apot.transform.forward;
                Vector3 lr = apot.transform.right;
                TakeShot(cam, dir, "03_apot_lookaround_closeup", lp + lf * 1.05f + lr * 0.25f + Vector3.up * 0.72f, lp + Vector3.up * 0.66f);

                // 4. Walk in place, salon overview.
                ResetApot(apot, startPos, startRot);
                if (face != null) { face.SetExpression(ApotExpression.Neutral); face.SnapExpression(); }
                Sample(apot, walk, 0.25f);
                LogPose(apot, "walk");
                cam.fieldOfView = 50f;
                TakeShot(cam, dir, "04_apot_walk_salon", new Vector3(-4.35f, 1.15f, 0.20f), new Vector3(-6.6f, 0.55f, -0.30f));
            }
            finally
            {
                UnityEngine.Object.DestroyImmediate(camGo);
                // Scene intentionally NOT saved: sampled poses and temporary placement are discarded.
            }
            Debug.Log("[ApotQA] captures written to " + dir + " (scene not saved)");
        }

        private static AtticSpot FindSpot(string id)
        {
            return UnityEngine.Object.FindObjectsByType<AtticSpot>(FindObjectsInactive.Include, FindObjectsSortMode.None)
                .FirstOrDefault(s => s.Id == id);
        }

        private static void ResetApot(GameObject apot, Vector3 pos, Quaternion rot)
        {
            apot.transform.position = pos;
            apot.transform.rotation = rot;
        }

        private static void Sample(GameObject apot, AnimationClip clip, float normalizedTime)
        {
            if (clip == null) { Debug.LogWarning("[ApotQA] clip missing; pose not sampled"); return; }
            float t = Mathf.Clamp01(normalizedTime) * clip.length;
            clip.SampleAnimation(apot, t);
            Debug.Log($"[ApotQA] sampled {clip.name} at {t:F2}s");
        }

        private static void LogPose(GameObject apot, string label)
        {
            var animator = apot.GetComponentInChildren<Animator>(true);
            var rends = apot.GetComponentsInChildren<SkinnedMeshRenderer>(false);
            Bounds b = new Bounds(apot.transform.position, Vector3.zero);
            bool has = false;
            foreach (var r in rends) { if (!has) { b = r.bounds; has = true; } else b.Encapsulate(r.bounds); }
            string bones = "";
            if (animator != null && animator.isHuman)
            {
                var lh = animator.GetBoneTransform(HumanBodyBones.LeftHand);
                var lf = animator.GetBoneTransform(HumanBodyBones.LeftFoot);
                var hips = animator.GetBoneTransform(HumanBodyBones.Hips);
                bones = $" hipsY={(hips != null ? hips.position.y : -1f):F3} handL={(lh != null ? lh.position.ToString("F2") : "?")} footL={(lf != null ? lf.position.ToString("F2") : "?")}";
            }
            Debug.Log($"[ApotQA] pose {label}: root={apot.transform.position.ToString("F2")} boundsY=[{b.min.y:F3},{b.max.y:F3}]{bones}");
        }

        private static void TakeShot(Camera cam, string dir, string name, Vector3 pos, Vector3 target)
        {
            cam.transform.position = pos;
            cam.transform.LookAt(target);
            foreach (var mb in UnityEngine.Object.FindObjectsByType<MonoBehaviour>(FindObjectsInactive.Exclude, FindObjectsSortMode.None))
            {
                if (mb == null || mb.GetType().Name != "ApotPlanarMirror") continue;
                var m = mb.GetType().GetMethod("RenderForCamera");
                if (m != null) m.Invoke(mb, new object[] { cam });
            }
            const int w = 1600, h = 1000;
            var rt = new RenderTexture(w, h, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB);
            cam.targetTexture = rt;
            cam.Render();
            RenderTexture.active = rt;
            var tex = new Texture2D(w, h, TextureFormat.RGB24, false);
            tex.ReadPixels(new Rect(0, 0, w, h), 0, 0);
            tex.Apply();
            File.WriteAllBytes(Path.Combine(dir, name + ".png"), tex.EncodeToPNG());
            cam.targetTexture = null;
            RenderTexture.active = null;
            rt.Release();
            UnityEngine.Object.DestroyImmediate(rt);
            UnityEngine.Object.DestroyImmediate(tex);
            Debug.Log("[ApotQA] shot " + name);
        }
    }
}
