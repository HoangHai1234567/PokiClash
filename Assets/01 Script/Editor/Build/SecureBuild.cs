// Bảo mật số (Lớp 3) ở bước build: bản build chỉ mang số dạng mã hoá, AssetStudio / UnityPy không đọc được.
//  - BalanceConfig: strip cfg thô khi đã có enc giải mã được (enc sinh lúc "Nhập dữ liệu", là nguồn thật lúc chạy: Resolve()).
//  - HeroDb, CardDb, ZoneDb (2026-11-30, đục thử APK đọc trơn chỉ số: GD_Claude/39): chụp asset thành JSON (bộ ghi riêng; số thực
//    nào không ghi gọn ≤15 chữ số được thì kèm bảng vá đúng bit, vì JsonUtility ghi lẫn đọc chỉ đúng ~15 chữ số: 0.44999999999999996
//    của stages.json) → mã hoá vào blob (SecureDb, nhãn "gamedb") → xoá danh sách. Chỉ xoá khi blob giải ra bằng đúng đường lúc chạy KHỚP TỪNG TRƯỜNG với asset (so sâu, số thực so
//    bằng tuyệt đối); lệch thì giữ asset thô và báo lỗi. Không bao giờ ship dữ liệu hỏng.
// Sao lưu bằng TỆP: chép nguyên tệp .asset vào Library/PokiBuild/data_backup trước khi đụng, build xong chép trả + nhập lại (bản sao
// Object trong bộ nhớ bị Unity dọn giữa build — lần build 30/11 đầu tiên mất HeroDb/CardDb như vậy). Editor tắt ngang giữa build thì
// lần nạp code sau tự trả từ tệp sao lưu (nhật ký Library/PokiBuild/data_strip.txt); mất cả tệp sao lưu thì dựng lại từ JSON.
using System;
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Text;
using PokiClash.Core;
using PokiClash.Game;
using PokiClash.Security;
using UnityEditor;
using UnityEngine;
using Object = UnityEngine.Object;

namespace PokiClash.EditorTools
{
    [InitializeOnLoad]
    public static class SecureBuild
    {
        const string BalancePath = "Assets/02 Data/BalanceConfig.asset";
        static readonly string[] DbNames = { "HeroDb", "CardDb", "ZoneDb" };
        static string Root => Path.GetFullPath(Path.Combine(Application.dataPath, ".."));
        static string Journal => Path.Combine(Root, "Library/PokiBuild/data_strip.txt");
        static string BackupDir => Path.Combine(Root, "Library/PokiBuild/data_backup");

        public sealed class Token
        {
            public bool balance;
            public readonly List<string> dbs = new List<string>();
            public readonly List<string> backedUp = new List<string>(); // đường dẫn asset đã sao lưu (để trả)

            // một dòng cho log cuối build
            public string Summary => $"balance {(balance ? "mã hoá" : "THÔ")}, dữ liệu {dbs.Count}/{DbNames.Length} mã hoá" +
                                     (dbs.Count < DbNames.Length ? $" (thô: {string.Join(", ", DbNames.Except(dbs))})" : "");
        }

        // Strip cả số balance lẫn ba asset dữ liệu. Trả token để Restore (gọi trong finally của build).
        public static Token Strip()
        {
            var tok = new Token();
            RestoreFromJournal(); // dọn sót từ lần trước (nếu có)
            Directory.CreateDirectory(BackupDir);
            var paths = new[] { BalancePath }.Concat(DbNames.Select(n => $"{DataImporter.DataDir}/{n}.asset")).ToList();
            foreach (var p in paths)
            {
                var a = AssetDatabase.LoadMainAssetAtPath(p);
                if (!a) continue;
                AssetDatabase.SaveAssetIfDirty(a); // tệp trên đĩa = bản đang dùng, rồi mới chép
                File.Copy(Path.Combine(Root, p), BackupFile(p), true);
                tok.backedUp.Add(p);
            }
            File.WriteAllLines(Journal, tok.backedUp); // ghi trước khi đụng asset
            StripBalance(tok);
            StripDbs(tok);
            AssetDatabase.SaveAssets();
            return tok;
        }

        static string BackupFile(string assetPath) => Path.Combine(BackupDir, Path.GetFileName(assetPath));

        static void StripBalance(Token tok)
        {
            var bal = AssetDatabase.LoadAssetAtPath<BalanceConfigAsset>(BalancePath);
            if (!bal)
            {
                Debug.LogWarning($"[Bảo mật] Không thấy {BalancePath}, bỏ qua strip số.");
                return;
            }
            if (bal.enc == null || bal.enc.Length == 0)
            {
                Debug.LogWarning("[Bảo mật] BalanceConfig chưa có enc (chạy 'PokiClash/Nhập dữ liệu' trước). Bản build vẫn mang số thô — số CHƯA được giấu.");
                return;
            }
            if (PokiCrypt.DecryptString(bal.enc, "balance") == null)
            {
                Debug.LogError("[Bảo mật] enc của BalanceConfig giải mã lỗi — KHÔNG strip cfg (giữ số thô để game chạy đúng). Hãy 'Nhập dữ liệu' lại.");
                return;
            }
            // bản ship: cfg trắng (số 0, chuỗi rỗng, danh sách rỗng, cả lớp con), số thật nằm trong enc. new BalanceConfig() không đủ:
            // giá trị mặc định trong code (danh sách rương chest_gold...) vẫn vào bản build (đục thử 30/11)
            try { bal.cfg = (BalanceConfig)Blank(typeof(BalanceConfig), 0); }
            catch (Exception e)
            {
                Debug.LogWarning("[Bảo mật] Không dựng được BalanceConfig trắng (" + e.Message + "), dùng bản mặc định của code.");
                bal.cfg = new BalanceConfig();
            }
            EditorUtility.SetDirty(bal);
            tok.balance = true;
        }

        // bản trắng của một lớp dữ liệu theo luật serialize của Unity: lớp con cũng phải trắng (Unity ghi lớp con null thành bản mặc định)
        static object Blank(Type t, int depth)
        {
            object o = Activator.CreateInstance(t);
            if (depth > 16) return o;
            foreach (var f in PreciseJson.Fields(t))
            {
                var ft = f.FieldType;
                object v = ft == typeof(string) ? "" : ft.IsArray ? Array.CreateInstance(ft.GetElementType(), 0)
                    : ft.IsPrimitive || ft.IsEnum ? Activator.CreateInstance(ft)
                    : typeof(IList).IsAssignableFrom(ft) ? Activator.CreateInstance(ft)
                    : typeof(Object).IsAssignableFrom(ft) ? null
                    : Blank(ft, depth + 1);
                f.SetValue(o, v);
            }
            return o;
        }

        static void StripDbs(Token tok)
        {
            var done = new List<string>();
            foreach (var name in DbNames)
            {
                string path = $"{DataImporter.DataDir}/{name}.asset";
                var so = AssetDatabase.LoadAssetAtPath<ScriptableObject>(path);
                if (!(so is ISealedDb sealedDb))
                {
                    Debug.LogWarning($"[Bảo mật] Không thấy {path} (hoặc không phải ISealedDb), bỏ qua.");
                    continue;
                }
                if (!tok.backedUp.Contains(path))
                {
                    Debug.LogError($"[Bảo mật] {name}: chưa sao lưu được tệp — KHÔNG strip.");
                    continue;
                }
                string json;
                var fixes = new List<(string path, double value)>();
                try { json = PreciseJson.Write(so, fixes); }
                catch (Exception e)
                {
                    Debug.LogError($"[Bảo mật] {name}: không chụp được JSON ({e.Message}) — KHÔNG strip, bản build mang số thô của {name}.");
                    continue;
                }
                string plain = fixes.Count == 0 ? json : json + SecureDb.FixMark + string.Join("\n",
                    fixes.Select(x => x.path + "\t" + BitConverter.DoubleToInt64Bits(x.value).ToString("x16", CultureInfo.InvariantCulture)));
                byte[] blob = PokiCrypt.EncryptString(plain, SecureDb.Label, SecureDb.Context(so));

                // kiểm: giải blob vào một bản mới bằng đúng đường lúc chạy (SecureDb.Open) rồi so sâu với asset thô
                var probe = (ScriptableObject)ScriptableObject.CreateInstance(so.GetType());
                ((ISealedDb)probe).Sealed = blob;
                string diff;
                try
                {
                    OpenAny(probe);
                    diff = ((ISealedDb)probe).Sealed != null ? "blob chưa nhả" : Diff(so, probe, name);
                }
                catch (Exception e) { diff = "giải lỗi: " + e.Message; }
                Object.DestroyImmediate(probe);
                if (diff != null)
                {
                    Debug.LogError($"[Bảo mật] {name}: blob giải ra lệch asset ({diff}) — KHÔNG strip, bản build mang số thô của {name}.");
                    continue;
                }

                var blank = ScriptableObject.CreateInstance(so.GetType());
                JsonUtility.FromJsonOverwrite(JsonUtility.ToJson(blank), so); // xoá mọi danh sách về mặc định (giữ tên asset)
                Object.DestroyImmediate(blank);
                ((ISealedDb)so).Sealed = blob;
                EditorUtility.SetDirty(so);
                tok.dbs.Add(name);
                done.Add($"{name} {json.Length / 1024} KB" + (fixes.Count > 0 ? $" ({fixes.Count} số thực vá đúng bit)" : ""));
            }
            if (done.Count > 0) Debug.Log("[Bảo mật] Đã mã hoá dữ liệu: " + string.Join(", ", done) + " (bản build chỉ còn blob).");
        }

        static void OpenAny(ScriptableObject so)
        {
            switch (so)
            {
                case HeroDb h: SecureDb.Open(h); break;
                case CardDb c: SecureDb.Open(c); break;
                case ZoneDb z: SecureDb.Open(z); break;
                default: throw new ArgumentException("Chưa biết mở " + so.GetType().Name);
            }
        }

        public static void Restore(Token tok)
        {
            if (tok == null) return;
            RestoreFromJournal();
        }

        // Chép trả các tệp đã sao lưu (theo nhật ký) rồi nhập lại; chỉ xoá nhật ký khi trả đủ.
        static void RestoreFromJournal()
        {
            if (!File.Exists(Journal)) return;
            var bad = new List<string>();
            foreach (var p in File.ReadAllLines(Journal).Where(l => l.Length > 0))
            {
                string bak = BackupFile(p), dst = Path.Combine(Root, p);
                try
                {
                    if (!File.Exists(bak)) { bad.Add(p + " (mất tệp sao lưu)"); continue; }
                    File.Copy(bak, dst, true);
                    AssetDatabase.ImportAsset(p, ImportAssetOptions.ForceUpdate | ImportAssetOptions.ForceSynchronousImport);
                    if (!File.ReadAllBytes(dst).SequenceEqual(File.ReadAllBytes(bak))) { bad.Add(p + " (chép trả lệch)"); continue; }
                    File.Delete(bak);
                }
                catch (Exception e) { bad.Add(p + " (" + e.Message + ")"); }
            }
            if (bad.Count == 0) { File.Delete(Journal); return; }
            Debug.LogError("[Bảo mật] Chưa trả được: " + string.Join(", ", bad) + ". Dựng lại từ JSON ('Nhập dữ liệu').");
            if (DataImporter.Run(false)) File.Delete(Journal);
        }

        // Editor tắt ngang giữa build (asset còn bị strip trên đĩa): trả từ tệp sao lưu.
        static SecureBuild() => EditorApplication.delayCall += () =>
        {
            if (BuildPipeline.isBuildingPlayer || !File.Exists(Journal)) return;
            Debug.LogWarning("[Bảo mật] Lần build trước tắt ngang khi số đang bị strip: trả HeroDb/CardDb/ZoneDb/BalanceConfig từ tệp sao lưu.");
            RestoreFromJournal();
        };

        // ---------- so sâu hai đồ thị dữ liệu theo luật serialize của Unity ----------

        public static string Diff(object a, object b, string path, int depth = 0)
        {
            if (depth > 32) return path + ": quá sâu";
            if (a == null || b == null)
            {
                // Unity ghi null thành rỗng: chuỗi rỗng / danh sách rỗng coi như null
                if (IsEmpty(a) && IsEmpty(b)) return null;
                return $"{path}: một bên null";
            }
            var t = a.GetType();
            if (t != b.GetType()) return $"{path}: khác kiểu {t.Name}/{b.GetType().Name}";
            if (t == typeof(double))
                return BitConverter.DoubleToInt64Bits((double)a) == BitConverter.DoubleToInt64Bits((double)b) ? null
                    : $"{path}: {((double)a).ToString("G17", CultureInfo.InvariantCulture)} ≠ {((double)b).ToString("G17", CultureInfo.InvariantCulture)}";
            if (t == typeof(float))
                return BitConverter.SingleToInt32Bits((float)a) == BitConverter.SingleToInt32Bits((float)b) ? null
                    : $"{path}: {((float)a).ToString("G9", CultureInfo.InvariantCulture)} ≠ {((float)b).ToString("G9", CultureInfo.InvariantCulture)}";
            if (t.IsPrimitive || t.IsEnum || t == typeof(string) || t == typeof(decimal))
                return Equals(a, b) ? null : $"{path}: {a} ≠ {b}";
            if (a is IList la)
            {
                var lb = (IList)b;
                if (la.Count != lb.Count) return $"{path}: {la.Count} ≠ {lb.Count} phần tử";
                for (int i = 0; i < la.Count; i++)
                {
                    var d = Diff(la[i], lb[i], $"{path}[{i}]", depth + 1);
                    if (d != null) return d;
                }
                return null;
            }
            if (typeof(Object).IsAssignableFrom(t) && depth > 0)
                return a == b ? null : $"{path}: tham chiếu Object khác";
            foreach (var f in PreciseJson.Fields(t))
            {
                if (typeof(ISealedDb).IsAssignableFrom(t) && f.Name == "enc") continue; // chính blob
                var d = Diff(f.GetValue(a), f.GetValue(b), path + "." + f.Name, depth + 1);
                if (d != null) return d;
            }
            return null;
        }

        static bool IsEmpty(object o) => o == null || (o is string s && s.Length == 0) || (o is IList l && l.Count == 0);
    }

    // Ghi JSON theo đúng luật serialize của Unity (trường public / [SerializeField], bỏ [NonSerialized], readonly, kiểu Unity không
    // giữ), để JsonUtility.FromJsonOverwrite đọc lại. Số thực: ghi gọn ≤15 chữ số nếu vẫn đúng bit (trình đọc của JsonUtility đúng ở
    // mức đó); không thì ghi G17 và thêm vào bảng vá (đường dẫn trường, giá trị) để SecureDb.Open đè đúng bit. float ghi G9.
    // Bỏ trường "enc" của ISealedDb (chính blob). Gặp kiểu chưa hỗ trợ (tham chiếu Object...) thì ném lỗi: không strip.
    public static class PreciseJson
    {
        static readonly CultureInfo Inv = CultureInfo.InvariantCulture;

        public static string Write(ScriptableObject so, List<(string path, double value)> fixes)
        {
            var sb = new StringBuilder(1 << 16);
            WriteObject(sb, so, so.GetType(), 0, null, fixes);
            return sb.ToString();
        }

        public static IEnumerable<FieldInfo> Fields(Type t)
        {
            var chain = new List<Type>();
            for (var ct = t; ct != null && ct != typeof(object) && ct != typeof(ValueType) && ct != typeof(ScriptableObject)
                             && ct != typeof(MonoBehaviour) && ct != typeof(Object); ct = ct.BaseType)
                chain.Insert(0, ct);
            foreach (var ct in chain)
                foreach (var f in ct.GetFields(BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.DeclaredOnly))
                {
                    if (f.IsNotSerialized || f.IsInitOnly || f.IsLiteral) continue;
                    if (!f.IsPublic && f.GetCustomAttribute<SerializeField>() == null) continue;
                    if (!Kept(f.FieldType)) continue;
                    yield return f;
                }
        }

        // kiểu Unity serialize (phần dữ liệu cần: số, chuỗi, enum, mảng/List một tầng, lớp/struct [Serializable])
        static bool Kept(Type t)
        {
            if (t.IsPrimitive || t.IsEnum || t == typeof(string)) return t != typeof(IntPtr) && t != typeof(UIntPtr);
            if (t.IsArray) return t.GetArrayRank() == 1 && Elem(t) is Type e && !IsList(e) && Kept(e);
            if (IsList(t)) return Elem(t) is Type e2 && !IsList(e2) && Kept(e2);
            if (typeof(Object).IsAssignableFrom(t)) return true; // tham chiếu: Write ném lỗi nếu gặp
            return !t.IsAbstract && !t.IsGenericType && t.IsSerializable && (t.IsValueType || t.IsClass);
        }

        static bool IsList(Type t) => t.IsArray || (t.IsGenericType && t.GetGenericTypeDefinition() == typeof(List<>));
        static Type Elem(Type t) => t.IsArray ? t.GetElementType() : t.GetGenericArguments()[0];

        static void WriteObject(StringBuilder sb, object o, Type t, int depth, string path, List<(string, double)> fixes)
        {
            if (depth > 16) throw new InvalidOperationException("quá sâu ở " + t.Name);
            if (o == null) o = Activator.CreateInstance(t); // Unity giữ lớp con null thành bản mặc định
            sb.Append('{');
            bool first = true;
            foreach (var f in Fields(t))
            {
                if (typeof(ISealedDb).IsAssignableFrom(t) && f.Name == "enc") continue;
                if (!first) sb.Append(',');
                first = false;
                WriteString(sb, f.Name);
                sb.Append(':');
                WriteValue(sb, f.GetValue(o), f.FieldType, depth + 1, path == null ? f.Name : path + "." + f.Name, fixes);
            }
            sb.Append('}');
        }

        static void WriteValue(StringBuilder sb, object v, Type t, int depth, string path, List<(string, double)> fixes)
        {
            if (t == typeof(string)) { WriteString(sb, (string)v ?? ""); return; }
            if (t == typeof(bool)) { sb.Append((bool)v ? "true" : "false"); return; }
            if (t.IsEnum) { sb.Append(Convert.ToInt64(v, Inv).ToString(Inv)); return; }
            if (t == typeof(double))
            {
                double d = (double)v;
                string s15 = Num(d, "G15");
                if (BitConverter.DoubleToInt64Bits(double.Parse(s15, Inv)) == BitConverter.DoubleToInt64Bits(d)) sb.Append(s15);
                else { sb.Append(Num(d, "G17")); fixes.Add((path, d)); }
                return;
            }
            if (t == typeof(float)) { sb.Append(Num((float)v, "G9")); return; }
            if (t == typeof(char)) { sb.Append(((int)(char)v).ToString(Inv)); return; }
            if (t.IsPrimitive) { sb.Append(Convert.ToString(v, Inv)); return; }
            if (typeof(Object).IsAssignableFrom(t))
            {
                if (v as Object) throw new NotSupportedException("có tham chiếu Object (" + t.Name + ")");
                sb.Append("{\"instanceID\":0}");
                return;
            }
            if (IsList(t))
            {
                var e = Elem(t);
                sb.Append('[');
                if (v is IList l)
                    for (int i = 0; i < l.Count; i++)
                    {
                        if (i > 0) sb.Append(',');
                        WriteValue(sb, l[i], e, depth + 1, path + "[" + i.ToString(Inv) + "]", fixes);
                    }
                sb.Append(']');
                return;
            }
            WriteObject(sb, v, t, depth, path, fixes);
        }

        static string Num(double d, string fmt)
        {
            if (double.IsNaN(d) || double.IsInfinity(d)) throw new NotSupportedException("số NaN/vô cực");
            return d.ToString(fmt, Inv);
        }

        static void WriteString(StringBuilder sb, string s)
        {
            sb.Append('"');
            foreach (char c in s)
            {
                switch (c)
                {
                    case '"': sb.Append("\\\""); break;
                    case '\\': sb.Append("\\\\"); break;
                    case '\n': sb.Append("\\n"); break;
                    case '\r': sb.Append("\\r"); break;
                    case '\t': sb.Append("\\t"); break;
                    default:
                        if (c < 0x20) sb.Append("\\u").Append(((int)c).ToString("x4"));
                        else sb.Append(c);
                        break;
                }
            }
            sb.Append('"');
        }
    }
}
