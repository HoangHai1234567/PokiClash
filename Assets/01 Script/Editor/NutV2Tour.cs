// Menu "PokiClash/Thử/Giao diện/Bộ UI mới: chụp cú bấm nút (đang Play)" (2026-12-02): soi nút bộ UI mới trong game.
// Mở hộp Lên cấp ở sảnh, đè rồi nhả nút chính (khung đảo màu, sao nổ sau nút, mảnh, mây, BAM!) và một nút thường (3 nêm), chụp từng nhịp
// ra Temp/PokiShots/nut_v2/<tên>.png. Màn quà hôm nay đang mở thì ẩn đi cho khỏi che.
using System.Collections;
using System.IO;
using PokiClash.Core;
using PokiClash.UI;
using UnityEditor;
using UnityEngine;

namespace PokiClash.EditorTools
{
    public static class NutV2Tour
    {
        static string Dir => Path.Combine(PlayTour.ShotDir, "nut_v2");

        [MenuItem("PokiClash/Thử/Giao diện/Bộ UI mới: chụp cú bấm nút (đang Play)", priority = 122)]
        static void Try()
        {
            if (!EditorApplication.isPlaying || App.I == null)
            {
                Debug.LogWarning("[NutV2Tour] Mở Boot.unity và bấm Play trước.");
                return;
            }
            App.I.StartCoroutine(Run());
        }

        static IEnumerator Run()
        {
            Directory.CreateDirectory(Dir);
            BootTitle.Dismiss();
            App.Modals.CloseAll();
            foreach (var g in Object.FindObjectsByType<DailyGiftView>(FindObjectsInactive.Exclude, FindObjectsSortMode.None)) g.gameObject.SetActive(false);
            App.Router.Go(SceneIds.Hub);
            float t0 = Time.realtimeSinceStartup;
            yield return null;
            while ((App.Router.Busy || App.Router.Current != SceneIds.Hub) && Time.realtimeSinceStartup - t0 < 30) yield return null;
            yield return new WaitForSecondsRealtime(0.8f);
            Dialogs.LevelUp(App.Save.Data.level, App.Save.Data.level + 1);
            yield return new WaitForSecondsRealtime(1.0f);

            SketchButton chinh = null, thuong = null;
            foreach (var b in Object.FindObjectsByType<SketchButton>(FindObjectsInactive.Exclude, FindObjectsSortMode.None))
            {
                if (!b.KieuMoi || !b.isActiveAndEnabled) continue;
                if (b.Primary && !chinh) chinh = b;
                else if (!b.Primary && !b.IsRound && !thuong) thuong = b;
            }
            Debug.Log($"[NutV2Tour] nút chính: {(chinh ? chinh.name + " \"" + chinh.Label?.text + "\"" : "không có")}, nút thường: {(thuong ? thuong.name : "không có")}");
            yield return Shot("00_nghi");
            if (chinh) yield return Bam(chinh, "chinh");
            yield return new WaitForSecondsRealtime(1.2f);
            App.Modals.CloseAll();
            yield return new WaitForSecondsRealtime(0.6f);
            // nút thường: lấy một nút đang hiện sau khi đóng hộp
            thuong = null;
            foreach (var b in Object.FindObjectsByType<SketchButton>(FindObjectsInactive.Exclude, FindObjectsSortMode.None))
                if (b.KieuMoi && b.isActiveAndEnabled && !b.Primary && b.Interactable)
                {
                    thuong = b;
                    break;
                }
            if (thuong) yield return Bam(thuong, "thuong", false);
            Debug.Log("[NutV2Tour] xong, ảnh ở " + Dir);
        }

        // đè (chụp lúc đang đè), nhả, chụp các nhịp sau; click = false thì chỉ đè / nhả (không mở màn khác)
        static IEnumerator Bam(SketchButton b, string ten, bool click = true)
        {
            b.OnPointerDown(null);
            yield return new WaitForSecondsRealtime(0.12f);
            yield return Shot(ten + "_1_de");
            b.OnPointerUp(null);
            if (click) b.SimulateClick();
            else
            {
                // nút thường: không bấm thật (khỏi mở màn khác), chỉ chạy hiệu ứng nhả như OnPointerClick
                UiMotion.Of(b).Punch();
                typeof(SketchButton).GetMethod("TickFx", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance)?.Invoke(b, null);
            }
            float t = 0;
            foreach (float at in new[] { 0.04f, 0.12f, 0.25f, 0.45f, 0.8f })
            {
                yield return new WaitForSecondsRealtime(at - t);
                t = at;
                yield return Shot($"{ten}_2_{Mathf.RoundToInt(at * 100):000}");
            }
        }

        static IEnumerator Shot(string name)
        {
            yield return new WaitForEndOfFrame();
            var tex = ScreenCapture.CaptureScreenshotAsTexture();
            File.WriteAllBytes(Path.Combine(Dir, name + ".png"), tex.EncodeToPNG());
            Object.Destroy(tex);
        }
    }
}
