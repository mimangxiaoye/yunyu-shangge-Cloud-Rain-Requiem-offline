using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using Mono.Cecil;

class CheckHarmony158b {
    static Dictionary<string, AssemblyDefinition> _asms = new Dictionary<string, AssemblyDefinition>(StringComparer.OrdinalIgnoreCase);

    static void LoadDir(string dir) {
        if (!Directory.Exists(dir)) return;
        foreach (var f in Directory.GetFiles(dir, "*.dll")) {
            var name = Path.GetFileNameWithoutExtension(f);
            if (_asms.ContainsKey(name)) continue;
            try {
                var r = new DefaultAssemblyResolver();
                r.AddSearchDirectory(dir);
                var ad = AssemblyDefinition.ReadAssembly(f, new ReaderParameters { AssemblyResolver = r, ReadSymbols = false });
                _asms[name] = ad;
            } catch { }
        }
    }

    static TypeDefinition FindType(string fullName) {
        foreach (var ad in _asms.Values) {
            var t = ad.MainModule.GetType(fullName);
            if (t != null) return t;
        }
        return null;
    }

    static string GetTypeArg(IEnumerable<CustomAttribute> attrs) {
        foreach (var ca in attrs) {
            if (!ca.AttributeType.FullName.Contains("HarmonyPatch")) continue;
            if (ca.ConstructorArguments.Count >= 1 && ca.ConstructorArguments[0].Value is TypeReference)
                return ((TypeReference)ca.ConstructorArguments[0].Value).FullName;
        }
        return null;
    }

    static void Main() {
        var game = @"E:\SteamLibrary\steamapps\common\Mount & Blade II Bannerlord";
        LoadDir(Path.Combine(game, @"bin\Win64_Shipping_Client"));
        LoadDir(Path.Combine(game, @"Modules\Native\bin\Win64_Shipping_Client"));
        LoadDir(Path.Combine(game, @"Modules\SandBox\bin\Win64_Shipping_Client"));
        LoadDir(Path.Combine(game, @"Modules\StoryMode\bin\Win64_Shipping_Client"));
        LoadDir(Path.Combine(game, @"Modules\CustomBattle\bin\Win64_Shipping_Client"));

        var cePath = Path.Combine(game, @"Modules\zCaptivityEvents\bin\Win64_Shipping_Client\CaptivityEvents.dll");
        var r = new DefaultAssemblyResolver();
        r.AddSearchDirectory(Path.GetDirectoryName(cePath));
        r.AddSearchDirectory(Path.Combine(game, @"bin\Win64_Shipping_Client"));
        var ce = AssemblyDefinition.ReadAssembly(cePath, new ReaderParameters { AssemblyResolver = r });

        int ok = 0, miss = 0;
        foreach (var td in ce.MainModule.Types) {
            string classType = GetTypeArg(td.CustomAttributes);
            foreach (var ca in td.CustomAttributes) {
                if (!ca.AttributeType.FullName.Contains("HarmonyPatch")) continue;
                var args = ca.ConstructorArguments;
                if (args.Count >= 2 && args[1].Value is string && classType != null) {
                    var mn = (string)args[1].Value;
                    var t = FindType(classType);
                    if (t == null || (!t.Methods.Any(m => m.Name == mn) && !t.Properties.Any(p => p.Name == mn))) {
                        Console.WriteLine("[CLASS MISS] " + td.FullName + " -> " + classType + "::" + mn);
                        miss++;
                    } else ok++;
                }
            }
            foreach (var m in td.Methods) {
                foreach (var ca in m.CustomAttributes) {
                    if (!ca.AttributeType.FullName.Contains("HarmonyPatch")) continue;
                    var args = ca.ConstructorArguments;
                    string tn = classType, mn = null;
                    if (args.Count >= 1 && args[0].Value is TypeReference) tn = ((TypeReference)args[0].Value).FullName;
                    else if (args.Count >= 1 && args[0].Value is string) {
                        var s = (string)args[0].Value;
                        if (args.Count == 1) mn = s;
                        else tn = s;
                    }
                    if (args.Count >= 2 && args[1].Value is string) mn = (string)args[1].Value;
                    if (tn == null || mn == null) continue;
                    var t = FindType(tn);
                    if (t == null) { Console.WriteLine("[METHOD MISS TYPE] " + td.FullName + "::" + m.Name + " -> " + tn + "::" + mn); miss++; }
                    else if (!t.Methods.Any(x => x.Name == mn) && !t.Properties.Any(p => p.Name == mn || "get_" + p.Name == mn || "set_" + p.Name == mn)) {
                        Console.WriteLine("[METHOD MISS] " + td.FullName + "::" + m.Name + " -> " + tn + "::" + mn);
                        miss++;
                    } else ok++;
                }
            }
        }
        Console.WriteLine("Result: OK=" + ok + ", MISS=" + miss);

        Console.WriteLine("=== IncidentsCampaignBehaviour methods in v1.5.8 ===");
        var icb = FindType("TaleWorlds.CampaignSystem.CampaignBehaviors.IncidentsCampaignBehaviour");
        if (icb != null) {
            foreach (var m in icb.Methods) Console.WriteLine("  " + m.FullName);
        }
    }
}
