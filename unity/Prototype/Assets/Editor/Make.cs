using System;
using System.IO;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;

namespace Mythos.Prototype.Editor
{
    /// <summary>Builds the prototype. It is its own small project: the game is not touched.</summary>
    public static class Make
    {
        const string Scene = "Assets/Prototype.unity";
        public static void Mac() => Go(BuildTarget.StandaloneOSX, "Mac/Mythos Prototype.app");
        public static void Web() => Go(BuildTarget.WebGL, "Web");
        static void Go(BuildTarget target, string name)
        {
            if (!File.Exists(Scene)) EditorSceneManager.SaveScene(EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single), Scene);
            PlayerSettings.colorSpace = ColorSpace.Gamma; PlayerSettings.productName = "Mythos Prototype"; PlayerSettings.companyName = "Mythos"; PlayerSettings.SetApplicationIdentifier(NamedBuildTarget.Standalone, "game.mythos.prototype"); PlayerSettings.runInBackground = true; PlayerSettings.defaultScreenWidth = 1280; PlayerSettings.defaultScreenHeight = 720; PlayerSettings.fullScreenMode = FullScreenMode.Windowed; PlayerSettings.resizableWindow = true; PlayerSettings.SplashScreen.show = false; PlayerSettings.graphicsJobs = false; PlayerSettings.gcIncremental = true;
            PlayerSettings.WebGL.compressionFormat = WebGLCompressionFormat.Gzip; PlayerSettings.WebGL.decompressionFallback = true; PlayerSettings.WebGL.dataCaching = true; PlayerSettings.WebGL.initialMemorySize = 256; PlayerSettings.WebGL.exceptionSupport = WebGLExceptionSupport.ExplicitlyThrownExceptionsOnly; PlayerSettings.SetManagedStrippingLevel(NamedBuildTarget.WebGL, ManagedStrippingLevel.Medium);
            var dir = Path.GetFullPath("../builds/Prototype/" + name); Directory.CreateDirectory(Path.GetDirectoryName(dir)); var r = BuildPipeline.BuildPlayer(new BuildPlayerOptions { scenes = new[] { Scene }, locationPathName = dir, target = target, options = BuildOptions.None });
            if (r.summary.result != BuildResult.Succeeded) throw new Exception("Build failed: " + r.summary.result); Debug.Log("PROTOTYPE BUILT " + dir + " " + r.summary.totalSize);
        }
    }
}
