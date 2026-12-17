// Pink Hill Zone: wind, cloth, looms, the lantern's hum and creaking wood.
//
// Every place that makes a steady sound is only a few numbers in a list. The nearest ones borrow a source from a small pool,
// so the number of places costs next to nothing. Looms and people humming stop when you come near, like the rest of the town.
using UdonSharp;
using UnityEngine;
using VRC.SDKBase;

[UdonBehaviourSyncMode(BehaviourSyncMode.None)]
public class IslandSounds : UdonSharpBehaviour
{
    [Header("Wind, heard everywhere")]
    [SerializeField] private AudioSource[] wind;
    [SerializeField] private float windVolume = 0.3f;
    [Tooltip("How much of it is left under a roof")]
    [SerializeField] private float windIndoors = 0.35f;
    [SerializeField] private LayerMask roofs;

    [Header("Places with a steady sound")]
    [SerializeField] private AudioSource[] pool;
    [SerializeField] private Vector3[] places;
    [SerializeField] private AudioClip[] clips;
    [SerializeField] private float[] volumes;
    [Tooltip("Full loudness this near (m)")]
    [SerializeField] private float[] near;
    [Tooltip("Silent this far off (m)")]
    [SerializeField] private float[] far;
    [Tooltip("They stop what they are doing when you are this near (m). 0 for things that aren't people.")]
    [SerializeField] private float[] shy;

    [Header("Creaks")]
    [SerializeField] private AudioSource creaker;
    [SerializeField] private AudioClip[] creaks;
    [SerializeField] private Vector3[] creakPlaces;
    [SerializeField] private float creakReach = 80f;

    private VRCPlayerApi _me;
    private int[] _source;     // which source each place has, -1 for none
    private bool[] _taken;
    private bool[] _stopped;   // they have heard you
    private float[] _calmAt;   // when they get back to work
    private float[] _looked;   // when each place was last seen to
    private int _place;
    private float _windNow;
    private float _windWanted;
    private float _nextRoof;
    private float _nextCreak;
    private int _lastCreak = -1;

    void Start()
    {
        _me = Networking.LocalPlayer;
        int n = places.Length;
        _source = new int[n];
        _stopped = new bool[n];
        _calmAt = new float[n];
        _looked = new float[n];
        for (int i = 0; i < n; i++) _source[i] = -1;
        _taken = new bool[pool.Length];
        for (int i = 0; i < wind.Length; i++) { wind[i].volume = 0f; wind[i].Play(); }
        _windWanted = 1f;
        _nextCreak = Time.time + 8f;
    }

    void Update()
    {
        if (!Utilities.IsValid(_me)) return;
        float now = Time.time;
        Vector3 ear = _me.GetTrackingData(VRCPlayerApi.TrackingDataType.Head).position;
        Wind(ear, now);
        if (places.Length > 0)
        {
            _place = (_place + 1) % places.Length;
            Place(_place, ear, now);
        }
        if (now >= _nextCreak) Creak(ear, now);
    }

    // The recordings swell in turn, so that the mix never repeats. Under a roof it drops.
    private void Wind(Vector3 ear, float now)
    {
        if (now >= _nextRoof)
        {
            _nextRoof = now + 0.5f;
            _windWanted = Physics.Raycast(ear, Vector3.up, 7f, roofs, QueryTriggerInteraction.Ignore) ? windIndoors : 1f;
        }
        _windNow = Mathf.MoveTowards(_windNow, _windWanted, Time.deltaTime * 0.7f);
        for (int i = 0; i < wind.Length; i++)
            wind[i].volume = windVolume * _windNow * (0.65f + 0.35f * Mathf.Sin(now * (0.11f + 0.04f * i) + i * 2.4f));
    }

    // One place a frame
    private void Place(int i, Vector3 ear, float now)
    {
        float dt = Mathf.Min(now - _looked[i], 0.5f);
        _looked[i] = now;
        float away = Vector3.Distance(ear, places[i]);
        int s = _source[i];
        if (away > far[i])
        {
            if (s >= 0) Give(i);
            return;
        }
        if (shy[i] > 0f)
        {
            if (away < shy[i]) { _stopped[i] = true; _calmAt[i] = now + 12f; }
            else if (_stopped[i] && away > shy[i] + 8f && now > _calmAt[i]) _stopped[i] = false;
        }
        if (s < 0)
        {
            if (_stopped[i]) return;
            s = 0;
            while (s < pool.Length && _taken[s]) s++;
            if (s == pool.Length) return;
            _taken[s] = true;
            _source[i] = s;
            AudioSource a = pool[s];
            a.transform.position = places[i];
            a.clip = clips[i];
            a.minDistance = near[i];
            a.maxDistance = far[i];
            a.volume = 0f;
            a.Play();
            a.time = Random.Range(0f, clips[i].length * 0.9f);
            return;
        }
        float to = _stopped[i] ? 0f : volumes[i];
        float v = Mathf.MoveTowards(pool[s].volume, to, dt * (_stopped[i] ? 3f : 0.3f));
        pool[s].volume = v;
        if (v == 0f && _stopped[i]) Give(i);
    }

    private void Give(int i)
    {
        int s = _source[i];
        pool[s].Stop();
        _taken[s] = false;
        _source[i] = -1;
    }

    // Big old wood and rope, easing in the wind
    private void Creak(Vector3 ear, float now)
    {
        _nextCreak = now + Random.Range(5f, 14f);
        if (creaks.Length == 0 || creakPlaces.Length == 0 || creaker.isPlaying) return;
        int first = Random.Range(0, creakPlaces.Length);
        for (int i = 0; i < creakPlaces.Length; i++)
        {
            Vector3 at = creakPlaces[(first + i) % creakPlaces.Length];
            if ((at - ear).sqrMagnitude > creakReach * creakReach) continue;
            int k = Random.Range(0, creaks.Length);
            if (k == _lastCreak) k = (k + 1) % creaks.Length;
            _lastCreak = k;
            creaker.transform.position = at;
            creaker.pitch = Random.Range(0.85f, 1.05f);
            creaker.PlayOneShot(creaks[k], Random.Range(0.5f, 0.9f));
            return;
        }
    }
}
