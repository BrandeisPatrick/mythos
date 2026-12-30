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
        enum Page { Home, Player, Rival, Duel, Result, Album, Island, Lessons, PracticeDeck, Editor, Browse }
        Page page;
        readonly Art art = new();
        Board board;
#if UNITY_WEBGL && !UNITY_EDITOR
        [System.Runtime.InteropServices.DllImport("__Internal")]
        static extern void MythosPlayEffect(string name);
#else
        AudioSource audioSource;
        readonly Dictionary<string,AudioClip> sounds = new();
#endif
        Session match;
        Duel D => match.Game;
        List<string> decks;
        string mine, theirs;
        Card selected;
        float selectedAt;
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
            // A 48 Hz timer skips one refresh in five on a 60 Hz display.
#if UNITY_WEBGL && !UNITY_EDITOR
            Application.targetFrameRate = -1;
#else
            Application.targetFrameRate = 60;
            QualitySettings.vSyncCount = Application.isMobilePlatform ? 0 : Screen.currentResolution.refreshRateRatio.value>=119 ? 2 : 1;
#endif
            Book.Load(Resources.Load<TextAsset>("mythos-data").text);
            decks = Book.Data.Texts("walk");
            board = gameObject.AddComponent<Board>();
            menuFont=Resources.Load<Font>("Oxanium-800");
#if !UNITY_WEBGL || UNITY_EDITOR
            audioSource = gameObject.AddComponent<AudioSource>();
            // Hold the short cues across screen changes so the first tap never has to decode them again.
            foreach (var cue in Resources.LoadAll<AudioClip>("fx")) sounds[cue.name]=cue;
#endif
            muted = PlayerPrefs.GetInt("quiet", 0) != 0;
            bold = Resources.Load<Font>("asap-700");
            normal = Resources.Load<Font>("asap-500");
            display = Resources.Load<Font>("alegreya-800");
            caps = Resources.Load<Font>("alegreya-sc-800");
            mine = PlayerPrefs.GetString("deck", "Dragon");
            if (!decks.Contains(mine)) mine = "Dragon";
            theirs = PlayerPrefs.GetString("rival",mine == "Kitchen" ? "Dragon" : "Kitchen");
            if(!decks.Contains(theirs))theirs="Kitchen";
            CheckLoadout();
            Debug.Log("Mythos ready · " + decks.Count + " decks");
#if DEVELOPMENT_BUILD || UNITY_EDITOR
            if(Environment.GetCommandLineArgs().Contains("-mythosBirds"))
            {
                StartCoroutine(BirdTable());
                return;
            }
            if(Environment.GetCommandLineArgs().Contains("-mythosMotion"))
            {
                StartCoroutine(MotionReview());
                return;
            }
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
#if UNITY_WEBGL && !UNITY_EDITOR
            MythosPlayEffect(effect);
#else
            if (!sounds.TryGetValue(effect, out var clip)) return;
            if (clip.loadState == AudioDataLoadState.Loaded) audioSource.PlayOneShot(clip, .48f);
            else StartCoroutine(PlayWhenReady(clip));
#endif
        }

        void Hush()
        {
#if UNITY_WEBGL && !UNITY_EDITOR
            MythosPlayEffect(null);
#else
            audioSource.Stop();
#endif
        }

#if !UNITY_WEBGL || UNITY_EDITOR
        IEnumerator PlayWhenReady(AudioClip clip)
        {
            if (clip.loadState == AudioDataLoadState.Unloaded) clip.LoadAudioData();
            while (clip.loadState == AudioDataLoadState.Loading) yield return null;
            if (!muted && clip.loadState == AudioDataLoadState.Loaded) audioSource.PlayOneShot(clip,.48f);
        }

#endif
        void Home()
        {
            if (busy) StopAllCoroutines();
            bool leavingWorld=page==Page.Duel || page==Page.Result || page==Page.Island;
            if(leavingWorld)
            {
                board.ResetTable();
                art.Clear();
                Resources.UnloadUnusedAssets();
            }
            match = null;
            shown=null;
            inspectNext=null;
            guideCard=null;
            guided=false;
            if (Practicing)
            {
                mine=previousDeck; theirs=previousRival;
                previousDeck=previousRival=null;
            }
            if(leavingWorld)CloseIsland();
            if(!preview)
            {
                mine=PlayerPrefs.GetString("deck",mine);
                theirs=PlayerPrefs.GetString("rival",theirs);
            }
            page = Page.Home;
            showUntil=meetingUntil=0;
            log=replaceDuel=false;
            paused = busy = extra = false;
            ClearChoice();
        }

        void StartGame(bool resume = false, string lesson = null)
        {
            try
            {
                match = lesson!=null ? Practice.Open(lesson) : resume ? Session.Load(campaign?.DuelSave ?? PlayerPrefs.GetString(SaveKey)) :
                    new Session(mine, theirs, UnityEngine.Random.Range(1, 1000000000),
                        playerList:campaign!=null?campaign.PlayerList:preview?null:EquippedList(mine));
            }
            catch (Exception e)
            {
                note = resume?"This save could not be opened. Start a new duel.":"This save could not be opened. Choose a starter deck.";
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
            if (!Practicing && !preview && !resume && campaign==null) PlayerPrefs.SetString("deck",mine);
            art.Clear();
            board.Set(D,art,mine);
            for(int i=0;i<2;i++)
            {
                lastLife[i]=targetLife[i]=D.Side[i].Life;
                lifeAt[i]=-1;
            }
            page = Page.Duel;
            finishReason=lastHit=null;
            decisive=null;
            meetingUntil=lesson==null && !resume && !preview?Time.unscaledTime+1.08f:0;
            openingTable=!preview;
            sceneCover=false;
            fanStart=Time.unscaledTime-(preview?1:0);
            history.Clear();
            effects.Clear();
            effect = default;
            revealUntil=effectUntil=0;
            log = false;
            paused = extra = busy = false;
            ClearChoice();
            Persist();
            showUntil=0;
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
            focusTarget=hoverTarget=null;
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
            focusTarget=hoverTarget=null;
            selected = c;
            selectedAt=Time.unscaledTime;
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
            nextAction=Time.time+.27f;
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
                if (turned) Hush();
            }
            if (turned || (page==Page.Island && island && !island.Ready)) return;
#if DEVELOPMENT_BUILD || UNITY_EDITOR
            if(scanning)return;
#endif
            if(page is Page.Player or Page.Rival or Page.PracticeDeck or Page.Browse)
                board.Lobby(art,focusDeck);
            else board.HideLobby();
            if (!busy && (Input.GetKeyDown(KeyCode.Escape) || Input.GetMouseButtonDown(1)))
            {
                if(page==Page.Editor)EditorBack();
                else if(replaceDuel) replaceDuel=false;
                else if (log) log=false;
                else if (page==Page.Island && island && island.Overview && !introduction) island.Overview=false;
                else if (page==Page.Album && albumCard!=null) albumCard=null;
                else if (page==Page.PracticeDeck || page==Page.Player || page==Page.Rival || page==Page.Browse) ClosePicker();
                else if (page==Page.Duel)
                {
                    if (discarding){discarding=false;first=0;}
                    else if (fusion?.Target!=null) { fusion=new Fusion(D,fusion.Spell); first=0; }
                    else if (selected!=null) ClearChoice();
                    else if (confirmEnd) confirmEnd=false;
                    else if (extra) extra=false;
                    else if (D.Ask==null) paused=!paused;
                }
                else if (page!=Page.Home) { SaveIsland(); Home(); }
                return;
            }
            if(page is Page.Player or Page.Rival or Page.PracticeDeck or Page.Browse)
            {
                if(Input.GetKeyDown(KeyCode.LeftArrow))ShiftDeck(-1);
                if(Input.GetKeyDown(KeyCode.RightArrow))ShiftDeck(1);
            }
            if (page==Page.Island && !introduction && Input.GetKeyDown(KeyCode.M)) island.Overview=!island.Overview;
            if (page == Page.Island) { Walk(); return; }
            if (page != Page.Duel || paused || busy || log || openingTable || Time.unscaledTime<meetingUntil) return;
            if (!match.Human && selected==null && Time.time>=nextAction && board.Pieces.Active==0) StartCoroutine(Act(null));
        }

        IEnumerator Act(Move move)
        {
            if (busy) yield break;
            busy = true;
            var paid=Materials(move);
            shown=new[]{new View(D,0),new View(D,1)};
            held=selected?.Id;
            inspectNext=null;
            extra = false;
            ClearChoice();
            var before = D.Player;
            List<Ev> events;
            try { events = match.DisplayStep(move); }
            catch (Refused e)
            {
                shown=null;
                busy = false;
                Notice(e.Message);
                Ready();
                yield break;
            }
            Persist();
            yield return ShowMove(events,before,paid);
            board.Sync();
            shown=null;
            for(int i=0;i<2;i++)targetLife[i]=D.Side[i].Life;
            if(D.Winner!=null)yield return new WaitForSeconds(.88f);
            else if(!match.Human)yield return new WaitForSeconds(.18f);
            else yield return null;
            busy=false;
            if(guided)
            {
                if(move?.A=="attack")
                {
                    int damage=events.Where(e=>e.E=="life" && e.P==1).Sum(e=>-(e.By??0));
                    decisive=guideCard;
                    finishReason="You fused "+Short(match.Name(guideCard))+" and dealt "+damage+" damage.";
                    page=Page.Result;
                    Sound("win");
                    yield break;
                }
                guideCard=D.Side[0].Field.First(c=>c!=null && D.Info(c).Role=="fusion");
                showUntil=0;
            }
            Ready();
            if(inspectNext is int id && page==Page.Duel && D.Ask==null && !guided)
            {
                var own=D.Side[0];
                var next=own.Hand.Concat(own.Field).FirstOrDefault(c=>c?.Id==id);
                if(next!=null)Select(next);
            }
            inspectNext=null;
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
            while(!island.Ready) yield return null;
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
