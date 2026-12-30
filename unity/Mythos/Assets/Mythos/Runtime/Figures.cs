using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.IO.Compression;
using GLTFast;
using GLTFast.Materials;
using Mythos.Rules;
using UnityEngine;
using UnityEngine.Networking;

namespace Mythos
{
    // Stream each rig and its clips once per table. A public play can warm the rig during card travel.
    public sealed class Figures : MonoBehaviour, IMaterialGenerator
    {
        readonly Dictionary<string, GameObject> originals = new();
        readonly HashSet<string> loading = new();
        readonly HashSet<UnityWebRequest> pending = new();
        readonly List<GltfImport> imports = new();
        Shader paint, enamel;
        TimeBudgetPerFrameDeferAgent budget;
        int generation;
        int active;
        public int Active => active;
        public int Faults { get; private set; }
        void Awake()
        {
            paint=Resources.Load<Shader>("Painted");
            enamel=Resources.Load<Shader>("Enamel");
            SurfaceTiles.Bind();
            // Share about four milliseconds across imports. glTFast assumes 30 Hz when
            // the browser controls refresh, so its default can consume a whole 60 Hz frame.
            budget=gameObject.AddComponent<TimeBudgetPerFrameDeferAgent>();
            budget.SetFrameBudget(Application.targetFrameRate<0?.12f:.24f);
        }

        public Material GetDefaultMaterial(bool pointsSupport = false) => new Material(paint);
        public void SetLogger(GLTFast.Logging.ICodeLogger logger) {}
        public Material GenerateMaterial(GLTFast.Schema.MaterialBase source, IGltfReadable file, bool pointsSupport = false)
        {
            // Clockwork's gold pulses use the same vertex colours and alpha
            // as the other rays. Leave its blue hourglass on the body.
            if (source.name is "fx" or "fx:#ffcf70") return new Material(Resources.Load<Shader>("Veil"));
            var mat = GetDefaultMaterial();
            string name=source.name??"";
            mat.SetFloat("_Finish",name switch {
                "metal"=>1,"gem"=>2,"cloth"=>3,"skin" or "face"=>4,"stone"=>5,"bone"=>6,"hair"=>7,_=>0
            });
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
            if(mat.mainTexture)
            {
                mat.mainTexture.anisoLevel=4;
                mat.mainTexture.filterMode=FilterMode.Trilinear;
            }
            return mat;
        }

        public void Clear()
        {
            generation++;
            // A swipe can replace both the arena and the ace before either
            // download returns. Free their slots on the next frame.
            foreach(var request in pending)
                if(!request.isDone)request.Abort();
            pending.Clear();
            HoldMonsters=false;
            foreach (var obj in originals.Values) if (obj) Destroy(obj);
            originals.Clear();
            foreach (var import in imports) import.Dispose();
            imports.Clear();
            loading.Clear();
        }

        void OnDestroy() => Clear();

        // Downloads can continue while a missing monster fights as its printed card.
        // Instantiation waits for the exchange so the rig cannot pop in halfway through it.
        internal bool HoldMonsters { get; set; }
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
            if (version != generation || (!prepare && !root)) yield break;
            if (!originals.ContainsKey(path))
            {
                loading.Add(path);
                active++;
                try {yield return Fetch(path, version);}
                finally
                {
                    active--;
                    if(version==generation)loading.Remove(path);
                }
                if (version != generation) yield break;
                if (!originals.ContainsKey(path))
                {
                    Faults++;
                    Debug.LogError("Could not load " + path);
                    yield break;
                }
            }
            if (prepare || !root || version != generation) yield break;
            if(HoldMonsters && path.StartsWith("monsters/"))
            {
                while(HoldMonsters && root && version==generation)yield return null;
                if(!root || !root.gameObject.activeInHierarchy || version!=generation)yield break;
            }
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
                ready?.Invoke(anim);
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
            if(version!=generation)yield break;
            using var request = UnityWebRequest.Get(Art.Stream(path));
            request.timeout = 30;
            var operation=request.SendWebRequest();
            pending.Add(request);
            try
            {
                while(version==generation && !operation.isDone)yield return null;
            }
            finally {pending.Remove(request);}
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
            // Only monster meshes store the material code and the two occlusion
            // channels in COLOR_0. Other models can use the same material names.
            if(path.StartsWith("monsters/"))
            {
                string slug=path.Substring("monsters/".Length);
                var actor=Book.Monsters.Find(m=>m.Slug==slug && !m.Old);
                float width=(float)(actor?.Data.Map("look")?.Number("wide")??2);
                float height=(float)(actor?.Data.Map("look")?.Number("tall")??2);
                float repeat=Mathf.Clamp(Mathf.Sqrt(width*height)*3.2f,3.4f,15f);
                foreach(var renderer in template.GetComponentsInChildren<Renderer>(true))
                    foreach(var mat in renderer.sharedMaterials)
                        if(mat && mat.shader==paint && mat.GetFloat("_Finish")>0)
                        {
                            // Only a unit needs the silhouette pass. Use the same paint,
                            // relief, shadows and transfer properties during its whole life.
                            if(enamel && enamel.isSupported)
                            {
                                mat.shader=enamel;
                                mat.renderQueue=2010;
                            }
                            mat.SetFloat("_PaintScale",repeat);
                        }
            }
            imports.Add(asset);
            originals[path] = template;
        }
    }
}
