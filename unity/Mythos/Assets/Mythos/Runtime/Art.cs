using System.Collections;
using System.Collections.Generic;
using System.IO;
using Mythos.Rules;
using UnityEngine;
using UnityEngine.Networking;

namespace Mythos
{
    // Packed artwork stays compressed until it is actually shown.
    public sealed class Art
    {
        readonly Dictionary<string,Texture2D> images = new();
        readonly Dictionary<string,Texture2D> detail = new();
        readonly HashSet<string> pending = new();
        readonly HashSet<string> unavailable = new();
        readonly List<string> age = new();
        int version, pixels;
        public Texture2D Get(string key)
        {
            if (images.TryGetValue(key, out var image)) return image;
            var bytes = Resources.Load<TextAsset>(key);
            if (!bytes)
            {
                Debug.LogError("Missing art " + key);
                return Texture2D.grayTexture;
            }
            bool mips=key!="Controls";
            image = new Texture2D(2, 2, TextureFormat.RGBA32, mips);
            image.filterMode=mips ? FilterMode.Trilinear : FilterMode.Bilinear;
            image.wrapMode = TextureWrapMode.Clamp;
            image.LoadImage(bytes.bytes, true);
            images[key] = image;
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

        public Texture2D Face(Card c, string deck, MonoBehaviour viewer = null)
        {
            var key=(c.Slug == null ? "spells/" : "cards/") + Key(c, deck);
            return viewer ? Large(key,viewer) : Get(key);
        }

        static int Grade(Card card) => Book.Data.Map("print").Map(card.Slug==null?"spellGrade":"monsterGrade").Whole(card.Slug??card.Kind);
        public static string Rarity(Card card) => (string)Book.Data.Map("print").List("grades")[Grade(card)];
        public Texture2D Frame(Card card) => Get("frames/"+(card.Slug==null?"spell":"monster")+Grade(card));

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
            var url=Application.streamingAssetsPath+"/Mythos/detail/"+key+".bytes";
            if(!url.Contains("://")) url=new System.Uri(url).AbsoluteUri;
            using var request=UnityWebRequest.Get(url);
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
            foreach (var image in images.Values) Object.Destroy(image);
            images.Clear();
        }
    }
}
