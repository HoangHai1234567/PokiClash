// Build APK thử bằng cờ (người dùng 2026-12-02: "build cho tôi đặt 0.6.1"): phiên Claude ghi Temp/build_apk.flag, nội dung là số phiên bản
// (để trống: giữ phiên bản đang đặt). Editor không biên dịch / không Play / không đang build thì đặt PlayerSettings.bundleVersion, lưu
// ProjectSettings rồi chạy PokiBuild.Run(AndroidTest) như menu "PokiClash/Build/Android thử (APK)". Cờ xoá ngay khi đọc (không build hai lần).
using System.IO;
using UnityEditor;
using UnityEngine;

namespace PokiClash.EditorTools
{
    [InitializeOnLoad]
    static class BuildFlag
    {
        const string Flag = "Temp/build_apk.flag";

        static BuildFlag() => EditorApplication.update += Poll;

        static void Poll()
        {
            if (!File.Exists(Flag) || EditorApplication.isCompiling || EditorApplication.isUpdating
                || EditorApplication.isPlayingOrWillChangePlaymode || BuildPipeline.isBuildingPlayer) return;
            string ver = "";
            try { ver = File.ReadAllText(Flag).Trim(); File.Delete(Flag); }
            catch (IOException) { return; }
            if (!string.IsNullOrEmpty(ver) && ver != PlayerSettings.bundleVersion)
            {
                PlayerSettings.bundleVersion = ver;
                AssetDatabase.SaveAssets();
            }
            Debug.Log("[Build] Cờ build APK: phiên bản " + PlayerSettings.bundleVersion + ", mã " + PlayerSettings.Android.bundleVersionCode);
            EditorApplication.delayCall += () => PokiBuild.Run(PokiBuild.Kind.AndroidTest);
        }
    }
}
