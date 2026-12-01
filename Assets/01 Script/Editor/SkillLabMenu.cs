// Màn thử chiêu (App/Scenes/SkillLabScene.cs, người dùng 2026-12-01): chọn tướng, diễn đánh thường / chiêu mana / chiêu cuối trên sân
// trận thật.
// - "Màn thử chiêu: dựng scene": scene Assets/00 Scenes/SkillLab.unity gồm một gốc SkillLab (SkillLabScene trỏ prefab Screens/Battle;
//   bản sao màn trận sinh lúc chạy nên luôn khớp prefab trận), thêm vào Build Settings để SceneRouter nạp được (PokiBuild.SkipScenes bỏ
//   khỏi bản build). Scene đã có thì chỉ gắn lại prefab. Cờ Temp/skilllab_build.flag cũng dựng (khi Unity rảnh, không Play).
// - "Màn thử chiêu (vào Play)": đang Play thì chuyển màn; không thì Play bắt đầu từ scene SkillLab (SceneRoot đưa qua Boot rồi quay
//   lại thẳng màn thử, không qua sảnh), giữ nguyên scene đang mở trong trình soạn.
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace PokiClash.EditorTools
{
    public static class SkillLabMenu
    {
        const string ScenePath = "Assets/00 Scenes/SkillLab.unity";
        const string BattlePath = "Assets/04 Prefabs/Screens/Battle.prefab";
        const string KeyStart = "PokiClash.SkillLabStart";
        static double nextPoll;

        static string Flag => Path.GetFullPath(Path.Combine(Application.dataPath, "../Temp/skilllab_build.flag"));

        [MenuItem("PokiClash/Thử/Tướng/Màn thử chiêu: dựng scene", priority = 147)]
        public static void Build()
        {
            if (EditorApplication.isPlayingOrWillChangePlaymode)
            {
                Debug.LogWarning("[Thử chiêu] Đang Play: thoát Play rồi dựng lại.");
                return;
            }
            var battle = AssetDatabase.LoadAssetAtPath<GameObject>(BattlePath);
            if (!battle || !battle.GetComponent<BattleView>())
            {
                Debug.LogError("[Thử chiêu] Không thấy prefab màn trận " + BattlePath);
                return;
            }
            var open = SceneManager.GetSceneByPath(ScenePath);
            bool wasOpen = open.IsValid() && open.isLoaded;
            Scene scene = wasOpen ? open
                : File.Exists(ScenePath) ? EditorSceneManager.OpenScene(ScenePath, OpenSceneMode.Additive)
                : EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Additive);
            SkillLabScene root = null;
            foreach (var go in scene.GetRootGameObjects())
                if (!root) root = go.GetComponentInChildren<SkillLabScene>(true);
            if (!root)
            {
                var go = new GameObject("SkillLab");
                SceneManager.MoveGameObjectToScene(go, scene);
                root = go.AddComponent<SkillLabScene>();
            }
            root.Setup(battle);
            EditorUtility.SetDirty(root);
            EditorSceneManager.MarkSceneDirty(scene);
            EditorSceneManager.SaveScene(scene, ScenePath);
            if (!wasOpen && SceneManager.sceneCount > 1) EditorSceneManager.CloseScene(scene, true);
            var list = EditorBuildSettings.scenes.ToList();
            if (!list.Any(s => s.path == ScenePath))
            {
                list.Add(new EditorBuildSettingsScene(ScenePath, true));
                EditorBuildSettings.scenes = list.ToArray();
            }
            else if (list.Any(s => s.path == ScenePath && !s.enabled))
            {
                EditorBuildSettings.scenes = list.Select(s => s.path == ScenePath ? new EditorBuildSettingsScene(ScenePath, true) : s).ToArray();
            }
            AssetDatabase.SaveAssets();
            Debug.Log("[Thử chiêu] Đã dựng " + ScenePath + " (đã có trong Build Settings, PokiBuild bỏ khỏi bản build)");
        }

        [MenuItem("PokiClash/Thử/Tướng/Màn thử chiêu (vào Play)", priority = 148)]
        public static void Open()
        {
            if (EditorApplication.isPlaying)
            {
                if (App.Router != null) App.Router.Go(SceneIds.SkillLab);
                return;
            }
            if (EditorApplication.isPlayingOrWillChangePlaymode) return;
            if (!File.Exists(ScenePath) || !EditorBuildSettings.scenes.Any(s => s.path == ScenePath && s.enabled)) Build();
            var asset = AssetDatabase.LoadAssetAtPath<SceneAsset>(ScenePath);
            if (!asset)
            {
                Debug.LogError("[Thử chiêu] Không thấy " + ScenePath);
                return;
            }
            EditorSceneManager.playModeStartScene = asset;
            SessionState.SetBool(KeyStart, true);
            EditorApplication.isPlaying = true;
        }

        [InitializeOnLoadMethod]
        static void Hook()
        {
            EditorApplication.update += Poll;
            EditorApplication.playModeStateChanged += s =>
            {
                // scene bắt đầu chỉ dùng cho lần Play này: trả lại để lần Play sau chạy scene đang mở như thường
                if ((s == PlayModeStateChange.EnteredPlayMode || s == PlayModeStateChange.EnteredEditMode) && SessionState.GetBool(KeyStart, false))
                {
                    SessionState.SetBool(KeyStart, false);
                    EditorSceneManager.playModeStartScene = null;
                }
            };
        }

        static void Poll()
        {
            if (EditorApplication.timeSinceStartup < nextPoll) return;
            nextPoll = EditorApplication.timeSinceStartup + 1;
            if (EditorApplication.isCompiling || EditorApplication.isUpdating || EditorApplication.isPlayingOrWillChangePlaymode) return;
            if (!File.Exists(Flag)) return;
            File.Delete(Flag);
            Build();
        }
    }
}
