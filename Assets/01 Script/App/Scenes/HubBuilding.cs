// Một công trình side meta ở rìa làng trên sảnh (prefab mục Items/CongTrinh; bốn bản sao đặt sẵn trong Screens/Hub):
// khung giấy, icon, tên, chấm đỏ báo việc. Chưa mở thì phác chì (khung mờ, icon và chữ xám).
// Kiểu huy hiệu (badge, menu "PokiClash/Prefab/Sảnh và đảo/Nút sảnh: huy hiệu", người dùng 2026-11-27: icon "bị chìm vào phần back,
// không đẹp và nhỏ quá"): khung giấy trong suốt (giữ làm vùng chạm), icon là huy hiệu vành vàng lòng màu đậm, tên chữ sáng trên băng tối.
// Độ nhún khi bấm (người dùng 2026-12-02: "các nút dọc bên phải này click vào chưa cho độ nhún"): như nút SketchButton kiểu thường của cột
// ưu đãi bên trái, đè thì cả ô lún (UiMotion.Press), nhả thì nảy (UiMotion.Punch) kèm nét mực bung; ô chưa mở thì không lún, chạm thì lắc.
// Tiếng "click" / "error" do việc của ô phát (LobbyDock). Vùng chạm là lòng ô (ClickCatcher ở con "nen"), nên HubBuildingPress gắn lúc
// Awake vào đúng vật đó: không phải dựng lại App.prefab.
using System;
using PokiClash.UI;
using TMPro;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace PokiClash
{
    public sealed class HubBuilding : MonoBehaviour
    {
        [SerializeField] Image bg, icon, dot;
        [SerializeField] TextMeshProUGUI label;
        [SerializeField] ClickCatcher click;
        [SerializeField] bool badge;
        // kiểu ô vuông (Editor/HubTileMenu.cs, người dùng 2026-11-27: icon hai cột sảnh "to rõ ràng, hình vuông bo tròn, có viền trắng"
        // như Clash of Critters): bg là lòng ô (Shop/v3/o_san_nen) tô màu tint, viền trắng là ảnh con, icon là hình to tràn mép trên,
        // tên chữ trắng viền mực ở đáy ô
        [SerializeField] bool tile;
        [SerializeField] Color tint = Color.white;

        public static readonly Color BadgeLabel = Theme.Hex("#fff1d2"), BadgeLabelLocked = Theme.Hex("#b9ad9c");
        static readonly Color LockedGray = new Color(0.55f, 0.55f, 0.6f, 1);

        public bool Badge => badge;
        public bool Tile => tile;

        bool open = true, pressed; // theo lần Bind gần nhất; đang đè

        void Awake()
        {
            if (click && !click.TryGetComponent<HubBuildingPress>(out _)) click.gameObject.AddComponent<HubBuildingPress>().Owner = this;
        }

        void OnDisable() => pressed = false; // UiMotion tự trả dáng gốc khi tắt

        // Dùng khi nướng prefab (Editor).
        public void Setup(Image bgImg, Image iconImg, TextMeshProUGUI text, Image alertDot, ClickCatcher catcher)
        {
            bg = bgImg;
            icon = iconImg;
            label = text;
            dot = alertDot;
            click = catcher;
        }

        // Dùng khi nướng prefab (Editor): icon cố định của công trình.
        public void SetIcon(Sprite s) => icon.sprite = s;

        // Dùng khi nướng prefab (Editor): bật kiểu huy hiệu (icon là huy hiệu, nhãn đã dời lên băng tối)
        public void SetBadge(bool on) => badge = on;

        // Dùng khi nướng prefab (Editor): bật kiểu ô vuông, màu lòng ô
        public void SetTile(bool on, Color c)
        {
            tile = on;
            tint = c;
            if (on) badge = false;
        }

        public Image Bg => bg;
        public Image Icon => icon;
        public Image Dot => dot;
        public TextMeshProUGUI Label => label;

        // alert: chấm đỏ (dãy huy hiệu mới, trang trại cần chăm, cây bi đầy)
        public void Bind(string title, bool open, bool alert, Action onClick)
        {
            this.open = open;
            label.text = title;
            if (tile)
            {
                // chưa mở: lòng ô ngả xám, hình xám, chữ xám nhạt
                bg.color = open ? tint : Color.Lerp(tint, LockedGray, 0.75f);
                icon.color = open ? Color.white : new Color(0.62f, 0.6f, 0.6f, 1);
                label.color = open ? Color.white : BadgeLabelLocked;
            }
            else if (badge)
            {
                // khung giấy trong suốt nhưng vẫn nhận chạm; chưa mở thì huy hiệu ngả xám
                bg.color = Color.clear;
                icon.color = open ? Color.white : new Color(0.62f, 0.6f, 0.6f, 1);
                label.color = open ? BadgeLabel : BadgeLabelLocked;
            }
            else
            {
                bg.color = open ? Theme.CardFill : new Color(0.93f, 0.9f, 0.84f, 0.55f);
                icon.color = open ? Color.white : new Color(0.45f, 0.42f, 0.4f, 0.6f);
                label.color = open ? Theme.Text : Theme.Ink3;
            }
            dot.gameObject.SetActive(alert);
            click.OnClick = onClick;
        }

        // đè / nhả trên lòng ô: cả ô lún 0,9 rồi bật về (ô chưa mở: không lún, như nút SketchButton tắt)
        internal void Press(bool down)
        {
            if (down)
            {
                if (!open || click == null || click.OnClick == null) return;
                pressed = true;
                UiMotion.Of(this).Press(true);
                return;
            }
            if (!pressed) return;
            pressed = false;
            if (TryGetComponent<UiMotion>(out var m)) m.Press(false);
        }

        // chạm xong (ClickCatcher cùng vật gọi việc của ô): ô mở thì nảy + nét mực bung, chưa mở thì lắc
        internal void Tapped(PointerEventData e)
        {
            if (click == null || click.OnClick == null) return;
            var m = UiMotion.Of(this);
            if (!open)
            {
                m.Shake();
                return;
            }
            m.Punch();
            if (e != null) InkBurst.At(this, e);
        }
    }

    // Nhận đè / nhả / chạm trên lòng ô (cùng vật với ClickCatcher, để vật nhận đè cũng là vật nhận chạm: click không bị huỷ), chuyển cho
    // HubBuilding. Cột công trình nằm ở canvas thanh trên (LobbyDock), không nằm trên bản đồ kéo được.
    public sealed class HubBuildingPress : MonoBehaviour, IPointerDownHandler, IPointerUpHandler, IPointerExitHandler, IPointerClickHandler
    {
        [NonSerialized] public HubBuilding Owner;

        public void OnPointerDown(PointerEventData e)
        {
            if (Owner) Owner.Press(true);
        }

        public void OnPointerUp(PointerEventData e)
        {
            if (Owner) Owner.Press(false);
        }

        public void OnPointerExit(PointerEventData e)
        {
            if (Owner) Owner.Press(false);
        }

        public void OnPointerClick(PointerEventData e)
        {
            if (Owner) Owner.Tapped(e);
        }
    }
}
