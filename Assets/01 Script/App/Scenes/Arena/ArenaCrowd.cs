// Khán giả sân đấu Đảo Đấu Trường nhún (người dùng 2026-11-30, bản 2: khán giả là ảnh gen riêng xếp lên hàng ghế trống, không cắt từ nền).
// Mỗi mảnh là một đoạn 2–4 người (RawImage trong atlas lop/arena_kg_atlas.png) hoặc một mảng hàng đầu, neo ở mép dưới (chỗ ngồi):
// nhún = giãn theo chiều cao từ mép dưới (scale Y), không dời lên xuống nên không bao giờ hở chân ghế. Lệch nhịp cố định theo thứ tự mảnh;
// Cheer() (đội vào sân, đối thủ ra cổng, dấu VS) thì giãn cao, nhanh hơn trong chốc lát. Dựng bằng menu (Editor/ArenaFightMenu.cs).
// Bản 3 (người dùng 2026-11-30: "cho mấy thằng nhân vật này cũng có anim nhẹ nhàng nữa"): lúc thường cũng thấy động, vẫn nhẹ:
// - nhún rõ hơn (idle x IdleGain), mỗi đoạn một nhịp;
// - lắc lư: nghiêng quanh mép dưới (đoạn khán đài Sway độ, hàng đầu to gần nên nghiêng ít hơn), nhịp chậm riêng từng đoạn;
// - thỉnh thoảng một đoạn khán đài bật nhảy một cái (như có người đứng lên hò), chọn theo dãy tất định (chụp thử lần nào cũng như nhau).
using System;
using UnityEngine;

namespace PokiClash
{
    public sealed class ArenaCrowd : MonoBehaviour
    {
        [Serializable]
        public struct Piece
        {
            public RectTransform rt;
            [Tooltip("Phần giãn cao nhất lúc reo hò (0,07 = cao thêm 7%)")]
            public float amp;
        }

        [SerializeField] Piece[] pieces;
        [Tooltip("Phần biên độ lúc bình thường so với lúc reo hò")]
        [SerializeField] float idle = 0.4f;

        const float IdleGain = 1.8f;   // prefab cũ ghi idle 0,4: nhân lên ~0,72 (bản 2 nhún 2–3% gần như đứng im)
        const float CheerGain = 1.6f;  // lúc reo giãn hơn lúc thường rõ rệt
        const float Sway = 1.1f;       // độ nghiêng lớn nhất của đoạn khán đài (độ; đoạn sát cột lệch đỉnh ~1,4 px, không lộ khe)
        const float SwayFront = 0.6f;  // hàng đầu (mảng to, gần)
        const float PopEvery = 1.1f;   // giây giữa hai lần một đoạn bật nhảy
        const float PopLen = 0.55f;    // thời gian một cú bật

        float[] beat, speed, swayPh, swaySpd, pop;
        float cheer, cheerTill, popClock;
        int popIndex;

        // Dùng khi dựng prefab (Editor).
        public void Setup(Piece[] list) => pieces = list;

        static float Hash(int i, int k) => Mathf.Repeat(Mathf.Sin(i * 12.9898f + k * 78.233f) * 43758.547f, 1f);

        void OnEnable()
        {
            if (pieces == null) return;
            if (beat == null || beat.Length != pieces.Length)
            {
                int n = pieces.Length;
                beat = new float[n];
                speed = new float[n];
                swayPh = new float[n];
                swaySpd = new float[n];
                pop = new float[n];
                for (int i = 0; i < n; i++)
                {
                    // lệch nhịp cố định (không ngẫu nhiên: ảnh chụp thử lần nào cũng như nhau)
                    beat[i] = (i * 0.37f) % 1f;
                    speed[i] = 0.9f + (i * 0.23f) % 0.45f;
                    swayPh[i] = Hash(i, 1) * 6.2832f;
                    swaySpd[i] = 1.3f + Hash(i, 2) * 1.1f; // rad/giây: một lượt lắc 2,6–4,8 giây
                }
            }
            cheer = 0;
            cheerTill = 0;
            popClock = 0;
            popIndex = 0;
            for (int i = 0; i < pop.Length; i++) pop[i] = 0;
        }

        // reo hò trong secs giây: giãn cao hơn, nhanh hơn
        public void Cheer(float secs = 1.3f) => cheerTill = Mathf.Max(cheerTill, Time.unscaledTime + secs);

        // mảng hàng đầu: amp gán khác đoạn khán đài (ArenaFightMenu.CrowdFront), nhận theo cỡ khung (cao hơn 150 đơn vị)
        bool Front(int i) => pieces[i].rt && pieces[i].rt.rect.height > 150;

        void Update()
        {
            if (beat == null) return;
            float dt = Mathf.Min(0.05f, Time.unscaledDeltaTime);
            cheer = Mathf.MoveTowards(cheer, Time.unscaledTime < cheerTill ? 1 : 0, dt * 4f);
            float k = Mathf.Lerp(idle * IdleGain, CheerGain, cheer);
            int n = pieces.Length;

            // một đoạn khán đài bật nhảy mỗi PopEvery giây (lúc reo thì cả sân đã nhảy, thôi)
            popClock += dt;
            if (popClock >= PopEvery && n > 0)
            {
                popClock -= PopEvery * (0.7f + 0.6f * Hash(popIndex, 7));
                for (int tries = 0; tries < 4; tries++)
                {
                    int j = Mathf.FloorToInt(Hash(popIndex, 3 + tries) * n) % n;
                    if (!Front(j) && pop[j] <= 0)
                    {
                        pop[j] = 1;
                        break;
                    }
                }
                popIndex++;
            }

            for (int i = 0; i < n; i++)
            {
                var rt = pieces[i].rt;
                if (!rt) continue;
                beat[i] += dt * speed[i] * (1f + 1.1f * cheer);
                // nảy: |sin| cho cú chạm đáy gọn, đỉnh tròn
                float hop = Mathf.Abs(Mathf.Sin(beat[i] * Mathf.PI));
                float jump = 0;
                if (pop[i] > 0)
                {
                    pop[i] = Mathf.Max(0, pop[i] - dt / PopLen);
                    jump = Mathf.Sin((1 - pop[i]) * Mathf.PI) * (1 - cheer); // một cú vồng lên rồi về
                }
                float amp = pieces[i].amp;
                rt.localScale = new Vector3(1 - 0.25f * amp * jump, 1 + amp * k * hop + amp * 1.6f * jump, 1);
                float sw = (Front(i) ? SwayFront : Sway) * (1f + 0.6f * cheer);
                rt.localRotation = Quaternion.Euler(0, 0, sw * Mathf.Sin(Time.unscaledTime * swaySpd[i] + swayPh[i]));
            }
        }
    }
}
