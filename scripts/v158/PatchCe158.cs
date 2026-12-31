using System;
using System.IO;
using System.Linq;
using Mono.Cecil;
using Mono.Cecil.Cil;

class PatchCe158 {
    static TypeReference ReplaceType(TypeReference tr, TypeReference oldType, TypeReference newType) {
        if (tr == null) return null;
        if (tr.FullName == oldType.FullName) return newType;
        var git = tr as GenericInstanceType;
        if (git != null) {
            bool changed = false;
            var newGit = new GenericInstanceType(ReplaceType(git.ElementType, oldType, newType));
            foreach (var arg in git.GenericArguments) {
                var r = ReplaceType(arg, oldType, newType);
                if (r.FullName != arg.FullName) changed = true;
                newGit.GenericArguments.Add(r);
            }
            return changed ? newGit : tr;
        }
        return tr;
    }

    static MethodReference ReplaceMethod(ModuleDefinition mod, MethodReference mr, TypeReference oldType, TypeReference newType) {
        if (mr == null) return null;
        var decl = mr.DeclaringType;
        var newDecl = ReplaceType(decl, oldType, newType);
        bool changed = (newDecl.FullName != decl.FullName);

        var gim = mr as GenericInstanceMethod;
        if (gim != null) {
            var newElem = ReplaceMethod(mod, gim.ElementMethod, oldType, newType);
            var newGim = new GenericInstanceMethod(newElem);
            bool gChanged = (newElem != gim.ElementMethod);
            foreach (var ga in gim.GenericArguments) {
                var rga = ReplaceType(ga, oldType, newType);
                if (rga.FullName != ga.FullName) gChanged = true;
                newGim.GenericArguments.Add(rga);
            }
            return gChanged ? newGim : mr;
        }

        if (!changed) {
            var newRet = ReplaceType(mr.ReturnType, oldType, newType);
            if (newRet.FullName != mr.ReturnType.FullName) changed = true;
            foreach (var p in mr.Parameters) {
                if (ReplaceType(p.ParameterType, oldType, newType).FullName != p.ParameterType.FullName) changed = true;
            }
        }
        if (!changed) return mr;

        var nmr = new MethodReference(mr.Name, ReplaceType(mr.ReturnType, oldType, newType), newDecl) {
            HasThis = mr.HasThis,
            ExplicitThis = mr.ExplicitThis,
            CallingConvention = mr.CallingConvention
        };
        foreach (var gp in mr.GenericParameters) {
            nmr.GenericParameters.Add(new GenericParameter(gp.Name, nmr));
        }
        foreach (var p in mr.Parameters) {
            nmr.Parameters.Add(new ParameterDefinition(p.Name, p.Attributes, ReplaceType(p.ParameterType, oldType, newType)));
        }
        return nmr;
    }

    static FieldReference ReplaceField(FieldReference fr, TypeReference oldType, TypeReference newType) {
        if (fr == null) return null;
        var newDecl = ReplaceType(fr.DeclaringType, oldType, newType);
        var newFt = ReplaceType(fr.FieldType, oldType, newType);
        if (newDecl.FullName == fr.DeclaringType.FullName && newFt.FullName == fr.FieldType.FullName) return fr;
        return new FieldReference(fr.Name, newFt, newDecl);
    }

    static void Main() {
        var game = @"E:\SteamLibrary\steamapps\common\Mount & Blade II Bannerlord";
        var srcPath = Path.Combine(game, @"_backup_before_v158_20261231\CaptivityEvents_v157.dll");
        var dstPath = Path.Combine(game, @"Modules\zCaptivityEvents\bin\Win64_Shipping_Client\CaptivityEvents.dll");

        var resolver = new DefaultAssemblyResolver();
        resolver.AddSearchDirectory(Path.GetDirectoryName(dstPath));
        resolver.AddSearchDirectory(Path.Combine(game, @"bin\Win64_Shipping_Client"));
        resolver.AddSearchDirectory(Path.Combine(game, @"Modules\Bannerlord.Harmony\bin\Win64_Shipping_Client"));

        var cs = AssemblyDefinition.ReadAssembly(Path.Combine(game, @"bin\Win64_Shipping_Client\TaleWorlds.CampaignSystem.dll"));
        var oldTypeDef = cs.MainModule.GetType("TaleWorlds.CampaignSystem.CampaignBehaviors.IncidentsCampaignBehaviour");
        var newTypeDef = cs.MainModule.GetType("TaleWorlds.CampaignSystem.Incidents.IncidentManager");
        if (oldTypeDef == null || newTypeDef == null) throw new Exception("Missing TaleWorlds types");

        using (var ad = AssemblyDefinition.ReadAssembly(srcPath, new ReaderParameters { AssemblyResolver = resolver })) {
            var mod = ad.MainModule;
            var oldRef = mod.ImportReference(oldTypeDef);
            var newRef = mod.ImportReference(newTypeDef);

            var patchType = mod.GetType("CaptivityEvents.Patches.CEIncidentsCampaignBehaviourPatch");
            if (patchType == null) throw new Exception("Missing CEIncidentsCampaignBehaviourPatch");

            // 1. Update [HarmonyPatch(typeof(IncidentsCampaignBehaviour), "OnIncidentResolved")] -> (typeof(IncidentManager), "IncidentResolved")
            int attrUpdated = 0;
            foreach (var ca in patchType.CustomAttributes) {
                if (ca.AttributeType.FullName.Contains("HarmonyPatch") && ca.ConstructorArguments.Count == 2) {
                    var arg0 = ca.ConstructorArguments[0];
                    var arg1 = ca.ConstructorArguments[1];
                    if (arg0.Value is TypeReference && ((TypeReference)arg0.Value).FullName == oldRef.FullName &&
                        arg1.Value is string && (string)arg1.Value == "OnIncidentResolved") {
                        ca.ConstructorArguments[0] = new CustomAttributeArgument(arg0.Type, newRef);
                        ca.ConstructorArguments[1] = new CustomAttributeArgument(arg1.Type, "IncidentResolved");
                        attrUpdated++;
                    }
                }
            }
            if (attrUpdated != 1) throw new Exception("Expected 1 HarmonyPatch attr update, got " + attrUpdated);
            Console.WriteLine("Updated HarmonyPatch attr -> IncidentManager::IncidentResolved");

            // 2. Update field types on patchType
            foreach (var f in patchType.Fields) {
                var nf = ReplaceType(f.FieldType, oldRef, newRef);
                if (nf.FullName != f.FieldType.FullName) {
                    f.FieldType = nf;
                    Console.WriteLine("Updated field: " + f.Name + " -> " + f.FieldType.FullName);
                }
            }

            // 3. Update nested delegate GetCooldownTimeDelegate parameter types
            foreach (var nt in patchType.NestedTypes) {
                foreach (var m in nt.Methods) {
                    foreach (var p in m.Parameters) {
                        var npt = ReplaceType(p.ParameterType, oldRef, newRef);
                        if (npt.FullName != p.ParameterType.FullName) {
                            p.ParameterType = npt;
                            Console.WriteLine("Updated delegate param: " + m.Name + "(" + p.Name + ") -> " + npt.FullName);
                        }
                    }
                }
            }

            // 4. Update Prefix & .cctor parameters and IL operands
            foreach (var m in patchType.Methods) {
                foreach (var p in m.Parameters) {
                    var npt = ReplaceType(p.ParameterType, oldRef, newRef);
                    if (npt.FullName != p.ParameterType.FullName) {
                        p.ParameterType = npt;
                        Console.WriteLine("Updated method param: " + m.Name + "(" + p.Name + ") -> " + npt.FullName);
                    }
                }
                if (!m.HasBody) continue;
                foreach (var ins in m.Body.Instructions) {
                    if (ins.Operand is TypeReference) {
                        var nr = ReplaceType((TypeReference)ins.Operand, oldRef, newRef);
                        if (nr.FullName != ((TypeReference)ins.Operand).FullName) {
                            ins.Operand = nr;
                            Console.WriteLine("Updated IL type ref in " + m.Name + ": " + nr.FullName);
                        }
                    } else if (ins.Operand is MethodReference) {
                        var nmr = ReplaceMethod(mod, (MethodReference)ins.Operand, oldRef, newRef);
                        if (nmr.FullName != ((MethodReference)ins.Operand).FullName) {
                            ins.Operand = nmr;
                            Console.WriteLine("Updated IL method ref in " + m.Name + ": " + nmr.FullName);
                        }
                    } else if (ins.Operand is FieldReference) {
                        var nfr = ReplaceField((FieldReference)ins.Operand, oldRef, newRef);
                        if (nfr.FullName != ((FieldReference)ins.Operand).FullName) {
                            ins.Operand = nfr;
                            Console.WriteLine("Updated IL field ref in " + m.Name + ": " + nfr.FullName);
                        }
                    }
                }
            }

            ad.Write(dstPath);
            Console.WriteLine("Wrote patched DLL: " + dstPath);
        }
    }
}
