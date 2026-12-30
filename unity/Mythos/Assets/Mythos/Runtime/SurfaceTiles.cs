using UnityEngine;

namespace Mythos
{
    // One linear array for all rigs. Its slices hold the two slopes, tone and roughness.
    internal static class SurfaceTiles
    {
        const int Side = 128, Layers = 16, SliceBytes = Side * Side * 4;
        static Texture2DArray tiles;

        internal static void Bind()
        {
            if (!tiles)
            {
                var source = Resources.Load<TextAsset>("SurfaceTiles");
                if (!source || source.dataSize != Layers * SliceBytes)
                {
                    Debug.LogError("Missing or invalid SurfaceTiles.bytes. Run the Unity export.");
                    return;
                }
                var data = source.GetData<byte>();
                tiles = new Texture2DArray(Side, Side, Layers, TextureFormat.RGBA32,
                    mipChain: true, linear: true, createUninitialized: true)
                {
                    name = "SurfaceTiles",
                    wrapMode = TextureWrapMode.Repeat,
                    filterMode = FilterMode.Trilinear
                };
                for (int layer = 0; layer < Layers; layer++)
                    tiles.SetPixelData(data, 0, layer, layer * SliceBytes);
                tiles.Apply(updateMipmaps: true, makeNoLongerReadable: true);
                Resources.UnloadAsset(source);
            }
            Shader.SetGlobalTexture("_SurfaceTiles", tiles);
        }
    }
}
