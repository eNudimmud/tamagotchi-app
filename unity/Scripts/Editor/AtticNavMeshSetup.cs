using System;
using System.Collections.Generic;
using System.Linq;
using Apot.Autonomous;
using Unity.AI.Navigation;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.AI;
using UnityEngine.SceneManagement;

namespace Apot.EditorTools
{
    /// <summary>
    /// Idempotent Editor setup of the autonomous life in Grenier_v39_URP (Unity 6.3 URP, AI Navigation 2.0.16):
    ///  - NavMeshSurface on "Attic_NavMesh" (reuses the existing "NavMesh_Grenier" created by the v39 import),
    ///    baked from PhysicsColliders (the COL_* MeshColliders), voxel 0.04 m (indoors 4-6 voxels per radius),
    ///    avatar layer 8 excluded, NavMeshData saved as an asset next to the scene (gameplay skill G2 trap).
    ///  - Agent type "Apot" (radius 0.22, height 1.0, climb 0.2) appended to ProjectSettings/NavMeshAreas.asset
    ///    if absent; the default Humanoid type (radius 0.5) is left untouched.
    ///  - NavMeshObstacle (carve) on the big furniture collider proxies.
    ///  - AtticSpot points placed from the real v39 geometry (FBX exports, Unity axes).
    ///  - NavMeshAgent + ApotFacialController + ApotBrain + Animator on the scene instance "Apot" and on
    ///    Assets/Apot/Prefabs/Apot_v1_URP.prefab.
    /// Never touches lighting, materials, the HDRP project or the avatar FBX.
    /// </summary>
    public static class AtticNavMeshSetup
    {
        public const string ScenePath = "Assets/Apot/Scenes/Grenier_v39_URP.unity";
        public const string PrefabPath = "Assets/Apot/Prefabs/Apot_v1_URP.prefab";
        public const string NavRootName = "Attic_NavMesh";
        public const string LegacyNavRootName = "NavMesh_Grenier";
        public const string SpotsRootName = "Attic_Spots";
        public const string AgentTypeName = "Apot";
        public const int AvatarLayer = 8;

        private struct SpotDef
        {
            public string id;
            public SpotType type;
            public Vector3 approach;
            public Vector3 lookAt;
            public float minStay, maxStay, weight;
            public SpotDef(string id, SpotType type, Vector3 approach, Vector3 lookAt, float minStay, float maxStay, float weight = 1f)
            {
                this.id = id; this.type = type; this.approach = approach; this.lookAt = lookAt;
                this.minStay = minStay; this.maxStay = maxStay; this.weight = weight;
            }
        }

        // Unity world coordinates derived from the v39 FBX exports (Blender -> Unity: x=-bx, y=bz, z=-by).
        // Furniture footprints (Unity): sofa X[-8.57,-6.03] Z[-3.23,-2.11]; coffee table X[-7.17,-6.05] Z[-1.41,-0.60];
        // floor cushion X[-6.42,-5.53] Z[-0.81,-0.02]; TV trunk X[-9.64,-8.56] Z[0.70,1.60];
        // salon window (east gable) X~-10.1 Z[-0.85,0.65]; kitchen counter X[-2.45,-0.04] Z[-1.30,-0.68];
        // bath vanity + mirror cabinet X[-2.44,-1.40] Z[2.16,2.69]; partition door to salon X~-3.66 Z[-0.54,0.54].
        // Apot currently stands at chest (-5.63, 0.67, 0.25).
        private static readonly SpotDef[] Spots =
        {
            new SpotDef("Wander_Salon_ApotStart", SpotType.WanderPoint, new Vector3(-5.63f, 0f, 0.25f), new Vector3(-4.86f, 0.6f, 0.08f), 2f, 5f),
            new SpotDef("Wander_Salon_Center",    SpotType.WanderPoint, new Vector3(-5.20f, 0f, 0.35f), new Vector3(-7.30f, 0.5f, -2.10f), 2f, 5f),
            new SpotDef("Wander_Salon_East",      SpotType.WanderPoint, new Vector3(-4.70f, 0f, 0.90f), new Vector3(-7.50f, 0.6f, 0.80f), 2f, 4f),
            new SpotDef("Wander_Salon_RugSouth",  SpotType.WanderPoint, new Vector3(-7.40f, 0f, 0.85f), new Vector3(-9.10f, 0.7f, 1.30f), 2f, 5f),
            new SpotDef("Wander_Salon_Door",      SpotType.WanderPoint, new Vector3(-4.30f, 0f, 0.00f), new Vector3(-3.66f, 0.8f, 0.00f), 1.5f, 3f, 0.6f),
            new SpotDef("Wander_Palier",          SpotType.WanderPoint, new Vector3(-2.20f, 0f, 0.00f), new Vector3(-5.20f, 0.6f, 0.35f), 2f, 4f, 0.6f),

            new SpotDef("Sit_FloorCushion", SpotType.SitSpot, new Vector3(-5.25f, 0f, -0.40f), new Vector3(-4.86f, 0.6f, 0.08f), 10f, 22f, 1.2f),
            new SpotDef("Sit_SofaFront",    SpotType.SitSpot, new Vector3(-7.30f, 0f, -1.72f), new Vector3(-6.60f, 0.45f, -1.00f), 10f, 20f, 0.8f),

            new SpotDef("Inspect_CoffeeTable", SpotType.InspectSpot, new Vector3(-5.70f, 0f, -1.00f), new Vector3(-6.61f, 0.45f, -1.00f), 4f, 9f),
            new SpotDef("Inspect_TV",          SpotType.InspectSpot, new Vector3(-8.15f, 0f, 1.15f),  new Vector3(-9.15f, 0.70f, 1.31f), 4f, 9f),
            new SpotDef("Window_Salon",        SpotType.WindowSpot,  new Vector3(-8.95f, 0f, -0.05f), new Vector3(-10.10f, 1.30f, -0.10f), 5f, 11f),
            new SpotDef("Mirror_SdB",          SpotType.MirrorSpot,  new Vector3(-1.92f, 0.015f, 1.80f), new Vector3(-1.92f, 1.28f, 2.55f), 4f, 8f, 0.7f),
            new SpotDef("Kitchen_Counter",     SpotType.KitchenSpot, new Vector3(-1.70f, 0f, -1.70f), new Vector3(-1.70f, 0.95f, -1.00f), 4f, 9f, 0.8f),
        };

        // Big furniture: collider proxy names from Grenier_v39_Colliders.fbx.
        private static readonly string[] ObstacleColliders =
        {
            "COL_Furniture_CoffeeTable", "COL_Furniture_Sofa", "COL_Furniture_KitchenCounter",
            "COL_Furniture_KitchenFridge", "COL_Furniture_TVTrunk", "COL_Furniture_WoodStove",
            "COL_Furniture_Ladder", "COL_Furniture_BathVanity", "COL_Furniture_BathToilet",
            "COL_Furniture_BathShower",
        };

        [MenuItem("Apot/Autonomous v1/Setup NavMesh + Spots + Brain")]
        public static void SetupAll()
        {
            var scene = EditorSceneManager.OpenScene(ScenePath, OpenSceneMode.Single);

            int agentTypeId = EnsureAgentType();
            ApotAnimatorSetup.SetupAll();
            var surface = EnsureSurface(agentTypeId);
            int obstacles = EnsureObstacles();
            BakeAndSave(surface, scene);
            int spots = EnsureSpots();
            bool sceneApot = ConfigureApotInScene();
            bool prefabApot = ConfigureApotPrefab();

            VerifyPaths();

            EditorSceneManager.MarkSceneDirty(scene);
            EditorSceneManager.SaveScene(scene);
            AssetDatabase.SaveAssets();
            Debug.Log($"[AtticNav] Setup done: agentType={agentTypeId} obstacles={obstacles} spots={spots} sceneApot={sceneApot} prefabApot={prefabApot}");
        }

        // ------------------------------------------------------------------ agent type

        private static int EnsureAgentType()
        {
            int count = NavMesh.GetSettingsCount();
            for (int i = 0; i < count; i++)
            {
                var s = NavMesh.GetSettingsByIndex(i);
                if (NavMesh.GetSettingsNameFromID(s.agentTypeID) == AgentTypeName) return s.agentTypeID;
            }

            try
            {
                var objs = AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/NavMeshAreas.asset");
                if (objs == null || objs.Length == 0) throw new InvalidOperationException("NavMeshAreas.asset not loaded");
                var so = new SerializedObject(objs[0]);
                var settings = so.FindProperty("m_Settings");
                var names = so.FindProperty("m_SettingNames");
                var lastId = so.FindProperty("m_LastAgentTypeID");
                if (settings == null || names == null) throw new InvalidOperationException("unexpected NavMeshProjectSettings layout");

                int newId = lastId != null ? unchecked(lastId.intValue + 1) : AgentTypeName.GetHashCode();
                if (newId == 0) newId = 1;

                int idx = settings.arraySize;
                settings.InsertArrayElementAtIndex(idx);
                var e = settings.GetArrayElementAtIndex(idx);
                SetInt(e, "agentTypeID", newId);
                SetFloat(e, "agentRadius", ApotBrain.AgentRadius);
                SetFloat(e, "agentHeight", ApotBrain.AgentHeight);
                SetFloat(e, "agentSlope", 45f);
                SetFloat(e, "agentClimb", 0.2f);
                SetFloat(e, "ledgeDropHeight", 0f);
                SetFloat(e, "maxJumpAcrossDistance", 0f);
                SetFloat(e, "minRegionArea", 0.5f);
                SetInt(e, "manualCellSize", 0);
                SetFloat(e, "cellSize", ApotBrain.AgentRadius / 3f);

                names.InsertArrayElementAtIndex(names.arraySize);
                names.GetArrayElementAtIndex(names.arraySize - 1).stringValue = AgentTypeName;
                if (lastId != null) lastId.intValue = newId;
                so.ApplyModifiedPropertiesWithoutUndo();
                AssetDatabase.SaveAssets();

                if (NavMesh.GetSettingsNameFromID(newId) == AgentTypeName)
                {
                    Debug.Log($"[AtticNav] Agent type '{AgentTypeName}' created id={newId} radius={ApotBrain.AgentRadius} height={ApotBrain.AgentHeight}");
                    return newId;
                }
                throw new InvalidOperationException("agent type not visible after write");
            }
            catch (Exception ex)
            {
                Debug.LogWarning($"[AtticNav] Could not create agent type '{AgentTypeName}' ({ex.Message}); using default Humanoid (radius 0.5). " +
                                 "Create it by hand: Window > AI > Navigation > Agents.");
                return 0;
            }
        }

        private static void SetFloat(SerializedProperty parent, string name, float v)
        {
            var p = parent.FindPropertyRelative(name);
            if (p != null) p.floatValue = v;
        }

        private static void SetInt(SerializedProperty parent, string name, int v)
        {
            var p = parent.FindPropertyRelative(name);
            if (p != null) p.intValue = v;
        }

        // ------------------------------------------------------------------ surface

        private static NavMeshSurface EnsureSurface(int agentTypeId)
        {
            GameObject go = GameObject.Find(NavRootName) ?? GameObject.Find(LegacyNavRootName);
            if (go == null)
            {
                go = new GameObject(NavRootName);
                var attic = GameObject.Find("Grenier_v39");
                if (attic != null) go.transform.SetParent(attic.transform, false);
            }
            go.transform.position = Vector3.zero;
            go.transform.rotation = Quaternion.identity;

            // One surface per agent type: drop duplicates.
            var surfaces = go.GetComponents<NavMeshSurface>();
            for (int i = 1; i < surfaces.Length; i++) UnityEngine.Object.DestroyImmediate(surfaces[i]);
            var surface = surfaces.Length > 0 ? surfaces[0] : go.AddComponent<NavMeshSurface>();

            surface.agentTypeID = agentTypeId;
            surface.collectObjects = CollectObjects.All;
            surface.useGeometry = NavMeshCollectGeometry.PhysicsColliders;
            surface.layerMask = ~(1 << AvatarLayer);
            surface.overrideVoxelSize = true;
            surface.voxelSize = 0.04f;
            EditorUtility.SetDirty(surface);
            Debug.Log($"[AtticNav] Surface on '{go.name}' agentType={agentTypeId} voxel=0.04 geometry=PhysicsColliders");
            return surface;
        }

        private static void BakeAndSave(NavMeshSurface surface, Scene scene)
        {
            surface.BuildNavMesh();
            if (surface.navMeshData != null)
            {
                string dir = "Assets/Apot/Scenes/" + scene.name;
                if (!AssetDatabase.IsValidFolder(dir)) AssetDatabase.CreateFolder("Assets/Apot/Scenes", scene.name);
                string assetPath = dir + "/NavMesh-" + surface.name + ".asset";
                var existing = AssetDatabase.LoadAssetAtPath<NavMeshData>(assetPath);
                if (existing != null && existing != surface.navMeshData) AssetDatabase.DeleteAsset(assetPath);
                if (!AssetDatabase.Contains(surface.navMeshData)) AssetDatabase.CreateAsset(surface.navMeshData, assetPath);
                EditorUtility.SetDirty(surface);
            }
            var tri = NavMesh.CalculateTriangulation();
            Debug.Log($"[AtticNav] NavMesh baked: verts={tri.vertices.Length} tris={tri.indices.Length / 3} dataAsset={(surface.navMeshData != null && AssetDatabase.Contains(surface.navMeshData))}");
        }

        private static void VerifyPaths()
        {
            var spots = UnityEngine.Object.FindObjectsByType<AtticSpot>(FindObjectsInactive.Include, FindObjectsSortMode.None);
            var start = spots.FirstOrDefault(s => s.Id == "Wander_Salon_ApotStart");
            if (start == null) return;
            if (!NavMesh.SamplePosition(start.ApproachPosition + Vector3.up * 0.1f, out var from, 1f, NavMesh.AllAreas))
            {
                Debug.LogWarning("[AtticNav] Start spot is not on the NavMesh.");
                return;
            }
            foreach (var s in spots.OrderBy(s => s.Id, StringComparer.Ordinal))
            {
                bool sampled = NavMesh.SamplePosition(s.ApproachPosition + Vector3.up * 0.1f, out var to, 0.8f, NavMesh.AllAreas);
                var path = new NavMeshPath();
                bool ok = sampled && NavMesh.CalculatePath(from.position, to.position, NavMesh.AllAreas, path);
                float snap = sampled ? Vector3.Distance(s.ApproachPosition, to.position) : -1f;
                string line = $"[AtticNav] Path start -> {s.Id} ({s.Type}): sampled={sampled} snap={snap:F2} ok={ok} status={path.status} corners={path.corners.Length}";
                if (ok && path.status == NavMeshPathStatus.PathComplete) Debug.Log(line); else Debug.LogWarning(line);
            }
        }

        // ------------------------------------------------------------------ obstacles

        private static int EnsureObstacles()
        {
            int n = 0;
            var all = UnityEngine.Object.FindObjectsByType<Transform>(FindObjectsInactive.Include, FindObjectsSortMode.None);
            foreach (var name in ObstacleColliders)
            {
                var t = all.FirstOrDefault(x => x.name == name);
                if (t == null)
                {
                    Debug.LogWarning($"[AtticNav] Furniture collider '{name}' not found; obstacle skipped.");
                    continue;
                }
                var col = t.GetComponent<Collider>();
                Bounds b;
                if (col != null) b = col.bounds;
                else
                {
                    var mf = t.GetComponent<MeshFilter>();
                    if (mf == null || mf.sharedMesh == null) continue;
                    b = mf.sharedMesh.bounds;
                    b = TransformBounds(t, b);
                }

                var ob = t.GetComponent<NavMeshObstacle>();
                if (ob == null) ob = t.gameObject.AddComponent<NavMeshObstacle>();
                ob.shape = NavMeshObstacleShape.Box;
                var ls = t.lossyScale;
                ob.center = t.InverseTransformPoint(b.center);
                ob.size = new Vector3(
                    b.size.x / Mathf.Max(1e-4f, Mathf.Abs(ls.x)),
                    b.size.y / Mathf.Max(1e-4f, Mathf.Abs(ls.y)),
                    b.size.z / Mathf.Max(1e-4f, Mathf.Abs(ls.z)));
                ob.carving = true;
                ob.carveOnlyStationary = true;
                n++;
            }
            Debug.Log($"[AtticNav] NavMeshObstacle carving on {n}/{ObstacleColliders.Length} furniture proxies");
            return n;
        }

        private static Bounds TransformBounds(Transform t, Bounds local)
        {
            var c = local.center; var e = local.extents;
            var b = new Bounds(t.TransformPoint(c), Vector3.zero);
            for (int i = 0; i < 8; i++)
            {
                var p = c + new Vector3((i & 1) == 0 ? -e.x : e.x, (i & 2) == 0 ? -e.y : e.y, (i & 4) == 0 ? -e.z : e.z);
                b.Encapsulate(t.TransformPoint(p));
            }
            return b;
        }

        // ------------------------------------------------------------------ spots

        private static int EnsureSpots()
        {
            var root = GameObject.Find(SpotsRootName);
            if (root == null) root = new GameObject(SpotsRootName);

            int n = 0;
            foreach (var d in Spots)
            {
                var t = root.transform.Find(d.id);
                GameObject go;
                if (t == null) { go = new GameObject(d.id); go.transform.SetParent(root.transform, false); }
                else go = t.gameObject;

                Vector3 pos = d.approach;
                if (NavMesh.SamplePosition(pos + Vector3.up * 0.1f, out var hit, 0.8f, NavMesh.AllAreas))
                    pos = new Vector3(pos.x, hit.position.y, pos.z);
                go.transform.position = pos;
                Vector3 dir = d.lookAt - pos; dir.y = 0f;
                if (dir.sqrMagnitude > 1e-6f) go.transform.rotation = Quaternion.LookRotation(dir.normalized, Vector3.up);

                var spot = go.GetComponent<AtticSpot>();
                if (spot == null) spot = go.AddComponent<AtticSpot>();
                spot.Configure(d.id, d.type, d.lookAt, d.minStay, d.maxStay, d.weight);
                EditorUtility.SetDirty(spot);
                n++;
            }
            Debug.Log($"[AtticNav] AtticSpot ready: {n}");
            return n;
        }

        // ------------------------------------------------------------------ Apot

        private static bool ConfigureApotInScene()
        {
            var apot = GameObject.Find("Apot");
            if (apot == null)
            {
                foreach (var t in UnityEngine.Object.FindObjectsByType<Transform>(FindObjectsInactive.Include, FindObjectsSortMode.None))
                    if (t.name == "Apot_v1_URP") { apot = t.gameObject; break; }
            }
            if (apot == null)
            {
                Debug.LogError("[AtticNav] Scene instance 'Apot' not found.");
                return false;
            }
            ConfigureApot(apot);
            Debug.Log($"[AtticNav] Scene Apot configured at {apot.transform.position}");
            return true;
        }

        private static bool ConfigureApotPrefab()
        {
            var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(PrefabPath);
            if (prefab == null)
            {
                Debug.LogWarning($"[AtticNav] Prefab {PrefabPath} not found; prefab setup skipped.");
                return false;
            }
            var contents = PrefabUtility.LoadPrefabContents(PrefabPath);
            try
            {
                ConfigureApot(contents);
                PrefabUtility.SaveAsPrefabAsset(contents, PrefabPath);
            }
            finally
            {
                PrefabUtility.UnloadPrefabContents(contents);
            }
            Debug.Log("[AtticNav] Prefab Apot_v1_URP configured");
            return true;
        }

        public static void ConfigureApot(GameObject apot)
        {
            var agent = apot.GetComponent<NavMeshAgent>();
            if (agent == null) agent = apot.AddComponent<NavMeshAgent>();
            agent.enabled = true;

            var face = apot.GetComponent<ApotFacialController>();
            if (face == null) face = apot.AddComponent<ApotFacialController>();

            var brain = apot.GetComponent<ApotBrain>();
            if (brain == null) brain = apot.AddComponent<ApotBrain>();

            var animator = apot.GetComponent<Animator>();
            if (animator == null) animator = apot.GetComponentInChildren<Animator>(true);
            if (animator == null) animator = apot.AddComponent<Animator>();
            var controller = AssetDatabase.LoadAssetAtPath<RuntimeAnimatorController>(ApotAnimatorSetup.ControllerPath);
            if (controller != null) animator.runtimeAnimatorController = controller;
            animator.applyRootMotion = false;
            animator.cullingMode = AnimatorCullingMode.AlwaysAnimate;
            if (animator.avatar == null || !animator.avatar.isHuman)
            {
                var avatar = AssetDatabase.LoadAllAssetsAtPath(ApotAnimatorSetup.CharacterFbx).OfType<Avatar>().FirstOrDefault();
                if (avatar != null) animator.avatar = avatar;
            }

            brain.ConfigureAgent();
            var so = new SerializedObject(brain);
            SetRef(so, "agent", agent);
            SetRef(so, "animator", animator);
            SetRef(so, "face", face);
            so.ApplyModifiedPropertiesWithoutUndo();

            agent.agentTypeID = FindAgentTypeId();
            EditorUtility.SetDirty(apot);
        }

        private static int FindAgentTypeId()
        {
            for (int i = 0; i < NavMesh.GetSettingsCount(); i++)
            {
                var s = NavMesh.GetSettingsByIndex(i);
                if (NavMesh.GetSettingsNameFromID(s.agentTypeID) == AgentTypeName) return s.agentTypeID;
            }
            return 0;
        }

        private static void SetRef(SerializedObject so, string field, UnityEngine.Object value)
        {
            var p = so.FindProperty(field);
            if (p != null) p.objectReferenceValue = value;
        }
    }
}
