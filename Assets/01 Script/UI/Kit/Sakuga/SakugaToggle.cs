// Công tắc sakuga, y như <sakuga-toggle> của repo sakuga-vfx: cú gạt là 43 khung vẽ sẵn (GPT Image, MIT), phát 30 khung / giây.
// Bật: núm lao qua kéo đuôi rách, đập vào đầu rãnh, vương miện nước, CLICK!, nước dâng sánh rồi lặng, lấp lánh (khung 0 → 42).
// Tắt: đoạn lao chạy ngược (khung 11 → 0). Đặt từ code (Set) thì nhảy thẳng tới khung cuối, không diễn.
// Khung: Baked/Sakuga/cong_tac_khung.png (8 cột, 300 × 325 mỗi khung; chữ カチッ! của repo đã thay bằng CLICK!, ArtGen/Sakuga/bake_chu.py).
// Nút 108 × 54 px CSS (game 173 × 86), tranh 150 × 162,5 px CSS đặt sao cho tâm nút ở 115,6 px tính từ mép trên tranh (như CSS repo).
// Prefab Kit/SakugaCongTac (menu "PokiClash/Prefab/Giao diện chung/Sakuga: lớp hiệu ứng, công tắc, thanh trượt + Sổ tay").
using System;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace PokiClash.UI
{
    public sealed class SakugaToggle : MonoBehaviour, IPointerClickHandler
    {
        public const int N = 43, Fps = 30, Cols = 8, Rows = 6, SlamFrame = 13;
        static readonly int[] Off = { 11, 10, 9, 8, 7, 6, 5, 4, 3, 2, 1, 0 };

        [SerializeField] RawImage frames;
        [SerializeField] Graphic hit; // vùng bấm (đúng khung nút), trong suốt

        public Action<bool> OnChange; // sau khi đổi (giá trị mới)
        public Action OnSlam; // khung núm đập vào đầu rãnh (bật) / núm về chỗ (tắt): rung máy
        public string ClickSound = "toggle";

        bool on, interactable = true, playing;
        int pos, shown = -1;
        float acc;

        public bool Value => on;

        public bool Interactable
        {
            get => interactable;
            set
            {
                interactable = value;
                if (frames) frames.color = new Color(1, 1, 1, value ? 1 : 0.5f);
            }
        }

        // Dùng khi nướng prefab (Editor).
        public void Setup(RawImage img, Graphic hitArea)
        {
            frames = img;
            hit = hitArea;
        }

        int Count => playing ? (on ? N : Off.Length) : 1;
        int Cur => playing ? (on ? Mathf.Min(pos, N - 1) : Off[Mathf.Min(pos, Off.Length - 1)]) : on ? N - 1 : 0;

        // đặt từ code: nhảy thẳng tới khung cuối; đang diễn tới đúng giá trị đó thì để diễn tiếp
        public void Set(bool v)
        {
            if (v == on && (playing || shown == Cur)) return;
            on = v;
            playing = false;
            Show(Cur);
        }

        void OnEnable() => Show(Cur);

        public void OnPointerClick(PointerEventData e)
        {
            if (!interactable) return;
            Flip();
        }

        public void Flip()
        {
            on = !on;
            playing = true;
            pos = SakugaFx.Calm ? Count - 1 : 0;
            acc = 0;
            Show(Cur);
            SketchButton.Sound?.Invoke(ClickSound);
            OnChange?.Invoke(on);
        }

        void Update() => Step(Time.unscaledDeltaTime);

        // một bước đồng hồ (Update gọi; menu xem trước trong Editor gọi tay)
        public void Step(float dt)
        {
            if (playing && pos < Count - 1)
            {
                acc += Mathf.Min(dt, 0.1f) * Fps;
                while (acc >= 1 && pos < Count - 1)
                {
                    acc -= 1;
                    pos++;
                    if (on ? pos == SlamFrame : pos == Count - 1) OnSlam?.Invoke();
                }
            }
            if (playing && pos >= Count - 1)
            {
                playing = false;
                pos = 0;
            }
            if (Cur != shown) Show(Cur);
        }

        void Show(int i)
        {
            shown = i;
            if (!frames) return;
            float w = 1f / Cols, h = 1f / Rows;
            int c = i % Cols, r = i / Cols;
            frames.uvRect = new Rect(c * w, 1 - (r + 1) * h, w, h);
        }
    }
}
