using System;
using System.IO;
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace Mythos.Editor
{
    public static class Build
    {
        const string Board = "Assets/Mythos/Duel.unity";
        [MenuItem("Mythos/Build/Mac")]
        public static void Mac() => Make(BuildTarget.StandaloneOSX, "Mac/Mythos.app");
        [MenuItem("Mythos/Build/Windows")]
        public static void Windows() => Make(BuildTarget.StandaloneWindows64, "Windows/Mythos.exe");
        [MenuItem("Mythos/Build/Web")]
        public static void Web() => Make(BuildTarget.WebGL, "Web");
        [MenuItem("Mythos/Build/iOS project")]
        public static void Apple() => Make(BuildTarget.iOS, "iOS");
        [MenuItem("Mythos/Build/Android")]
        public static void Android() => Make(BuildTarget.Android, "Android/Mythos.apk");
        public static void Check()
        {
            string name=PlayerSettings.productName;
            string id=PlayerSettings.applicationIdentifier;
            bool background=PlayerSettings.runInBackground;
            try { Make(BuildTarget.StandaloneOSX, "Check/Mythos.app", true); }
            finally
            {
                PlayerSettings.productName=name;
                PlayerSettings.applicationIdentifier=id;
                PlayerSettings.runInBackground=background;
            }
        }

        static void Make(BuildTarget target, string name, bool check = false)
        {
            if (!File.Exists("Assets/StreamingAssets/Mythos/detail/cards/dravenna.bytes") ||
                Directory.GetFiles("Assets/StreamingAssets/Mythos/monsters", "*.bytes").Length != 154 ||
                !File.Exists("Assets/Mythos/Generated/Resources/cards/dravenna.bytes"))
                throw new InvalidOperationException("Run npm run unity:export first.");
            if (!BuildPipeline.IsBuildTargetSupported(BuildPipeline.GetBuildTargetGroup(target),target))
                throw new InvalidOperationException("Missing build support for " + target);
            foreach (var path in Directory.GetFiles("Assets/Mythos/Generated/Resources/fx","*.mp3"))
            {
                var importer=AssetImporter.GetAtPath(path.Replace('\\','/')) as AudioImporter;
                if (!importer) continue;
                var sound=importer.defaultSampleSettings;
                if (sound.preloadAudioData) continue;
                sound.preloadAudioData=true;
                importer.defaultSampleSettings=sound;
                importer.SaveAndReimport();
            }
            if (!File.Exists(Board))
            {
                if (UnityEngine.SceneManagement.SceneManager.GetActiveScene().isDirty) throw new InvalidOperationException("Save your scene first.");
                var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
                EditorSceneManager.SaveScene(scene,Board);
            }
            EditorBuildSettings.scenes = new[] { new EditorBuildSettingsScene(Board,true) };
            PlayerSettings.productName = check ? "Mythos Preview" : "Mythos";
            PlayerSettings.companyName = "Mythos";
            PlayerSettings.SetIcons(UnityEditor.Build.NamedBuildTarget.Unknown, new[] { AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Mythos/Icon.png") }, IconKind.Application);
            PlayerSettings.applicationIdentifier = check ? "game.mythos.preview" : "game.mythos.duel";
            PlayerSettings.defaultScreenWidth = 1280;
            PlayerSettings.defaultScreenHeight = 720;
            PlayerSettings.resizableWindow = true;
            PlayerSettings.runInBackground = check;
            PlayerSettings.fullScreenMode = FullScreenMode.Windowed;
            PlayerSettings.defaultInterfaceOrientation = UIOrientation.AutoRotation;
            PlayerSettings.allowedAutorotateToLandscapeLeft = true;
            PlayerSettings.allowedAutorotateToLandscapeRight = true;
            PlayerSettings.allowedAutorotateToPortrait = false;
            PlayerSettings.allowedAutorotateToPortraitUpsideDown = false;
            PlayerSettings.WebGL.compressionFormat = WebGLCompressionFormat.Gzip;
            PlayerSettings.WebGL.decompressionFallback = true;
            PlayerSettings.WebGL.dataCaching = true;
            PlayerSettings.WebGL.wasm2023 = false;
            PlayerSettings.WebGL.nameFilesAsHashes = true;
            var dir = Path.GetFullPath("../builds/" + name);
            Directory.CreateDirectory(Path.GetDirectoryName(dir));
            var report = BuildPipeline.BuildPlayer(new BuildPlayerOptions {
                scenes = new[] { Board }, locationPathName = dir, target = target,
                options = check ? BuildOptions.Development : BuildOptions.None
            });
            if (report.summary.result != BuildResult.Succeeded) throw new Exception("Player failed: " + report.summary.result);
            Debug.Log("Mythos build complete " + dir + " " + report.summary.totalSize);
        }
    }
}
