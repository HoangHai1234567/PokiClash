// Nới lưới của Image viền (HomeObject "vien", shader PokiClash/UIHomeRim) ra mỗi phía pad đơn vị: khung ảnh công trình cắt sát hình
// (đỉnh mái, góc dưới chân thoi, hai góc bên chạm mép khung) nên viền ngoài hình cần chỗ vẽ ngoài khung. uv kéo dài cùng tỉ lệ: trong
// khung cũ vẫn đúng 0..1 của ảnh, phần nới có uv ngoài 0..1 (shader coi là trong suốt). Chỉ cho Image Simple (4 đỉnh).
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash
{
    public sealed class HomeRimMesh : BaseMeshEffect
    {
        public float pad = 20;

        public override void ModifyMesh(VertexHelper vh)
        {
            if (!IsActive() || vh.currentVertCount == 0 || pad <= 0) return;
            var v = new UIVertex();
            Vector2 pMin = new Vector2(float.MaxValue, float.MaxValue), pMax = new Vector2(float.MinValue, float.MinValue);
            Vector2 uMin = pMin, uMax = pMax;
            for (int i = 0; i < vh.currentVertCount; i++)
            {
                vh.PopulateUIVertex(ref v, i);
                pMin = Vector2.Min(pMin, v.position);
                pMax = Vector2.Max(pMax, v.position);
                uMin = Vector2.Min(uMin, v.uv0);
                uMax = Vector2.Max(uMax, v.uv0);
            }
            var size = pMax - pMin;
            if (size.x <= 0 || size.y <= 0) return;
            var du = new Vector2(pad / size.x * (uMax.x - uMin.x), pad / size.y * (uMax.y - uMin.y));
            var mid = (pMin + pMax) / 2;
            for (int i = 0; i < vh.currentVertCount; i++)
            {
                vh.PopulateUIVertex(ref v, i);
                float sx = v.position.x < mid.x ? -1 : 1, sy = v.position.y < mid.y ? -1 : 1;
                v.position += new Vector3(sx * pad, sy * pad, 0);
                var uv = (Vector2)v.uv0;
                v.uv0 = new Vector4(uv.x + sx * du.x, uv.y + sy * du.y, 0, 0);
                vh.SetUIVertex(v, i);
            }
        }
    }
}
