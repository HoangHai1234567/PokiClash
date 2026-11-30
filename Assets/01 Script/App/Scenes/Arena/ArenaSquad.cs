// Một đội tướng đứng trên sân của Đảo Đấu Trường (sân đấu ArenaFightScene: đội mình + đối thủ ghép được; sân tập ArenaTrainingScene: đội
// mình + đội tập). Mỗi chỗ một rig thật (AolaSticker) đứng idle, hiện chân dung tĩnh khi rig chưa nạp xong (chờ tối đa RigWait). Chạy ra
// từ một điểm (cổng / mép màn), dời sang chỗ khác (đổi cỡ theo chiều cao chỗ mới), nhún một cái. Chỗ dựng bằng menu (Editor/ArenaFightMenu).
// Chỗ đứng: Vector3 (x, y chân, cao dáng đứng) theo toạ độ sân khấu; chỗ 0 là tướng đại diện, vẽ trước nhất (chỗ gần máy).
using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using PokiClash.Core;
using PokiClash.Game;
using UnityEngine;

namespace PokiClash
{
    public sealed class ArenaSquad : MonoBehaviour
    {
        [Serializable]
        public struct Spot
        {
            public RectTransform root, body;
            public HeroPortrait portrait;
        }

        [SerializeField] Spot[] spots;
        [SerializeField] CanvasGroup group;

        const float RunLen = 0.32f, RunLag = 0.07f, RigWait = 0.6f;

        readonly AolaSticker[] anim = new AolaSticker[3];
        readonly string[] waitForm = new string[3];
        readonly HeroDef[] heroes = new HeroDef[3];
        readonly float[] built = new float[3]; // chiều cao dáng lúc dựng
        readonly Vector3[] at = new Vector3[3]; // chỗ đứng hiện tại
        int bindFrame;
        float fillTime, t, phase;
        bool flip;

        // Dùng khi nướng prefab (Editor).
        public void Setup(Spot[] list, CanvasGroup g)
        {
            spots = list;
            group = g;
        }

        public bool Busy { get; private set; }
        public int Count => heroes.Count(h => h != null);
        public bool Ready => waitForm.All(w => w == null);
        public RectTransform Rect => (RectTransform)transform;

        public float Alpha
        {
            get => group.alpha;
            set => group.alpha = value;
        }

        void Update()
        {
            t += Mathf.Min(0.05f, Time.unscaledDeltaTime);
            for (int i = 0; i < anim.Length; i++) anim[i]?.Show(HeroViewer.Idle, t + phase + i * 0.37f, true, group.alpha, false, 0);
        }

        void LateUpdate()
        {
            if (Time.frameCount <= bindFrame || !AolaSticker.CanBuildNow) return;
            bool late = Time.unscaledTime - fillTime > RigWait;
            for (int i = 0; i < waitForm.Length; i++)
                if (waitForm[i] != null && heroes[i] != null && late) spots[i].portrait.gameObject.SetActive(true);
            for (int i = 0; i < waitForm.Length; i++)
            {
                if (waitForm[i] == null) continue;
                if (heroes[i] == null)
                {
                    waitForm[i] = null;
                    continue;
                }
                if (!AolaActor.Ready(waitForm[i])) continue;
                anim[i] = AolaSticker.TryCreate(spots[i].body, heroes[i], waitForm[i], built[i], flip);
                if (anim[i] != null)
                {
                    spots[i].portrait.gameObject.SetActive(false);
                }
                waitForm[i] = null;
                return;
            }
        }

        void OnDestroy() => Clear();

        public void Clear()
        {
            for (int i = 0; i < anim.Length; i++)
            {
                anim[i]?.Destroy();
                anim[i] = null;
                waitForm[i] = null;
                heroes[i] = null;
            }
            if (spots != null)
                foreach (var sp in spots)
                    if (sp.root) sp.root.gameObject.SetActive(false);
        }

        // đặt đội: list (tướng, sao) theo thứ tự đại diện trước; stand: chỗ đứng cho đúng số tướng; faceLeft: quay mặt sang trái (đối thủ)
        public void Fill(IList<(HeroDef hero, int star)> list, Vector3[] stand, bool faceLeft)
        {
            Clear();
            flip = faceLeft;
            phase = UnityEngine.Random.value * 3;
            int n = Mathf.Min(list.Count, Mathf.Min(spots.Length, stand.Length));
            for (int i = 0; i < spots.Length; i++)
            {
                var sp = spots[i];
                var h = i < n ? list[i].hero : null;
                sp.root.gameObject.SetActive(h != null);
                if (h == null) continue;
                int star = Math.Max(1, list[i].star);
                heroes[i] = h;
                built[i] = stand[i].z;
                at[i] = stand[i];
                sp.root.anchoredPosition = new Vector2(stand[i].x, stand[i].y);
                sp.root.localScale = Vector3.one;
                string form = HeroArt.FormOf(h, star).aola;
                bool rig = AolaActor.Find(form, out _, out _);
                var c = PortraitBoxes.Of(form);
                sp.portrait.Bind(h, stand[i].z * 1.2f / Mathf.Max(0.2f, c.height), false, star);
                var pr = sp.portrait.Rect;
                pr.anchorMin = pr.anchorMax = new Vector2(0.5f, 0);
                pr.pivot = new Vector2(c.center.x, c.yMin);
                pr.anchoredPosition = Vector2.zero;
                pr.localScale = new Vector3(faceLeft ? -1 : 1, 1, 1);
                sp.portrait.gameObject.SetActive(!rig);
                if (rig)
                {
                    waitForm[i] = form;
                    AolaActor.Ready(form);
                }
            }
            bindFrame = Time.frameCount;
            fillTime = Time.unscaledTime;
        }

        // chạy từ from (toạ độ sân khấu) ra chỗ đứng, từng con nhỏ → to, nảy một cái; chờ rig tối đa RigWait. beforeRun: chạy ngay trước
        // lúc lao ra (rig đã sẵn): mở cổng sắt, khán giả reo
        public IEnumerator RunFrom(Vector2 from, float fromScale = 0.3f, Func<IEnumerator> beforeRun = null)
        {
            Busy = true;
            group.alpha = 0;
            float t0 = Time.unscaledTime;
            while (App.Router.Busy && Time.unscaledTime - t0 < 10) yield return null;
            t0 = Time.unscaledTime;
            fillTime = Mathf.Max(fillTime, t0);
            while (!Ready && Time.unscaledTime - t0 < RigWait) yield return null;
            int n = Count;
            if (n > 0 && beforeRun != null) yield return beforeRun();
            if (n > 0) App.Audio.Play("whoosh", 0.5f, 1.2f);
            float len = RunLen + RunLag * Mathf.Max(0, n - 1);
            for (float u = 0; u < len; u += Time.unscaledDeltaTime)
            {
                group.alpha = Mathf.Clamp01(u / 0.08f);
                for (int i = 0; i < spots.Length; i++)
                {
                    if (heroes[i] == null) continue;
                    float a = Mathf.Clamp01((u - i * RunLag) / RunLen);
                    float e = 1 - Mathf.Pow(1 - a, 3);
                    var p = Vector2.LerpUnclamped(from, new Vector2(at[i].x, at[i].y), e);
                    p.y += Mathf.Sin(a * Mathf.PI) * 46;
                    spots[i].root.anchoredPosition = p;
                    float sc = Mathf.Lerp(fromScale, 1f, e) * at[i].z / Mathf.Max(1, built[i]);
                    spots[i].root.localScale = new Vector3(sc, sc, 1);
                }
                yield return null;
            }
            Snap();
            group.alpha = 1;
            Busy = false;
        }

        // dời cả đội sang chỗ đứng mới (cỡ theo chiều cao chỗ mới so với lúc dựng)
        public IEnumerator MoveTo(Vector3[] stand, float len)
        {
            Busy = true;
            var from = new Vector3[3];
            for (int i = 0; i < 3; i++) from[i] = at[i];
            for (int i = 0; i < Mathf.Min(3, stand.Length); i++)
                if (heroes[i] != null) at[i] = stand[i];
            for (float u = 0; u < len; u += Time.unscaledDeltaTime)
            {
                float a = Mathf.Clamp01(u / len);
                float e = a * a * (3 - 2 * a);
                for (int i = 0; i < spots.Length; i++)
                {
                    if (heroes[i] == null) continue;
                    var p = Vector3.LerpUnclamped(from[i], at[i], e);
                    spots[i].root.anchoredPosition = new Vector2(p.x, p.y + Mathf.Sin(a * Mathf.PI) * 30);
                    float sc = p.z / Mathf.Max(1, built[i]);
                    spots[i].root.localScale = new Vector3(sc, sc, 1);
                }
                yield return null;
            }
            Snap();
            Busy = false;
        }

        // nảy tại chỗ (sẵn sàng, thắng)
        public IEnumerator Hop(float height = 40, float len = 0.28f)
        {
            for (float u = 0; u < len; u += Time.unscaledDeltaTime)
            {
                float a = Mathf.Clamp01(u / len);
                for (int i = 0; i < spots.Length; i++)
                {
                    if (heroes[i] == null) continue;
                    float k = Mathf.Clamp01(a * 1.25f - i * 0.08f);
                    spots[i].root.anchoredPosition = new Vector2(at[i].x, at[i].y + Mathf.Sin(k * Mathf.PI) * height);
                }
                yield return null;
            }
            Snap();
        }

        void Snap()
        {
            for (int i = 0; i < spots.Length; i++)
            {
                if (heroes[i] == null) continue;
                spots[i].root.anchoredPosition = new Vector2(at[i].x, at[i].y);
                float sc = at[i].z / Mathf.Max(1, built[i]);
                spots[i].root.localScale = new Vector3(sc, sc, 1);
            }
        }

        // ---------- đội từ dữ liệu ----------

        public static List<(HeroDef, int)> Of(GameData d, ArenaFoe f) =>
            f == null ? new List<(HeroDef, int)>() : f.team.Where(m => d.Hero(m.hero) != null).Take(3).Select(m => (d.Hero(m.hero), m.star)).ToList();

        public static List<(HeroDef, int)> Of(SaveData s, GameData d, IEnumerable<string> team) =>
            // sao để vẽ: dạng hiển thị người chơi chọn (StarTier.ShowStar)
            team.Select(h => (d.Hero(h), s.Hero(h))).Where(x => x.Item1 != null).Take(3)
                .Select(x => (x.Item1, x.Item2 != null ? StarTier.ShowStar(d.Cfg, x.Item1, x.Item2) : 1)).ToList();
    }
}
