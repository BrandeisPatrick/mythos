using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using Mythos.Rules;
using UnityEngine;

namespace Mythos
{
    public sealed partial class MythosGame : MonoBehaviour
    {
        const string SaveKey = "mythos.duel.1";
        enum Page { Home, Player, Rival, Duel, Result, Album, Island, Lessons, PracticeDeck }
        Page page;
        readonly Art art = new();
        Board board;
        AudioSource audioSource;
        Session match;
        Duel D => match.Game;
        List<string> decks;
        string mine, theirs;
        Card selected;
        int owner, first;
        bool busy, muted, paused, extra;
        bool preview=false;
        string note = "";
        List<Session.Option> options = new();
        float showUntil;
        Font bold, normal, display, caps;
        readonly List<string> history = new();
        readonly Queue<(string name,string text)> effects = new();
        (string name,string text) effect;
        float effectUntil;
        Fusion fusion;
        bool log;
        string previousDeck, previousRival;
        bool Practicing => previousDeck != null;
        bool guided;
        Card guideCard;
        int scroll;
        Card albumCard;
        static JsonMap DeckInfo(string key) => Book.Data.Map("decks").Map(key);
        static string Title(string key) => DeckInfo(key).Text("title");
        static string Short(string text) => text?.Split(',')[0] ?? "";
        static string Label(Card c, int p, Session match) => Short(match.Name(c, p));

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Run()
        {
#if UNITY_STANDALONE && !UNITY_EDITOR
            if (Application.isBatchMode && Environment.GetCommandLineArgs().Contains("-mythosVerify"))
            {
                try
                {
                    Book.Load(Resources.Load<TextAsset>("mythos-data").text);
                    foreach (var deck in Book.Data.Texts("walk"))
                    {
                        var round=Practice.Open(deck);
                        var option=round.Options(Practice.Starter(round)).First(o=>o.Move.As.HasValue);
                        round.Step(option.Move);
                        if(Session.Load(round.Save()).Save()!=round.Save()) throw new Exception("Save mismatch for "+deck);
                    }
                    int count=0;
                    foreach(var monster in Book.Monsters.Where(m=>!m.Old))
                    {
                        var file=System.IO.Path.Combine(Application.streamingAssetsPath,"Mythos","monsters",monster.Slug+".bytes");
                        if(!System.IO.File.Exists(file)) throw new Exception("Missing monster "+monster.Slug);
                        count++;
                    }
                    if(count!=154 || Book.Data.Texts("walk").Count!=23 ||
                       !Resources.Load<TextAsset>("LastShore") || !Resources.Load<TextAsset>("Wayfarer"))
                        throw new Exception("Incomplete game data");
                    Debug.Log("Mythos verified 23 decks, 154 monsters, 4 summons and save replay");
                    Application.Quit(0);
                }
                catch(Exception e) { Debug.LogException(e); Application.Quit(1); }
                return;
            }
#endif
            if (!FindAnyObjectByType<MythosGame>()) new GameObject("Mythos").AddComponent<MythosGame>();
        }

        void Start()
        {
            Application.targetFrameRate = Application.isMobilePlatform ? 30 : 48;
            QualitySettings.vSyncCount = 0;
            Book.Load(Resources.Load<TextAsset>("mythos-data").text);
            decks = Book.Data.Texts("walk");
            board = gameObject.AddComponent<Board>();
            audioSource = gameObject.AddComponent<AudioSource>();
            muted = PlayerPrefs.GetInt("quiet", 0) != 0;
            bold = Resources.Load<Font>("asap-700");
            normal = Resources.Load<Font>("asap-500");
            display = Resources.Load<Font>("alegreya-800");
            caps = Resources.Load<Font>("alegreya-sc-800");
            mine = PlayerPrefs.GetString("deck", "Dragon");
            if (!decks.Contains(mine)) mine = "Dragon";
            theirs = mine == "Kitchen" ? "Dragon" : "Kitchen";
            Debug.Log("Mythos ready · " + decks.Count + " decks");
#if DEVELOPMENT_BUILD || UNITY_EDITOR
            if(Environment.GetCommandLineArgs().Contains("-mythosType"))
            {
                try { TypeReview(); Application.Quit(); }
                catch(Exception ex) { Debug.LogException(ex); Application.Quit(1); }
                return;
            }
            if(Environment.GetCommandLineArgs().Contains("-mythosField"))
            {
                Application.runInBackground=true;
                StartCoroutine(FieldReview());
                return;
            }
            if(Environment.GetCommandLineArgs().Contains("-mythosScale"))
            {
                Application.runInBackground=true;
                StartCoroutine(ScaleReview());
                return;
            }
            if(Environment.GetCommandLineArgs().Contains("-mythosPlaces"))
            {
                Application.runInBackground=true;
                StartCoroutine(Places());
                return;
            }
            if (Environment.GetCommandLineArgs().Contains("-mythosScan"))
            {
                Application.runInBackground=true;
                StartCoroutine(Scan());
                return;
            }
            if (Environment.GetCommandLineArgs().Contains("-mythosCheck"))
            {
                Application.runInBackground = true;
                Application.targetFrameRate=30;
                muted = true;
                Debug.Log("Checking player");
                StartCoroutine(CheckPlayer());
            }
#endif
        }

        void Sound(string effect)
        {
            if (muted) return;
            var clip = Resources.Load<AudioClip>("fx/" + effect);
            if (!clip) return;
            if (clip.loadState == AudioDataLoadState.Loaded) audioSource.PlayOneShot(clip, .48f);
            else StartCoroutine(PlayWhenReady(clip));
        }

        IEnumerator PlayWhenReady(AudioClip clip)
        {
            if (clip.loadState == AudioDataLoadState.Unloaded) clip.LoadAudioData();
            while (clip.loadState == AudioDataLoadState.Loading) yield return null;
            if (!muted && clip.loadState == AudioDataLoadState.Loaded) audioSource.PlayOneShot(clip,.48f);
        }

        void Home()
        {
            if (busy) StopAllCoroutines();
            board.ResetTable();
            art.Clear();
            Resources.UnloadUnusedAssets();
            match = null;
            guideCard=null;
            guided=false;
            if (Practicing)
            {
                mine=previousDeck; theirs=previousRival;
                previousDeck=previousRival=null;
            }
            CloseIsland();
            page = Page.Home;
            paused = busy = extra = false;
            ClearChoice();
        }

        void StartGame(bool resume = false, string lesson = null)
        {
            try
            {
                match = lesson!=null ? Practice.Open(lesson) : resume ? Session.Load(campaign?.DuelSave ?? PlayerPrefs.GetString(SaveKey)) :
                    new Session(mine, theirs, UnityEngine.Random.Range(1, 1000000000));
            }
            catch (Exception e)
            {
                note = "This save could not be opened. Start a new duel.";
                Debug.LogWarning(e.Message);
                return;
            }
            if (lesson!=null && !Practicing)
            {
                previousDeck=mine;
                previousRival=theirs;
            }
            mine = match.Decks[0];
            theirs = match.Decks[1];
            if (!Practicing && !preview) PlayerPrefs.SetString("deck", mine);
            art.Clear();
            board.Set(D,art,mine);
            for(int i=0;i<2;i++)
            {
                lastLife[i]=targetLife[i]=D.Side[i].Life;
                lifeAt[i]=-1;
            }
            page = Page.Duel;
            finishReason=lastHit=null;
            history.Clear();
            effects.Clear();
            effect = default;
            effectUntil=0;
            log = false;
            paused = extra = busy = false;
            ClearChoice();
            Persist();
            Notice(Title(mine) + "   /   " + Title(theirs));
            Sound("draw");
            Ready();
            if (lesson!=null)
            {
                guideCard=guided?Practice.Starter(match):null;
                Select(guideCard??Practice.Starter(match));
                if(!guided)Notice("Practice   /   "+Method(mine));
            }
        }

        void Persist()
        {
            if (Practicing || preview) return;
            if (campaign != null)
            {
                SaveIsland();
                return;
            }
            if (D.Winner != null) PlayerPrefs.DeleteKey(SaveKey);
            else PlayerPrefs.SetString(SaveKey, match.Save());
            PlayerPrefs.Save();
        }

        void ClearChoice()
        {
            confirmEnd=false;
            answerIndex=0;
            discarding=false;
            board.Preview(null);
            selected = null;
            fusion = null;
            first = 0;
            options.Clear();
        }

        void Select(Card c, int seat = 0)
        {
            if (D.Ask != null || busy || c == null) return;
            if (selected == c) { ClearChoice(); return; }
            confirmEnd=false;
            selected = c;
            board.Preview(seat==0?c:null);
            owner = seat;
            first = 0;
            options = seat == 0 ? match.Options(c).ToList() : new List<Session.Option>();
            if(guided)options.RemoveAll(option=>c!=guideCard || (!option.Move.As.HasValue && option.Move.A!="attack"));
            Sound("tap");
        }

        void Notice(string message)
        {
            note = message ?? "";
            showUntil = Time.unscaledTime + 1.5f;
        }

        float nextAction;
        void Ready()
        {
            nextAction=Time.time+.54f;
            if (D.Winner != null)
            {
                if (campaign != null) ResolveIsland();
                page = Page.Result;
                Sound(D.Winner == 0 ? "win" : "lose");
            }
            else if (D.Ask != null && match.Human)
            {
                options=match.Answers().ToList();
                (incomingTitle,incomingEffect)=match.Incoming();
            }
        }

        bool turned;
        void Update()
        {
            if (turned != (Screen.height > Screen.width))
            {
                turned = !turned;
                Time.timeScale = turned ? 0 : 1;
                AudioListener.pause = turned;
            }
            if (turned) return;
            if (!busy && (Input.GetKeyDown(KeyCode.Escape) || Input.GetMouseButtonDown(1)))
            {
                if(replaceDuel) replaceDuel=false;
                else if (log) log=false;
                else if (page==Page.Island && island && island.Overview && !introduction) island.Overview=false;
                else if (page==Page.Album && albumCard!=null) albumCard=null;
                else if (page==Page.PracticeDeck) page=Page.Lessons;
                else if (page==Page.Duel)
                {
                    if (fusion?.Target!=null) { fusion=new Fusion(D,fusion.Spell); first=0; }
                    else if (selected!=null) ClearChoice();
                    else if (confirmEnd) confirmEnd=false;
                    else if (extra) extra=false;
                    else if (D.Ask==null) paused=!paused;
                }
                else if (page!=Page.Home) { SaveIsland(); Home(); }
                return;
            }
            if (page==Page.Island && !introduction && Input.GetKeyDown(KeyCode.M)) island.Overview=!island.Overview;
            if (page == Page.Island) { Walk(); return; }
            if (page != Page.Duel || paused || busy || log) return;
            if (!match.Human && selected==null && Time.time>=nextAction && board.Pieces.Active==0) StartCoroutine(Act(null));
        }

        IEnumerator Act(Move move)
        {
            if (busy) yield break;
            busy = true;
            var paid=Materials(move);
            extra = false;
            ClearChoice();
            var before = D.Player;
            var back=D.Side[0].Back.Append(D.Side[0].Ground).ToArray();
            List<Ev> events;
            try { events = match.DisplayStep(move); }
            catch (Refused e)
            {
                busy = false;
                Notice(e.Message);
                Ready();
                yield break;
            }
            Persist();
            float delay = .14f;
            for(int i=0;i<events.Count;i++)
            {
                var e=events[i];
                Record(e,before,back);
                switch (e.E)
                {
                    case "position":
                        if(!e.Hidden && e.Z.HasValue)yield return board.Reveal(e.P??before,e.Z.Value);
                        break;
                    case "count": case "style":
                        board.Work(e.P ?? before);
                        break;
                    case "soar":
                        yield return board.Fly(e);
                        break;
                    case "alight":
                        Notice(Short(D.Facts(e.Slug)?.Name)+" returned");
                        delay=.7f;
                        break;
                    case "battle":
                        if(e.Flipped && e.Target.HasValue)yield return board.Reveal(1-e.P.Value,e.Target.Value);
                        var hit=events.Skip(i+1).TakeWhile(x=>x.E=="destroy" || x.E=="life").FirstOrDefault(x=>x.E=="life");
                        yield return board.Battle(e,point=>{
                            Sound("hit_light");
                            if(hit!=null) LifeChange(hit,point);
                        });
                        break;
                    case "destroy":
                        yield return board.Leave(e);
                        break;
                    case "summon": case "rise":
                        bool great=e.Fuse || e.Form!=null;
                        Sound(great ? "fuse" : "summon_medium");
                        if (great && !e.Hidden && e.Slug!=null) yield return Arrival(e,paid);
                        if (!e.Hidden) Notice(Short(D.Facts(e.Slug)?.Name));
                        delay = .6f;
                        break;
                    case "turn":
                        Sound(e.P == 0 ? "turn_you" : "turn_foe");
                        delay = .48f;
                        break;
                    case "spell": case "snare":
                        board.Spell(e);
                        Sound("spell");
                        Notice(Book.SpellOf(e.Kind, D.Side[e.P ?? before].Style)?.Name ?? "Spell");
                        delay = .55f;
                        break;
                    case "life":
                        LifeChange(e);
                        break;
                }
            }
            board.Sync();
            for(int i=0;i<2;i++) targetLife[i]=D.Side[i].Life;
            yield return new WaitForSeconds(D.Winner!=null ? 1.18f : delay);
            busy = false;
            if(guided)
            {
                if(move?.A=="attack")
                {
                    int damage=events.Where(e=>e.E=="life" && e.P==1).Sum(e=>-(e.By??0));
                    finishReason="You fused "+Short(match.Name(guideCard))+" and dealt "+damage+" damage.";
                    page=Page.Result;
                    Sound("win");
                    yield break;
                }
                guideCard=D.Side[0].Field.First(c=>c!=null && D.Info(c).Role=="fusion");
                showUntil=0;
            }
            Ready();
        }

#if DEVELOPMENT_BUILD || UNITY_EDITOR
        IEnumerator CheckPlayer()
        {
            string output = Environment.GetEnvironmentVariable("MYTHOS_SHOTS");
            preview=true;
            yield return new WaitForSeconds(.7f);
            ScreenCapture.CaptureScreenshot(output + "/home.png");
            yield return new WaitForSeconds(.5f);
            mine = "Dragon"; theirs = "Kitchen";
            campaign=Campaign.New(mine,79);
            introduction=false;
            EnterIsland();
            yield return new WaitForSeconds(.7f);
            ScreenCapture.CaptureScreenshot(output + "/island.png");
            island.Overview=true;
            yield return new WaitForSeconds(1.2f);
            ScreenCapture.CaptureScreenshot(output + "/map.png");
            yield return new WaitForSeconds(.5f);
            Home();
            StartGame();
            yield return new WaitForSeconds(1);
            var card = D.Me.Hand.First(c => D.CanSummon(c));
            Select(card);
            ScreenCapture.CaptureScreenshot(output + "/choice.png");
            yield return new WaitForSeconds(.5f);
            yield return Act(options.First(o => o.Move.A == "summon").Move);
            yield return new WaitForSeconds(2);
            ScreenCapture.CaptureScreenshot(output + "/board.png");
            yield return new WaitForSeconds(.5f);
            yield return Act(new Move { A = "finish" });
            for (int n = 0; n < 180 && (busy || !match.Human); n++) yield return new WaitForSeconds(.15f);
            yield return new WaitForSeconds(1);
            ScreenCapture.CaptureScreenshot(output + "/rival.png");
            yield return new WaitForSeconds(.65f);
            Debug.Log("PLAYER CHECK " + D.Turn + " / errors " + board.Pieces.Faults + " / meshes " + FindObjectsByType<SkinnedMeshRenderer>().Length);
            Application.Quit(board.Pieces.Faults == 0 && D.Turn >= 3 ? 0 : 1);
        }
#endif
    }
}
