using UnityEngine;

namespace Mythos.Prototype
{
    /// <summary>Spilling light, colour and corners for the camera that sees the world.</summary>
    [RequireComponent(typeof(Camera))]
    public class Finish : MonoBehaviour
    {
        public Mood Mood = new Mood(); public float Fade; public Color FadeCol = Color.black; Material m; readonly RenderTexture[] t = new RenderTexture[6];
        void OnRenderImage(RenderTexture a, RenderTexture b)
        {
            if (!m) m = new Material(Resources.Load<Shader>("Finish")); int w = a.width / 2, h = a.height / 2, n = 0; var f = a.format; m.SetFloat("_Thr", Mood.Thr);
            for (; n < 6 && h > 8; n++) { t[n] = RenderTexture.GetTemporary(w, h, 0, f); t[n].filterMode = FilterMode.Bilinear; Graphics.Blit(n == 0 ? a : t[n - 1], t[n], m, n == 0 ? 0 : 1); w /= 2; h /= 2; }
            m.SetFloat("_Up", .85f); for (int i = n - 1; i > 0; i--) Graphics.Blit(t[i], t[i - 1], m, 2);
            m.SetTexture("_Bloom", t[0]); m.SetFloat("_K", Mood.Bloom * .32f); m.SetVector("_Gain", Mood.Gain); m.SetVector("_Gamma", Mood.Gamma); m.SetFloat("_Sat", Mood.Sat); m.SetFloat("_Vig", Mood.Vig); m.SetFloat("_Fade", Fade); m.SetColor("_FadeCol", FadeCol.linear); Graphics.Blit(a, b, m, 3);
            for (int i = 0; i < n; i++) RenderTexture.ReleaseTemporary(t[i]);
        }
    }
}
