// Khán giả sân đấu Đảo Đấu Trường nhún (người dùng 2026-11-30, bản 2: khán giả là ảnh gen riêng xếp lên hàng ghế trống, không cắt từ nền).
// Mỗi mảnh là một đoạn 2–4 người (RawImage trong atlas lop/arena_kg_atlas.png) hoặc một mảng hàng đầu, neo ở mép dưới (chỗ ngồi):
// nhún = giãn theo chiều cao từ mép dưới (scale Y), không dời lên xuống nên không bao giờ hở chân ghế. Lệch nhịp cố định theo thứ tự mảnh;
// Cheer() (đội vào sân, đối thủ ra cổng, dấu VS) thì giãn cao, nhanh hơn trong chốc lát. Dựng bằng menu (Editor/ArenaFightMenu.cs).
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

        float[] beat, speed;
        float cheer, cheerTill;

        // Dùng khi dựng prefab (Editor).
        public void Setup(Piece[] list) => pieces = list;

        void OnEnable()
        {
            if (pieces == null) return;
            if (beat == null || beat.Length != pieces.Length)
            {
                beat = new float[pieces.Length];
                speed = new float[pieces.Length];
                for (int i = 0; i < pieces.Length; i++)
                {
                    // lệch nhịp cố định (không ngẫu nhiên: ảnh chụp thử lần nào cũng như nhau)
                    beat[i] = (i * 0.37f) % 1f;
                    speed[i] = 0.9f + (i * 0.23f) % 0.45f;
                }
            }
            cheer = 0;
            cheerTill = 0;
        }

        // reo hò trong secs giây: giãn cao hơn, nhanh hơn
        public void Cheer(float secs = 1.3f) => cheerTill = Mathf.Max(cheerTill, Time.unscaledTime + secs);

        void Update()
        {
            if (beat == null) return;
            float dt = Mathf.Min(0.05f, Time.unscaledDeltaTime);
            cheer = Mathf.MoveTowards(cheer, Time.unscaledTime < cheerTill ? 1 : 0, dt * 4f);
            float k = Mathf.Lerp(idle, 1f, cheer);
            for (int i = 0; i < pieces.Length; i++)
            {
                var rt = pieces[i].rt;
                if (!rt) continue;
                beat[i] += dt * speed[i] * (1f + 1.1f * cheer);
                // nảy: |sin| cho cú chạm đáy gọn, đỉnh tròn
                float hop = Mathf.Abs(Mathf.Sin(beat[i] * Mathf.PI));
                rt.localScale = new Vector3(1, 1 + pieces[i].amp * k * hop, 1);
            }
        }
    }
}
