// Bắt chạm trên mặt đất Nhà (ảnh nền, raycastTarget): đổi điểm chạm ra toạ độ bản đồ (px từ góc trên trái, y xuống) rồi báo HomeScene.
// - Chạm: OnTap.
// - Nhấn xuống trúng bóng ma (đang xây / dời): OnPress trả true thì ngón đó cầm bóng ma luôn, kéo là dời (OnGrabMove, OnGrabEnd).
// - Giữ yên HoldTime giây trên công trình (như Clash of Critters, Clash of Clans): OnHold trả true thì nhấc công trình lên, cùng ngón kéo đi.
// - Chế độ cọ (Brush trả true, chế độ Lát ô; người dùng 2026-11-30: "drag để xây hàng loạt"): một ngón (chuột trái) kéo là tô ngay,
//   không chờ giữ (OnBrushStart từ chỗ nhấn tới chỗ ngón, OnBrushMove, OnBrushEnd). Kéo bản đồ bằng hai ngón (chuột phải / giữa trên máy):
//   ngón thứ hai chạm giữa nét thì nét dừng (OnBrushCancel; nét còn non dưới BrushUndo giây thì trả lại các ô vừa tô, vì người chơi
//   định đặt hai ngón), ngón đầu nhập vào LandView để chụm / kéo cùng ngón kia.
// - Bắt đầu kéo / chụm bản đồ: OnPan (HomeScene tắt vòng nút của vật đang chọn, người dùng 2026-12-04: "khi drag thì tắt phần Ui vừa click").
// - Còn lại (kéo bản đồ, chụm hai ngón): chuyển nguyên sự kiện cho LandView ở lớp cha. Mặt đất bắt IDragHandler nên EventSystem gửi kéo
//   tới đây trước; không chuyển thì bản đồ hết kéo được.
using System;
using UnityEngine;
using UnityEngine.EventSystems;

namespace PokiClash
{
    public sealed class HomeTap : MonoBehaviour, IPointerClickHandler, IPointerDownHandler, IPointerUpHandler, IBeginDragHandler, IDragHandler, IEndDragHandler
    {
        public const float HoldTime = 0.45f;

        public Action<Vector2> OnTap;
        public Func<Vector2, bool> OnPress;
        public Func<Vector2, bool> OnHold;
        public Action<Vector2> OnGrabMove;
        public Action<Vector2> OnGrabEnd;
        public Action OnPan;
        public GameObject pass; // LandView

        public const float BrushUndo = 0.3f;
        public Func<bool> Brush;
        public Action<Vector2, Vector2> OnBrushStart; // (chỗ nhấn, chỗ ngón lúc vượt ngưỡng kéo)
        public Action<Vector2> OnBrushMove;
        public Action OnBrushEnd;
        public Action<bool> OnBrushCancel; // true: trả lại các ô của nét
        bool brush, stroke; // cú nhấn này là cọ (chờ kéo hoặc đang tô); đang tô
        float strokeT;

        PointerEventData down; // ngón đang nhấn (EventSystem cập nhật vị trí mỗi khung)
        // camera của cú nhấn, lưu lúc nhấn: ngoài hàm sự kiện down.pressEventCamera có thể là null (InputSystemUIInputModule dùng chung
        // một PointerEventData cho ba nút chuột; khung ngón rung, xử lý xong nút giữa thì trạng thái nhấn là của nút giữa), Update đổi
        // chỗ giữ ra ô sai, nhấc nhầm công trình
        Camera downCam;
        LandView view; // của pass, lấy lúc cần
        float downT;
        bool grab, grabDrag, held, noClick, panned;

        public bool Grabbing => grab;

        Vector2 Map(Vector2 screen, Camera cam)
        {
            var rt = (RectTransform)transform;
            RectTransformUtility.ScreenPointToLocalPointInRectangle(rt, screen, cam, out var local);
            var r = rt.rect;
            return new Vector2(local.x - r.xMin, r.yMax - local.y);
        }

        public void OnPointerDown(PointerEventData e)
        {
            if (down != null)
            {
                // ngón thứ hai: để LandView chụm; huỷ giữ-nhấc của ngón đầu (quét Nhà 2026-11-28: một ngón đặt trên công trình, ngón kia
                // kéo bản đồ thì sau 0,45 giây công trình bị nhấc, bản đồ khựng)
                if (!grab)
                {
                    held = true;
                    OnPan?.Invoke(); // hai ngón: chụm / kéo bản đồ
                }
                // chế độ cọ: hai ngón là kéo bản đồ, ngón đầu thôi tô (chưa kéo thì nhấc tay cũng không lát ô)
                if (stroke) Handover();
                else if (brush)
                {
                    brush = false;
                    noClick = true;
                }
                return;
            }
            // bản đồ đang trôi sau cú vuốt: chạm là dừng, không thì đất trượt dưới ngón và giữ nhấc nhầm công trình trôi tới
            if (pass)
            {
                if (!view) view = pass.GetComponent<LandView>();
                if (view) view.Halt();
            }
            down = e;
            downCam = e.pressEventCamera;
            downT = Time.unscaledTime;
            held = panned = grabDrag = false;
            noClick = false;
            stroke = false;
            brush = Brush != null && Brush() && e.button == PointerEventData.InputButton.Left;
            grab = !brush && OnPress != null && OnPress(Map(e.position, e.pressEventCamera));
            if (grab) noClick = true;
        }

        // ngón thứ hai chạm giữa nét: dừng nét, ngón đầu nhập vào LandView (chưa có trong danh sách ngón của nó vì kéo nãy giờ là tô)
        void Handover()
        {
            bool undo = Time.unscaledTime - strokeT < BrushUndo;
            stroke = brush = false;
            panned = true;
            OnBrushCancel?.Invoke(undo);
            if (pass && down != null) ExecuteEvents.Execute(pass, down, ExecuteEvents.beginDragHandler);
        }

        void Update()
        {
            if (down == null || grab || held || panned || brush) return; // cọ: giữ yên không nhấc gì, nhấc tay là lát một ô
            if (Time.unscaledTime - downT < HoldTime) return;
            held = true;
            if (OnHold != null && OnHold(Map(down.position, downCam)))
            {
                grab = true;
                noClick = true;
            }
        }

        public void OnPointerUp(PointerEventData e)
        {
            if (down == null || e.pointerId != down.pointerId) return;
            if (grab && !grabDrag)
            {
                grab = false;
                OnGrabEnd?.Invoke(Map(e.position, e.pressEventCamera));
            }
            if (!grabDrag && !stroke) down = null; // đang kéo bóng ma / tô thì OnEndDrag (đến sau) dọn
        }

        public void OnPointerClick(PointerEventData e)
        {
            // kéo bản đồ / chụm xong nhấc tay không phải chạm (quét Nhà 2026-11-28): InputSystemUIInputModule vẫn gửi click sau kéo khi vật
            // nhận nhấn cũng là vật nhận kéo (ở đây là mặt đất), click đến trước OnEndDrag nên e.dragging, panned còn đúng. Trước đây nhấc
            // tay trên công trình là mở vòng nút, ở chế độ lát là lát ô mất gỗ, ở chế độ xây là bóng ma nhảy theo
            if (noClick || e.dragging || panned)
            {
                noClick = false;
                return;
            }
            OnTap?.Invoke(Map(e.position, e.pressEventCamera));
        }

        bool Mine(PointerEventData e) => grab && down != null && e.pointerId == down.pointerId;

        public void OnBeginDrag(PointerEventData e)
        {
            if (Mine(e))
            {
                grabDrag = true;
                OnGrabMove?.Invoke(Map(e.position, e.pressEventCamera));
                return;
            }
            if (grab) return; // đang cầm công trình: ngón khác không kéo bản đồ
            if (brush && !stroke && down != null && e.pointerId == down.pointerId && e.button == PointerEventData.InputButton.Left)
            {
                // vượt ngưỡng kéo: tô từ chỗ nhấn (ô dưới chỗ nhấn không bị bỏ qua) tới chỗ ngón
                stroke = true;
                strokeT = Time.unscaledTime;
                noClick = true;
                OnBrushStart?.Invoke(Map(e.pressPosition, downCam), Map(e.position, e.pressEventCamera));
                return;
            }
            if (down != null && e.pointerId == down.pointerId) panned = true;
            OnPan?.Invoke();
            if (pass) ExecuteEvents.Execute(pass, e, ExecuteEvents.beginDragHandler);
        }

        public void OnDrag(PointerEventData e)
        {
            if (Mine(e))
            {
                OnGrabMove?.Invoke(Map(e.position, e.pressEventCamera));
                return;
            }
            if (grab) return;
            if (Stroking(e))
            {
                OnBrushMove?.Invoke(Map(e.position, e.pressEventCamera));
                return;
            }
            if (pass) ExecuteEvents.Execute(pass, e, ExecuteEvents.dragHandler);
        }

        bool Stroking(PointerEventData e) => stroke && down != null && e.pointerId == down.pointerId;

        public void OnEndDrag(PointerEventData e)
        {
            if (Mine(e) && grabDrag)
            {
                grab = grabDrag = false;
                down = null;
                OnGrabEnd?.Invoke(Map(e.position, e.pressEventCamera));
                return;
            }
            if (Stroking(e))
            {
                stroke = brush = false;
                down = null;
                OnBrushEnd?.Invoke();
                return;
            }
            if (pass) ExecuteEvents.Execute(pass, e, ExecuteEvents.endDragHandler);
            if (down != null && e.pointerId == down.pointerId) down = null;
        }

        void OnDisable()
        {
            if (stroke) OnBrushEnd?.Invoke(); // rời màn giữa nét: nét đã tô vẫn lưu
            down = null;
            grab = grabDrag = held = noClick = panned = brush = stroke = false;
        }
    }
}
