using System.Collections;
using System.Collections.Generic;
using System.IO;
using Mythos.Rules;
using UnityEngine;
using UnityEngine.Networking;

namespace Mythos
{
    // Decode packed artwork on demand, with room to prepare the next deck fan.
    public sealed class Art
    {
        // Keep room for the album's 14 faces, their overlays and the next deck fan.
        const int PreviewBudget = 7_000_000;
        readonly Dictionary<string,(Texture2D image, LinkedListNode<string> preview)> images = new();
        readonly LinkedList<string> previews = new();
        int previewPixels;
        readonly Dictionary<string,Texture2D> detail = new();
        readonly HashSet<string> pending = new();
        readonly HashSet<string> unavailable = new();
        readonly List<string> age = new();
        int version, pixels;
        public bool Loading => pending.Count!=0;
        public Texture2D Get(string key) => Read(key,false);

        internal static string Stream(string key)
        {
            var url=Application.streamingAssetsPath+"/Mythos/"+key+".bytes";
#if UNITY_WEBGL && !UNITY_EDITOR
            // Art and rigs keep their names across releases. A returning
            // browser should reuse a download only within this build.
            return url+"?v="+Application.buildGUID;
#else
            return url.Contains("://")?url:new System.Uri(url).AbsoluteUri;
#endif
        }

        Texture2D Read(string key, bool pin)
        {
            if (images.TryGetValue(key, out var cached))
            {
                if (cached.preview != null)
                {
                    previews.Remove(cached.preview);
                    if (pin)
                    {
                        previewPixels -= cached.image.width * cached.image.height;
                        images[key] = (cached.image,null);
                    }
                    else previews.AddLast(cached.preview);
                }
                return cached.image;
            }
            var bytes = Resources.Load<TextAsset>(key);
            if (!bytes)
            {
                Debug.LogError("Missing art " + key);
                return Texture2D.grayTexture;
            }
            bool mips=key!="Controls";
            var image = new Texture2D(2, 2, TextureFormat.RGBA32, mips);
            image.filterMode=mips ? FilterMode.Trilinear : FilterMode.Bilinear;
            image.wrapMode = TextureWrapMode.Clamp;
            image.LoadImage(bytes.bytes, true);
            if (!pin && (key.StartsWith("cards/",System.StringComparison.Ordinal) ||
                key.StartsWith("spells/",System.StringComparison.Ordinal) ||
                key.StartsWith("over/",System.StringComparison.Ordinal) ||
                key.StartsWith("boxes/",System.StringComparison.Ordinal) ||
                key.StartsWith("lit_",System.StringComparison.Ordinal) ||
                key.StartsWith("lobby/",System.StringComparison.Ordinal)))
            {
                images[key] = (image,previews.AddLast(key));
                previewPixels += image.width * image.height;
                while (previewPixels > PreviewBudget && previews.Count > 1)
                {
                    var oldest = previews.First.Value;
                    var texture = images[oldest].image;
                    previews.RemoveFirst();
                    images.Remove(oldest);
                    previewPixels -= texture.width * texture.height;
                    Object.Destroy(texture);
                }
            }
            else images[key] = (image,null);
            return image;
        }

        public static string Key(Card c, string deck)
        {
            if (c.Slug != null) return c.Slug;
            if (deck == "Arcade") deck = "Pixel";
            var file = Book.Data.Map("decks").Map(deck).Map("art")?.Text(c.Kind)
                ?? Book.Data.Map("spells").Map(c.Kind)?.Text("art");
            return Path.GetFileNameWithoutExtension(file);
        }

        static string FaceKey(Card c, string deck) => (c.Slug == null ? "spells/" : "cards/") + Key(c, deck);

        // A board material can keep displaying a face between turns without asking for it again.
        public Texture2D BoardSky(string deck) => Read("lit_"+deck.ToLowerInvariant(),true);
        public Texture2D BoardFace(Card c, string deck) => Read(FaceKey(c,deck),true);

        public Texture2D Face(Card c, string deck, MonoBehaviour viewer = null)
        {
            var key=FaceKey(c,deck);
            return viewer ? Large(key,viewer) : Get(key);
        }

        static int Grade(Card card) => Book.Data.Map("print").Map(card.Slug==null?"spellGrade":"monsterGrade").Whole(card.Slug??card.Kind);
        public static string Rarity(Card card) => (string)Book.Data.Map("print").List("grades")[Grade(card)];
        static string Profile(Card card) => card.Slug!=null ? "monster" :
            Book.Data.Map("spells").Map(card.Kind)?.Yes("trap")==true ? "trap" : "spell";
        internal static bool HasCutout(Card card) => Profile(card)!="spell";

        // The spell painting starts 71 pixels above the 400 x 584 proof.
        // Unity measures from the bottom. The other faces retain their 2.7-unit inset.
        internal static readonly int PrintUV=Shader.PropertyToID("_PrintUV");
        static readonly Vector4 SpellWindow=new(400f/370,584f/542,-15f/370,-113f/542);
        static readonly Vector4 InsetWindow=new(1.05708f,1.03852f,-.02854f,-.01926f);
        internal Texture2D BindFrame(Material mat,Card card)
        {
            string profile=Profile(card);
            var mask=Get("frames/"+profile+"-mask");
            mat.SetTexture("_Frame",Get("frames/"+profile+Grade(card)));
            mat.SetTexture("_Mask",mask);
            mat.SetVector(PrintUV,profile=="spell"?SpellWindow:InsetWindow);
            return mask;
        }

        // Keep the hand immediately available. Only visible close-ups fetch the original painting.
        public Texture2D Large(string key, MonoBehaviour viewer)
        {
            if(detail.TryGetValue(key,out var found))
            {
                age.Remove(key);
                age.Add(key);
                return found;
            }
            if(pending.Count<2 && !unavailable.Contains(key) && pending.Add(key))
                viewer.StartCoroutine(Load(key,version));
            return Get(key);
        }

        IEnumerator Load(string key, int requestVersion)
        {
            using var request=UnityWebRequest.Get(Stream("detail/"+key));
            request.timeout=15;
            yield return request.SendWebRequest();
            if(requestVersion!=version) yield break;
            pending.Remove(key);
            if(request.result!=UnityWebRequest.Result.Success) { unavailable.Add(key); yield break; }
            var image=new Texture2D(2,2,TextureFormat.RGBA32,true) {
                wrapMode=TextureWrapMode.Clamp, filterMode=FilterMode.Trilinear
            };
            if(!image.LoadImage(request.downloadHandler.data,true))
            {
                unavailable.Add(key);
                Object.Destroy(image);
                yield break;
            }
            detail.Add(key,image);
            age.Add(key);
            pixels+=image.width*image.height;
            // One cover and backdrop or several cards, bounded even when browsing the full album.
            while(pixels>4500000 && age.Count>1)
            {
                var old=age[0];
                age.RemoveAt(0);
                var texture=detail[old];
                pixels-=texture.width*texture.height;
                detail.Remove(old);
                Object.Destroy(texture);
            }
        }

        public void Clear()
        {
            version++;
            pending.Clear();
            unavailable.Clear();
            age.Clear();
            pixels=0;
            foreach (var image in detail.Values) Object.Destroy(image);
            detail.Clear();
            previews.Clear();
            previewPixels=0;
            foreach (var cached in images.Values) Object.Destroy(cached.image);
            images.Clear();
        }
    }
}
