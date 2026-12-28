using System.Collections.Generic;
using System.Linq;
using Apot.Autonomous;
using NUnit.Framework;
using UnityEditor;
using UnityEditor.Animations;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.AI;

namespace Apot.Tests
{
    /// <summary>
    /// EditMode checks for the autonomous-life setup (run after Apot.EditorTools.AtticNavMeshSetup.SetupAll).
    /// Scene-dependent checks open Grenier_v39_URP additively and close it without saving.
    /// </summary>
    public class ApotAutonomousTests
    {
        private const string ScenePath = "Assets/Apot/Scenes/Grenier_v39_URP.unity";
        private const string ControllerPath = "Assets/Apot/Animations/Apot_Animator.controller";
        private const string AvatarFbx = "Assets/Apot/Art/Apot_v1/Apot_Tripo35_Rigged_Emotions.fbx";

        private readonly List<GameObject> _spawned = new List<GameObject>();

        [TearDown]
        public void TearDown()
        {
            foreach (var go in _spawned) if (go != null) Object.DestroyImmediate(go);
            _spawned.Clear();
        }

        private GameObject Spawn(string name)
        {
            var go = new GameObject(name);
            _spawned.Add(go);
            return go;
        }

        private static GameObject FindApotInScene(UnityEngine.SceneManagement.Scene scene)
        {
            foreach (var root in scene.GetRootGameObjects())
            {
                if (root.name == "Apot") return root;
                foreach (var t in root.GetComponentsInChildren<Transform>(true))
                    if (t.name == "Apot") return t.gameObject;
            }
            return null;
        }

        private static T WithSceneApot<T>(System.Func<GameObject, T> f)
        {
            var scene = EditorSceneManager.OpenScene(ScenePath, OpenSceneMode.Additive);
            try
            {
                var apot = FindApotInScene(scene);
                Assert.IsNotNull(apot, "Scene instance 'Apot' not found in " + ScenePath);
                return f(apot);
            }
            finally
            {
                EditorSceneManager.CloseScene(scene, true);
            }
        }

        // ---------------- BlendShapes ----------------

        [Test]
        public void ExpectedBlendShapeList_Has48UniqueV12Names()
        {
            var names = ApotFacialController.ExpectedBlendShapeNames;
            Assert.AreEqual(48, names.Length);
            Assert.AreEqual(48, names.Distinct().Count());
            CollectionAssert.Contains(names, "Blink_L");
            CollectionAssert.Contains(names, "Blink_R");
            CollectionAssert.Contains(names, "Expr_Curiosity");
            CollectionAssert.Contains(names, "Expr_Sleepy");
            CollectionAssert.Contains(names, "Expr_Surprise");
        }

        [Test]
        public void AvatarV12_ContainsEveryExpectedBlendShape()
        {
            var meshes = AssetDatabase.LoadAllAssetsAtPath(AvatarFbx).OfType<Mesh>().ToArray();
            if (meshes.Length == 0) Assert.Ignore("Avatar FBX not present: " + AvatarFbx);
            var body = meshes.FirstOrDefault(m => m.blendShapeCount > 0);
            Assert.IsNotNull(body, "No mesh with BlendShapes in " + AvatarFbx);
            var meshNames = Enumerable.Range(0, body.blendShapeCount).Select(body.GetBlendShapeName).ToArray();
            var missing = ApotFacialController.ExpectedBlendShapeNames
                .Where(n => ApotFacialController.ResolveIndex(meshNames, n) < 0).ToArray();
            Assert.IsEmpty(missing, "BlendShapes missing on avatar: " + string.Join(", ", missing));
            Assert.AreEqual(48, body.blendShapeCount, "Apot_Body should carry the 48 v1.2 BlendShapes");
        }

        [Test]
        public void ResolveIndex_IsTolerant()
        {
            var meshNames = new[] { "Apot_Body.Blink_L", "blink_r", "Expr-Curiosity", "Mouth Smile" };
            Assert.AreEqual(0, ApotFacialController.ResolveIndex(meshNames, "Blink_L"));
            Assert.AreEqual(1, ApotFacialController.ResolveIndex(meshNames, "Blink_R"));
            Assert.AreEqual(2, ApotFacialController.ResolveIndex(meshNames, "Expr_Curiosity"));
            Assert.AreEqual(3, ApotFacialController.ResolveIndex(meshNames, "Mouth_Smile"));
            Assert.AreEqual(-1, ApotFacialController.ResolveIndex(meshNames, "Expr_Sleepy"));
        }

        [Test]
        public void Presets_OnlyUseExpectedBlendShapeNames()
        {
            var known = new HashSet<string>(ApotFacialController.ExpectedBlendShapeNames);
            foreach (ApotExpression e in System.Enum.GetValues(typeof(ApotExpression)))
                foreach (var sw in ApotFacialController.GetPreset(e))
                {
                    Assert.IsTrue(known.Contains(sw.shape), $"{e} uses unknown BlendShape '{sw.shape}'");
                    Assert.That(sw.weight, Is.InRange(0f, 100f));
                }
        }

        [Test]
        public void FacialController_MapsBlendShapesOnSceneApot()
        {
            WithSceneApot(apot =>
            {
                var face = apot.GetComponent<ApotFacialController>();
                Assert.IsNotNull(face, "ApotFacialController missing on scene Apot");
                face.Initialize();
                Assert.IsNotNull(face.BodyRenderer, "Apot_Body renderer not resolved");
                Assert.Greater(face.ResolvedBlendShapeCount, 0, "BlendShape mapping is empty");
                Assert.IsEmpty(face.MissingBlendShapes, "Missing: " + string.Join(", ", face.MissingBlendShapes));
                Assert.AreEqual(48, face.ResolvedBlendShapeCount);
                return true;
            });
        }

        [Test]
        public void FacialController_HoodSwitchIsMutuallyExclusive()
        {
            var root = Spawn("apot_hood_test");
            var up = new GameObject(ApotFacialController.HoodUpName);
            var down = new GameObject(ApotFacialController.HoodDownName);
            up.transform.SetParent(root.transform);
            down.transform.SetParent(root.transform);
            var face = root.AddComponent<ApotFacialController>();
            face.Initialize();

            face.SetHoodUp(false);
            Assert.IsFalse(face.IsHoodUp);
            Assert.IsFalse(up.activeSelf);
            Assert.IsTrue(down.activeSelf);

            face.SetHoodUp(true);
            Assert.IsTrue(face.IsHoodUp);
            Assert.IsTrue(up.activeSelf);
            Assert.IsFalse(down.activeSelf);
        }

        // ---------------- spots ----------------

        [Test]
        public void AtticSpot_OccupancyIsExclusiveAndStayClamped()
        {
            var go = Spawn("spot");
            go.SetActive(true);
            var spot = go.AddComponent<AtticSpot>();
            spot.Configure("Sit_Test", SpotType.SitSpot, new Vector3(0f, 0f, 1f), 8f, 3f);
            Assert.AreEqual(SpotType.SitSpot, spot.Type);
            Assert.AreEqual(8f, spot.MaxStaySeconds, 1e-4f, "max stay must be >= min stay");

            var a = Spawn("a");
            var b = Spawn("b");
            Assert.IsTrue(spot.TryOccupy(a));
            Assert.IsTrue(spot.IsOccupied);
            Assert.IsFalse(spot.TryOccupy(b));
            spot.Release(b);
            Assert.IsTrue(spot.IsOccupied, "only the occupant can release");
            spot.Release(a);
            Assert.IsFalse(spot.IsOccupied);
            Assert.Greater(Vector3.Dot(spot.GetFacingDirection(go.transform.position), Vector3.forward), 0.99f);
        }

        [Test]
        public void Scene_HasAtticSpotsOfEveryKind()
        {
            var scene = EditorSceneManager.OpenScene(ScenePath, OpenSceneMode.Additive);
            try
            {
                var spots = scene.GetRootGameObjects()
                    .SelectMany(r => r.GetComponentsInChildren<AtticSpot>(true)).ToArray();
                Assert.GreaterOrEqual(spots.Length, 10, "AtticSpot count");
                foreach (SpotType t in System.Enum.GetValues(typeof(SpotType)))
                    Assert.IsTrue(spots.Any(s => s.Type == t), "No spot of type " + t);
                Assert.AreEqual(spots.Length, spots.Select(s => s.Id).Distinct().Count(), "Duplicate spot ids");
            }
            finally
            {
                EditorSceneManager.CloseScene(scene, true);
            }
        }

        // ---------------- agent / brain ----------------

        [Test]
        public void SceneApot_HasBrainAgentAndDimensionsFor098m()
        {
            WithSceneApot(apot =>
            {
                var brain = apot.GetComponent<ApotBrain>();
                Assert.IsNotNull(brain, "ApotBrain missing on scene Apot");
                var agent = apot.GetComponent<NavMeshAgent>();
                Assert.IsNotNull(agent, "NavMeshAgent missing on scene Apot");
                Assert.AreEqual(0.22f, agent.radius, 0.03f);
                Assert.AreEqual(1.0f, agent.height, 0.1f);
                Assert.AreEqual(0.75f, agent.speed, 0.05f);
                Assert.AreEqual(0.15f, agent.stoppingDistance, 0.03f);
                Assert.IsTrue(agent.updatePosition);
                Assert.IsTrue(agent.updateRotation);
                var animator = apot.GetComponentInChildren<Animator>(true);
                Assert.IsNotNull(animator, "Animator missing");
                Assert.IsFalse(animator.applyRootMotion, "in-place clips: root motion must be off");
                return true;
            });
        }

        [Test]
        public void Brain_StartsIdleAndAcceptsStateTransitions()
        {
            var go = Spawn("brain");
            go.AddComponent<NavMeshAgent>();
            var brain = go.AddComponent<ApotBrain>();
            brain.ConfigureAgent();
            brain.StartBrain();
            Assert.AreEqual(ApotBrainState.Idle, brain.State);

            brain.EnterState(ApotBrainState.LookingAtCamera);
            Assert.AreEqual(ApotBrainState.LookingAtCamera, brain.State);
            Assert.AreEqual(ApotBrainState.Idle, brain.PreviousState);

            brain.EnterState(ApotBrainState.Sitting);
            Assert.AreEqual(ApotBrainState.Sitting, brain.State);

            brain.Pause();
            Assert.IsTrue(brain.IsPaused);
            float t = brain.StateTime;
            brain.Tick(1f);
            Assert.AreEqual(t, brain.StateTime, "paused brain must not advance");
            brain.Resume();
            Assert.IsFalse(brain.IsPaused);
        }

        [Test]
        public void Brain_LookingAtCameraReturnsToIdleAfterDuration()
        {
            var go = Spawn("brain2");
            go.AddComponent<NavMeshAgent>();
            var brain = go.AddComponent<ApotBrain>();
            brain.StartBrain();
            brain.CommandLookAtCamera(1.0f);
            Assert.AreEqual(ApotBrainState.LookingAtCamera, brain.State);
            for (int i = 0; i < 15; i++) brain.Tick(0.1f);
            Assert.AreEqual(ApotBrainState.Idle, brain.State);
        }

        // ---------------- animator ----------------

        [Test]
        public void AnimatorController_HasStatesAndParameters()
        {
            var ac = AssetDatabase.LoadAssetAtPath<AnimatorController>(ControllerPath);
            Assert.IsNotNull(ac, "Missing " + ControllerPath);
            var names = ac.parameters.ToDictionary(p => p.name, p => p.type);
            Assert.AreEqual(AnimatorControllerParameterType.Float, names["Speed"]);
            Assert.AreEqual(AnimatorControllerParameterType.Bool, names["IsSitting"]);
            Assert.AreEqual(AnimatorControllerParameterType.Trigger, names["LookAround"]);

            var states = ac.layers[0].stateMachine.states.Select(s => s.state.name).ToArray();
            CollectionAssert.AreEquivalent(new[] { "Idle", "Walk", "Sit", "LookAround" }, states);
            Assert.AreEqual("Idle", ac.layers[0].stateMachine.defaultState.name);
        }
    }
}
