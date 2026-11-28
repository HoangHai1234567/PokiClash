// Nhóm chọn một sakuga, y như <sakuga-radio> của repo sakuga-vfx: mỗi lựa chọn là chấm tròn viền tím than (32 px CSS, viền 3,2, ruột
// trắng) + chữ; chọn thì chấm tím (19 px) nảy vào theo lò xo (520, 14), một quạt nêm hồng toả ra, ba vạch tốc độ, hai cụm bụi trôi đi,
// chữ POP! rỗng. OnChange gọi sau Delay giây để hiệu ứng kịp diễn (đổi ngôn ngữ nạp lại cả màn).
// Dựng bằng menu "PokiClash/Prefab/Giao diện chung/Sakuga: ... + Sổ tay" (dòng Ngôn ngữ, các lựa chọn xếp ngang).
using System;
using TMPro;
using UnityEngine;
using UnityEngine.EventSystems;

namespace PokiClash.UI
{
    public sealed class SakugaRadio : MonoBehaviour, IPointerClickHandler
    {
        const float K = SakugaFx.K;

        [SerializeField] RectTransform[] options; // vùng bấm từng lựa chọn
        [SerializeField] SakugaCircle[] dots;
        [SerializeField] TextMeshProUGUI[] labels;
        public float Delay = 0.5f;

        public Action<int> OnChange;
        int selected = -1;
        bool waiting;
        SkSpring[] springs;

        public int Selected => selected;

        // Dùng khi nướng prefab (Editor).
        public void Setup(RectTransform[] opts, SakugaCircle[] dotArr, TextMeshProUGUI[] labelArr)
        {
            options = opts;
            dots = dotArr;
            labels = labelArr;
        }

        void Springs()
        {
            int n = dots != null ? dots.Length : 0;
            if (springs != null && springs.Length == n) return;
            springs = new SkSpring[n];
            for (int i = 0; i < n; i++) springs[i] = new SkSpring(0, 520, 14);
        }

        public void Bind(string[] texts, int sel)
        {
            Springs();
            selected = sel;
            waiting = false;
            for (int i = 0; i < springs.Length; i++)
            {
                bool has = texts != null && i < texts.Length;
                if (options != null && i < options.Length && options[i]) options[i].gameObject.SetActive(has);
                if (has && labels != null && i < labels.Length && labels[i]) labels[i].text = texts[i];
                springs[i].Snap(i == sel ? 1 : 0);
                if (dots[i]) dots[i].SetDot(springs[i].x);
            }
        }

        public void OnPointerClick(PointerEventData e)
        {
            if (options == null) return;
            for (int i = 0; i < options.Length; i++)
                if (options[i] && options[i].gameObject.activeInHierarchy &&
                    RectTransformUtility.RectangleContainsScreenPoint(options[i], e.position, e.pressEventCamera))
                {
                    Pick(i);
                    return;
                }
        }

        public void Pick(int i)
        {
            Springs();
            if (waiting || i == selected || i < 0 || i >= springs.Length) return;
            selected = i;
            for (int k = 0; k < springs.Length; k++) springs[k].to = k == i ? 1 : 0;
            SketchButton.Sound?.Invoke("click");
            var fx = SakugaFx.For(this);
            if (fx && dots[i])
            {
                var c = fx.At(dots[i].rectTransform);
                fx.Ticks(c, 4, 20, 15, 2.3f, 0.5f, 0.36f);
                fx.Lines(c + new Vector2(-26, -18) * K, 3, -2.6f, 26, 6);
                fx.Puff(c + new Vector2(26, 22) * K, 3, 8, new Vector2(16, 14), 0.7f);
                fx.Later(0.12f, () => { if (fx) fx.Puff(c + new Vector2(78, -2) * K, 3, 7, new Vector2(10, 10), 0.6f); });
                fx.Word(SkWord.Pop, c + new Vector2(70, 76) * K, 86, -0.06f, 0.8f);
            }
            if (OnChange == null) return;
            waiting = true;
            if (fx) fx.Later(Delay, () => OnChange?.Invoke(i));
            else OnChange(i);
        }

        void Update() => Step(Time.unscaledDeltaTime);

        // một bước đồng hồ (Update gọi; menu xem trước trong Editor gọi tay)
        public void Step(float dt)
        {
            if (springs == null || dots == null) return;
            dt = Mathf.Min(dt, 0.034f);
            for (int i = 0; i < springs.Length; i++)
            {
                springs[i].Step(dt);
                if (dots[i]) dots[i].SetDot(springs[i].x);
            }
        }
    }
}
