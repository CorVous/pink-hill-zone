// Pink Hill Zone: the people of Thrum, who hear you coming. shy_townsfolk.md, beside the house notes, says who they are and why they hide.
//
// One of these runs the whole town. Nothing is synced: everyone has their own sightings. Each frame it moves the few things that
// are moving and looks at one house. Figures and sounds come from small pools, and nothing here has a collider.
using UdonSharp;
using UnityEngine;
using VRC.SDKBase;

[UdonBehaviourSyncMode(BehaviourSyncMode.None)]
public class ShyTownsfolk : UdonSharpBehaviour
{
    [Header("Where it happens")]
    [SerializeField] private Vector3 middle;
    [Tooltip("Nothing runs further out than this (m)")]
    [SerializeField] private float reach = 130f;
    [Tooltip("What can hide a figure: walls, ground and trunks")]
    [SerializeField] private LayerMask walls;

    [Header("Houses")]
    [SerializeField] private Vector3[] houses;
    [Tooltip("These never go dark. 48 Welcome is the one.")]
    [SerializeField] private bool[] neverDark;
    [Tooltip("Every renderer with lamps in it, and the house each belongs to")]
    [SerializeField] private Renderer[] lamps;
    [SerializeField] private int[] lampHouse;
    [SerializeField] private Color[] lampColour;

    [Header("Figures")]
    [SerializeField] private Transform[] figures;
    [SerializeField] private Renderer[] figureLooks;
    [SerializeField] private MeshFilter[] figureShapes;
    [SerializeField] private Mesh[] people;
    [Tooltip("Places to stand, each with two ways to slip out of sight")]
    [SerializeField] private Vector3[] spots;
    [SerializeField] private Vector3[] hideA;
    [SerializeField] private Vector3[] hideB;
    [Tooltip("Nobody is seen or heard nearer than this (m): the houses next door are always empty. Lamps go out a little past it, further the louder you are.")]
    [SerializeField] private float nearest = 20f;
    [Tooltip("or seen further off than this (m)")]
    [SerializeField] private float furthest = 70f;

    [Header("People at home")]
    [Tooltip("One more figure, for windows and doorways")]
    [SerializeField] private Transform insider;
    [SerializeField] private Renderer insiderLook;
    [SerializeField] private MeshFilter insiderShape;
    [Tooltip("Where they stand, seen from the lanes, the step that hides them, and whose house it is")]
    [SerializeField] private Vector3[] indoors;
    [SerializeField] private Vector3[] indoorsHide;
    [SerializeField] private int[] indoorsHouse;

    [Header("Sounds")]
    [SerializeField] private AudioSource[] voices;
    [Tooltip("Footsteps, one kind of feet after another")]
    [SerializeField] private AudioClip[] steps;
    [Tooltip("Where each kind of feet starts in that list")]
    [SerializeField] private int[] feet;
    [SerializeField] private AudioClip[] doorCloths;
    [SerializeField] private AudioClip[] pots;
    [SerializeField] private AudioClip[] hushes;
    [SerializeField] private AudioClip[] stools;
    [Tooltip("A lamp blown out")]
    [SerializeField] private AudioClip[] puffs;
    [SerializeField] private AudioClip[] coughs;
    [Tooltip("Tea being stirred, when they think you've gone")]
    [SerializeField] private AudioClip[] stirs;
    [Tooltip("Talk through a wall, when they think you've gone")]
    [SerializeField] private AudioClip[] murmurs;

    [Header("Things just left behind")]
    [Tooltip("A stool still rocking, a spindle still turning. Their own pivots.")]
    [SerializeField] private Transform[] left;
    [SerializeField] private bool[] leftSpins;

    // How loud you have been, 0 to 1, and how long you have been quiet (s)
    private float _noise;
    private float _quiet;

    private VRCPlayerApi _me;
    private MaterialPropertyBlock _block;
    private int _lampId;
    private int _fadeId;
    private float _wake;

    private float[] _glow;        // each house's lamps now, 0 to 1
    private float[] _shown;       // and as last sent to its renderers
    private int[] _firstLamp;     // where its lamps start in the list, which goes house by house
    private float[] _turn;        // when it next changes its mind
    private bool[] _dark;
    private float[] _goesAt;      // when the dark gets to it
    private float[] _visited;     // when each thing left behind was last set going
    private Quaternion[] _rest;
    private int[] _busy;          // houses whose lamps are changing, so that the rest cost nothing
    private int _busyCount;
    private int _house;
    private int _thing;
    private int _moving = -1;     // the thing left behind that is moving
    private float _movingSince;

    private int[] _state;         // 0 away, 1 watching, 2 slipping off
    private float[] _since;
    private float[] _stared;
    private int[] _spot;
    private Vector3[] _to;
    private float _nextFigure;
    private int _lastSpot = -1;

    private int _home;            // the one at home: 0 away, 1 at the window, 2 ducking
    private int _homeSpot;
    private int _lastHome = -1;
    private float _homeSince;
    private float _homeStared;
    private float _nextHome;

    private Vector3[] _voiceGoes; // how a sound moves (m/s); zero when it stays put
    private float[] _voiceSteps;  // when its next footstep falls
    private int[] _voiceLeft;     // footsteps still to come
    private int[] _voiceFeet;     // whose feet
    private int[] _voiceHouse;    // the house a long sound comes from, -1 if none. It stops dead when they hear you
    private AudioClip[][] _pools;
    private int[] _lastClip;      // what each pool played last, so that it isn't played twice running
    private float _nextPuff;
    private float _nextCough;
    private float _nextFlee;
    private float _nextMurmur;
    private float _nextHush;
    private float _nextChatter;

    private const int Steps = 0, Cloths = 1, Pots = 2, Hushes = 3, Stools = 4, Puffs = 5, Coughs = 6, Stirs = 7, Murmurs = 8;

    private const float Stare = 1.5f;          // Seconds you can look at someone before they go
    private const float SlipTime = 0.6f;
    private const float DuckTime = 0.45f;
    private const float LampAfterDuck = 0.12f; // They are out of sight this long before their lamp dies
    private const float WaveSpeed = 14f;       // How fast the dark runs ahead of you (m/s)
    private const float CalmAfter = 20f;       // Quiet for this long and the first lamps come back
    private const float SettledAfter = 60f;    // and for this long, they forget you are there
    private const float LampStep = 0.07f;      // Smallest change of a lamp worth sending

    void Start()
    {
        _me = Networking.LocalPlayer;
        _block = new MaterialPropertyBlock();
        _lampId = VRCShader.PropertyToID("_LampColor");
        _fadeId = VRCShader.PropertyToID("_Fade");
        int n = houses.Length;
        _glow = new float[n];
        _shown = new float[n];
        _turn = new float[n];
        _dark = new bool[n];
        _goesAt = new float[n];
        _busy = new int[n];
        for (int i = 0; i < n; i++) { _glow[i] = 1f; _shown[i] = 1f; }
        _firstLamp = new int[n];
        for (int k = lamps.Length - 1; k >= 0; k--) _firstLamp[lampHouse[k]] = k;

        n = figures.Length;
        _state = new int[n];
        _since = new float[n];
        _stared = new float[n];
        _spot = new int[n];
        _to = new Vector3[n];
        for (int i = 0; i < n; i++) figureLooks[i].enabled = false;

        n = voices.Length;
        _voiceGoes = new Vector3[n];
        _voiceSteps = new float[n];
        _voiceLeft = new int[n];
        _voiceFeet = new int[n];
        _voiceHouse = new int[n];
        for (int i = 0; i < n; i++) _voiceHouse[i] = -1;
        _pools = new AudioClip[][] { steps, doorCloths, pots, hushes, stools, puffs, coughs, stirs, murmurs };
        _lastClip = new int[_pools.Length];
        for (int i = 0; i < _lastClip.Length; i++) _lastClip[i] = -1;

        n = left.Length;
        _visited = new float[n];
        _rest = new Quaternion[n];
        for (int i = 0; i < n; i++) { _visited[i] = -999f; _rest[i] = left[i].localRotation; }

        insiderLook.enabled = false;
        _nextFigure = Time.time + 6f;
        _nextHome = Time.time + 3f;
    }

    void Update()
    {
        float now = Time.time;
        if (now < _wake || !Utilities.IsValid(_me)) return;

        VRCPlayerApi.TrackingData head = _me.GetTrackingData(VRCPlayerApi.TrackingDataType.Head);
        Vector3 eye = head.position;
        Vector3 far = eye - middle;
        far.y = 0f;
        if (far.sqrMagnitude > reach * reach)
        {
            // Everyone goes home while you are away, and it looks again in a second.
            AllAway();
            _wake = now + 1f;
            return;
        }

        float dt = Time.deltaTime;
        Listen(dt);
        Houses(eye, now, dt);
        Vector3 look = head.rotation * Vector3.forward;
        Figures(eye, look, now, dt);
        AtHome(eye, look, now, dt);
        Voices(now, dt);
        LeftBehind(eye, now);
    }

    // Moving is noisy and faster more so. Standing still lets it die away. VRChat's ordinary pace is 4 m/s
    // (a stick pushed all the way), so that only counts as middling: they still peek at you, and lamps go out further ahead.
    private void Listen(float dt)
    {
        Vector3 v = _me.GetVelocity();
        float speed = Mathf.Sqrt(v.x * v.x + v.z * v.z);
        float loud = Mathf.Clamp01((speed - 1f) / 7f);
        if (loud > _noise) _noise = Mathf.MoveTowards(_noise, loud, dt * 1.5f);
        else _noise = Mathf.MoveTowards(_noise, loud, dt * 0.06f);
        _quiet = speed > 0.6f ? 0f : _quiet + dt;
    }

    private void Houses(Vector3 eye, float now, float dt)
    {
        int n = houses.Length;
        if (n == 0) return;

        // One house a frame makes up its mind.
        _house = (_house + 1) % n;
        int h = _house;
        if (!neverDark[h] && now >= _turn[h])
        {
            float away = Vector3.Distance(eye, houses[h]);
            // The dark reaches further the louder you are, and draws in as you stay quiet. Once they've settled it's gone.
            float calm = Mathf.Clamp01((_quiet - CalmAfter) / (SettledAfter - CalmAfter));
            float hush = (nearest + Mathf.Lerp(2f, 24f, _noise)) * (1f - calm);
            bool dark = _dark[h] ? away < hush + 6f : away < hush;
            if (dark != _dark[h])
            {
                SetDark(h, dark);
                if (dark)
                {
                    _turn[h] = now + 4f;
                    _goesAt[h] = now + away / WaveSpeed;
                    // Whoever is at the window gets out of sight first.
                    if (_home == 1 && indoorsHouse[_homeSpot] == h) Duck(now);
                    if (away > nearest) Flee(houses[h], eye, now);
                }
                else _turn[h] = now + Random.Range(1f, 5f);
            }
        }

        // Lamps go out fast, one after another away from you, and come back slowly. Only ones that are changing cost anything.
        for (int b = _busyCount - 1; b >= 0; b--)
        {
            int i = _busy[b];
            if (_dark[i] && now < _goesAt[i]) continue;
            // Next door nobody blows the lamp out. It only burns low.
            bool far = (houses[i] - eye).sqrMagnitude > nearest * nearest;
            if (_dark[i] && _glow[i] == 1f && now >= _nextPuff && far)
            {
                _nextPuff = now + Random.Range(1.5f, 4f);
                Say(Puffs, houses[i] + Vector3.up * 1.5f, 0.45f, -1);
            }
            float to = _dark[i] ? 0f : 1f;
            _glow[i] = Mathf.MoveTowards(_glow[i], to, dt * (_dark[i] && far ? 5f : 0.35f));
            bool done = _glow[i] == to;
            if (!done && Mathf.Abs(_glow[i] - _shown[i]) < LampStep) continue;
            _shown[i] = _glow[i];
            for (int k = _firstLamp[i]; k < lamps.Length; k++)
            {
                if (lampHouse[k] != i) break;
                // Fully lit again, they go back to plain materials, which draw together.
                if (_shown[i] >= 1f) { lamps[k].SetPropertyBlock(null); continue; }
                _block.Clear();
                _block.SetColor(_lampId, lampColour[k] * _shown[i]);
                lamps[k].SetPropertyBlock(_block);
            }
            if (done) _busy[b] = _busy[--_busyCount];
        }
    }

    private void SetDark(int h, bool dark)
    {
        if (_dark[h] == dark) return;
        _dark[h] = dark;
        if (dark)
        {
            for (int v = 0; v < voices.Length; v++)
            {
                if (_voiceHouse[v] != h) continue;
                voices[v].Stop();
                _voiceHouse[v] = -1;
            }
        }
        for (int b = 0; b < _busyCount; b++) if (_busy[b] == h) return;
        _busy[_busyCount++] = h;
    }

    private void Figures(Vector3 eye, Vector3 look, float now, float dt)
    {
        if (now >= _nextFigure && _noise < 0.6f) Appear(eye, look, now);

        for (int i = 0; i < figures.Length; i++)
        {
            if (_state[i] == 0) continue;
            Transform f = figures[i];
            Vector3 to = f.position + Vector3.up * 1.2f - eye;
            float away = to.magnitude;
            float t = now - _since[i];
            if (away < nearest) { Away(i, now); continue; }   // you respawned or teleported right up to them

            if (_state[i] == 1)
            {
                bool seen = Vector3.Dot(to, look) > 0.97f * away;
                _stared[i] = seen ? _stared[i] + dt : Mathf.Max(_stared[i] - dt * 0.5f, 0f);
                // Once you have been still a long while they put up with being looked at for longer.
                float patience = _quiet > SettledAfter ? Stare * 4f : Stare;
                if (away < nearest + 3f || _stared[i] > patience || _noise > 0.85f) SlipOff(i, eye, now);
                else if (t > 25f && Vector3.Dot(to, look) < 0.3f * away) Away(i, now);
            }
            else
            {
                float s = t / SlipTime;
                if (s >= 1f) { Away(i, now); continue; }
                Vector3 from = spots[_spot[i]];
                f.position = Vector3.Lerp(from, _to[i], s * s * (3f - 2f * s));
                if (s > 0.6f)
                {
                    // Only matters where the cover isn't complete: they melt into the dark instead of vanishing.
                    _block.Clear();
                    _block.SetFloat(_fadeId, (s - 0.6f) / 0.4f);
                    figureLooks[i].SetPropertyBlock(_block);
                }
            }
        }
    }

    // Someone in a lit window or doorway. Catch their eye and they duck aside, and then the lamp dies.
    private void AtHome(Vector3 eye, Vector3 look, float now, float dt)
    {
        if (_home == 0)
        {
            if (now >= _nextHome && _noise < 0.6f) ComeToWindow(eye, look, now);
            return;
        }
        float t = now - _homeSince;
        Vector3 at = indoors[_homeSpot];
        if (_home == 2)
        {
            float s = t / DuckTime;
            if (s >= 1f) { LeaveWindow(now); return; }
            insider.position = Vector3.Lerp(at, indoorsHide[_homeSpot], s * s * (3f - 2f * s));
            return;
        }
        Vector3 to = at + Vector3.up * 1.2f - eye;
        float away = to.magnitude;
        if (away < nearest || away > furthest * 1.5f) { LeaveWindow(now); return; }
        float ahead = Vector3.Dot(to, look);
        _homeStared = ahead > 0.97f * away ? _homeStared + dt : Mathf.Max(_homeStared - dt * 0.5f, 0f);
        float patience = _quiet > SettledAfter ? Stare * 4f : Stare;
        if (away < nearest + 3f || _homeStared > patience || _noise > 0.85f)
        {
            int h = indoorsHouse[_homeSpot];
            if (!neverDark[h])
            {
                SetDark(h, true);
                _turn[h] = now + 7f;
                _goesAt[h] = now;
            }
            Duck(now);
        }
        else if (t > 40f && ahead < 0.3f * away) LeaveWindow(now);
    }

    private void Duck(float now)
    {
        _home = 2;
        _homeSince = now;
        int h = indoorsHouse[_homeSpot];
        _goesAt[h] = Mathf.Max(_goesAt[h], now + DuckTime + LampAfterDuck);
        Vector3 way = indoorsHide[_homeSpot] - indoors[_homeSpot];
        way.y = 0f;
        if (way.sqrMagnitude > 0.01f) insider.rotation = Quaternion.LookRotation(way);
    }

    private void LeaveWindow(float now)
    {
        insiderLook.enabled = false;
        _home = 0;
        _nextHome = now + Random.Range(6f, 14f);
    }

    // As outdoors, they are only ever already there when you turn your head. Tries one window a frame.
    private void ComeToWindow(Vector3 eye, Vector3 look, float now)
    {
        if (indoors.Length == 0) { _nextHome = now + 60f; return; }
        int s = Random.Range(0, indoors.Length);
        int h = indoorsHouse[s];
        if (s == _lastHome || _dark[h] || _glow[h] < 1f) return;
        Vector3 to = indoors[s] + Vector3.up * 1.2f - eye;
        float away = to.magnitude;
        if (away < nearest + 5f || away > furthest) return;
        float ahead = Vector3.Dot(to, look) / away;
        if (ahead > 0.34f || ahead < -0.8f) return;
        if (Physics.Linecast(eye, indoors[s] + Vector3.up * 1.2f, walls, QueryTriggerInteraction.Ignore)) return;

        Vector3 back = eye - indoors[s];
        back.y = 0f;
        insider.SetPositionAndRotation(indoors[s], Quaternion.LookRotation(back));
        insiderShape.sharedMesh = people[Random.Range(0, people.Length)];
        insiderLook.enabled = true;
        _home = 1;
        _homeSpot = s;
        _lastHome = s;
        _homeSince = now;
        _homeStared = 0f;
    }

    // Puts someone where you aren't looking but soon might be. Tries one place a frame.
    private void Appear(Vector3 eye, Vector3 look, float now)
    {
        int i = 0;
        while (i < _state.Length && _state[i] != 0) i++;
        if (i == _state.Length || spots.Length == 0) { _nextFigure = now + 3f; return; }

        int s = Random.Range(0, spots.Length);
        if (s == _lastSpot) return;
        for (int k = 0; k < _state.Length; k++) if (_state[k] != 0 && _spot[k] == s) return;
        Vector3 to = spots[s] + Vector3.up * 1.2f - eye;
        float away = to.magnitude;
        if (away < nearest + 5f || away > furthest) return;
        float ahead = Vector3.Dot(to, look) / away;
        bool hidden = Physics.Linecast(eye, spots[s] + Vector3.up * 1.2f, walls, QueryTriggerInteraction.Ignore);
        // Either between 70 and 125 degrees off, outside a headset's view and a turn of the head away,
        // or out in front but round a corner, there when you get to it.
        bool aside = ahead <= 0.34f && ahead >= -0.57f && !hidden;
        bool round = ahead > 0.5f && hidden && away > nearest + 10f;
        if (!aside && !round) return;

        Transform f = figures[i];
        Vector3 back = eye - spots[s];
        back.y = 0f;
        f.SetPositionAndRotation(spots[s], Quaternion.LookRotation(back));
        figureShapes[i].sharedMesh = people[Random.Range(0, people.Length)];
        _block.Clear();
        _block.SetFloat(_fadeId, 0f);
        figureLooks[i].SetPropertyBlock(_block);
        figureLooks[i].enabled = true;
        _state[i] = 1;
        _since[i] = now;
        _stared[i] = 0f;
        _spot[i] = s;
        _lastSpot = s;
        _nextFigure = now + Random.Range(7f, 16f);
    }

    private void SlipOff(int i, Vector3 eye, float now)
    {
        int s = _spot[i];
        // Whichever side puts a wall between you
        bool a = Physics.Linecast(eye, hideA[s] + Vector3.up, walls, QueryTriggerInteraction.Ignore);
        _to[i] = a ? hideA[s] : hideB[s];
        Vector3 way = _to[i] - spots[s];
        way.y = 0f;
        if (way.sqrMagnitude > 0.01f) figures[i].rotation = Quaternion.LookRotation(way);
        _state[i] = 2;
        _since[i] = now;
        Run(_to[i], eye, now, 0.15f);
    }

    private void Away(int i, float now)
    {
        figureLooks[i].enabled = false;
        _state[i] = 0;
        _nextFigure = Mathf.Max(_nextFigure, now + 5f);
    }

    private void AllAway()
    {
        for (int i = 0; i < _state.Length; i++)
        {
            if (_state[i] == 0) continue;
            figureLooks[i].enabled = false;
            _state[i] = 0;
        }
        for (int i = 0; i < voices.Length; i++) _voiceLeft[i] = 0;
        if (_home != 0) LeaveWindow(Time.time);
    }

    // A house has heard you: one small sound at the door, and feet going the other way.
    private void Flee(Vector3 house, Vector3 eye, float now)
    {
        if (now < _nextFlee) return;
        _nextFlee = now + Random.Range(3f, 8f);
        // The first house to hear you shushes the rest. After that it's whatever they knock over.
        if (now >= _nextHush)
        {
            _nextHush = now + Random.Range(12f, 25f);
            Say(Hushes, house + Vector3.up, 1f, -1);
        }
        else
        {
            float what = Random.value;
            Say(what < 0.45f ? Cloths : what < 0.75f ? Pots : Stools, house + Vector3.up, 0.6f, -1);
        }
        if (Random.value < 0.7f) Run(house, eye, now, 0.5f);
    }

    // Footsteps that start here and only ever get further from you
    private void Run(Vector3 from, Vector3 eye, float now, float wait)
    {
        int v = FreeVoice();
        if (v < 0) return;
        Vector3 way = from - eye;
        way.y = 0f;
        way = way.normalized;
        float turn = Random.Range(-0.5f, 0.5f);
        way = (way + new Vector3(way.z, 0f, -way.x) * turn).normalized;
        voices[v].transform.position = from;
        _voiceGoes[v] = way * 4.5f;
        _voiceLeft[v] = Random.Range(7, 12);
        _voiceFeet[v] = Random.Range(0, feet.Length);
        _voiceSteps[v] = now + wait;
    }

    // Give it a house and the sound stops the moment that house hears you.
    private void Say(int pool, Vector3 at, float volume, int house)
    {
        int n = _pools[pool].Length;
        int v = FreeVoice();
        if (v < 0 || n == 0) return;
        AudioSource a = voices[v];
        a.transform.position = at;
        a.pitch = Random.Range(0.92f, 1.08f);
        _voiceHouse[v] = house;
        a.PlayOneShot(Pick(pool, 0, n), volume * Random.Range(0.8f, 1f));
    }

    // Any clip between these two places in the pool but the one it played last
    private AudioClip Pick(int pool, int from, int to)
    {
        int k = Random.Range(from, to);
        if (k == _lastClip[pool] && to - from > 1) k = k + 1 < to ? k + 1 : from;
        _lastClip[pool] = k;
        return _pools[pool][k];
    }

    private int FreeVoice()
    {
        for (int i = 0; i < voices.Length; i++) if (_voiceLeft[i] == 0 && !voices[i].isPlaying) return i;
        return -1;
    }

    private void Voices(float now, float dt)
    {
        for (int i = 0; i < voices.Length; i++)
        {
            if (_voiceLeft[i] == 0) continue;
            AudioSource a = voices[i];
            a.transform.position += _voiceGoes[i] * dt;
            if (now < _voiceSteps[i]) continue;
            if (feet.Length > 0)
            {
                int kind = _voiceFeet[i];
                a.pitch = Random.Range(1.05f, 1.25f);
                _voiceHouse[i] = -1;
                a.PlayOneShot(Pick(Steps, feet[kind], kind + 1 < feet.Length ? feet[kind + 1] : steps.Length), Mathf.Clamp01(_voiceLeft[i] * 0.15f));
            }
            _voiceLeft[i]--;
            _voiceSteps[i] = now + Random.Range(0.15f, 0.21f);
        }

        if (houses.Length == 0) return;
        // Stand still in a street gone dark and somebody hiding can't hold it in.
        if (now >= _nextCough && _quiet > 6f && _quiet < CalmAfter)
        {
            _nextCough = now + 5f;
            int h = Nearby(true, nearest, 55f);
            if (h >= 0)
            {
                _nextCough = now + Random.Range(35f, 80f);
                Say(Coughs, houses[h] + Vector3.up, 0.7f, -1);
            }
        }

        // Talk carries from the lit houses out past the dark, even while you walk. It stops when that house hears you.
        if (now >= _nextChatter && murmurs.Length > 0)
        {
            _nextChatter = now + 4f;
            float edge = nearest + Mathf.Lerp(2f, 24f, _noise) + 4f;
            int far = Nearby(false, edge, edge + 25f);
            if (far >= 0)
            {
                _nextChatter = now + Random.Range(14f, 30f);
                Say(Murmurs, houses[far] + Vector3.up, 1f, far);
            }
        }

        // Stay still long enough and the town picks up where it left off, a few doors away.
        if (_quiet < SettledAfter || now < _nextMurmur) return;
        _nextMurmur = now + Random.Range(6f, 16f);
        int home = Nearby(false, nearest, 65f);
        if (home < 0) return;
        float what = Random.value;
        bool talk = what < 0.4f && murmurs.Length > 0;
        Say(talk ? Murmurs : what < 0.6f ? Stirs : what < 0.8f ? Pots : what < 0.9f ? Stools : Cloths, houses[home] + Vector3.up, talk ? 0.9f : 0.5f, home);
    }

    // Some house between these distances, dark or not, or -1
    private int Nearby(bool dark, float from, float to)
    {
        Vector3 me = _me.GetPosition();
        int first = Random.Range(0, houses.Length);
        for (int i = 0; i < houses.Length; i++)
        {
            int h = (first + i) % houses.Length;
            float d = (houses[h] - me).sqrMagnitude;
            if (_dark[h] == dark && d > from * from && d < to * to) return h;
        }
        return -1;
    }

    // Come near something they were using a moment ago and it is still moving, once, until it has been left in peace again.
    private void LeftBehind(Vector3 eye, float now)
    {
        if (left.Length == 0) return;
        if (_moving >= 0)
        {
            float t = now - _movingSince;
            Transform m = left[_moving];
            float dying = Mathf.Exp(-t * 0.45f);
            if (dying < 0.02f)
            {
                if (!leftSpins[_moving]) m.localRotation = _rest[_moving];
                _moving = -1;
            }
            else if (leftSpins[_moving]) m.localRotation = _rest[_moving] * Quaternion.Euler(0f, 900f * (1f - dying), 0f);
            else m.localRotation = _rest[_moving] * Quaternion.Euler(Mathf.Sin(t * 5.5f) * 11f * dying, 0f, 0f);
            return;
        }
        _thing = (_thing + 1) % left.Length;
        if (now - _visited[_thing] < 90f) return;
        if ((left[_thing].position - eye).sqrMagnitude > 49f) return;
        _visited[_thing] = now;
        _moving = _thing;
        _movingSince = now;
    }
}
