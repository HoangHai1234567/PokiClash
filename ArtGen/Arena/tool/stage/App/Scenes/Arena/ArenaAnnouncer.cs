// Người dẫn trận ở sân đấu Đảo Đấu Trường (người dùng 2026-11-30): gà trống MC áo đuôi tôm đỏ cầm loa đồng (kiểu hoạt hình ống cao su như
// Lão Mực), đứng ở mép ban công bình luận bên trái cổng. Bốn tư thế là bốn ảnh cùng khung (lop/arena_mc_0..3: đứng, hô loa, chỉ, reo),
// đổi ảnh khi nói; động theo thủ tục: đứng thở + thỉnh thoảng ưỡn ngực, nói thì nảy nhịp chữ (co giãn từ chân) + lắc nhẹ, reo thì nhảy.
// Lời nói hiện trong bong bóng bên phải đầu (nằm giữa đáy bảng điểm và đỉnh cổng, không đè bảng tìm trận), chữ chạy dần, kèm tiếng lách
// cách nhỏ. Chạm vào người dẫn trận: nói một mẹo. ArenaFightScene gọi Say / Hush. Dựng bằng menu (Editor/ArenaFightMenu.cs).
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
        public bool Talking => sayCo != null;

        Pose pose;
        float t, nextPuff, puff;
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
            nextPuff = Time.unscaledTime + 3f;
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
            if (pose == Pose.Cheer)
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
                // đứng: thở, thỉnh thoảng ưỡn ngực một cái
                sy = 1 + 0.012f * Mathf.Sin(t * 2.4f);
                if (Time.unscaledTime > nextPuff)
                {
                    puff = 1;
                    nextPuff = Time.unscaledTime + UnityEngine.Random.Range(3.5f, 6.5f);
                }
                puff = Mathf.MoveTowards(puff, 0, dt * 3.2f);
                float pf = Mathf.Sin(puff * Mathf.PI);
                sy += 0.04f * pf;
                sx += 0.025f * pf;
                rot = -2.5f * pf;
            }
            body.localScale = new Vector3(sx, sy, 1);
            body.localRotation = Quaternion.Euler(0, 0, rot);
            body.anchoredPosition = home + new Vector2(0, dy);
        }

        // nói line với tư thế p trong secs giây (secs <= 0: giữ tới khi gọi lại / Hush)
        public void Say(string line, Pose p, float secs = 2.8f)
        {
            if (!isActiveAndEnabled || string.IsNullOrEmpty(line)) return;
            if (sayCo != null) StopCoroutine(sayCo);
            sayCo = StartCoroutine(SayRun(line, p, secs));
        }

        public void Hush()
        {
            if (sayCo != null) StopCoroutine(sayCo);
            sayCo = null;
            SetPose(Pose.Idle);
            if (bubble) bubble.gameObject.SetActive(false);
        }

        IEnumerator SayRun(string line, Pose p, float secs)
        {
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
