// Người dẫn trận ở sân đấu Đảo Đấu Trường (người dùng 2026-11-30): gà trống MC áo đuôi tôm đỏ cầm loa đồng (kiểu hoạt hình ống cao su như
// Lão Mực), đứng ở mép ban công bình luận bên trái cổng. Bốn tư thế là bốn ảnh cùng khung (lop/arena_mc_0..3: đứng, hô loa, chỉ, reo),
// đổi ảnh khi nói; động theo thủ tục: đứng thở + thỉnh thoảng ưỡn ngực, nói thì nảy nhịp chữ (co giãn từ chân) + lắc nhẹ, reo thì nhảy.
// Lời nói hiện trong bong bóng bên phải đầu (nằm giữa đáy bảng điểm và đỉnh cổng, không đè bảng tìm trận), chữ chạy dần, kèm tiếng lách
// cách nhỏ. Chạm vào người dẫn trận: nói một mẹo. ArenaFightScene gọi Say / Hush. Dựng bằng menu (Editor/ArenaFightMenu.cs).
// Bản 2 (người dùng 2026-11-30: "cho mấy thằng nhân vật này cũng có anim nhẹ nhàng nữa"): lúc đứng cũng đung đưa nhẹ quanh chân, thở rõ
// hơn, và cứ 6–11 giây tự làm một trò ngắn khi không nói: chỉ tay ra sân, nhún reo một cái, hay ngó quanh (lật hình). Say / Hush vẫn như
// cũ: đang làm trò mà được gọi nói thì bỏ trò ngay.
// Hướng dẫn đảo (ArenaGuide, 2026-11-30): lớp phủ hướng dẫn mượn chính ông (Guide.GaActor): GuideTalk đổi tư thế và nhún như đang nói
// (lời hiện trên ghi chú của lớp phủ, cạnh đầu ông, bong bóng riêng tắt), GuideEnd khi câu xong.
using System;
using System.Collections;
using PokiClash.UI;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace PokiClash
{
    public sealed class ArenaAnnouncer : MonoBehaviour
    {
        public enum Pose { Idle, Shout, Point, Cheer }

        [SerializeField] RectTransform body;
        [SerializeField] Image image;
        [SerializeField] Sprite[] poses = new Sprite[4];
        [SerializeField] RectTransform bubble;
        [SerializeField] CanvasGroup bubbleGroup;
        [SerializeField] TextMeshProUGUI text;
        [SerializeField] ClickCatcher tap;

        public Action Tapped;
        public bool Talking => sayCo != null || guided;
        public RectTransform Body => body;

        bool guided; // lớp phủ hướng dẫn đang mượn ông nói

        Pose pose;
        float t, nextPuff, puff;
        // trò lúc rảnh: 0 không, 1 chỉ tay, 2 nhún reo, 3 ngó quanh; actT: thời gian đã làm, actLen: độ dài trò
        int act;
        float actT, actLen, nextAct;
        Coroutine sayCo;
        Vector2 home;
        bool homeKnown;

        // Dùng khi dựng prefab (Editor).
        public void Setup(RectTransform bodyRt, Image img, Sprite[] poseSprites, RectTransform bubbleRt, CanvasGroup bubbleCg,
            TextMeshProUGUI line, ClickCatcher click)
        {
            body = bodyRt; image = img; poses = poseSprites; bubble = bubbleRt; bubbleGroup = bubbleCg; text = line; tap = click;
        }

        void OnEnable()
        {
            if (!homeKnown && body)
            {
                home = body.anchoredPosition;
                homeKnown = true;
            }
            if (tap) tap.OnClick = () => Tapped?.Invoke();
            SetPose(Pose.Idle);
            if (bubble) bubble.gameObject.SetActive(false);
            sayCo = null;
            guided = false;
            nextPuff = Time.unscaledTime + 3f;
            act = 0;
            nextAct = Time.unscaledTime + 5f;
        }

        void EndAct()
        {
            if (act == 0) return;
            act = 0;
            if (body) body.localScale = new Vector3(Mathf.Abs(body.localScale.x), body.localScale.y, 1);
            if (!Talking && pose != Pose.Idle) SetPose(Pose.Idle);
            nextAct = Time.unscaledTime + UnityEngine.Random.Range(6f, 11f);
        }

        void SetPose(Pose p)
        {
            pose = p;
            int i = (int)p;
            if (image && poses != null && i < poses.Length && poses[i]) image.sprite = poses[i];
        }

        void Update()
        {
            if (!body) return;
            float dt = Mathf.Min(0.05f, Time.unscaledDeltaTime);
            t += dt;
            float sx = 1, sy = 1, rot = 0, dy = 0;
            if (Talking && act != 0) EndAct(); // được gọi nói: bỏ trò
            if (act != 0)
            {
                actT += dt;
                if (actT >= actLen) EndAct();
            }
            else if (!Talking && pose == Pose.Idle && Time.unscaledTime > nextAct)
            {
                float r = UnityEngine.Random.value;
                act = r < 0.4f ? 1 : r < 0.7f ? 2 : 3;
                actT = 0;
                actLen = act == 1 ? 1.7f : act == 2 ? 0.9f : 1.6f;
                if (act == 1) SetPose(Pose.Point);
                else if (act == 2) SetPose(Pose.Cheer);
            }
            if (act == 2)
            {
                // nhún reo một cái: một cú bật thấp, không tưng tưng như lúc cả sân reo
                float u = actT / actLen;
                float hop = Mathf.Sin(u * Mathf.PI);
                dy = hop * 10;
                sy = 1 + 0.04f * (1 - hop) * (1 - u);
                sx = 1 - 0.025f * (1 - hop) * (1 - u);
                rot = Mathf.Sin(actT * 9f) * 2f;
            }
            else if (act == 1)
            {
                // chỉ tay ra sân: nghiêng người theo tay, gật nhẹ hai cái
                float u = actT / actLen;
                float lean = Mathf.SmoothStep(0, 1, Mathf.Min(1, u * 5)) * Mathf.SmoothStep(0, 1, Mathf.Min(1, (1 - u) * 5));
                rot = -3f * lean;
                sy = 1 + 0.02f * Mathf.Abs(Mathf.Sin(actT * 7f)) * lean;
            }
            else if (pose == Pose.Cheer)
            {
                // reo: nhảy tưng tưng
                float hop = Mathf.Abs(Mathf.Sin(t * 7.5f));
                dy = hop * 16;
                sy = 1 + 0.05f * (1 - hop);
                sx = 1 - 0.03f * (1 - hop);
            }
            else if (Talking)
            {
                // nói: nảy theo nhịp chữ, lắc nhẹ
                float beat = Mathf.Abs(Mathf.Sin(t * 13f));
                sy = 1 + 0.035f * beat;
                sx = 1 - 0.02f * beat;
                rot = Mathf.Sin(t * 6.5f) * 2.2f;
            }
            else
            {
                // đứng: thở, đung đưa nhẹ quanh chân, thỉnh thoảng ưỡn ngực một cái; trò "ngó quanh" thì lật hình nhìn sang phía kia
                sy = 1 + 0.018f * Mathf.Sin(t * 2.4f);
                sx = 1 - 0.006f * Mathf.Sin(t * 2.4f);
                rot = Mathf.Sin(t * 1.3f) * 1.6f + Mathf.Sin(t * 0.55f + 1.7f) * 0.8f;
                if (act == 3)
                {
                    float u = actT / actLen;
                    if (u > 0.2f && u < 0.75f) sx = -sx; // quay sang nhìn khán đài phía kia rồi quay lại
                    dy = 4 * Mathf.Abs(Mathf.Sin(u * Mathf.PI * 2));
                }
                if (Time.unscaledTime > nextPuff)
                {
                    puff = 1;
                    nextPuff = Time.unscaledTime + UnityEngine.Random.Range(3.5f, 6.5f);
                }
                puff = Mathf.MoveTowards(puff, 0, dt * 3.2f);
                float pf = Mathf.Sin(puff * Mathf.PI);
                sy += 0.04f * pf;
                sx += 0.025f * Mathf.Sign(sx) * pf;
                rot += -2.5f * pf;
            }
            body.localScale = new Vector3(sx, sy, 1);
            body.localRotation = Quaternion.Euler(0, 0, rot);
            body.anchoredPosition = home + new Vector2(0, dy);
        }

        // lớp phủ hướng dẫn mượn ông nói (lời ở ghi chú của lớp phủ): tắt bong bóng riêng, đổi tư thế, nhún như đang nói
        public void GuideTalk(Pose p)
        {
            act = 0;
            if (sayCo != null) StopCoroutine(sayCo);
            sayCo = null;
            if (bubble) bubble.gameObject.SetActive(false);
            if (body) body.localScale = new Vector3(Mathf.Abs(body.localScale.x), body.localScale.y, 1);
            guided = true;
            SetPose(p);
        }

        public void GuideEnd()
        {
            if (!guided) return;
            guided = false;
            if (sayCo == null) SetPose(Pose.Idle); // màn vừa gọi Say ngay lúc câu hướng dẫn tắt thì giữ tư thế của câu đó
            nextAct = Time.unscaledTime + UnityEngine.Random.Range(6f, 11f);
        }

        // nói line với tư thế p trong secs giây (secs <= 0: giữ tới khi gọi lại / Hush)
        public void Say(string line, Pose p, float secs = 2.8f)
        {
            if (!isActiveAndEnabled || string.IsNullOrEmpty(line)) return;
            guided = false;
            if (sayCo != null) StopCoroutine(sayCo);
            sayCo = StartCoroutine(SayRun(line, p, secs));
        }

        public void Hush()
        {
            act = 0;
            if (sayCo != null) StopCoroutine(sayCo);
            sayCo = null;
            SetPose(Pose.Idle);
            if (bubble) bubble.gameObject.SetActive(false);
        }

        IEnumerator SayRun(string line, Pose p, float secs)
        {
            act = 0;
            SetPose(p);
            bubble.gameObject.SetActive(true);
            text.text = line;
            text.maxVisibleCharacters = 0;
            StartCoroutine(ChestBox.Pop(bubble, 1.08f));
            bubbleGroup.alpha = 1;
            // chữ chạy dần (~45 ký tự / giây), lách cách nhỏ vài nhịp đầu
            int n = line.Length;
            float cps = 45f, shown = 0;
            int lastBlip = -1;
            while (shown < n)
            {
                shown += Time.unscaledDeltaTime * cps;
                int k = Mathf.Min(n, Mathf.FloorToInt(shown));
                text.maxVisibleCharacters = k;
                if (k / 3 != lastBlip && k < 24)
                {
                    lastBlip = k / 3;
                    App.Audio.Play("pick", 0.18f, UnityEngine.Random.Range(1.5f, 1.8f));
                }
                yield return null;
            }
            text.maxVisibleCharacters = n;
            if (secs <= 0) yield break; // giữ bong bóng (Talking vẫn đúng tới khi Hush / Say mới)
            for (float u = 0; u < secs; u += Time.unscaledDeltaTime) yield return null;
            for (float u = 0; u < 0.2f; u += Time.unscaledDeltaTime)
            {
                bubbleGroup.alpha = 1 - u / 0.2f;
                yield return null;
            }
            bubble.gameObject.SetActive(false);
            SetPose(Pose.Idle);
            sayCo = null;
        }
    }
}
