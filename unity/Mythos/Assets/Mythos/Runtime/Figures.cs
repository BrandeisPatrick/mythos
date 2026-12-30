using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.IO.Compression;
using GLTFast;
using GLTFast.Materials;
using UnityEngine;
using UnityEngine.Networking;

namespace Mythos
{
    // Stream each rig and its clips once per table. A public play can warm the rig during card travel.
    public sealed class Figures : MonoBehaviour, IMaterialGenerator
    {
        readonly Dictionary<string, GameObject> originals = new();
        readonly HashSet<string> loading = new();
        readonly List<GltfImport> imports = new();
        Shader paint;
        TimeBudgetPerFrameDeferAgent budget;
        int generation;
        int active;
        public int Active => active;
        public int Faults { get; private set; }
        void Awake()
        {
            paint=Resources.Load<Shader>("Painted");
            // Share about four milliseconds across imports. glTFast assumes 30 Hz when
            // the browser controls refresh, so its default can consume a whole 60 Hz frame.
            budget=gameObject.AddComponent<TimeBudgetPerFrameDeferAgent>();
            budget.SetFrameBudget(Application.targetFrameRate<0?.12f:.24f);
        }

        public Material GetDefaultMaterial(bool pointsSupport = false) => new Material(paint);
        public void SetLogger(GLTFast.Logging.ICodeLogger logger) {}
        public Material GenerateMaterial(GLTFast.Schema.MaterialBase source, IGltfReadable file, bool pointsSupport = false)
        {
            if (source.name == "fx") return new Material(Resources.Load<Shader>("Veil"));
            var mat = GetDefaultMaterial();
            string name=source.name??"";
            if (name.StartsWith("glow:"))
            {
                mat.SetFloat("_Surface",3);
                if(ColorUtility.TryParseHtmlString(name.Substring(5),out var hue))
                    mat.SetColor("_Radiance",hue);
            }
            else mat.SetFloat("_Surface",name switch {
                "metal" or "gem" => 2, "floor" => 4, "land" or "props" => 5,
                "flame" => 6, "fall" => 7, _ => 1
            });
            if(mat.GetFloat("_Surface")<4) mat.renderQueue=2010;
            var surface = source.PbrMetallicRoughness;
            if (surface == null) return mat;
            mat.color = surface.BaseColor.gamma;
            if (surface.BaseColorTexture != null) mat.mainTexture = file.GetTexture(surface.BaseColorTexture.index);
            if(source.NormalTexture!=null && source.NormalTexture.index>=0)
            {
                mat.SetTexture("_Slope",file.GetTexture(source.NormalTexture.index));
                mat.SetFloat("_Relief",name=="metal" || name=="gem" ? .94f : .69f);
            }
            if(mat.mainTexture) mat.mainTexture.anisoLevel=4;
            return mat;
        }

        public void Clear()
        {
            generation++;
            foreach (var obj in originals.Values) if (obj) Destroy(obj);
            originals.Clear();
            foreach (var import in imports) import.Dispose();
            imports.Clear();
            loading.Clear();
        }

        void OnDestroy() => Clear();

        public void Spawn(string path, Transform root, bool summon = false, Action<Animation> ready = null) =>
            StartCoroutine(Create(path, root, summon, generation, ready:ready));

        public void Prepare(string path)
        {
            if (!originals.ContainsKey(path) && !loading.Contains(path))
                StartCoroutine(Create(path, null, false, generation, true));
        }

        IEnumerator Create(string path, Transform root, bool summon, int version, bool prepare=false, Action<Animation> ready=null)
        {
            while (loading.Contains(path) || (!originals.ContainsKey(path) && active >= 2))
            {
                if (version != generation || (!prepare && !root)) yield break;
                yield return null;
            }
            if (!originals.ContainsKey(path))
            {
                loading.Add(path);
                active++;
                yield return Fetch(path, version);
                active--;
                if (version != generation) yield break;
                loading.Remove(path);
                if (!originals.ContainsKey(path))
                {
                    Faults++;
                    Debug.LogError("Could not load " + path);
                    yield break;
                }
            }
            if (prepare || !root || version != generation) yield break;
            var model = Instantiate(originals[path], root, false);
            model.SetActive(true);
            if(path.StartsWith("props/deed_"))
            {
                var soft=new MaterialPropertyBlock();
                soft.SetFloat("_Spell",1);
                foreach(var renderer in model.GetComponentsInChildren<Renderer>())renderer.SetPropertyBlock(soft);
            }
            var anim = model.GetComponentInChildren<Animation>();
            if (!anim) {ready?.Invoke(null);yield break;}
            foreach (AnimationState state in anim)
                state.wrapMode = state.name == "idle" || state.name=="stance" || state.name=="walk"
                    ? WrapMode.Loop : WrapMode.Once;
            if (anim["work"]!=null && anim["idle"]==null)
            {
                anim.Play("work");
                yield break;
            }
            if (anim["rise"]!=null)
            {
                anim.Play("rise");
                anim.PlayQueued("idle");
                yield break;
            }
            if (summon && anim["summon"] != null)
            {
                var intro=anim["summon"];
                intro.speed= intro.length / Motion.Entrance(intro.length);
                anim.Play("summon");
                anim.CrossFadeQueued("idle",.16f);
            }
            else if (anim["idle"]!=null) anim.Play("idle");
            ready?.Invoke(anim);
        }

        IEnumerator Fetch(string path, int version)
        {
            var url = Application.streamingAssetsPath + "/Mythos/" + path + ".bytes";
            if (!url.Contains("://")) url = new Uri(url).AbsoluteUri;
            using var request = UnityWebRequest.Get(url);
            request.timeout = 30;
            yield return request.SendWebRequest();
            if (version != generation) yield break;
            if (request.result != UnityWebRequest.Result.Success)
            {
                Debug.LogWarning(path + " " + request.error);
                yield break;
            }
            // Our packed GLBs have a single gzip member. Decode into the final buffer
            // and share the frame budget with the card already moving on screen.
            var data=request.downloadHandler.data;
            if(data.Length<18) yield break;
            int length=BitConverter.ToInt32(data,data.Length-4);
            if(length<12 || length>64*1024*1024) yield break;
            var glb=new byte[length];
            using (var zip = new GZipStream(new MemoryStream(data), CompressionMode.Decompress))
            {
                int offset=0;
                double until=Time.realtimeSinceStartupAsDouble+.0025;
                while(offset<length)
                {
                    int count;
                    try { count=zip.Read(glb,offset,Math.Min(131072,length-offset)); }
                    catch (InvalidDataException e) { Debug.LogWarning(e.Message); yield break; }
                    if(count==0)yield break;
                    offset+=count;
                    if(Time.realtimeSinceStartupAsDouble<until)continue;
                    yield return null;
                    if(version!=generation)yield break;
                    until=Time.realtimeSinceStartupAsDouble+.0025;
                }
            }
            data=null;
            yield return null;
            if (version != generation) yield break;
            var asset = new GltfImport(deferAgent:budget,materialGenerator:this);
            var task = asset.Load(glb, importSettings: new ImportSettings {
                AnimationMethod = AnimationMethod.Legacy, GenerateMipMaps = true
            });
            while (!task.IsCompleted) yield return null;
            if (version != generation || task.IsFaulted || task.IsCanceled || !task.Result)
            {
                if (task.IsFaulted) Debug.LogException(task.Exception);
                asset.Dispose();
                yield break;
            }
            var template = new GameObject(path);
            template.SetActive(false);
            template.transform.SetParent(transform, false);
            var make = asset.InstantiateMainSceneAsync(template.transform);
            while (!make.IsCompleted) yield return null;
            if (!template || version != generation || make.IsFaulted || make.IsCanceled || !make.Result)
            {
                if (make.IsFaulted) Debug.LogException(make.Exception);
                if (template) Destroy(template);
                asset.Dispose();
                yield break;
            }
            imports.Add(asset);
            originals[path] = template;
        }
    }
}
