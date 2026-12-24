using System;
using System.Collections.Generic;
using System.Reflection;
using HarmonyLib;
using TaleWorlds.Engine;
using TaleWorlds.Engine.GauntletUI;
using TaleWorlds.Library;
using TaleWorlds.MountAndBlade;
using TaleWorlds.MountAndBlade.GauntletUI;
using TaleWorlds.TwoDimension;

namespace YunyuLoadingRandom
{
    public class LoadingRandomSubModule : MBSubModuleBase
    {
        private static bool _patched;
        private static readonly string LogPath = System.IO.Path.Combine(
            System.IO.Path.GetDirectoryName(typeof(LoadingRandomSubModule).Assembly.Location) ?? ".",
            "YunyuLoadingRandom.log"
        );

        internal static void Log(string msg)
        {
            try
            {
                System.IO.File.AppendAllText(LogPath, string.Format("[{0:yyyy-MM-dd HH:mm:ss}] {1}\r\n", DateTime.Now, msg));
            }
            catch
            {
            }
        }

        protected override void OnSubModuleLoad()
        {
            base.OnSubModuleLoad();
            if (_patched) return;
            _patched = true;

            try
            {
                Harmony harmony = new Harmony("com.yunyu.loadingrandom");

                AppDomain.CurrentDomain.UnhandledException += (sender, args) =>
                {
                    Log("UNHANDLED EXCEPTION: " + (args != null ? args.ExceptionObject : "null"));
                };

                int firstChanceLogged = 0;
                AppDomain.CurrentDomain.FirstChanceException += (sender, args) =>
                {
                    if (args == null || args.Exception == null) return;
                    if (firstChanceLogged >= 30) return;
                    Exception ex = args.Exception;
                    if (ex is MissingMethodException ||
                        ex is TypeLoadException ||
                        ex is MissingFieldException ||
                        ex is MethodAccessException ||
                        ex is BadImageFormatException ||
                        ex is NullReferenceException)
                    {
                        firstChanceLogged++;
                        Log(string.Format("FIRST_CHANCE [{0}]: {1}: {2}\r\n{3}",
                            firstChanceLogged, ex.GetType().FullName, ex.Message, ex.StackTrace ?? ""));
                    }
                };

                MethodInfo initMethod = AccessTools.Method(
                    typeof(GauntletDefaultLoadingWindowManager),
                    "TaleWorlds.Engine.ILoadingWindowManager.Initialize"
                );
                if (initMethod == null)
                {
                    initMethod = AccessTools.Method(typeof(GauntletDefaultLoadingWindowManager), "Initialize");
                }
                if (initMethod != null)
                {
                    harmony.Patch(
                        initMethod,
                        postfix: new HarmonyMethod(typeof(LoadingWindowPatch), "ManagerInitPostfix")
                    );
                }

                MethodInfo nextImg = AccessTools.Method(typeof(LoadingWindowViewModel), "SetNextGenericImage");
                if (nextImg != null)
                {
                    harmony.Patch(
                        nextImg,
                        prefix: new HarmonyMethod(typeof(LoadingWindowPatch), "SetNextGenericImagePrefix")
                    );
                }

                MethodInfo handleEnable = AccessTools.Method(typeof(LoadingWindowViewModel), "HandleEnable");
                if (handleEnable != null)
                {
                    harmony.Patch(
                        handleEnable,
                        postfix: new HarmonyMethod(typeof(LoadingWindowPatch), "HandleEnablePostfix")
                    );
                }

                Log(string.Format("Harmony patches registered (v1.4.8). init={0}, nextImg={1}, handleEnable={2}", initMethod != null, nextImg != null, handleEnable != null));
            }
            catch (Exception ex)
            {
                Log("OnSubModuleLoad ERROR: " + ex);
            }
        }
    }

    internal static class LoadingWindowPatch
    {
        private const int MergedTotalCount = 38;
        private const string CategoryName = "ui_loading";

        private static readonly Random Rng = new Random();
        private static readonly List<int> Bag = new List<int>();
        private static int _lastLoadedIndex = -1;
        private static int _activeCount = 12;
        private static long _lastSwitchTicks = 0;
        private static bool _forceNextSwitch = true;
        private const long MinSwitchIntervalTicks = 3000L * TimeSpan.TicksPerMillisecond;

        private static readonly FieldInfo FieldCurrentImage =
            AccessTools.Field(typeof(LoadingWindowViewModel), "_currentImage");
        private static readonly FieldInfo FieldTotalCount =
            AccessTools.Field(typeof(LoadingWindowViewModel), "_totalGenericImageCount");
        private static readonly FieldInfo FieldLoadDelegate =
            AccessTools.Field(typeof(LoadingWindowViewModel), "_loadImageDelegate");
        private static readonly FieldInfo FieldUnloadDelegate =
            AccessTools.Field(typeof(LoadingWindowViewModel), "_unloadImageDelegate");

        private static readonly Vec2i[] MergedSheetSizes = BuildSheetSizes();

        private static Vec2i[] BuildSheetSizes()
        {
            Vec2i[] arr = new Vec2i[MergedTotalCount];
            for (int i = 0; i < MergedTotalCount; i++)
            {
                arr[i] = new Vec2i(3840, 2160);
            }
            arr[12] = new Vec2i(1920, 1080); // UI_loading_13 (0216 loadingscreen_texture_1)
            arr[28] = new Vec2i(2752, 1536); // UI_loading_29 (SFW UI_loading_3)
            arr[30] = new Vec2i(2560, 1440); // UI_loading_31 (SFW UI_loading_5)
            return arr;
        }

        private static bool HasMergedPack()
        {
            try
            {
                string asmDir = System.IO.Path.GetDirectoryName(typeof(LoadingWindowPatch).Assembly.Location) ?? ".";
                string modRoot = System.IO.Path.GetFullPath(System.IO.Path.Combine(asmDir, "..", ".."));
                string packPath = System.IO.Path.Combine(modRoot, "AssetPackages", "pack0.tpac");
                if (!System.IO.File.Exists(packPath)) return false;
                System.IO.FileInfo fi = new System.IO.FileInfo(packPath);
                return fi.Length > 40L * 1024L * 1024L;
            }
            catch
            {
                return false;
            }
        }

        public static void ManagerInitPostfix(GauntletDefaultLoadingWindowManager __instance)
        {
            try
            {
                SpriteData spriteData = UIResourceManager.SpriteData;
                SpriteCategory cat;
                if (spriteData == null || !spriteData.SpriteCategories.TryGetValue(CategoryName, out cat))
                {
                    LoadingRandomSubModule.Log("SpriteCategory 'ui_loading' not found.");
                    return;
                }

                bool isMerged = HasMergedPack();
                int targetCount = isMerged ? MergedTotalCount : Math.Max(12, cat.SpriteSheetCount);
                _activeCount = targetCount;

                if (isMerged)
                {
                    cat.SpriteSheetCount = targetCount;
                    cat.SheetSizes = MergedSheetSizes;

                    while (cat.SpriteSheets.Count < targetCount)
                    {
                        cat.SpriteSheets.Add(null);
                    }

                    for (int i = 1; i <= targetCount; i++)
                    {
                        string partName = "loading_" + i.ToString("00");
                        SpritePart part;
                        if (!spriteData.SpriteParts.TryGetValue(partName, out part))
                        {
                            Vec2i sz = MergedSheetSizes[i - 1];
                            part = new SpritePart(partName, cat, sz.X, sz.Y);
                            part.SheetID = i;
                            part.SheetX = 0;
                            part.SheetY = 0;
                            part.UpdateInitValues();
                            spriteData.SpriteParts[partName] = part;
                        }

                        if (!cat.SpriteParts.Contains(part))
                        {
                            cat.SpriteParts.Add(part);
                        }

                        if (!spriteData.Sprites.ContainsKey(partName))
                        {
                            SpriteNinePatchParameters ninePatch = SpriteNinePatchParameters.Empty;
                            ConstructorInfo sgCtor = typeof(SpriteGeneric).GetConstructor(
                                new Type[] { typeof(string), typeof(SpritePart), typeof(SpriteNinePatchParameters).MakeByRefType() }
                            );
                            if (sgCtor != null)
                            {
                                spriteData.Sprites[partName] = (Sprite)sgCtor.Invoke(new object[] { partName, part, ninePatch });
                            }
                        }
                    }
                }

                FieldInfo vmField = AccessTools.Field(typeof(GauntletDefaultLoadingWindowManager), "_loadingWindowViewModel");
                LoadingWindowViewModel vm = (vmField != null) ? (vmField.GetValue(__instance) as LoadingWindowViewModel) : null;
                if (vm != null)
                {
                    vm.SetTotalGenericImageCount(targetCount);
                }

                RefillBag(targetCount, -1);
                LoadingRandomSubModule.Log(string.Format("Initialized ui_loading pool (v1.4.8): isMerged={0}, count={1}, spriteParts={2}, sprites16={3}",
                    isMerged, targetCount, cat.SpriteParts.Count, spriteData.GetSprite("loading_16") != null));

                if (vm != null)
                {
                    _forceNextSwitch = true;
                    SetNextGenericImagePrefix(vm);
                }
            }
            catch (Exception ex)
            {
                LoadingRandomSubModule.Log("ManagerInitPostfix ERROR: " + ex);
            }
        }

        public static void HandleEnablePostfix(LoadingWindowViewModel __instance)
        {
            _forceNextSwitch = true;
        }

        private static void RefillBag(int total, int avoidLast)
        {
            Bag.Clear();
            for (int i = 1; i <= total; i++)
            {
                Bag.Add(i);
            }
            for (int i = Bag.Count - 1; i > 0; i--)
            {
                int j = Rng.Next(i + 1);
                int tmp = Bag[i];
                Bag[i] = Bag[j];
                Bag[j] = tmp;
            }
            if (total > 1 && avoidLast > 0 && Bag[Bag.Count - 1] == avoidLast)
            {
                int swapIdx = Rng.Next(Bag.Count - 1);
                int tmp = Bag[Bag.Count - 1];
                Bag[Bag.Count - 1] = Bag[swapIdx];
                Bag[swapIdx] = tmp;
            }
        }

        private static int NextRandomIndex(int total)
        {
            if (total <= 1) return 1;
            if (Bag.Count == 0)
            {
                RefillBag(total, _lastLoadedIndex);
            }
            int last = Bag.Count - 1;
            int idx = Bag[last];
            Bag.RemoveAt(last);
            return idx;
        }

        public static bool SetNextGenericImagePrefix(LoadingWindowViewModel __instance)
        {
            try
            {
                long now = DateTime.UtcNow.Ticks;
                if (!_forceNextSwitch && _lastLoadedIndex >= 1 && (now - _lastSwitchTicks) < MinSwitchIntervalTicks)
                {
                    return false;
                }
                _forceNextSwitch = false;
                _lastSwitchTicks = now;

                int total = _activeCount;
                if (FieldTotalCount != null)
                {
                    int vmTotal = (int)FieldTotalCount.GetValue(__instance);
                    if (vmTotal > 0) total = vmTotal;
                }

                LoadingWindowViewModel.LoadImageDelegate loadDel =
                    (FieldLoadDelegate != null) ? (FieldLoadDelegate.GetValue(__instance) as LoadingWindowViewModel.LoadImageDelegate) : null;
                LoadingWindowViewModel.UnloadImageDelegate unloadDel =
                    (FieldUnloadDelegate != null) ? (FieldUnloadDelegate.GetValue(__instance) as LoadingWindowViewModel.UnloadImageDelegate) : null;

                int prev = _lastLoadedIndex;
                int next = NextRandomIndex(total);

                if (unloadDel != null)
                {
                    if (prev >= 1 && prev <= total && prev != next)
                    {
                        unloadDel(prev);
                    }
                    else if (prev == -1 && next != 1)
                    {
                        unloadDel(1);
                    }
                }

                string imageName = "loading_" + next.ToString("00");
                if (loadDel != null)
                {
                    string loadedName;
                    loadDel(next, out loadedName);
                    if (!string.IsNullOrEmpty(loadedName))
                    {
                        imageName = loadedName;
                    }
                }

                // Diagnostic check & fallback for ui_loading_N / UI_loading_N
                SpriteData spriteData = UIResourceManager.SpriteData;
                SpriteCategory cat;
                if (spriteData != null && spriteData.SpriteCategories.TryGetValue(CategoryName, out cat))
                {
                    int sheetIdx = next - 1;
                    bool sheetLoaded = (sheetIdx >= 0 && sheetIdx < cat.SpriteSheets.Count && cat.SpriteSheets[sheetIdx] != null);
                    if (!sheetLoaded && sheetIdx >= 0 && sheetIdx < cat.SpriteSheets.Count)
                    {
                        string lowerName = "ui_loading_" + next;
                        string upperName = "UI_loading_" + next;
                        TaleWorlds.Engine.Texture lowerTex = TaleWorlds.Engine.Texture.CheckAndGetFromResource(lowerName);
                        TaleWorlds.Engine.Texture upperTex = TaleWorlds.Engine.Texture.CheckAndGetFromResource(upperName);
                        TaleWorlds.Engine.Texture picked = lowerTex ?? upperTex;
                        if (picked != null)
                        {
                            picked.SetTextureAsAlwaysValid();
                            picked.PreloadTexture(true);
                            cat.SpriteSheets[sheetIdx] = new TaleWorlds.TwoDimension.Texture(new EngineTexture(picked));
                            sheetLoaded = true;
                        }
                        LoadingRandomSubModule.Log(string.Format(
                            "Select next={0}, img={1}, fallback: lower={2}, upper={3}, finalLoaded={4}",
                            next, imageName, lowerTex != null, upperTex != null, sheetLoaded));
                    }
                    else
                    {
                        Sprite spCheck = spriteData.GetSprite(imageName);
                        TaleWorlds.TwoDimension.Texture twTex = cat.SpriteSheets[sheetIdx];
                        LoadingRandomSubModule.Log(string.Format(
                            "Select next={0}, img={1}, sheetLoaded={2}, spriteOk={3}, tex={4}x{5}",
                            next, imageName, sheetLoaded, spCheck != null,
                            twTex != null ? twTex.Width : -1,
                            twTex != null ? twTex.Height : -1));
                    }
                }

                _lastLoadedIndex = next;

                if (FieldCurrentImage != null)
                {
                    FieldCurrentImage.SetValue(__instance, next);
                }
                __instance.IsDevelopmentMode = NativeConfig.IsDevelopmentMode;
                __instance.LoadingImageName = imageName;

                return false;
            }
            catch (Exception ex)
            {
                LoadingRandomSubModule.Log("SetNextGenericImagePrefix ERROR: " + ex);
                return true;
            }
        }
    }
}
