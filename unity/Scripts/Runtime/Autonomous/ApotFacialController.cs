using System;
using System.Collections.Generic;
using UnityEngine;

namespace Apot.Autonomous
{
    /// <summary>Expression presets driven by <see cref="ApotFacialController"/>.</summary>
    public enum ApotExpression
    {
        Neutral = 0,
        Curious = 1,
        Happy = 2,
        Focused = 3,
        Sleepy = 4,
        Surprised = 5,
    }

    /// <summary>
    /// Drives the 48 BlendShapes of Apot_Body (avatar v1.2, Apot_Tripo35_Rigged_Emotions_v1_2)
    /// and the hood up/down switch.
    ///
    /// Exact BlendShape names read from the v1.2 GLB/FBX (Apot_Body_Mesh):
    /// Blink_L, Blink_R, Squint_L, Squint_R, EyeWide_L, EyeWide_R, LookUp, LookDown, LookLeft, LookRight,
    /// BrowUp_L, BrowUp_R, BrowDown_L, BrowDown_R, BrowInnerUp, BrowFurrow, Crests_Flair, Crests_Relax,
    /// Ears_Back, Ears_Perked, Mouth_Smile, Mouth_BigSmile, Mouth_Frown, Mouth_Open, Mouth_Laugh, Mouth_O,
    /// Mouth_A, Mouth_E, Mouth_M, Mouth_LipPout, Mouth_Yawn, Tongue_Out, Expr_Joy, Expr_BigHappiness,
    /// Expr_Laugh, Expr_Surprise, Expr_Sadness, Expr_Anger, Expr_Rage, Expr_Disgust, Expr_Fear,
    /// Expr_Curiosity, Expr_Wink, Expr_Mischief, Expr_Yawn, Expr_Sleepy, Expr_Love, Expr_Doubt.
    ///
    /// Resolution is tolerant (exact, case-insensitive, then suffix after '.'/':' and separators
    /// '_' '-' ' ' ignored) and every missing name is reported once at init; nothing is invented.
    /// One writer per BlendShape: this component owns the face. Weights are 0..100.
    /// </summary>
    [DisallowMultipleComponent]
    public sealed class ApotFacialController : MonoBehaviour
    {
        public const string BodyRendererName = "Apot_Body";
        public const string HoodUpName = "Apot_Hood_Up";
        public const string HoodDownName = "Apot_Hood_Down";
        public const int ExpectedBlendShapeCount = 48;

        /// <summary>The 48 names of Apot_Body v1.2, in mesh order.</summary>
        public static readonly string[] ExpectedBlendShapeNames =
        {
            "Blink_L", "Blink_R", "Squint_L", "Squint_R", "EyeWide_L", "EyeWide_R",
            "LookUp", "LookDown", "LookLeft", "LookRight",
            "BrowUp_L", "BrowUp_R", "BrowDown_L", "BrowDown_R", "BrowInnerUp", "BrowFurrow",
            "Crests_Flair", "Crests_Relax", "Ears_Back", "Ears_Perked",
            "Mouth_Smile", "Mouth_BigSmile", "Mouth_Frown", "Mouth_Open", "Mouth_Laugh",
            "Mouth_O", "Mouth_A", "Mouth_E", "Mouth_M", "Mouth_LipPout", "Mouth_Yawn", "Tongue_Out",
            "Expr_Joy", "Expr_BigHappiness", "Expr_Laugh", "Expr_Surprise", "Expr_Sadness", "Expr_Anger",
            "Expr_Rage", "Expr_Disgust", "Expr_Fear", "Expr_Curiosity", "Expr_Wink", "Expr_Mischief",
            "Expr_Yawn", "Expr_Sleepy", "Expr_Love", "Expr_Doubt",
        };

        // Channels this controller writes (all from the list above).
        private const string BlinkL = "Blink_L";
        private const string BlinkR = "Blink_R";
        private const string SquintL = "Squint_L";
        private const string SquintR = "Squint_R";
        private const string EyeWideL = "EyeWide_L";
        private const string EyeWideR = "EyeWide_R";
        private const string BrowUpL = "BrowUp_L";
        private const string BrowUpR = "BrowUp_R";
        private const string BrowDownL = "BrowDown_L";
        private const string BrowDownR = "BrowDown_R";
        private const string BrowInnerUp = "BrowInnerUp";
        private const string EarsBack = "Ears_Back";
        private const string EarsPerked = "Ears_Perked";
        private const string MouthSmile = "Mouth_Smile";
        private const string MouthO = "Mouth_O";
        private const string ExprJoy = "Expr_Joy";
        private const string ExprSurprise = "Expr_Surprise";
        private const string ExprCuriosity = "Expr_Curiosity";
        private const string ExprSleepy = "Expr_Sleepy";

        [Serializable]
        public struct ShapeWeight
        {
            public string shape;
            [Range(0f, 100f)] public float weight;
            public ShapeWeight(string shape, float weight) { this.shape = shape; this.weight = weight; }
        }

        [Header("Renderers")]
        [SerializeField] private SkinnedMeshRenderer bodyRenderer;
        [SerializeField] private GameObject hoodUpObject;
        [SerializeField] private GameObject hoodDownObject;
        [SerializeField] private bool hoodUp = true;

        [Header("Blink")]
        [SerializeField] private bool autoBlink = true;
        [SerializeField, Min(0.1f)] private float blinkIntervalMin = 2.5f;
        [SerializeField, Min(0.1f)] private float blinkIntervalMax = 6f;
        [SerializeField, Range(0f, 1f)] private float doubleBlinkChance = 0.18f;
        [SerializeField, Min(0.01f)] private float blinkCloseSeconds = 0.07f;
        [SerializeField, Min(0f)] private float blinkHoldSeconds = 0.03f;
        [SerializeField, Min(0.01f)] private float blinkOpenSeconds = 0.14f;
        [SerializeField, Min(0f)] private float doubleBlinkGapSeconds = 0.09f;
        [SerializeField] private int randomSeed = 0;

        [Header("Expressions")]
        [SerializeField] private ApotExpression initialExpression = ApotExpression.Neutral;
        [SerializeField, Min(0.01f)] private float expressionSmoothTime = 0.35f;
        [SerializeField, Min(1f)] private float expressionMaxSpeed = 400f;

        // Resolved indices: channel name -> mesh index (-1 = missing).
        private readonly Dictionary<string, int> _index = new Dictionary<string, int>(StringComparer.Ordinal);
        private readonly List<string> _missing = new List<string>();
        private readonly List<string> _driven = new List<string>();

        // Expression layers: current and target weights per driven channel.
        private readonly Dictionary<string, float> _current = new Dictionary<string, float>(StringComparer.Ordinal);
        private readonly Dictionary<string, float> _target = new Dictionary<string, float>(StringComparer.Ordinal);
        private readonly Dictionary<string, float> _velocity = new Dictionary<string, float>(StringComparer.Ordinal);

        private System.Random _rng;
        private float _blinkTimer;
        private float _blinkPhaseTime;
        private int _blinkPhase; // 0 idle, 1 closing, 2 hold, 3 opening, 4 gap before second blink
        private int _blinksRemaining;
        private float _blinkWeight;
        private bool _initialized;
        private bool _hoodResolved;
        private ApotExpression _expression;
        // Optional Apot.World.ApotHoodToggle, resolved by type name so this file compiles even if that script is absent.
        private Component _hoodToggle;

        public SkinnedMeshRenderer BodyRenderer => bodyRenderer;
        public ApotExpression CurrentExpression => _expression;
        public bool IsHoodUp => hoodUp;
        public bool IsBlinking => _blinkPhase != 0;
        public float BlinkWeight => _blinkWeight;
        public IReadOnlyList<string> MissingBlendShapes => _missing;
        public int ResolvedBlendShapeCount => _index.Count - _missing.Count;
        public int MeshBlendShapeCount => bodyRenderer != null && bodyRenderer.sharedMesh != null ? bodyRenderer.sharedMesh.blendShapeCount : 0;

        private void Awake()
        {
            Initialize();
        }

        private void OnEnable()
        {
            if (!_initialized) Initialize();
        }

        /// <summary>Resolve renderer, hood objects and BlendShape indices. Safe to call repeatedly.</summary>
        public void Initialize()
        {
            ResolveReferences();
            _rng = randomSeed != 0 ? new System.Random(randomSeed) : new System.Random(unchecked(Environment.TickCount * 31 + GetHashCode()));
            BuildIndex();
            _expression = initialExpression;
            ApplyPresetTargets(_expression);
            foreach (var kv in _target) _current[kv.Key] = kv.Value;
            ScheduleNextBlink();
            _initialized = true;
            ApplyToMesh();
            ApplyHood();
        }

        private void ResolveReferences()
        {
            var smrs = GetComponentsInChildren<SkinnedMeshRenderer>(true);
            if (bodyRenderer == null)
            {
                foreach (var s in smrs) if (s.name == BodyRendererName) { bodyRenderer = s; break; }
                if (bodyRenderer == null)
                    foreach (var s in smrs) if (s.sharedMesh != null && s.sharedMesh.blendShapeCount > 0) { bodyRenderer = s; break; }
            }
            foreach (var t in GetComponentsInChildren<Transform>(true))
            {
                if (hoodUpObject == null && t.name == HoodUpName) hoodUpObject = t.gameObject;
                if (hoodDownObject == null && t.name == HoodDownName) hoodDownObject = t.gameObject;
            }
            _hoodToggle = FindHoodToggle();
            // Only adopt the current hood state on the first resolution; later calls (SetHoodUp)
            // must keep the requested value.
            if (_hoodResolved) return;
            _hoodResolved = true;
            if (_hoodToggle != null)
            {
                var p = _hoodToggle.GetType().GetProperty("IsHoodUp");
                if (p != null && p.PropertyType == typeof(bool)) hoodUp = (bool)p.GetValue(_hoodToggle);
            }
            else if (hoodUpObject != null) hoodUp = hoodUpObject.activeSelf;
        }

        private void BuildIndex()
        {
            _index.Clear();
            _missing.Clear();
            _driven.Clear();
            Mesh mesh = bodyRenderer != null ? bodyRenderer.sharedMesh : null;
            if (mesh == null)
            {
                Debug.LogWarning("[ApotFacial] Apot_Body SkinnedMeshRenderer not found; facial animation disabled.", this);
                return;
            }

            var meshNames = new string[mesh.blendShapeCount];
            for (int i = 0; i < meshNames.Length; i++) meshNames[i] = mesh.GetBlendShapeName(i);

            foreach (var expected in ExpectedBlendShapeNames)
            {
                int idx = ResolveIndex(meshNames, expected);
                _index[expected] = idx;
                if (idx < 0) _missing.Add(expected);
            }

            string[] driven =
            {
                SquintL, SquintR, EyeWideL, EyeWideR, BrowUpL, BrowUpR, BrowDownL, BrowDownR, BrowInnerUp,
                EarsBack, EarsPerked, MouthSmile, MouthO, ExprJoy, ExprSurprise, ExprCuriosity, ExprSleepy,
            };
            foreach (var d in driven)
            {
                _driven.Add(d);
                if (!_current.ContainsKey(d)) _current[d] = 0f;
                if (!_target.ContainsKey(d)) _target[d] = 0f;
                _velocity[d] = 0f;
            }

            if (mesh.blendShapeCount != ExpectedBlendShapeCount)
                Debug.LogWarning($"[ApotFacial] Apot_Body has {mesh.blendShapeCount} BlendShapes, expected {ExpectedBlendShapeCount} (v1.2).", this);
            if (_missing.Count > 0)
                Debug.LogWarning("[ApotFacial] Missing BlendShapes: " + string.Join(", ", _missing), this);
            else
                Debug.Log($"[ApotFacial] Mapped {ExpectedBlendShapeCount}/{ExpectedBlendShapeCount} BlendShapes on {bodyRenderer.name}.", this);
        }

        /// <summary>Exact, then case-insensitive, then normalized suffix match. -1 if absent.</summary>
        public static int ResolveIndex(string[] meshNames, string wanted)
        {
            if (meshNames == null || string.IsNullOrEmpty(wanted)) return -1;
            for (int i = 0; i < meshNames.Length; i++)
                if (string.Equals(meshNames[i], wanted, StringComparison.Ordinal)) return i;
            for (int i = 0; i < meshNames.Length; i++)
                if (string.Equals(meshNames[i], wanted, StringComparison.OrdinalIgnoreCase)) return i;
            string w = Normalize(wanted);
            for (int i = 0; i < meshNames.Length; i++)
            {
                string n = meshNames[i] ?? string.Empty;
                int cut = Math.Max(n.LastIndexOf('.'), n.LastIndexOf(':'));
                string suffix = cut >= 0 && cut < n.Length - 1 ? n.Substring(cut + 1) : n;
                if (Normalize(suffix) == w) return i;
            }
            return -1;
        }

        private static string Normalize(string s)
        {
            var sb = new System.Text.StringBuilder(s.Length);
            foreach (char c in s)
            {
                if (c == '_' || c == '-' || c == ' ') continue;
                sb.Append(char.ToLowerInvariant(c));
            }
            return sb.ToString();
        }

        public bool HasBlendShape(string name) => _index.TryGetValue(name, out int i) && i >= 0;

        public int GetBlendShapeIndex(string name) => _index.TryGetValue(name, out int i) ? i : -1;

        private void Update()
        {
            Tick(Time.deltaTime);
        }

        /// <summary>Advance blinking and expression smoothing. Public for tests and external clocks.</summary>
        public void Tick(float dt)
        {
            if (!_initialized) Initialize();
            if (dt <= 0f) return;
            if (autoBlink) TickBlink(dt);

            for (int i = 0; i < _driven.Count; i++)
            {
                string k = _driven[i];
                float cur = _current[k];
                float tgt = _target[k];
                float vel = _velocity[k];
                cur = Mathf.SmoothDamp(cur, tgt, ref vel, expressionSmoothTime, expressionMaxSpeed, dt);
                if (Mathf.Abs(cur - tgt) < 0.05f && Mathf.Abs(vel) < 0.5f) { cur = tgt; vel = 0f; }
                _current[k] = cur;
                _velocity[k] = vel;
            }
            ApplyToMesh();
        }

        // ---------------- expressions ----------------

        public void SetExpression(ApotExpression expression)
        {
            if (!_initialized) Initialize();
            _expression = expression;
            ApplyPresetTargets(expression);
        }

        /// <summary>Snap immediately to the current preset (no smoothing), e.g. for captures.</summary>
        public void SnapExpression()
        {
            foreach (var k in _driven) { _current[k] = _target[k]; _velocity[k] = 0f; }
            ApplyToMesh();
        }

        public float GetExpressionWeight(string shape) => _current.TryGetValue(shape, out float v) ? v : 0f;

        /// <summary>Preset table. Uses only names from <see cref="ExpectedBlendShapeNames"/>.</summary>
        public static ShapeWeight[] GetPreset(ApotExpression e)
        {
            switch (e)
            {
                case ApotExpression.Curious:
                    return new[]
                    {
                        new ShapeWeight(ExprCuriosity, 70f), new ShapeWeight(BrowUpL, 25f), new ShapeWeight(BrowUpR, 40f),
                        new ShapeWeight(EyeWideL, 15f), new ShapeWeight(EyeWideR, 15f), new ShapeWeight(EarsPerked, 45f),
                        new ShapeWeight(MouthSmile, 10f),
                    };
                case ApotExpression.Happy:
                    return new[]
                    {
                        new ShapeWeight(ExprJoy, 75f), new ShapeWeight(MouthSmile, 45f), new ShapeWeight(SquintL, 20f),
                        new ShapeWeight(SquintR, 20f), new ShapeWeight(EarsPerked, 25f),
                    };
                case ApotExpression.Focused:
                    return new[]
                    {
                        new ShapeWeight(SquintL, 35f), new ShapeWeight(SquintR, 35f), new ShapeWeight(BrowDownL, 25f),
                        new ShapeWeight(BrowDownR, 25f),
                    };
                case ApotExpression.Sleepy:
                    return new[]
                    {
                        new ShapeWeight(ExprSleepy, 80f), new ShapeWeight(BrowInnerUp, 20f), new ShapeWeight(EarsBack, 20f),
                    };
                case ApotExpression.Surprised:
                    return new[]
                    {
                        new ShapeWeight(ExprSurprise, 85f), new ShapeWeight(EyeWideL, 60f), new ShapeWeight(EyeWideR, 60f),
                        new ShapeWeight(BrowUpL, 60f), new ShapeWeight(BrowUpR, 60f), new ShapeWeight(MouthO, 35f),
                        new ShapeWeight(EarsPerked, 50f),
                    };
                default:
                    return Array.Empty<ShapeWeight>();
            }
        }

        private void ApplyPresetTargets(ApotExpression e)
        {
            foreach (var k in _driven) _target[k] = 0f;
            foreach (var sw in GetPreset(e))
                if (_target.ContainsKey(sw.shape)) _target[sw.shape] = Mathf.Clamp(sw.weight, 0f, 100f);
        }

        // ---------------- blink ----------------

        private void ScheduleNextBlink()
        {
            float a = Mathf.Min(blinkIntervalMin, blinkIntervalMax);
            float b = Mathf.Max(blinkIntervalMin, blinkIntervalMax);
            _blinkTimer = Mathf.Lerp(a, b, (float)_rng.NextDouble());
        }

        /// <summary>Force a blink now (single or double).</summary>
        public void TriggerBlink(bool doubleBlink = false)
        {
            if (_blinkPhase != 0) return;
            _blinksRemaining = doubleBlink ? 2 : 1;
            _blinkPhase = 1;
            _blinkPhaseTime = 0f;
        }

        private void TickBlink(float dt)
        {
            if (_blinkPhase == 0)
            {
                _blinkTimer -= dt;
                if (_blinkTimer <= 0f)
                    TriggerBlink(_rng.NextDouble() < doubleBlinkChance);
                if (_blinkPhase == 0) return;
            }

            _blinkPhaseTime += dt;
            switch (_blinkPhase)
            {
                case 1: // fast close, ease-in
                {
                    float t = Mathf.Clamp01(_blinkPhaseTime / blinkCloseSeconds);
                    _blinkWeight = 100f * t * t;
                    if (t >= 1f) { _blinkWeight = 100f; _blinkPhase = 2; _blinkPhaseTime = 0f; }
                    break;
                }
                case 2: // short hold
                {
                    _blinkWeight = 100f;
                    if (_blinkPhaseTime >= blinkHoldSeconds) { _blinkPhase = 3; _blinkPhaseTime = 0f; }
                    break;
                }
                case 3: // soft open, smoothstep
                {
                    float t = Mathf.Clamp01(_blinkPhaseTime / blinkOpenSeconds);
                    float s = t * t * (3f - 2f * t);
                    _blinkWeight = 100f * (1f - s);
                    if (t >= 1f)
                    {
                        _blinkWeight = 0f;
                        _blinksRemaining--;
                        if (_blinksRemaining > 0) { _blinkPhase = 4; _blinkPhaseTime = 0f; }
                        else { _blinkPhase = 0; ScheduleNextBlink(); }
                    }
                    break;
                }
                case 4: // gap between the two blinks of a double blink
                {
                    _blinkWeight = 0f;
                    if (_blinkPhaseTime >= doubleBlinkGapSeconds) { _blinkPhase = 1; _blinkPhaseTime = 0f; }
                    break;
                }
            }
        }

        // ---------------- mesh write ----------------

        private void ApplyToMesh()
        {
            if (bodyRenderer == null || bodyRenderer.sharedMesh == null) return;
            for (int i = 0; i < _driven.Count; i++)
            {
                string k = _driven[i];
                float w = _current[k];
                // Sleepy already closes the lids partly: let the blink take the max, never add.
                SetWeight(k, w);
            }

            float sleepyLids = _current.TryGetValue(ExprSleepy, out float sl) ? sl * 0.35f : 0f;
            float lid = Mathf.Max(_blinkWeight, sleepyLids);
            SetWeight(BlinkL, lid);
            SetWeight(BlinkR, lid);
        }

        private void SetWeight(string shape, float weight)
        {
            if (_index.TryGetValue(shape, out int idx) && idx >= 0)
                bodyRenderer.SetBlendShapeWeight(idx, Mathf.Clamp(weight, 0f, 100f));
        }

        // ---------------- hood ----------------

        /// <summary>
        /// Switch hood up/down by toggling the Apot_Hood_Up / Apot_Hood_Down objects (mutually exclusive).
        /// Delegates to the existing ApotHoodToggle component (Apot.World) when present so both never disagree. Skinning untouched.
        /// </summary>
        public void SetHoodUp(bool up)
        {
            hoodUp = up;
            if (hoodUpObject == null || hoodDownObject == null || (_hoodToggle == null && Application.isPlaying == false))
                ResolveReferences();
            ApplyHood();
        }

        public void ToggleHood() => SetHoodUp(!hoodUp);

        private Component FindHoodToggle()
        {
            foreach (var c in GetComponentsInChildren<MonoBehaviour>(true))
                if (c != null && c.GetType().Name == "ApotHoodToggle") return c;
            return null;
        }

        private void ApplyHood()
        {
            if (_hoodToggle != null)
            {
                var m = _hoodToggle.GetType().GetMethod("SetHoodUp", new[] { typeof(bool) });
                if (m != null)
                {
                    m.Invoke(_hoodToggle, new object[] { hoodUp });
                    return;
                }
            }
            if (hoodUpObject != null && hoodUpObject.activeSelf != hoodUp) hoodUpObject.SetActive(hoodUp);
            if (hoodDownObject != null && hoodDownObject.activeSelf == hoodUp) hoodDownObject.SetActive(!hoodUp);
        }
    }
}
