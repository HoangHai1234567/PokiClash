// Ô số bo góc có viền + mũi nhọn chĩa xuống (.val, .val::after); chữ là TMP con.
// Chép CSS repo sakuga-vfx (MIT); tô phẳng bằng màu đỉnh (material Plain). Mỗi class một file: Unity chỉ nhận script MonoBehaviour khi tên file
// trùng tên class (gộp chung file thì prefab báo "missing script").
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash.UI
{
    public sealed class SakugaBubble : SakugaGraphic
    {
        public float border = 4.16f; // 2,6 × K
        public float radius = 14.4f; // 9 × K
        public float tipW = 8f, tipH = 11.2f; // mũi: nửa rộng 5, cao 7 (× K)
        public Color borderColor = Ink;

        protected override void OnPopulateMesh(VertexHelper vh)
        {
            vh.Clear();
            var r = rectTransform.rect;
            if (r.width < 2 || r.height < 2) return;
            RoundRect(pts, r, radius);
            Fan(vh, r.center, pts, borderColor, SakugaFx.Tex.Ink);
            var inner = new Rect(r.xMin + border, r.yMin + border, r.width - 2 * border, r.height - 2 * border);
            RoundRect(pts, inner, Mathf.Max(0, radius - border));
            Fan(vh, inner.center, pts, color, SakugaFx.Tex.Light);
            float cx = r.center.x;
            int i = vh.currentVertCount;
            Color32 bc = borderColor;
            vh.AddVert(new Vector2(cx - tipW, r.yMin + 0.5f), bc, Vector4.zero);
            vh.AddVert(new Vector2(cx + tipW, r.yMin + 0.5f), bc, Vector4.zero);
            vh.AddVert(new Vector2(cx, r.yMin - tipH), bc, Vector4.zero);
            vh.AddTriangle(i, i + 1, i + 2);
        }
    }
}
