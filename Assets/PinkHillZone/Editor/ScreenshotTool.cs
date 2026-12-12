using System;
using System.IO;
using UnityEditor;
using UnityEngine;

namespace PinkHillZone
{
    // Takes high quality pictures of what the Scene view shows, with the main camera's look (post-processing, HDR).
    // Open it with Tools > Pink Hill Zone > Screenshot Tool. Pictures go into "Screenshots", next to the Assets folder.
    // Editor only: nothing here goes into the world.
    public class ScreenshotTool : EditorWindow
    {
        const string Menu = "Tools/Pink Hill Zone/";
        const string Prefs = "PinkHillZone.Screenshot.";
        const long LargestDrawn = 40000000;      // Pixels drawn at once (8K, or 4K at double size). More can run out of graphics memory.

        static readonly string[] SizeNames = { "Full HD (1080)", "1440", "4K (2160)", "8K (4320)" };
        static readonly int[] Sizes = { 1080, 1440, 2160, 4320 };
        static readonly string[] ShapeNames = { "Same as the Scene view", "Wide 16:9", "Square 1:1", "Upright 9:16", "VRChat thumbnail 4:3" };
        static readonly float[] Shapes = { 0f, 16f / 9f, 1f, 9f / 16f, 4f / 3f };

        static int Size { get => Mathf.Clamp(EditorPrefs.GetInt(Prefs + "Size", 2), 0, Sizes.Length - 1); set => EditorPrefs.SetInt(Prefs + "Size", value); }
        static int Shape { get => Mathf.Clamp(EditorPrefs.GetInt(Prefs + "Shape", 0), 0, Shapes.Length - 1); set => EditorPrefs.SetInt(Prefs + "Shape", value); }
        static bool Smooth { get => EditorPrefs.GetBool(Prefs + "Smooth", true); set => EditorPrefs.SetBool(Prefs + "Smooth", value); }
        static bool FullDetail { get => EditorPrefs.GetBool(Prefs + "FullDetail", true); set => EditorPrefs.SetBool(Prefs + "FullDetail", value); }

        static string Folder => Path.GetFullPath(Path.Combine(Application.dataPath, "..", "Screenshots"));

        string last;

        [MenuItem(Menu + "Screenshot Tool")]
        static void Open() => GetWindow<ScreenshotTool>("Screenshot").minSize = new Vector2(300, 210);

        [MenuItem(Menu + "Take Screenshot _F12")]
        static void TakeFromMenu() => Take();

        void OnGUI()
        {
            EditorGUILayout.Space();
            Size = EditorGUILayout.Popup(new GUIContent("Size", "The length of the picture's shorter side"), Size, SizeNames);
            Shape = EditorGUILayout.Popup(new GUIContent("Shape", "The top and bottom always match the Scene view. Other shapes show more or less at the sides."), Shape, ShapeNames);
            Smooth = EditorGUILayout.Toggle(new GUIContent("Extra smooth edges", "Draws at double size and shrinks it. Skipped when that would be too large, as at 8K."), Smooth);
            FullDetail = EditorGUILayout.Toggle(new GUIContent("Full detail far away", "Draws distant trees and buildings with more detail than players see"), FullDetail);

            SceneView view = SceneView.lastActiveSceneView;
            if (view != null)
            {
                Vector2Int size = PictureSize(view.camera.aspect);
                EditorGUILayout.LabelField("Picture", size.x + " x " + size.y);
            }

            EditorGUILayout.Space();
            using (new EditorGUI.DisabledScope(view == null))
                if (GUILayout.Button("Take screenshot (F12)", GUILayout.Height(34)))
                    last = Take() ?? last;

            if (GUILayout.Button("Open folder"))
            {
                Directory.CreateDirectory(Folder);
                EditorUtility.OpenWithDefaultApp(Folder);
            }
            if (!string.IsNullOrEmpty(last)) EditorGUILayout.LabelField("Saved", Path.GetFileName(last));
        }

        static Vector2Int PictureSize(float viewAspect)
        {
            float aspect = Shapes[Shape] > 0f ? Shapes[Shape] : viewAspect;
            int side = Sizes[Size];
            Vector2 size = aspect >= 1f ? new Vector2(side * aspect, side) : new Vector2(side, side / aspect);
            size *= Mathf.Min(1f, SystemInfo.maxTextureSize / Mathf.Max(size.x, size.y), Mathf.Sqrt(LargestDrawn / (size.x * size.y)));
            return new Vector2Int(Mathf.RoundToInt(size.x), Mathf.RoundToInt(size.y));
        }

        // Takes the picture and returns where it was saved, or null if it couldn't.
        public static string Take()
        {
            SceneView view = SceneView.lastActiveSceneView;
            if (view == null)
            {
                Debug.LogWarning("Screenshot: open a Scene view first.");
                return null;
            }

            Camera from = view.camera;
            Vector2Int size = PictureSize(from.aspect);
            int scale = Smooth && (long)size.x * size.y * 4 <= LargestDrawn && Mathf.Max(size.x, size.y) * 2 <= SystemInfo.maxTextureSize ? 2 : 1;
            long drawn = (long)size.x * size.y * scale * scale;

            float lodBias = QualitySettings.lodBias;
            bool crossFade = QualitySettings.enableLODCrossFade;
            RenderTexture active = RenderTexture.active;
            GameObject holder = null;
            RenderTexture large = null, small = null;
            Texture2D picture = null;
            try
            {
                // A copy of the main camera, so the picture has its post-processing. The real one isn't touched.
                Camera main = Camera.main;
                holder = main != null ? Instantiate(main.gameObject) : new GameObject("Screenshot", typeof(Camera));
                holder.hideFlags = HideFlags.HideAndDontSave;
                foreach (AudioListener ears in holder.GetComponentsInChildren<AudioListener>()) ears.enabled = false;
                Camera camera = holder.GetComponent<Camera>();
                if (main == null) camera.CopyFrom(from);
                camera.enabled = false;
                camera.cameraType = CameraType.Game;
                camera.stereoTargetEye = StereoTargetEyeMask.None;
                camera.rect = new Rect(0, 0, 1, 1);
                camera.transform.SetPositionAndRotation(from.transform.position, from.transform.rotation);
                camera.orthographic = from.orthographic;
                camera.orthographicSize = from.orthographicSize;
                camera.fieldOfView = from.fieldOfView;
                camera.farClipPlane = Mathf.Max(camera.farClipPlane, 6000f);
                camera.depthTextureMode |= DepthTextureMode.Depth;      // the fog needs it

                large = new RenderTexture(size.x * scale, size.y * scale, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB)
                {
                    antiAliasing = drawn <= 9000000 ? 8 : drawn <= 18000000 ? 4 : 2,
                    filterMode = FilterMode.Bilinear
                };
                if (!large.Create()) throw new Exception("not enough graphics memory for this size");
                camera.targetTexture = large;
                camera.aspect = (float)size.x / size.y;

                // Detail levels normally fade into each other with a dotted pattern, which shows in a still picture
                QualitySettings.enableLODCrossFade = false;
                if (FullDetail) QualitySettings.lodBias = lodBias * 4f;
                camera.Render();

                small = new RenderTexture(size.x, size.y, 0, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB);
                Graphics.Blit(large, small);
                RenderTexture.active = small;
                picture = new Texture2D(size.x, size.y, TextureFormat.RGB24, false);
                picture.ReadPixels(new Rect(0, 0, size.x, size.y), 0, 0);

                Directory.CreateDirectory(Folder);
                string path = Path.Combine(Folder, "Pink Hill Zone " + DateTime.Now.ToString("yyyy-MM-dd HH-mm-ss-fff") + ".png");
                File.WriteAllBytes(path, picture.EncodeToPNG());
                Debug.Log("Screenshot saved (" + size.x + " x " + size.y + "): " + path);
                view.ShowNotification(new GUIContent("Screenshot saved"), 1.5);
                return path;
            }
            catch (Exception e)
            {
                Debug.LogError("Screenshot failed: " + e.Message);
                return null;
            }
            finally
            {
                QualitySettings.lodBias = lodBias;
                QualitySettings.enableLODCrossFade = crossFade;
                RenderTexture.active = active;
                if (holder != null) DestroyImmediate(holder);
                if (large != null) DestroyImmediate(large);
                if (small != null) DestroyImmediate(small);
                if (picture != null) DestroyImmediate(picture);
            }
        }
    }
}
