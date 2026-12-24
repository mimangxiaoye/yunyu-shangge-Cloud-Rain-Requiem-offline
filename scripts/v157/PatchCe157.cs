using System;
using System.IO;
using System.Linq;
using Mono.Cecil;
using Mono.Cecil.Cil;

class PatchCe157
{
    static MethodDefinition MakeSwitchString(TypeReference strType, TypeReference intType, string name, string[] values, string fallback)
    {
        var m = new MethodDefinition(name, MethodAttributes.Public | MethodAttributes.Static | MethodAttributes.HideBySig, strType);
        m.Parameters.Add(new ParameterDefinition("v", ParameterAttributes.None, intType));
        var il = m.Body.GetILProcessor();
        var lblDefault = il.Create(OpCodes.Ldstr, fallback);
        var lbls = values.Select(v => il.Create(OpCodes.Ldstr, v)).ToArray();
        il.Emit(OpCodes.Ldarg_0);
        il.Emit(OpCodes.Switch, lbls);
        il.Emit(OpCodes.Br, lblDefault);
        for (int i = 0; i < lbls.Length; i++)
        {
            il.Append(lbls[i]);
            il.Emit(OpCodes.Ret);
        }
        il.Append(lblDefault);
        il.Emit(OpCodes.Ret);
        return m;
    }

    static MethodDefinition MakeTriggerObj157(
        ModuleDefinition mod,
        TypeReference incTriggerRef,
        MethodReference incTriggerCtorRef,
        MethodReference incTriggerAddRef,
        string[] bitNames)
    {
        var strType = mod.TypeSystem.String;
        var intType = mod.TypeSystem.Int32;
        var m = new MethodDefinition("TriggerObj157", MethodAttributes.Public | MethodAttributes.Static | MethodAttributes.HideBySig, incTriggerRef);
        m.Parameters.Add(new ParameterDefinition("mask", ParameterAttributes.None, intType));
        m.Body.InitLocals = true;
        var vObj = new VariableDefinition(incTriggerRef);
        m.Body.Variables.Add(vObj);

        var il = m.Body.GetILProcessor();
        il.Emit(OpCodes.Ldc_I4_0);
        il.Emit(OpCodes.Newarr, strType);
        il.Emit(OpCodes.Newobj, incTriggerCtorRef);
        il.Emit(OpCodes.Stloc, vObj);

        for (int i = 0; i < bitNames.Length; i++)
        {
            var next = il.Create(OpCodes.Nop);
            il.Emit(OpCodes.Ldarg_0);
            il.Emit(OpCodes.Ldc_I4, 1 << i);
            il.Emit(OpCodes.And);
            il.Emit(OpCodes.Brfalse, next);
            il.Emit(OpCodes.Ldloc, vObj);
            il.Emit(OpCodes.Ldstr, bitNames[i]);
            il.Emit(OpCodes.Callvirt, incTriggerAddRef);
            il.Append(next);
        }

        il.Emit(OpCodes.Ldloc, vObj);
        il.Emit(OpCodes.Ret);
        return m;
    }

    static int Main()
    {
        string gameRoot = @"E:\SteamLibrary\steamapps\common\Mount & Blade II Bannerlord";
        string srcDll = Path.Combine(gameRoot, @"_backup_before_v157_20261224\CaptivityEvents_v145.dll");
        string dstDll = Path.Combine(gameRoot, @"Modules\zCaptivityEvents\bin\Win64_Shipping_Client\CaptivityEvents.dll");
        string bin = Path.Combine(gameRoot, @"bin\Win64_Shipping_Client");

        var resolver = new DefaultAssemblyResolver();
        resolver.AddSearchDirectory(bin);
        resolver.AddSearchDirectory(Path.GetDirectoryName(dstDll));
        resolver.AddSearchDirectory(Path.Combine(gameRoot, @"Modules\Bannerlord.Harmony\bin\Win64_Shipping_Client"));
        resolver.AddSearchDirectory(Path.Combine(gameRoot, @"Modules\Native\bin\Win64_Shipping_Client"));
        resolver.AddSearchDirectory(Path.Combine(gameRoot, @"Modules\SandBox\bin\Win64_Shipping_Client"));
        resolver.AddSearchDirectory(Path.Combine(gameRoot, @"Modules\SandBoxCore\bin\Win64_Shipping_Client"));
        resolver.AddSearchDirectory(Path.Combine(gameRoot, @"Modules\StoryMode\bin\Win64_Shipping_Client"));
        resolver.AddSearchDirectory(@"E:\SteamLibrary\steamapps\workshop\content\261550\2859238197\bin\Win64_Shipping_Client");

        var rp = new ReaderParameters { AssemblyResolver = resolver, ReadSymbols = false };
        var wp = new WriterParameters { WriteSymbols = false };

        var csAsm = AssemblyDefinition.ReadAssembly(Path.Combine(bin, "TaleWorlds.CampaignSystem.dll"), rp);
        var vmAsm = AssemblyDefinition.ReadAssembly(Path.Combine(bin, "TaleWorlds.CampaignSystem.ViewModelCollection.dll"), rp);

        var incType = csAsm.MainModule.GetType("TaleWorlds.CampaignSystem.Incidents.Incident");
        var incTriggerType = csAsm.MainModule.GetType("TaleWorlds.CampaignSystem.Incidents.Incident/IncidentTrigger");
        var incTriggerCtorDef = incTriggerType.Methods.First(m => m.IsConstructor && m.Parameters.Count == 1);
        var incTriggerAddDef = incTriggerType.Methods.First(m => m.Name == "AddTrigger" && m.Parameters.Count == 1);
        var incTriggerHasObjDef = incTriggerType.Methods.First(m => m.Name == "HasTrigger" && m.Parameters.Count == 1 && m.Parameters[0].ParameterType.FullName.Contains("IncidentTrigger"));
        var incGetTriggerDef = incType.Methods.First(m => m.Name == "get_Trigger");
        var incInitDef = incType.Methods.First(m => m.Name == "Initialize");

        var cardInfoType = vmAsm.MainModule.GetType("TaleWorlds.CampaignSystem.ViewModelCollection.ClanManagement.ClanCardSelectionItemInfo");
        var cardCtor11Def = cardInfoType.Methods.First(m => m.IsConstructor && m.Parameters.Count == 11);
        var cardCtor5Def = cardInfoType.Methods.First(m => m.IsConstructor && m.Parameters.Count == 5);

        using (var asm = AssemblyDefinition.ReadAssembly(srcDll, rp))
        {
            var mod = asm.MainModule;
            var strType = mod.TypeSystem.String;
            var intType = mod.TypeSystem.Int32;
            var incTriggerRef = mod.ImportReference(incTriggerType);
            var incTriggerCtorRef = mod.ImportReference(incTriggerCtorDef);
            var incTriggerAddRef = mod.ImportReference(incTriggerAddDef);
            var incTriggerHasObjRef = mod.ImportReference(incTriggerHasObjDef);
            var incGetTriggerRef = mod.ImportReference(incGetTriggerDef);
            var incInitRef = mod.ImportReference(incInitDef);
            var cardCtor11Ref = mod.ImportReference(cardCtor11Def);
            var cardCtor5Ref = mod.ImportReference(cardCtor5Def);

            // Inject two tiny static string-mapping helpers onto CEIncidentHandler
            var handler = mod.GetType("CaptivityEvents.Incidents.CEIncidentHandler");

            var triggerNames = new[] {
                "LeavingVillage", "LeavingTown", "LeavingCastle", "LeavingEncounter", "LeavingBattle",
                "EnteringVillage", "EnteringTown", "EnteringCastle", "WaitingInSettlement", "DuringSiege"
            };
            var typeNames = new[] {
                "TroopSettlementRelation", "FoodConsumption", "PlightOfCivilians", "PartyCampLife",
                "AnimalIllness", "Illness", "HuntingForaging", "PostBattle", "HardTravel",
                "Profit", "DreamsSongsAndSigns", "FiefManagement", "Siege", "Workshop"
            };

            var mTypeName = MakeSwitchString(strType, intType, "TypeName157", typeNames, "PartyCampLife");
            var mTrigObj = MakeTriggerObj157(mod, incTriggerRef, incTriggerCtorRef, incTriggerAddRef, triggerNames);
            handler.Methods.Add(mTypeName);
            handler.Methods.Add(mTrigObj);

            // 1) Patch CEIncidentHandler::RegisterIncident
            var reg = handler.Methods.First(m => m.Name == "RegisterIncident");
            for (int i = 0; i < reg.Body.Instructions.Count; i++)
            {
                var ins = reg.Body.Instructions[i];
                var mr = ins.Operand as MethodReference;
                if (mr != null && mr.FullName.Contains("Incidents.Incident::Initialize"))
                {
                    var il = reg.Body.GetILProcessor();
                    // Before callvirt Initialize: stack has [incident, title, desc, trigger(int), type(int), cooldown, condition]
                    // Transform arg trigger(int) right after ldarg.s trigger, and type(int) right after ldarg.s type
                    var insTrig = reg.Body.Instructions.First(x => x.OpCode == OpCodes.Ldarg_S && x.Operand is ParameterDefinition && ((ParameterDefinition)x.Operand).Name == "trigger");
                    var insType = reg.Body.Instructions.First(x => x.OpCode == OpCodes.Ldarg_S && x.Operand is ParameterDefinition && ((ParameterDefinition)x.Operand).Name == "type");
                    il.InsertAfter(insTrig, il.Create(OpCodes.Call, mTrigObj));
                    il.InsertAfter(insType, il.Create(OpCodes.Call, mTypeName));
                    ins.Operand = incInitRef;
                    Console.WriteLine("PATCHED: CEIncidentHandler::RegisterIncident -> v1.5.7 Incident::Initialize");
                    break;
                }
            }

            // 2) Patch CEIncidentHandler/<>c__DisplayClass16_0::<GetOccurableEventsForTrigger>b__0
            foreach (var nt in handler.NestedTypes)
            {
                var m = nt.Methods.FirstOrDefault(x => x.Name == "<GetOccurableEventsForTrigger>b__0");
                if (m == null) continue;
                var il = m.Body.GetILProcessor();
                var instrs = m.Body.Instructions;
                for (int i = 0; i < instrs.Count; i++)
                {
                    var mr = instrs[i].Operand as MethodReference;
                    if (mr != null && mr.FullName.Contains("Incidents.Incident::get_Trigger"))
                    {
                        instrs[i].Operand = incGetTriggerRef;
                        // Next instructions load this.trigger (int) and ceq
                        var andIns = instrs.Skip(i + 1).FirstOrDefault(x => x.OpCode == OpCodes.And);
                        if (andIns != null)
                        {
                            il.InsertBefore(andIns, il.Create(OpCodes.Call, mTrigObj));
                            andIns.OpCode = OpCodes.Callvirt;
                            andIns.Operand = incTriggerHasObjRef;
                            Console.WriteLine("PATCHED: " + nt.Name + "::" + m.Name + " -> IncidentTrigger.HasTrigger(IncidentTrigger)");
                        }
                        break;
                    }
                }
            }

            // 3) Patch CaptiveSpecifics::CECaptivityLeave -> remove obsolete PartyBase::UpdateVisibilityAndInspected(pos, 0f)
            var csType = mod.GetType("CaptivityEvents.Events.CaptiveSpecifics");
            var leave = csType.Methods.First(m => m.Name == "CECaptivityLeave");
            for (int i = 0; i < leave.Body.Instructions.Count; i++)
            {
                var ins = leave.Body.Instructions[i];
                var mr = ins.Operand as MethodReference;
                if (mr != null && mr.FullName.Contains("PartyBase::UpdateVisibilityAndInspected"))
                {
                    var il = leave.Body.GetILProcessor();
                    ins.OpCode = OpCodes.Pop;
                    ins.Operand = null;
                    il.InsertAfter(ins, il.Create(OpCodes.Pop));
                    il.InsertAfter(ins, il.Create(OpCodes.Pop));
                    Console.WriteLine("PATCHED: CaptiveSpecifics::CECaptivityLeave -> no-op UpdateVisibilityAndInspected");
                    break;
                }
            }

            // 4) Patch SharedCallBackHelper::ConsequenceTeleportPlayer -> remove obsolete Hideout::set_IsSpotted(bool)
            var scbh = mod.GetType("CaptivityEvents.Events.SharedCallBackHelper");
            var tp = scbh.Methods.First(m => m.Name == "ConsequenceTeleportPlayer");
            for (int i = 0; i < tp.Body.Instructions.Count; i++)
            {
                var ins = tp.Body.Instructions[i];
                var mr = ins.Operand as MethodReference;
                if (mr != null && mr.FullName.Contains("Hideout::set_IsSpotted"))
                {
                    var il = tp.Body.GetILProcessor();
                    ins.OpCode = OpCodes.Pop;
                    ins.Operand = null;
                    il.InsertAfter(ins, il.Create(OpCodes.Pop));
                    Console.WriteLine("PATCHED: SharedCallBackHelper::ConsequenceTeleportPlayer -> no-op Hideout.set_IsSpotted");
                    break;
                }
            }

            // 5) Patch CEBrothelClanFinanceItemVM/<GetManageWorkshopItems>d__4::MoveNext() -> ClanCardSelectionItemInfo ctor (+isInitiallySelected=false)
            var bvm = mod.GetType("CaptivityEvents.Brothel.CEBrothelClanFinanceItemVM");
            var mn = bvm.NestedTypes.First(x => x.Name.Contains("GetManageWorkshopItems")).Methods.First(m => m.Name == "MoveNext");
            int patchedCtors = 0;
            for (int i = 0; i < mn.Body.Instructions.Count; i++)
            {
                var ins = mn.Body.Instructions[i];
                var mr = ins.Operand as MethodReference;
                if (mr != null && mr.DeclaringType.FullName.EndsWith("ClanCardSelectionItemInfo") && mr.Name == ".ctor")
                {
                    var il = mn.Body.GetILProcessor();
                    if (mr.Parameters.Count == 10)
                    {
                        il.InsertBefore(ins, il.Create(OpCodes.Ldc_I4_0));
                        ins.Operand = cardCtor11Ref;
                        i++;
                        patchedCtors++;
                    }
                    else if (mr.Parameters.Count == 4)
                    {
                        il.InsertBefore(ins, il.Create(OpCodes.Ldc_I4_0));
                        ins.Operand = cardCtor5Ref;
                        i++;
                        patchedCtors++;
                    }
                }
            }
            Console.WriteLine("PATCHED: CEBrothelClanFinanceItemVM ClanCardSelectionItemInfo ctors = " + patchedCtors);

            asm.Write(dstDll, wp);
            Console.WriteLine("WROTE PATCHED DLL: " + dstDll);
        }

        csAsm.Dispose();
        vmAsm.Dispose();
        return 0;
    }
}
