// Một lớp vẽ của Lão Mực (DealerRig): chỉ dựng lưới các slot có frontMask[s] == front, từ tư thế chung của rig, vào một Graphic
// uGUI (thứ tự vẽ theo vị trí trong cây canvas như mọi Image). Lớp sau và lớp trước kẹp mặt bàn + đồ trên bàn ở giữa.
// Gốc rig ở gốc RectTransform (pivot); RectTransform nên đặt pivot (0.5, 0) ở chỗ "giữa hai bàn chân" trong cảnh.
// Viền sticker (người dùng 2026-12-04: "thêm shader viền trắng cho các nhân vật trong đảo casino"; DealerRig.outline, bật mặc định
// lúc chạy): lưới không vẽ thẳng lên canvas mà vẽ vào RenderTexture riêng của lớp (CommandBuffer, shader Hidden/PokiClash/RigToRT), lớp
// chỉ hiện MỘT tấm phủ khung đó qua shader PokiClash/RigOutline (viền trắng + viền mực như tướng). Khung (đơn vị canvas của lớp) và độ nét
// (điểm ảnh màn / đơn vị) do DealerRig chia chung cho lớp sau và lớp trước; tấm vẫn nằm đúng chỗ trong cây canvas nên RectMask2D (khung cắt
// mép quầy), CanvasGroup, thứ tự lớp như cũ. Lớp trước nhận ảnh lớp sau (_Under) để bỏ viền chỗ tay đè lên thân.
using AtomSpine;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.UI;

namespace PokiClash
{
    [RequireComponent(typeof(CanvasRenderer))]
    public sealed class DealerLayer : MaskableGraphic
    {
        DealerRig rig;
        bool[] mask;
        bool want;
        AtomikPose.SkinPass pass;
        Vector3[] verts;
        Vector2[] uvs;
        Color32[] cols;

        // ---- chế độ viền: lưới vào RenderTexture, lớp hiện một tấm ----
        static Material drawSrc, quadSrc;
        static CommandBuffer cmd;
        static MaterialPropertyBlock props;
        static readonly int MainTexId = Shader.PropertyToID("_MainTex");
        bool rtMode;
        RenderTexture rt;
        Mesh mesh;
        Material quad;
        Rect win;          // khung đang hiện (đơn vị canvas của lớp)
        int nv;            // số đỉnh của lần dựng gần nhất (Prepare)
        Rect bounds;       // hộp lưới của lần dựng gần nhất
        System.Collections.Generic.List<int> tris;

        public override Texture mainTexture => rtMode && rt ? rt
            : rig != null && rig.Asset != null && rig.Asset.atlas != null ? rig.Asset.atlas : s_WhiteTexture;

        public RenderTexture Rt => rtMode ? rt : null;

        public void Bind(DealerRig r, bool[] slotMask, bool front)
        {
            rig = r;
            mask = slotMask;
            want = front;
            pass = r.State.pose.NewPass();
            int n = Mathf.Max(1, r.State.pose.maxVerts);
            verts = new Vector3[n];
            uvs = new Vector2[n];
            cols = new Color32[n];
            raycastTarget = false;
            SetMaterialDirty();
            SetVerticesDirty();
        }

        // vật liệu viền có sẵn trong Resources (RigOutline.mat, RigToRT.mat); thiếu thì lớp vẽ thẳng như cũ
        public static bool OutlineReady
        {
            get
            {
                if (!drawSrc) drawSrc = Resources.Load<Material>("RigToRT");
                if (!quadSrc) quadSrc = Resources.Load<Material>("RigOutline");
                return drawSrc && quadSrc && drawSrc.shader && drawSrc.shader.isSupported && quadSrc.shader && quadSrc.shader.isSupported;
            }
        }

        // điểm ảnh màn trên một đơn vị canvas của lớp (độ nét của RenderTexture)
        public float ScreenDensity()
        {
            var c = canvas;
            if (!c) return 1;
            var root = c.rootCanvas;
            float rs = root.transform.lossyScale.x;
            if (rs <= 0) return 1;
            return Mathf.Abs(rectTransform.lossyScale.x) / rs * root.scaleFactor;
        }

        // dựng lưới theo tư thế hiện tại (chế độ viền); false: lớp không có đỉnh nào
        public bool Prepare(out Rect box)
        {
            box = default;
            nv = 0;
            if (rig == null || rig.State == null || pass == null) return false;
            var pose = rig.State.pose;
            var c = color;
            pose.tint = new Color(c.r, c.g, c.b, 1);
            nv = pose.Skin(pass, mask, want, verts, uvs, cols, 1f, false, -1, out _);
            if (nv == 0) return false;
            float s = rig.Scale;
            float x0 = float.MaxValue, y0 = float.MaxValue, x1 = float.MinValue, y1 = float.MinValue;
            for (int i = 0; i < nv; i++)
            {
                var v = verts[i];
                float x = v.x * s, y = v.y * s;
                verts[i] = new Vector3(x, y, 0);
                if (x < x0) x0 = x;
                if (x > x1) x1 = x;
                if (y < y0) y0 = y;
                if (y > y1) y1 = y;
            }
            bounds = box = Rect.MinMaxRect(x0, y0, x1, y1);
            return true;
        }

        // vẽ lưới đã dựng (Prepare) vào RenderTexture w x h phủ khung `area`; tấm của lớp đổi theo khung. under: ảnh lớp sau (lớp trước bỏ
        // viền chỗ đó, phía trên mép bàn underCut tính theo đơn vị canvas của lớp); white, ink: bề viền tính bằng texel
        public void Render(Rect area, int w, int h, float white, float ink, RenderTexture under, float underCut)
        {
            if (!OutlineReady) return;
            if (!rt || rt.width != w || rt.height != h)
            {
                if (rt) rt.Release();
                rt = new RenderTexture(w, h, 0, RenderTextureFormat.ARGB32) { name = "rig_" + name, filterMode = FilterMode.Bilinear };
                rt.Create();
                SetMaterialDirty();
            }
            if (!mesh)
            {
                mesh = new Mesh { name = "rig_" + name };
                mesh.MarkDynamic();
                tris = new System.Collections.Generic.List<int>(1024);
            }
            if (!quad)
            {
                quad = new Material(quadSrc) { name = "RigOutline_" + name };
                material = quad;
            }
            cmd ??= new CommandBuffer { name = "DealerLayer viền" };
            props ??= new MaterialPropertyBlock();

            mesh.Clear();
            if (nv > 0)
            {
                mesh.SetVertices(verts, 0, nv);
                mesh.SetUVs(0, uvs, 0, nv);
                mesh.SetColors(cols, 0, nv);
                tris.Clear();
                var t = pass.Tris;
                int count = pass.Count;
                for (int k = 0; k + 2 < count; k += 3)
                {
                    int a = t[k], b = t[k + 1], c = t[k + 2];
                    if (a == b && b == c) continue;
                    tris.Add(a);
                    tris.Add(b);
                    tris.Add(c);
                }
                mesh.SetTriangles(tris, 0, false);
            }
            cmd.Clear();
            cmd.SetRenderTarget(rt);
            cmd.ClearRenderTarget(false, true, Color.clear);
            if (nv > 0 && rig.Asset.atlas)
            {
                cmd.SetViewProjectionMatrices(Matrix4x4.identity, Matrix4x4.Ortho(area.xMin, area.xMax, area.yMin, area.yMax, -10, 10));
                props.SetTexture(MainTexId, rig.Asset.atlas);
                cmd.DrawMesh(mesh, Matrix4x4.identity, drawSrc, 0, 0, props);
            }
            Graphics.ExecuteCommandBuffer(cmd);

            // số của tấm chỉ đổi khi khung / độ nét / ảnh lớp sau đổi: đặt lại và báo material đổi (bản sao stencil của Mask chép lại)
            float cut = area.height > 0 ? (underCut - area.yMin) / area.height : 0;
            if (white != qWhite || ink != qInk || under != qUnder || cut != qCut)
            {
                qWhite = white;
                qInk = ink;
                qUnder = under;
                qCut = cut;
                quad.SetFloat("_White", white);
                quad.SetFloat("_Ink", ink);
                quad.SetFloat("_UseUnder", under ? 1 : 0);
                quad.SetTexture("_Under", under ? under : Texture2D.blackTexture);
                quad.SetFloat("_UnderCut", cut);
                SetMaterialDirty();
            }
            if (!rtMode || win != area)
            {
                rtMode = true;
                win = area;
                SetVerticesDirty();
                SetMaterialDirty();
            }
        }

        float qWhite = -1, qInk = -1, qCut = -1;
        RenderTexture qUnder;

        // thôi chế độ viền (rig tắt viền hoặc thiếu shader): vẽ thẳng như cũ
        public void PlainMode()
        {
            if (!rtMode) return;
            rtMode = false;
            material = null;
            SetMaterialDirty();
            SetVerticesDirty();
        }

        protected override void OnPopulateMesh(VertexHelper vh)
        {
            vh.Clear();
            if (rtMode)
            {
                // một tấm phủ khung của RenderTexture; màu (trừ alpha) đã nhân vào ảnh lúc vẽ
                var c = new Color32(255, 255, 255, (byte)Mathf.RoundToInt(Mathf.Clamp01(color.a) * 255));
                vh.AddVert(new Vector3(win.xMin, win.yMin), c, new Vector2(0, 0));
                vh.AddVert(new Vector3(win.xMin, win.yMax), c, new Vector2(0, 1));
                vh.AddVert(new Vector3(win.xMax, win.yMax), c, new Vector2(1, 1));
                vh.AddVert(new Vector3(win.xMax, win.yMin), c, new Vector2(1, 0));
                vh.AddTriangle(0, 1, 2);
                vh.AddTriangle(2, 3, 0);
                return;
            }
            if (rig == null || rig.State == null || pass == null) return;
            var pose = rig.State.pose;
            pose.tint = color;
            int n = pose.Skin(pass, mask, want, verts, uvs, cols, 1f, false, -1, out _);
            if (n == 0) return;
            float s = rig.Scale;
            for (int i = 0; i < n; i++) vh.AddVert(new Vector3(verts[i].x * s, verts[i].y * s, 0), cols[i], uvs[i]);
            var tr = pass.Tris;
            int count = pass.Count;
            for (int k = 0; k + 2 < count; k += 3)
            {
                int a = tr[k], b = tr[k + 1], c = tr[k + 2];
                if (a == b && b == c) continue;
                vh.AddTriangle(a, b, c);
            }
        }

        protected override void OnDestroy()
        {
            base.OnDestroy();
            if (rt)
            {
                rt.Release();
                Destroy(rt);
            }
            if (mesh) Destroy(mesh);
            if (quad) Destroy(quad);
        }
    }
}
