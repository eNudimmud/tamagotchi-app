using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.AI;

namespace Apot.Autonomous
{
    /// <summary>States of the autonomous-life FSM.</summary>
    public enum ApotBrainState
    {
        Idle = 0,
        Wander = 1,
        MovingToSpot = 2,
        Inspecting = 3,
        Sitting = 4,
        LookingAtCamera = 5,
    }

    /// <summary>
    /// Autonomous life of Apot in the attic: a small deterministic FSM (scenario-unity-gameplay stance 5:
    /// FSM while transitions stay few) driving the NavMeshAgent, the Animator and ApotFacialController.
    ///
    /// Locomotion coupling: clips are in-place, so the agent drives the transform
    /// (updatePosition = true, updateRotation = true, Animator.applyRootMotion = false).
    /// One writer per piece of state (gameplay stance 3).
    ///
    /// Animator contract (Apot_Animator.controller): float "Speed" (m/s), bool "IsSitting", trigger "LookAround".
    ///
    /// External commands (future stream / Tamagotchi) go through CommandGoTo, CommandSit, CommandLookAtCamera,
    /// CommandWander, CommandSetExpression, CommandSetHood; Pause()/Resume() freeze the FSM cleanly.
    /// </summary>
    [DisallowMultipleComponent]
    [RequireComponent(typeof(NavMeshAgent))]
    public sealed class ApotBrain : MonoBehaviour
    {
        public const string ParamSpeed = "Speed";
        public const string ParamIsSitting = "IsSitting";
        public const string ParamLookAround = "LookAround";

        // Agent calibration for a ~0.98 m creature.
        public const float AgentRadius = 0.22f;
        public const float AgentHeight = 1.0f;
        public const float AgentSpeed = 0.75f;
        public const float AgentAngularSpeed = 240f;
        public const float AgentAcceleration = 3.0f;
        public const float AgentStoppingDistance = 0.15f;

        [Header("References")]
        [SerializeField] private NavMeshAgent agent;
        [SerializeField] private Animator animator;
        [SerializeField] private ApotFacialController face;
        [SerializeField] private Transform cameraTarget;

        [Header("Timing")]
        [SerializeField, Min(0.1f)] private float idleMinSeconds = 2.5f;
        [SerializeField, Min(0.1f)] private float idleMaxSeconds = 6f;
        [SerializeField, Min(0.5f)] private float lookAtCameraSeconds = 4f;
        [SerializeField, Min(1f)] private float moveTimeoutSeconds = 25f;
        [SerializeField, Min(0.1f)] private float sitStandUpSeconds = 0.6f;

        [Header("Decisions (weights, normalized internally)")]
        [SerializeField, Min(0f)] private float chanceWander = 0.40f;
        [SerializeField, Min(0f)] private float chanceVisitSpot = 0.40f;
        [SerializeField, Min(0f)] private float chanceLookAtCamera = 0.12f;
        [SerializeField, Min(0f)] private float chanceStayIdle = 0.08f;
        [SerializeField, Range(0f, 1f)] private float lookAroundInIdleChance = 0.35f;

        [Header("Turning")]
        [SerializeField, Min(1f)] private float turnSpeedDegPerSec = 200f;

        [SerializeField] private int randomSeed = 12345;
        [SerializeField] private bool autoStart = true;

        private System.Random _rng;
        private ApotBrainState _state = ApotBrainState.Idle;
        private ApotBrainState _stateBeforePause = ApotBrainState.Idle;
        private float _stateTime;
        private float _stateDuration;
        private AtticSpot _targetSpot;
        private AtticSpot _lastSpot;
        private bool _paused;
        private bool _started;
        private bool _standingUp;
        private float _standUpTimer;
        private bool _hasFacing;
        private Vector3 _facingDir;
        private float _speedSmoothed;
        private bool _externalExpression;
        private readonly Queue<Action> _pendingCommands = new Queue<Action>();

        private int _hashSpeed, _hashSitting, _hashLookAround;
        private bool _hasSpeed, _hasSitting, _hasLookAround;

        public ApotBrainState State => _state;
        public ApotBrainState PreviousState { get; private set; } = ApotBrainState.Idle;
        public bool IsPaused => _paused;
        public AtticSpot TargetSpot => _targetSpot;
        public NavMeshAgent Agent => agent;
        public ApotFacialController Face => face;
        public float StateTime => _stateTime;

        public event Action<ApotBrainState, ApotBrainState> StateChanged;

        private void Awake()
        {
            ResolveReferences();
            _rng = new System.Random(randomSeed);
            CacheAnimatorParams();
            ConfigureAgent();
        }

        private void OnEnable()
        {
            if (autoStart && !_started) StartBrain();
        }

        private void OnDisable()
        {
            ReleaseSpot();
        }

        private void ResolveReferences()
        {
            if (agent == null) agent = GetComponent<NavMeshAgent>();
            if (animator == null) animator = GetComponent<Animator>();
            if (animator == null) animator = GetComponentInChildren<Animator>(true);
            if (face == null) face = GetComponent<ApotFacialController>();
            if (face == null) face = GetComponentInChildren<ApotFacialController>(true);
        }

        /// <summary>Calibrate the NavMeshAgent for the ~0.98 m avatar and in-place clips.</summary>
        public void ConfigureAgent()
        {
            // EditMode / editor setup: Awake has not run, so the serialized reference may be empty.
            if (agent == null) agent = GetComponent<NavMeshAgent>();
            if (animator == null) animator = GetComponent<Animator>();
            if (agent == null) return;
            agent.radius = AgentRadius;
            agent.height = AgentHeight;
            agent.speed = AgentSpeed;
            agent.angularSpeed = AgentAngularSpeed;
            agent.acceleration = AgentAcceleration;
            agent.stoppingDistance = AgentStoppingDistance;
            agent.autoBraking = true;
            agent.updatePosition = true;
            agent.updateRotation = true;
            agent.baseOffset = 0f;
            if (animator != null) animator.applyRootMotion = false;
        }

        private void CacheAnimatorParams()
        {
            _hasSpeed = _hasSitting = _hasLookAround = false;
            if (animator == null || animator.runtimeAnimatorController == null) return;
            foreach (var p in animator.parameters)
            {
                if (p.name == ParamSpeed && p.type == AnimatorControllerParameterType.Float) _hasSpeed = true;
                else if (p.name == ParamIsSitting && p.type == AnimatorControllerParameterType.Bool) _hasSitting = true;
                else if (p.name == ParamLookAround && p.type == AnimatorControllerParameterType.Trigger) _hasLookAround = true;
            }
            _hashSpeed = Animator.StringToHash(ParamSpeed);
            _hashSitting = Animator.StringToHash(ParamIsSitting);
            _hashLookAround = Animator.StringToHash(ParamLookAround);
        }

        /// <summary>Re-read Animator parameters (call after assigning a controller at runtime).</summary>
        public void RefreshAnimator() => CacheAnimatorParams();

        private void EnsureInitialized()
        {
            // Awake is not called on AddComponent in EditMode; make entry points safe.
            if (_rng != null) return;
            ResolveReferences();
            _rng = new System.Random(randomSeed);
            CacheAnimatorParams();
        }

        public void StartBrain()
        {
            EnsureInitialized();
            _started = true;
            EnterState(ApotBrainState.Idle);
        }

        private void Update()
        {
            Tick(Time.deltaTime);
        }

        /// <summary>Advance the FSM by dt. Public so tests / external clocks can drive it deterministically.</summary>
        public void Tick(float dt)
        {
            if (_paused || dt <= 0f) return;
            EnsureInitialized();

            // Deferred commands (e.g. issued while sitting) wait until she is standing.
            if (_pendingCommands.Count > 0 && !_standingUp && _state != ApotBrainState.Sitting)
            {
                var cmd = _pendingCommands.Dequeue();
                cmd?.Invoke();
            }

            _stateTime += dt;

            switch (_state)
            {
                case ApotBrainState.Idle: TickIdle(); break;
                case ApotBrainState.Wander: TickMoving(arrivedState: ApotBrainState.Idle); break;
                case ApotBrainState.MovingToSpot: TickMoving(arrivedState: ArrivalStateFor(_targetSpot)); break;
                case ApotBrainState.Inspecting: TickStationary(); break;
                case ApotBrainState.Sitting: TickSitting(dt); break;
                case ApotBrainState.LookingAtCamera: TickLookingAtCamera(); break;
            }

            UpdateFacing(dt);
            SyncAnimator(dt);
        }

        // ---------------- state ticks ----------------

        private void TickIdle()
        {
            if (_stateTime < _stateDuration) return;
            DecideNextActivity();
        }

        private void TickMoving(ApotBrainState arrivedState)
        {
            if (!AgentReady())
            {
                // Not on a NavMesh (bake missing or agent off mesh): do not stay stuck.
                if (_stateTime > 1f) EnterState(ApotBrainState.Idle);
                return;
            }
            if (agent.pathPending) return;

            bool arrived = agent.remainingDistance <= agent.stoppingDistance + 0.02f &&
                           (!agent.hasPath || agent.velocity.sqrMagnitude < 0.01f);
            if (arrived)
            {
                StopAgent();
                EnterState(arrivedState);
                return;
            }

            bool failed = agent.pathStatus == NavMeshPathStatus.PathInvalid ||
                          (agent.pathStatus == NavMeshPathStatus.PathPartial && agent.remainingDistance <= agent.stoppingDistance + 0.05f);
            if (failed || _stateTime > moveTimeoutSeconds)
            {
                Debug.LogWarning($"[ApotBrain] Could not reach {(_targetSpot != null ? _targetSpot.Id : "destination")} (status={agent.pathStatus}, t={_stateTime:F1}s); back to Idle.", this);
                StopAgent();
                EnterState(ApotBrainState.Idle);
            }
        }

        private void TickStationary()
        {
            if (_stateTime < _stateDuration) return;
            EnterState(ApotBrainState.Idle);
        }

        private void TickSitting(float dt)
        {
            if (_standingUp)
            {
                _standUpTimer += dt;
                if (_standUpTimer >= sitStandUpSeconds)
                {
                    _standingUp = false;
                    EnterState(ApotBrainState.Idle);
                }
                return;
            }
            if (_stateTime >= _stateDuration)
            {
                // Stand up: clear IsSitting, let the Sit -> Idle transition play, then leave.
                _standingUp = true;
                _standUpTimer = 0f;
                if (_hasSitting) animator.SetBool(_hashSitting, false);
            }
        }

        private void TickLookingAtCamera()
        {
            FaceCamera();
            if (_stateTime >= _stateDuration) EnterState(ApotBrainState.Idle);
        }

        // ---------------- decisions ----------------

        private void DecideNextActivity()
        {
            float total = chanceWander + chanceVisitSpot + chanceLookAtCamera + chanceStayIdle;
            if (total <= 0f) { EnterState(ApotBrainState.Idle); return; }
            float r = (float)_rng.NextDouble() * total;

            if ((r -= chanceWander) < 0f)
            {
                var wp = PickSpot(s => s.Type == SpotType.WanderPoint);
                if (wp != null && MoveTo(wp)) { EnterState(ApotBrainState.Wander); return; }
            }
            else if ((r -= chanceVisitSpot) < 0f)
            {
                var sp = PickSpot(s => s.Type != SpotType.WanderPoint);
                if (sp != null && sp.TryOccupy(gameObject) && MoveTo(sp))
                {
                    _targetSpot = sp;
                    EnterState(ApotBrainState.MovingToSpot);
                    return;
                }
                if (sp != null) sp.Release(gameObject);
            }
            else if ((r -= chanceLookAtCamera) < 0f)
            {
                if (GetCameraTransform() != null) { EnterState(ApotBrainState.LookingAtCamera); return; }
            }

            // Stay idle a bit longer, sometimes glancing around.
            EnterState(ApotBrainState.Idle);
            if (_rng.NextDouble() < lookAroundInIdleChance) TriggerLookAround();
        }

        private AtticSpot PickSpot(Func<AtticSpot, bool> predicate)
        {
            var spots = AtticSpot.Active;
            float total = 0f;
            for (int i = 0; i < spots.Count; i++)
            {
                var s = spots[i];
                if (s == null || !predicate(s) || !s.IsAvailableFor(gameObject)) continue;
                if (s == _lastSpot && spots.Count > 1) continue;
                total += s.Weight;
            }
            if (total <= 0f) return null;
            float r = (float)_rng.NextDouble() * total;
            for (int i = 0; i < spots.Count; i++)
            {
                var s = spots[i];
                if (s == null || !predicate(s) || !s.IsAvailableFor(gameObject)) continue;
                if (s == _lastSpot && spots.Count > 1) continue;
                r -= s.Weight;
                if (r <= 0f) return s;
            }
            return null;
        }

        private bool MoveTo(AtticSpot spot)
        {
            if (spot == null || !AgentReady()) return false;
            Vector3 dest = spot.ApproachPosition;
            if (NavMesh.SamplePosition(dest, out var hit, 0.6f, agent.areaMask))
                dest = hit.position;
            if (!agent.SetDestination(dest)) return false;
            agent.isStopped = false;
            if (spot.Type == SpotType.WanderPoint) _targetSpot = spot;
            return true;
        }

        private static ApotBrainState ArrivalStateFor(AtticSpot spot)
        {
            if (spot == null) return ApotBrainState.Idle;
            switch (spot.Type)
            {
                case SpotType.SitSpot: return ApotBrainState.Sitting;
                case SpotType.WanderPoint: return ApotBrainState.Idle;
                default: return ApotBrainState.Inspecting;
            }
        }

        // ---------------- transitions ----------------

        /// <summary>Change state. Public for tests and scripted sequences.</summary>
        public void EnterState(ApotBrainState next)
        {
            EnsureInitialized();
            var prev = _state;
            if (prev == ApotBrainState.Sitting && next != ApotBrainState.Sitting && _hasSitting && animator != null)
                animator.SetBool(_hashSitting, false);

            PreviousState = prev;
            _state = next;
            _stateTime = 0f;
            _standingUp = false;
            _hasFacing = false;

            switch (next)
            {
                case ApotBrainState.Idle:
                    StopAgent();
                    _stateDuration = RandomRange(idleMinSeconds, idleMaxSeconds);
                    if (_targetSpot != null)
                    {
                        if (_targetSpot.Type == SpotType.WanderPoint) _lastSpot = _targetSpot;
                        else _targetSpot.Release(gameObject); // idempotent: only clears if we hold it
                    }
                    _targetSpot = null;
                    SetAutoExpression(ApotExpression.Neutral);
                    break;

                case ApotBrainState.Wander:
                    _stateDuration = moveTimeoutSeconds;
                    SetAutoExpression(ApotExpression.Neutral);
                    break;

                case ApotBrainState.MovingToSpot:
                    _stateDuration = moveTimeoutSeconds;
                    SetAutoExpression(ApotExpression.Curious);
                    break;

                case ApotBrainState.Inspecting:
                    StopAgent();
                    _stateDuration = _targetSpot != null ? _targetSpot.RandomStaySeconds(_rng) : 5f;
                    if (_targetSpot != null)
                    {
                        _lastSpot = _targetSpot;
                        SetFacing(_targetSpot.GetFacingDirection(transform.position));
                    }
                    SetAutoExpression(_targetSpot != null && _targetSpot.Type == SpotType.MirrorSpot
                        ? ApotExpression.Happy
                        : ApotExpression.Curious);
                    TriggerLookAround();
                    break;

                case ApotBrainState.Sitting:
                    StopAgent();
                    _stateDuration = _targetSpot != null ? _targetSpot.RandomStaySeconds(_rng) : 10f;
                    if (_targetSpot != null)
                    {
                        _lastSpot = _targetSpot;
                        SetFacing(_targetSpot.GetFacingDirection(transform.position));
                    }
                    if (_hasSitting) animator.SetBool(_hashSitting, true);
                    SetAutoExpression(_rng.NextDouble() < 0.5 ? ApotExpression.Happy : ApotExpression.Neutral);
                    break;

                case ApotBrainState.LookingAtCamera:
                    StopAgent();
                    ReleaseSpot();
                    _stateDuration = lookAtCameraSeconds;
                    SetAutoExpression(ApotExpression.Curious);
                    FaceCamera();
                    break;
            }

            if (prev != next) StateChanged?.Invoke(prev, next);
        }

        private void SetAutoExpression(ApotExpression e)
        {
            if (_externalExpression) return;
            if (face != null) face.SetExpression(e);
        }

        private void TriggerLookAround()
        {
            if (_hasLookAround) animator.SetTrigger(_hashLookAround);
        }

        // ---------------- helpers ----------------

        private bool AgentReady() => agent != null && agent.enabled && agent.isOnNavMesh;

        private void StopAgent()
        {
            if (!AgentReady()) return;
            agent.isStopped = true;
            agent.ResetPath();
            agent.velocity = Vector3.zero;
        }

        private void ReleaseSpot()
        {
            if (_targetSpot != null && _targetSpot.Type != SpotType.WanderPoint) _targetSpot.Release(gameObject);
        }

        private float RandomRange(float a, float b)
        {
            float lo = Mathf.Min(a, b), hi = Mathf.Max(a, b);
            return Mathf.Lerp(lo, hi, (float)_rng.NextDouble());
        }

        private Transform GetCameraTransform()
        {
            if (cameraTarget != null) return cameraTarget;
            var cam = Camera.main;
            return cam != null ? cam.transform : null;
        }

        private void FaceCamera()
        {
            var cam = GetCameraTransform();
            if (cam == null) return;
            Vector3 d = cam.position - transform.position;
            d.y = 0f;
            if (d.sqrMagnitude > 1e-4f) SetFacing(d.normalized);
        }

        private void SetFacing(Vector3 dir)
        {
            dir.y = 0f;
            if (dir.sqrMagnitude < 1e-6f) return;
            _facingDir = dir.normalized;
            _hasFacing = true;
        }

        private void UpdateFacing(float dt)
        {
            if (!_hasFacing) return;
            if (_state == ApotBrainState.Wander || _state == ApotBrainState.MovingToSpot) return;
            Quaternion target = Quaternion.LookRotation(_facingDir, Vector3.up);
            transform.rotation = Quaternion.RotateTowards(transform.rotation, target, turnSpeedDegPerSec * dt);
            if (Quaternion.Angle(transform.rotation, target) < 0.5f) _hasFacing = false;
        }

        private void SyncAnimator(float dt)
        {
            if (animator == null || animator.runtimeAnimatorController == null) return;
            float speed = 0f;
            if (AgentReady() && (_state == ApotBrainState.Wander || _state == ApotBrainState.MovingToSpot))
            {
                Vector3 v = agent.velocity; v.y = 0f;
                speed = v.magnitude;
            }
            _speedSmoothed = Mathf.MoveTowards(_speedSmoothed, speed, 3f * dt);
            if (_hasSpeed) animator.SetFloat(_hashSpeed, _speedSmoothed);
            if (_hasSitting) animator.SetBool(_hashSitting, _state == ApotBrainState.Sitting && !_standingUp);
        }

        // ---------------- pause / external commands ----------------

        public void Pause()
        {
            if (_paused) return;
            _paused = true;
            _stateBeforePause = _state;
            if (AgentReady()) agent.isStopped = true;
            if (animator != null) animator.speed = 0f;
        }

        public void Resume()
        {
            if (!_paused) return;
            _paused = false;
            if (animator != null) animator.speed = 1f;
            if (AgentReady() && (_stateBeforePause == ApotBrainState.Wander || _stateBeforePause == ApotBrainState.MovingToSpot))
                agent.isStopped = false;
        }

        /// <summary>Queue a command; executed at the start of the next tick (deterministic ordering).</summary>
        public void EnqueueCommand(Action command)
        {
            if (command != null) _pendingCommands.Enqueue(command);
        }

        public void CommandGoTo(AtticSpot spot)
        {
            if (spot == null) return;
            if (_state == ApotBrainState.Sitting && !_standingUp) { EnqueueCommand(() => CommandGoTo(spot)); BeginStandUp(); return; }
            ReleaseSpot();
            if (spot.Type != SpotType.WanderPoint && !spot.TryOccupy(gameObject)) return;
            _targetSpot = spot;
            if (!MoveTo(spot)) { ReleaseSpot(); _targetSpot = null; return; }
            EnterState(spot.Type == SpotType.WanderPoint ? ApotBrainState.Wander : ApotBrainState.MovingToSpot);
        }

        public void CommandSit(AtticSpot sitSpot) 
        {
            if (sitSpot == null || sitSpot.Type != SpotType.SitSpot) return;
            CommandGoTo(sitSpot);
        }

        public void CommandWander()
        {
            var wp = PickSpot(s => s.Type == SpotType.WanderPoint);
            if (wp != null) CommandGoTo(wp);
        }

        public void CommandLookAtCamera(float seconds = -1f)
        {
            if (_state == ApotBrainState.Sitting && !_standingUp) { EnqueueCommand(() => CommandLookAtCamera(seconds)); BeginStandUp(); return; }
            ReleaseSpot();
            _targetSpot = null;
            EnterState(ApotBrainState.LookingAtCamera);
            if (seconds > 0f) _stateDuration = seconds;
        }

        /// <summary>Override facial expression from outside; pass release=true to give control back to the FSM.</summary>
        public void CommandSetExpression(ApotExpression expression, bool hold = true)
        {
            _externalExpression = hold;
            if (face != null) face.SetExpression(expression);
        }

        public void ReleaseExpressionOverride() => _externalExpression = false;

        public void CommandSetHood(bool up)
        {
            if (face != null) face.SetHoodUp(up);
        }

        private void BeginStandUp()
        {
            if (_state != ApotBrainState.Sitting || _standingUp) return;
            _standingUp = true;
            _standUpTimer = 0f;
            if (_hasSitting) animator.SetBool(_hashSitting, false);
        }
    }
}
