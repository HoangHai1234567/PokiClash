// Tròn có viền (núm thanh trượt .th, chấm radio .dot) + chấm trong co giãn (radio .dot::after).
// Chép CSS repo sakuga-vfx (MIT); tô phẳng bằng màu đỉnh (material Plain). Mỗi class một file: Unity chỉ nhận script MonoBehaviour khi tên file
// trùng tên class (gộp chung file thì prefab báo "missing script").
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash.UI
{
    public sealed class SakugaCircle : SakugaGraphic
    {
        public float border = 5.12f; // 3,2 × K
        public Color borderColor = Ink;
        [Range(0, 1)] public float dotSize; // chấm trong: đường kính / đường kính ngoài (radio: 19 / 32), 0 = không có
        public Color dotColor = Pri;
        float dot; // độ co giãn của chấm (lò xo, có thể vượt 1)

        public void SetDot(float d)
        {
            d = Mathf.Max(0, d);
            if (Mathf.Abs(d - dot) < 0.002f) return;
            dot = d;
            SetVerticesDirty();
        }

        protected override void OnPopulateMesh(VertexHelper vh)
        {
            vh.Clear();
            var r = rectTransform.rect;
            float R = Mathf.Min(r.width, r.height) * 0.5f;
            if (R < 1) return;
            Circle(pts, r.center, R);
            Fan(vh, r.center, pts, borderColor, SakugaFx.Tex.Ink);
            Circle(pts, r.center, R - border);
            Fan(vh, r.center, pts, color, SakugaFx.Tex.Light);
            float rd = R * dotSize * dot;
            if (dotSize > 0 && rd > 0.3f)
            {
                Circle(pts, r.center, rd, 32);
                Fan(vh, r.center, pts, dotColor);
            }
        }
    }
}
