using System.Collections.Generic;
using UnityEngine;

namespace Apot.Autonomous
{
    /// <summary>Kind of point of interest in the attic (grenier).</summary>
    public enum SpotType
    {
        WanderPoint = 0,
        SitSpot = 1,
        InspectSpot = 2,
        WindowSpot = 3,
        MirrorSpot = 4,
        KitchenSpot = 5,
    }

    /// <summary>
    /// Marks a point of interest Apot can walk to on her own.
    /// The transform position is the approach position (where her feet stop, on the floor).
    /// Facing on arrival: <see cref="lookAtTarget"/> if set, otherwise <see cref="LookAtPosition"/>
    /// if <see cref="HasLookAtPosition"/>, otherwise the spot's own forward.
    /// Occupancy is exclusive (one user at a time), same rule as Apot.World.InteractionPoint.
    /// Live registry instead of scene searches (scenario-unity-architecture stance 1).
    /// </summary>
    [DisallowMultipleComponent]
    public sealed class AtticSpot : MonoBehaviour
    {
        [SerializeField] private string id = "spot";
        [SerializeField] private SpotType spotType = SpotType.WanderPoint;
        [SerializeField] private Transform lookAtTarget;
        [SerializeField] private bool hasLookAtPosition;
        [SerializeField] private Vector3 lookAtPosition;
        [SerializeField, Min(0f)] private float minStaySeconds = 3f;
        [SerializeField, Min(0f)] private float maxStaySeconds = 8f;
        [SerializeField, Min(0f)] private float weight = 1f;
        [SerializeField] private bool isOccupied;

        private GameObject _occupant;

        private static readonly List<AtticSpot> s_Active = new List<AtticSpot>();

        /// <summary>All enabled spots in the loaded scenes (registration order).</summary>
        public static IReadOnlyList<AtticSpot> Active => s_Active;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        private static void ResetStatics()
        {
            // Enter Play Mode without domain reload keeps statics alive between sessions.
            s_Active.Clear();
        }

        public string Id => id;
        public SpotType Type => spotType;
        public Transform LookAtTarget => lookAtTarget;
        public bool HasLookAtPosition => hasLookAtPosition;
        public Vector3 LookAtPosition => lookAtPosition;
        public float MinStaySeconds => minStaySeconds;
        public float MaxStaySeconds => Mathf.Max(minStaySeconds, maxStaySeconds);
        public float Weight => weight;
        public Vector3 ApproachPosition => transform.position;
        public bool IsOccupied => isOccupied && _occupant != null;
        public GameObject Occupant => _occupant;

        /// <summary>Editor/setup configuration. Keeps max >= min.</summary>
        public void Configure(string newId, SpotType type, Vector3 lookAt, float minStay, float maxStay, float newWeight = 1f)
        {
            id = string.IsNullOrEmpty(newId) ? name : newId;
            spotType = type;
            hasLookAtPosition = true;
            lookAtPosition = lookAt;
            minStaySeconds = Mathf.Max(0f, minStay);
            maxStaySeconds = Mathf.Max(minStaySeconds, maxStay);
            weight = Mathf.Max(0f, newWeight);
        }

        public void SetLookAtTarget(Transform target) => lookAtTarget = target;

        /// <summary>World point Apot should face once she stands on the approach position.</summary>
        public Vector3 GetFacingPoint()
        {
            if (lookAtTarget != null) return lookAtTarget.position;
            if (hasLookAtPosition) return lookAtPosition;
            return transform.position + transform.forward;
        }

        /// <summary>Horizontal facing direction on arrival (falls back to transform.forward).</summary>
        public Vector3 GetFacingDirection(Vector3 fromPosition)
        {
            Vector3 d = GetFacingPoint() - fromPosition;
            d.y = 0f;
            if (d.sqrMagnitude < 1e-6f)
            {
                d = transform.forward;
                d.y = 0f;
            }
            return d.sqrMagnitude < 1e-6f ? Vector3.forward : d.normalized;
        }

        public float RandomStaySeconds(System.Random rng)
        {
            if (rng == null) return (MinStaySeconds + MaxStaySeconds) * 0.5f;
            return Mathf.Lerp(MinStaySeconds, MaxStaySeconds, (float)rng.NextDouble());
        }

        public bool IsAvailableFor(GameObject user)
        {
            if (!isActiveAndEnabled) return false;
            return !IsOccupied || _occupant == user;
        }

        public bool TryOccupy(GameObject user)
        {
            if (user == null) return false;
            if (IsOccupied && _occupant != user) return false;
            _occupant = user;
            isOccupied = true;
            return true;
        }

        public void Release(GameObject user)
        {
            if (_occupant != user) return;
            _occupant = null;
            isOccupied = false;
        }

        private void OnEnable()
        {
            if (!s_Active.Contains(this)) s_Active.Add(this);
        }

        private void OnDisable()
        {
            s_Active.Remove(this);
            _occupant = null;
            isOccupied = false;
        }

        private void OnValidate()
        {
            if (maxStaySeconds < minStaySeconds) maxStaySeconds = minStaySeconds;
        }

        private void OnDrawGizmos()
        {
            switch (spotType)
            {
                case SpotType.SitSpot: Gizmos.color = new Color(0.95f, 0.55f, 0.15f, 0.9f); break;
                case SpotType.InspectSpot: Gizmos.color = new Color(0.95f, 0.85f, 0.25f, 0.9f); break;
                case SpotType.WindowSpot: Gizmos.color = new Color(0.35f, 0.65f, 1f, 0.9f); break;
                case SpotType.MirrorSpot: Gizmos.color = new Color(0.75f, 0.75f, 0.85f, 0.9f); break;
                case SpotType.KitchenSpot: Gizmos.color = new Color(0.45f, 0.85f, 0.45f, 0.9f); break;
                default: Gizmos.color = new Color(0.3f, 0.9f, 0.9f, 0.7f); break;
            }
            Gizmos.DrawWireSphere(transform.position + Vector3.up * 0.03f, 0.12f);
            Vector3 dir = GetFacingDirection(transform.position);
            Gizmos.DrawLine(transform.position + Vector3.up * 0.03f, transform.position + Vector3.up * 0.03f + dir * 0.35f);
        }
    }
}
