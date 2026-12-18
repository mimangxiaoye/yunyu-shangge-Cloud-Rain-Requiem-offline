using System;
using System.Reflection;
using TaleWorlds.MountAndBlade;

namespace YunyuDiag
{
    /// <summary>
    /// Suppresses the anti-resale popup shown by Hom.dll (System.Windows.Forms.MessageBox.Show with
    /// title "Q群690071589(不用管我，我自己会关闭)") by Harmony-patching WinForms MessageBox.Show
    /// to return DialogResult.OK without displaying anything.
    /// </summary>
    public static class PopupSuppressor
    {
        private static bool _installed;
        private static Type _dialogResultType;
        private static int _blocked;

        public static void Install()
        {
            if (_installed)
            {
                SafeLog("POPUP_GUARD", "already installed");
                return;
            }
            try
            {
                Assembly winforms = FindAssembly("System.Windows.Forms");
                if (winforms == null)
                {
                    SafeLog("POPUP_GUARD_ERROR", "System.Windows.Forms not found");
                    return;
                }
                Type msgBox = winforms.GetType("System.Windows.Forms.MessageBox", false);
                _dialogResultType = winforms.GetType("System.Windows.Forms.DialogResult", false);
                if (msgBox == null || _dialogResultType == null)
                {
                    SafeLog("POPUP_GUARD_ERROR", "System.Windows.Forms.MessageBox / DialogResult not found");
                    return;
                }

                Assembly harmonyAsm = FindAssembly("0Harmony");
                if (harmonyAsm == null)
                {
                    SafeLog("POPUP_GUARD_ERROR", "0Harmony not loaded");
                    return;
                }
                Type harmonyType = harmonyAsm.GetType("HarmonyLib.Harmony", false);
                Type harmonyMethodType = harmonyAsm.GetType("HarmonyLib.HarmonyMethod", false);
                if (harmonyType == null || harmonyMethodType == null)
                {
                    SafeLog("POPUP_GUARD_ERROR", "HarmonyLib types not found in 0Harmony");
                    return;
                }

                MethodInfo prefix = typeof(PopupSuppressor).GetMethod("Prefix", BindingFlags.Static | BindingFlags.NonPublic);
                if (prefix == null)
                {
                    SafeLog("POPUP_GUARD_ERROR", "prefix method missing");
                    return;
                }
                object harmonyMethod = Activator.CreateInstance(harmonyMethodType, new object[] { prefix });
                object harmony = Activator.CreateInstance(harmonyType, new object[] { "com.yunyu.popupguard" });
                MethodInfo patchMethod = harmonyType.GetMethod("Patch", new Type[]
                {
                    typeof(MethodBase), harmonyMethodType, harmonyMethodType, harmonyMethodType, harmonyMethodType
                });
                if (patchMethod == null)
                {
                    SafeLog("POPUP_GUARD_ERROR", "Harmony.Patch(MethodBase, HarmonyMethod x4) not found");
                    return;
                }

                int patched = 0, failed = 0;
                foreach (MethodInfo m in msgBox.GetMethods(BindingFlags.Public | BindingFlags.Static))
                {
                    if (m.Name != "Show" || m.ReturnType != _dialogResultType) continue;
                    try
                    {
                        patchMethod.Invoke(harmony, new object[] { m, harmonyMethod, null, null, null });
                        patched++;
                    }
                    catch (Exception ex)
                    {
                        failed++;
                        Exception inner = ex.InnerException ?? ex;
                        SafeLog("POPUP_GUARD_PATCH_FAIL", m.ToString() + " -> " + inner.GetType().Name + ": " + inner.Message);
                    }
                }
                _installed = true;
                SafeLog("POPUP_GUARD", "installed WinForms MessageBox.Show prefix, patched=" + patched + " failed=" + failed);
            }
            catch (Exception ex)
            {
                SafeLog("POPUP_GUARD_ERROR", ex.ToString());
            }
        }

        private static bool Prefix(ref object __result)
        {
            try
            {
                _blocked++;
                try { __result = Enum.ToObject(_dialogResultType, 1); } // DialogResult.OK
                catch { __result = null; }
                SafeLog("POPUP_BLOCKED", "WinForms MessageBox.Show intercepted (#" + _blocked + ")");
            }
            catch { }
            return false;
        }

        private static Assembly FindAssembly(string simpleName)
        {
            try
            {
                foreach (Assembly a in AppDomain.CurrentDomain.GetAssemblies())
                {
                    if (string.Equals(a.GetName().Name, simpleName, StringComparison.OrdinalIgnoreCase)) return a;
                }
                return Assembly.Load(simpleName);
            }
            catch
            {
                return null;
            }
        }

        private static void SafeLog(string tag, string msg)
        {
            try { RuntimeLog.Event(tag, msg); } catch { }
        }
    }

    public class PopupGuardSubModule : MBSubModuleBase
    {
        protected override void OnSubModuleLoad()
        {
            RuntimeLog.Init("HFor1.2 PopupGuard");
            RuntimeLog.Event("SUBMODULE_LOAD", "class=" + GetType().FullName + " (early guard)");
            PopupSuppressor.Install();
            base.OnSubModuleLoad();
        }
    }
}
