// Hình công trình Nhà theo cấp (người dùng 2026-12-04; HomeScene.LookTier / LookId): nạp các ảnh bậc home_b_<loại>_t<n> (và mặt nạ đèn
// home_e_<loại>_t<n> nếu có) có trong home_art.json vào mảng art của prefab Screens/Home, KHÔNG dựng lại cả màn (menu "Nhà: dựng màn"
// cũng tự gom các khoá này, nhưng dựng lại từ đầu, đè các phần menu khác đã vá vào prefab). Ảnh vào Assets bằng
// ArtGen/Home/levels/import_levels.py. Chạy lại nhiều lần được: khoá đã có thì thay ảnh, neo; khoá mới thì thêm.
// Cờ Temp/home_level_art.flag: tự chạy khi biên dịch xong và không Play (phiên khác đang giữ Unity thì không phải bấm menu).
using System.Collections.Generic;
using System.IO;
using UnityEditor;
using PokiClash.Core;
using UnityEngine;

namespace PokiClash.EditorTools
{
    public static class HomeLevelArtMenu
    {
        const string ScreenPath = "Assets/04 Prefabs/Screens/Home.prefab";
        const string ArtDir = "Assets/03 Art/Home/";
        const string Flag = "Temp/home_level_art.flag";

        [InitializeOnLoadMethod]
        static void Poll()
        {
            EditorApplication.delayCall += () =>
            {
                if (!File.Exists(Flag) || EditorApplication.isPlayingOrWillChangePlaymode || EditorApplication.isCompiling) return;
                File.Delete(Flag);
                Run();
            };
        }

        [MenuItem("PokiClash/Prefab/Nhà và side meta/Nhà: nạp ảnh theo cấp công trình", priority = 66)]
        public static void Run()
        {
            var metaPath = ArtDir + "home_art.json";
            if (!File.Exists(metaPath))
            {
                Debug.LogError("[Nhà cấp] Thiếu " + metaPath);
                return;
            }
            var meta = J.Obj(MiniJson.Parse(File.ReadAllText(metaPath)));
            var add = new List<HomeScene.ArtMeta>();
            foreach (var kv in meta)
            {
                if (!System.Text.RegularExpressions.Regex.IsMatch(kv.Key, @"^home_b_.+_t\d+$")) continue; // home_b_tree không phải bậc
                var m = J.Obj(kv.Value);
                var sp = HomeSceneMenu.ImportSprite(ArtDir + kv.Key + ".png", 1024);
                if (!sp)
                {
                    Debug.LogWarning("[Nhà cấp] Thiếu ảnh " + kv.Key + ".png");
                    continue;
                }
                var piv = J.Arr(m, "pivot");
                var a = new HomeScene.ArtMeta
                {
                    id = kv.Key, sprite = sp, pivot = piv.Count >= 2 ? new Vector2((float)(double)piv[0], (float)(double)piv[1]) : new Vector2(0.5f, 0),
                    foot = (float)J.Num(m, "foot", sp.rect.width), cells = J.Int(m, "cells"),
                };
                add.Add(a);
                var esp = HomeSceneMenu.ImportSprite(ArtDir + "home_e_" + kv.Key.Substring(7) + ".png", 1024);
                if (esp)
                {
                    var e = a;
                    e.id = "home_e_" + kv.Key.Substring(7);
                    e.sprite = esp;
                    add.Add(e);
                }
            }
            if (add.Count == 0)
            {
                Debug.Log("[Nhà cấp] Chưa có ảnh bậc nào trong home_art.json.");
                return;
            }
            var root = PrefabUtility.LoadPrefabContents(ScreenPath);
            try
            {
                var scene = root.GetComponentInChildren<HomeScene>(true);
                if (!scene)
                {
                    Debug.LogError("[Nhà cấp] Prefab không có HomeScene: " + ScreenPath);
                    return;
                }
                var so = new SerializedObject(scene);
                var arr = so.FindProperty("art");
                int added = 0, replaced = 0;
                foreach (var a in add)
                {
                    int at = -1;
                    for (int i = 0; i < arr.arraySize; i++)
                        if (arr.GetArrayElementAtIndex(i).FindPropertyRelative("id").stringValue == a.id)
                        {
                            at = i;
                            break;
                        }
                    if (at < 0)
                    {
                        at = arr.arraySize;
                        arr.InsertArrayElementAtIndex(at);
                        added++;
                    }
                    else replaced++;
                    var el = arr.GetArrayElementAtIndex(at);
                    el.FindPropertyRelative("id").stringValue = a.id;
                    el.FindPropertyRelative("sprite").objectReferenceValue = a.sprite;
                    el.FindPropertyRelative("pivot").vector2Value = a.pivot;
                    el.FindPropertyRelative("foot").floatValue = a.foot;
                    el.FindPropertyRelative("cells").intValue = a.cells;
                }
                so.ApplyModifiedPropertiesWithoutUndo();
                PrefabUtility.SaveAsPrefabAsset(root, ScreenPath);
                Debug.Log($"[Nhà cấp] Prefab Home: thêm {added}, thay {replaced} ảnh bậc ({string.Join(", ", add.ConvertAll(x => x.id))})");
            }
            finally
            {
                PrefabUtility.UnloadPrefabContents(root);
            }
        }
    }
}
