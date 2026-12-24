using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using Mono.Cecil;

class CheckAbi157
{
    static int Main(string[] args)
    {
        string gameRoot = @"E:\SteamLibrary\steamapps\common\Mount & Blade II Bannerlord";
        var searchDirs = new List<string>
        {
            Path.Combine(gameRoot, @"bin\Win64_Shipping_Client"),
            Path.Combine(gameRoot, @"Modules\Native\bin\Win64_Shipping_Client"),
            Path.Combine(gameRoot, @"Modules\SandBox\bin\Win64_Shipping_Client"),
            Path.Combine(gameRoot, @"Modules\SandBoxCore\bin\Win64_Shipping_Client"),
            Path.Combine(gameRoot, @"Modules\StoryMode\bin\Win64_Shipping_Client"),
            Path.Combine(gameRoot, @"Modules\CustomBattle\bin\Win64_Shipping_Client"),
            Path.Combine(gameRoot, @"Modules\Bannerlord.Harmony\bin\Win64_Shipping_Client"),
            Path.Combine(gameRoot, @"Modules\zCaptivityEvents\bin\Win64_Shipping_Client"),
            @"E:\SteamLibrary\steamapps\workshop\content\261550\2859232415\bin\Win64_Shipping_Client",
            @"E:\SteamLibrary\steamapps\workshop\content\261550\2859222409\bin\Win64_Shipping_Client",
            @"E:\SteamLibrary\steamapps\workshop\content\261550\2859238197\bin\Win64_Shipping_Client",
        };

        var resolver = new DefaultAssemblyResolver();
        foreach (var d in searchDirs.Where(Directory.Exists))
            resolver.AddSearchDirectory(d);

        var targets = new[]
        {
            @"Modules\zCaptivityEvents\bin\Win64_Shipping_Client\CaptivityEvents.dll",
            @"Modules\zCENaoxiaoqi\bin\Win64_Shipping_Client\YunyuLoadingRandom.dll",
            @"Modules\zCENaoxiaoqi\bin\Win64_Shipping_Client\YunyuDiag.dll",
            @"Modules\HFor1.2\bin\Win64_Shipping_Client\Hom.dll",
            @"Modules\HFor1.2\bin\Win64_Shipping_Client\HighHeels.dll",
            @"Modules\HFor1.2\bin\Win64_Shipping_Client\MixAndMatchWeaponPack.dll",
            @"Modules\Hom_Beatrice\bin\Win64_Shipping_Client\Hom_WE.dll",
            @"Modules\Hom_Beatrice\bin\Win64_Shipping_Client\Hom.dll",
            @"Modules\ModderLords.Compat\bin\Win64_Shipping_Client\ModderLords.CompatSync.dll",
            @"E:\SteamLibrary\steamapps\workshop\content\261550\2859232415\bin\Win64_Shipping_Client\Bannerlord.ButterLib.dll",
            @"E:\SteamLibrary\steamapps\workshop\content\261550\2859222409\bin\Win64_Shipping_Client\Bannerlord.UIExtenderEx.dll",
            @"E:\SteamLibrary\steamapps\workshop\content\261550\2859238197\bin\Win64_Shipping_Client\MCMv5.dll",
        };

        var rparams = new ReaderParameters { AssemblyResolver = resolver, ReadingMode = ReadingMode.Deferred };
        foreach (var rel in targets)
        {
            string full = Path.IsPathRooted(rel) ? rel : Path.Combine(gameRoot, rel);
            if (!File.Exists(full))
            {
                Console.WriteLine("SKIP (missing): " + rel);
                continue;
            }
            string dir = Path.GetDirectoryName(full);
            resolver.AddSearchDirectory(dir);
            try
            {
                using (var asm = AssemblyDefinition.ReadAssembly(full, rparams))
                {
                    var mod = asm.MainModule;
                    var missingTypes = new HashSet<string>();
                    var missingMembers = new HashSet<string>();
                    var unresolvedAsms = new HashSet<string>();

                    foreach (var tr in mod.GetTypeReferences())
                    {
                        var scopeName = tr.Scope != null ? tr.Scope.Name : "";
                        if (!scopeName.StartsWith("TaleWorlds.") && !scopeName.StartsWith("SandBox") && !scopeName.StartsWith("StoryMode"))
                            continue;
                        try
                        {
                            var td = tr.Resolve();
                            if (td == null)
                                missingTypes.Add(scopeName + " :: " + tr.FullName);
                        }
                        catch (AssemblyResolutionException)
                        {
                            unresolvedAsms.Add(scopeName);
                        }
                        catch (Exception ex)
                        {
                            missingTypes.Add(scopeName + " :: " + tr.FullName + " (" + ex.GetType().Name + ")");
                        }
                    }

                    foreach (var mr in mod.GetMemberReferences())
                    {
                        var dt = mr.DeclaringType;
                        var scopeName = (dt != null && dt.Scope != null) ? dt.Scope.Name : "";
                        if (!scopeName.StartsWith("TaleWorlds.") && !scopeName.StartsWith("SandBox") && !scopeName.StartsWith("StoryMode"))
                            continue;
                        try
                        {
                            var td = dt.Resolve();
                            if (td == null) continue;
                            if (mr is MethodReference)
                            {
                                if (((MethodReference)mr).Resolve() == null)
                                    missingMembers.Add("METHOD " + dt.FullName + "::" + mr.Name + " (" + mr.FullName + ")");
                            }
                            else if (mr is FieldReference)
                            {
                                if (((FieldReference)mr).Resolve() == null)
                                    missingMembers.Add("FIELD " + dt.FullName + "::" + mr.Name);
                            }
                        }
                        catch (AssemblyResolutionException)
                        {
                            unresolvedAsms.Add(scopeName);
                        }
                        catch
                        {
                        }
                    }

                    Console.WriteLine("=== " + rel + " ===");
                    Console.WriteLine("  UnresolvedAsm=" + unresolvedAsms.Count + " MissingTypes=" + missingTypes.Count + " MissingMembers=" + missingMembers.Count);
                    foreach (var a in unresolvedAsms.OrderBy(x => x).Take(5))
                        Console.WriteLine("  [ASM] " + a);
                    foreach (var t in missingTypes.OrderBy(x => x).Take(20))
                        Console.WriteLine("  [TYPE] " + t);
                    foreach (var m in missingMembers.OrderBy(x => x).Take(30))
                        Console.WriteLine("  [MEMBER] " + m);
                }
            }
            catch (Exception ex)
            {
                Console.WriteLine("ERROR reading " + rel + ": " + ex.Message);
            }
        }
        return 0;
    }
}
