// 45 tướng và 6 lính của ải, dựng từ Assets/02 Data/Json/heroes.json bằng menu "PokiClash/Nhập dữ liệu". Không sửa tay.
using System.Collections.Generic;
using PokiClash.Core;
using UnityEngine;

namespace PokiClash.Game
{
    [CreateAssetMenu(menuName = "PokiClash/HeroDb", fileName = "HeroDb")]
    public sealed class HeroDb : ScriptableObject, ISealedDb
    {
        public List<HeroDef> heroes = new List<HeroDef>();
        public List<HeroDef> minions = new List<HeroDef>(); // lính: chỉ làm địch trong ải, không thu phục
        public List<string> starters = new List<string>();
        public string legendMilestoneHero;

        // bản build: số ở trên nằm trong blob mã hoá này, danh sách để rỗng (SecureDb, GD_Claude/30 Lớp 3); Editor để trống
        [SerializeField, HideInInspector] byte[] enc;
        public byte[] Sealed { get => enc; set => enc = value; }
    }
}
