// Mây che từng đảo trên bản đồ sảnh (người dùng 2026-11-19: "ban đầu mây che hết, chọn xong mây đảo đó tan ra", xong trận hướng dẫn
// thì tan nốt). Mỗi đảo một nhóm mây (con "may_<hệ>" của lớp "suong_mu", dựng sẵn trong Screens/Hub bằng menu "PokiClash/Prefab/Sảnh
// bản đồ thế giới (mây, điểm bấm)" từ Assets/03 Art/Islands/hub_map.json). Mây nhận chạm: chạm vào đảo còn mây thì báo cách mở.
// Tan mây: từng đám dạt ra xa tâm đảo, phồng lên, mờ dần, đám gần tâm tan trước; xong thì tắt cả nhóm.
// Mây nhường đảo đã mở (người dùng 2026-12-04: "khi chạm đảo để mở nhớ clear phần mây cho rõ ràng để người chơi chạm dễ dàng"): đám mép
// nhóm Kim / Mộc trùm quá nửa đảo Hỏa, nên mới chơi chọn Hỏa thì đảo vẫn bị mây đảo bên cạnh che, chạm trúng mây chứ không vào đảo.
// Group.yields (ArtGen/Islands/sanh_moi/may_nhuong_dao.py, menu "Mây che đảo: nhường đảo đã mở") ghi mỗi đám nhường đảo nào: đảo đó
// tan mây thì đám này tan cùng lúc (dạt ra xa tâm đảo vừa mở) rồi tắt luôn, đảo bên cạnh vẫn che phần còn lại.
using System;
using System.Collections;
using System.Collections.Generic;
using PokiClash.Core;
using PokiClash.UI;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash
{
    public sealed class HubFog : MonoBehaviour
    {
        [Serializable]
        public struct Group
        {
            public Elem zone;
            public RectTransform root; // tâm đảo (điểm bấm), các đám mây đặt quanh
            public Image[] clouds;
            public ClickCatcher[] hits;
            [Tooltip("Song song clouds: mặt nạ HubIslands.Bit các đảo mà đám này nhường (đảo đó tan mây thì đám này tan theo rồi tắt); " +
                     "menu PokiClash/Prefab/Sảnh và đảo/Mây che đảo: nhường đảo đã mở")]
            public int[] yields;
        }

        [SerializeField] Group[] groups;
        [SerializeField] float revealTime = 1.6f;

        // đám đang diễn tan (đảo này hay đảo khác đang tan kéo theo): đảo tan sau không giành
        readonly HashSet<Image> busy = new HashSet<Image>();

        // Dùng khi dựng prefab (Editor).
        public void Setup(Group[] g) => groups = g;

        // màn tắt giữa lúc diễn tan (coroutine dừng theo): bỏ dấu đang diễn, lần tan sau còn lấy được các đám đó
        void OnDisable() => busy.Clear();

        public bool Has(Elem e) => Find(e) >= 0;

        int Find(Elem e)
        {
            if (groups == null) return -1;
            for (int i = 0; i < groups.Length; i++)
                if (groups[i].zone == e && groups[i].root)
                    return i;
            return -1;
        }

        public RectTransform Center(Elem e)
        {
            int i = Find(e);
            return i >= 0 ? groups[i].root : null;
        }

        static int YieldOf(Group g, int k) => g.yields != null && k < g.yields.Length ? g.yields[k] : 0;

        // covered: bit = Elem còn mây (chưa mở, hoặc mở rồi mà chưa diễn tan); onLockedTap: chạm vào mây của đảo đó.
        // Đảo không còn trong covered là đã tan mây: đám của đảo khác nhường nó thì tắt.
        public void Apply(int covered, Action<Elem> onLockedTap)
        {
            if (groups == null) return;
            int clear = HubIslands.All & ~covered;
            foreach (var g in groups)
            {
                if (!g.root) continue;
                bool on = (covered & HubIslands.Bit(g.zone)) != 0;
                g.root.gameObject.SetActive(on);
                if (!on) continue;
                ResetGroup(g, clear);
                var z = g.zone;
                if (g.hits != null)
                    foreach (var h in g.hits)
                        if (h)
                            h.OnClick = () => onLockedTap?.Invoke(z);
            }
        }

        static void ResetGroup(Group g, int clear)
        {
            if (g.clouds == null) return;
            for (int k = 0; k < g.clouds.Length; k++)
            {
                var c = g.clouds[k];
                if (!c) continue;
                bool off = (YieldOf(g, k) & clear) != 0;
                c.gameObject.SetActive(!off);
                if (off) continue;
                c.transform.localScale = new Vector3(Mathf.Sign(c.transform.localScale.x == 0 ? 1 : c.transform.localScale.x), 1, 1);
                var col = c.color;
                col.a = 1;
                c.color = col;
                c.raycastTarget = true;
            }
        }

        // diễn tan mây một đảo (gọi khi nhóm đang hiện) cùng các đám của đảo khác nhường nó; xong thì tắt nhóm, tắt các đám nhường
        public IEnumerator Reveal(Elem e)
        {
            int i = Find(e);
            if (i < 0) yield break;
            var g = groups[i];
            var list = new List<Image>(); // đám diễn tan
            var own = new List<bool>(); // đám của nhóm e (xong thì cả nhóm tắt) hay đám nhường của nhóm khác (xong thì tắt riêng đám đó)
            if (g.clouds != null)
                foreach (var c in g.clouds)
                    if (c && c.gameObject.activeSelf && !busy.Contains(c))
                    {
                        list.Add(c);
                        own.Add(true);
                    }
            int bit = HubIslands.Bit(e);
            foreach (var o in groups)
            {
                if (o.zone == e || !o.root || !o.root.gameObject.activeSelf || o.clouds == null) continue;
                for (int k = 0; k < o.clouds.Length; k++)
                {
                    var c = o.clouds[k];
                    if (c && c.gameObject.activeSelf && (YieldOf(o, k) & bit) != 0 && !busy.Contains(c))
                    {
                        list.Add(c);
                        own.Add(false);
                    }
                }
            }
            if (list.Count == 0)
            {
                g.root.gameObject.SetActive(false);
                yield break;
            }
            int n = list.Count;
            var start = new Vector2[n];
            var dir = new Vector2[n];
            var delay = new float[n];
            var flip = new float[n];
            float far = 1;
            var rel = new Vector2[n];
            for (int k = 0; k < n; k++)
            {
                var c = list[k];
                busy.Add(c);
                start[k] = c.rectTransform.anchoredPosition;
                // vị trí so với tâm đảo e (các nhóm cùng cha, cùng tỉ lệ): đám nhường của đảo bên cạnh cũng dạt ra xa đảo vừa mở
                rel[k] = g.root.InverseTransformPoint(c.rectTransform.position);
                far = Mathf.Max(far, rel[k].magnitude);
                c.raycastTarget = false;
                flip[k] = Mathf.Sign(c.transform.localScale.x == 0 ? 1 : c.transform.localScale.x);
            }
            for (int k = 0; k < n; k++)
            {
                float m = rel[k].magnitude;
                dir[k] = m > 1 ? rel[k] / m : UnityEngine.Random.insideUnitCircle.normalized;
                // đám gần tâm tan trước, lệch nhẹ ngẫu nhiên
                delay[k] = 0.35f * (m / far) + UnityEngine.Random.Range(0f, 0.12f);
            }
            App.Audio?.Play("whoosh");
            float t = 0, life = revealTime;
            while (t < life + 0.5f)
            {
                t += Time.unscaledDeltaTime;
                for (int k = 0; k < n; k++)
                {
                    var c = list[k];
                    if (!c) continue;
                    float u = Mathf.Clamp01((t - delay[k]) / (life - 0.4f));
                    float ease = 1 - (1 - u) * (1 - u) * (1 - u);
                    c.rectTransform.anchoredPosition = start[k] + dir[k] * (260 + 180 * (k % 3)) * ease;
                    float sc = 1 + 0.35f * ease;
                    c.transform.localScale = new Vector3(flip[k] * sc, sc, 1);
                    var col = c.color;
                    col.a = 1 - Mathf.SmoothStep(0, 1, Mathf.Clamp01((u - 0.15f) / 0.85f));
                    c.color = col;
                }
                yield return null;
            }
            for (int k = 0; k < n; k++)
            {
                var c = list[k];
                busy.Remove(c);
                if (!c) continue;
                c.rectTransform.anchoredPosition = start[k];
                c.transform.localScale = new Vector3(flip[k], 1, 1);
                if (!own[k]) c.gameObject.SetActive(false); // Apply lần sau dựng lại theo đảo đã tan (giữ tắt)
            }
            g.root.gameObject.SetActive(false);
        }
    }
}
