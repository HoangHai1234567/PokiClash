// Lớp gốc của hình vẽ control sakuga: màu theme, bảng texel mã hoá (material Kit: viền mực nâu, tô vân sáp), hàm dựng lưới dùng chung.
// Chép CSS repo sakuga-vfx (MIT); tô phẳng bằng màu đỉnh (material Plain). Mỗi class một file: Unity chỉ nhận script MonoBehaviour khi tên file
// trùng tên class (gộp chung file thì prefab báo "missing script").
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash.UI
{
    public abstract class SakugaGraphic : MaskableGraphic
    {
        // màu theme (chỗ repo dùng --sk-ink / --sk-pri / --sk-card)
        public static readonly Color Ink = new Color32(0x2b, 0x21, 0x18, 0xff);
        public static readonly Color Pri = new Color32(0x4a, 0x90, 0xd9, 0xff); // lam (Theme.Blue), cùng màu nước công tắc
        public static readonly Color Card = new Color32(0xff, 0xfa, 0xf0, 0xff);

        [SerializeField] protected Texture2D palette; // sk_Sakuga (material Kit): viền = mực nâu, tô có vân sáp

        public override Texture mainTexture => palette ? palette : s_WhiteTexture;

        // Dùng khi nướng prefab (Editor).
        public void SetPalette(Texture2D pal)
        {
            palette = pal;
            SetMaterialDirty();
            SetVerticesDirty();
        }

        protected Vector4 UV(SakugaFx.Tex t) => palette ? new Vector4(((int)t + 0.5f) / 4f, 0.5f, 0, 0) : new Vector4(0.5f, 0.5f, 0, 0);

        protected static readonly List<Vector2> pts = new List<Vector2>();

        protected void Fan(VertexHelper vh, Vector2 c, List<Vector2> p, Color32 col, SakugaFx.Tex tx = SakugaFx.Tex.Fill)
        {
            if (p.Count < 3) return;
            var uv = UV(tx);
            int i0 = vh.currentVertCount;
            vh.AddVert(c, col, uv);
            foreach (var q in p) vh.AddVert(q, col, uv);
            for (int k = 0; k < p.Count; k++) vh.AddTriangle(i0, i0 + 1 + k, i0 + 1 + (k + 1) % p.Count);
        }

        protected void Quad(VertexHelper vh, Vector2 a, Vector2 b, Vector2 c, Vector2 d, Color32 col, SakugaFx.Tex tx = SakugaFx.Tex.Fill)
        {
            var uv = UV(tx);
            int i = vh.currentVertCount;
            vh.AddVert(a, col, uv);
            vh.AddVert(b, col, uv);
            vh.AddVert(c, col, uv);
            vh.AddVert(d, col, uv);
            vh.AddTriangle(i, i + 1, i + 2);
            vh.AddTriangle(i, i + 2, i + 3);
        }

        protected static void Circle(List<Vector2> o, Vector2 c, float r, int n = 48)
        {
            o.Clear();
            for (int i = 0; i < n; i++)
            {
                float a = i * Mathf.PI * 2 / n;
                o.Add(c + new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * r);
            }
        }

        // hình chữ nhật bo góc bán kính r (r >= nửa cạnh ngắn thì thành viên thuốc)
        protected static void RoundRect(List<Vector2> o, Rect rc, float r, int seg = 10)
        {
            o.Clear();
            r = Mathf.Max(0, Mathf.Min(r, Mathf.Min(rc.width, rc.height) * 0.5f));
            var cs = new[]
            {
                new Vector2(rc.xMax - r, rc.yMax - r), new Vector2(rc.xMin + r, rc.yMax - r),
                new Vector2(rc.xMin + r, rc.yMin + r), new Vector2(rc.xMax - r, rc.yMin + r),
            };
            for (int k = 0; k < 4; k++)
                for (int i = 0; i <= seg; i++)
                {
                    float a = (k + (float)i / seg) * Mathf.PI * 0.5f;
                    o.Add(cs[k] + new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * r);
                }
        }
    }
}
