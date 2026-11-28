// Rãnh viên thuốc có viền (.trk) + phần đầy màu pri tới mép, cắt trong lòng rãnh.
// Chép CSS repo sakuga-vfx (MIT); tô phẳng bằng màu đỉnh (material Plain). Mỗi class một file: Unity chỉ nhận script MonoBehaviour khi tên file
// trùng tên class (gộp chung file thì prefab báo "missing script").
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash.UI
{
    public sealed class SakugaCapsule : SakugaGraphic
    {
        const int Strips = 12;
        public float border = 5.12f;
        public Color borderColor = Ink;
        public Color fillColor = Pri;
        public float fillExtra = 9.6f; // phần đầy rộng thêm 6 px CSS như repo (calc(v * 100% + 6px))
        float edge;

        public void SetEdge(float e)
        {
            e = Mathf.Clamp01(e);
            if (Mathf.Abs(e - edge) < 0.0005f) return;
            edge = e;
            SetVerticesDirty();
        }

        static void Extent(Rect r, float y, out float xl, out float xr)
        {
            float R = r.height * 0.5f, dy = Mathf.Abs(y - r.center.y);
            float inset = R - Mathf.Sqrt(Mathf.Max(0, R * R - dy * dy));
            xl = r.xMin + inset;
            xr = r.xMax - inset;
        }

        protected override void OnPopulateMesh(VertexHelper vh)
        {
            vh.Clear();
            var r = rectTransform.rect;
            if (r.height < 2) return;
            RoundRect(pts, r, r.height * 0.5f);
            Fan(vh, r.center, pts, borderColor, SakugaFx.Tex.Ink);
            var inner = new Rect(r.xMin + border, r.yMin + border, r.width - 2 * border, r.height - 2 * border);
            if (inner.height < 1) return;
            RoundRect(pts, inner, inner.height * 0.5f);
            Fan(vh, inner.center, pts, color, SakugaFx.Tex.Light);
            float ex = inner.xMin + inner.width * edge + fillExtra;
            if (ex <= inner.xMin + 0.5f || edge <= 0) return;
            Color32 fc = fillColor;
            for (int j = 0; j < Strips; j++)
            {
                float y0 = inner.yMin + inner.height * j / Strips, y1 = inner.yMin + inner.height * (j + 1) / Strips;
                Extent(inner, y0, out float l0, out float r0);
                Extent(inner, y1, out float l1, out float r1);
                float e0 = Mathf.Clamp(ex, l0, r0), e1 = Mathf.Clamp(ex, l1, r1);
                if (e0 - l0 < 0.2f && e1 - l1 < 0.2f) continue;
                Quad(vh, new Vector2(l0, y0), new Vector2(l1, y1), new Vector2(e1, y1), new Vector2(e0, y0), fc, SakugaFx.Tex.Light);
            }
        }
    }
}
