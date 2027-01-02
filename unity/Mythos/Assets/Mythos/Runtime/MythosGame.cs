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
        enum Page { Home, Player, Rival, Duel, Result, Album, Island, Lessons, PracticeDeck, Editor, Browse, Away }
#if MYTHOS_LANDS
        Page page=Page.Away;
#else
        Page page;
#endif
        readonly Art art = new();
        Board board;
#if UNITY_WEBGL && !UNITY_EDITOR
        [System.Runtime.InteropServices.DllImport("__Internal")]
        static extern void MythosPlayEffect(string name);
#else
        AudioSource audioSource;
        int soundSession;
        readonly Dictionary<string,AudioClip> sounds = new();
#endif
        Session match;
        Duel D => match.Game;
        List<string> decks;
        string mine, theirs;
        Card selected;
        float selectedAt;
        int owner, first;
        bool busy, muted, paused, extra, fastRival, fastAttack, playingRival, playingAttack;
        bool preview=false;
        string note = "";
        List<Session.Option> options = new();
        float showUntil;
        Font bold, normal, display, caps;
        readonly List<LogLine> history = new();
        readonly Queue<((string name,string text) caption,bool atSide)> effects = new();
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

#if !MYTHOS_LANDS
        // The lands start the game themselves and lend it their duel stations.
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
#endif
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
            Offer(decks);
            board = gameObject.AddComponent<Board>();
            menuFont=Resources.Load<Font>("Oxanium-800");
#if !UNITY_WEBGL || UNITY_EDITOR
            audioSource = gameObject.AddComponent<AudioSource>();
            // Hold the short cues across screen changes so the first tap never has to decode them again.
            foreach (var cue in Resources.LoadAll<AudioClip>("fx")) sounds[cue.name]=cue;
#endif
            muted = PlayerPrefs.GetInt("quiet", 0) != 0;
            fastRival=PlayerPrefs.GetInt("rival.speed",0)==1;
            fastAttack=PlayerPrefs.GetInt("attack.speed",0)==1;
            bold = Resources.Load<Font>("asap-700");
            normal = Resources.Load<Font>("asap-500");
            display = Resources.Load<Font>("alegreya-800");
            caps = Resources.Load<Font>("alegreya-sc-800");
#if DEVELOPMENT_BUILD || UNITY_EDITOR
            if(Environment.GetCommandLineArgs().Contains("-mythosEffect"))
            {
                StartCoroutine(EffectReview());
                return;
            }
#endif
            LoadLobbyDecks();
            CheckLoadout();
            Debug.Log("Mythos ready · " + decks.Count + " decks");
#if DEVELOPMENT_BUILD || UNITY_EDITOR
            if(Environment.GetCommandLineArgs().Contains("-mythosEncounters"))
            {
                StartCoroutine(EncounterReview());
                return;
            }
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
#if DEVELOPMENT_BUILD || UNITY_EDITOR
            effectCue?.Invoke(effect);
#endif
            if (muted) return;
#if UNITY_WEBGL && !UNITY_EDITOR
            MythosPlayEffect(effect);
#else
            if (!sounds.TryGetValue(effect, out var clip)) return;
            float gain=(float)Book.Data.Map("tableGains").Number(effect);
            if(clip.loadState==AudioDataLoadState.Loaded)audioSource.PlayOneShot(clip,gain);
            else StartCoroutine(PlayWhenReady(clip,gain,soundSession));
#endif
        }

        void Hush()
        {
#if UNITY_WEBGL && !UNITY_EDITOR
            MythosPlayEffect(null);
#else
            soundSession++;
            audioSource.Stop();
#endif
        }

#if !UNITY_WEBGL || UNITY_EDITOR
        IEnumerator PlayWhenReady(AudioClip clip,float gain,int session)
        {
            if (clip.loadState == AudioDataLoadState.Unloaded) clip.LoadAudioData();
            float deadline=Time.unscaledTime+.20f;
            while(clip.loadState==AudioDataLoadState.Loading && Time.unscaledTime<deadline && session==soundSession)
                yield return null;
            if(!muted && session==soundSession && Time.unscaledTime<deadline && clip.loadState==AudioDataLoadState.Loaded)
                audioSource.PlayOneShot(clip,gain);
        }

#endif
        void LoadLobbyDecks()
        {
            // An island encounter and a resumed duel have their own pair of decks.
            mine=PlayerPrefs.GetString("deck","Dragon");
            if(!decks.Contains(mine))mine="Dragon";
            var rival=mine=="Kitchen"?"Dragon":"Kitchen";
            if(!decks.Contains(rival))rival=decks.First(d=>d!=mine);
            theirs=PlayerPrefs.GetString("rival",rival);
            if(!decks.Contains(theirs))theirs=rival;
        }

        void EndPlayback()
        {
            if(busy)
            {
                StopAllCoroutines();
                Hush();
            }
            shown=null;
            inspectNext=held=heldZone=null;
            handPreview=null;
            ace=null;
            cardPress=null;
            playingRival=playingAttack=false;
        }

        void Home()
        {
            LeaveFriend();
            EndPlayback();
            bool leavingWorld=page==Page.Duel || page==Page.Result || page==Page.Island;
            if(leavingWorld)
            {
                board.ResetTable();
                art.Clear();
                Resources.UnloadUnusedAssets();
            }
            match = null;
            guideCard=null;
            guided=false;
            if (Practicing)
            {
                mine=previousDeck; theirs=previousRival;
                previousDeck=previousRival=null;
            }
            if(leavingWorld)CloseIsland();
            if(!preview)LoadLobbyDecks();
            savedLabelsReady=false;
            page = Page.Home;
            showUntil=meetingUntil=0;
            log=replaceDuel=false;
            paused = busy = extra = false;
            ClearChoice();
            if(Venue.Now!=null){Wait();Venue.Now.Leave();}
        }

        void StartGame(bool resume = false, string lesson = null, Session friendly = null)
        {
            if(friendly==null)LeaveFriend();
            // Only publish the restored history after the save and encounter validate.
            var restored=resume?new List<LogLine>():null;
            try
            {
                match = friendly ?? Given() ?? (lesson!=null ? Practice.Open(lesson) : resume ? Session.Load(
#if DEVELOPMENT_BUILD || UNITY_EDITOR
                    effectSave ??
#endif
                    (campaign!=null ? campaign.DuelSave : PlayerPrefs.GetString(SaveKey)),
                    (source,before,back,entry)=>Record(entry,before,back,source,restored)) :
                    new Session(mine, theirs, UnityEngine.Random.Range(1, 1000000000),
                        playerList:campaign!=null?campaign.PlayerList:preview?null:EquippedList(mine)));
                if(campaign!=null && !campaign.Matches(match))
                    throw new FormatException("Duel does not belong to this island run.");
            }
            catch (Exception e)
            {
                if(campaign!=null)
                {
                    match=null;
                    Notice(resume?"Could not restore the duel. Back on the island.":"Could not start this duel. Your island progress is safe.");
                }
                else note = resume?"This save could not be opened. Start a new duel.":"This save could not be opened. Choose a starter deck.";
                Debug.LogWarning(e.Message);
                return;
            }
            // A restart from the rival menu can interrupt a coroutine that owns
            // the previous table. Stop it before replacing its meshes or views.
            EndPlayback();
            if (lesson!=null && !Practicing)
            {
                previousDeck=mine;
                previousRival=theirs;
            }
            mine = match.Decks[0];
            theirs = match.Decks[1];
            if (!Practicing && !preview && !resume && campaign==null) PlayerPrefs.SetString("deck",mine);
            // Travellers keep their original badge textures for the whole encounter.
            if(campaign==null)art.Clear();
            board.Set(D,art,mine,island,campaign);
            for(int i=0;i<2;i++)
            {
                lastLife[i]=targetLife[i]=D.Side[i].Life;
                lifeAt[i]=-1;
                blow[i]=0;
            }
            page = Page.Duel;
            actedTurn=-1;
            finishReason=lastHit=finishPower=null;
            decisive=null;
            meetingUntil=lesson==null && !resume && !preview?Time.unscaledTime+1.08f:0;
            if(board.IslandFight && meetingUntil>0)Unfold(0);
            openingTable=!preview;
            sceneCover=false;
            fanStart=Time.unscaledTime-(preview?1:0);
            answerAt=-1;
            history.Clear();
            showPlateAfter=new float[2,Rule.Zones];
            if(restored!=null)
            {
                restored.Reverse();
                history.AddRange(restored);
            }
            effects.Clear();
            previousCast=default;
            effect = default;
            comebackUntil=revealUntil=effectStart=effectUntil=0;
            drawing=false;
            pendingTrap=null;
            sideCaption=false;
            anchoredAt=-1;
            log = false;
            pileSeat=-1;
            paused = extra = busy = fieldVisible = false;
            fieldChanged=-1;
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
            if (Practicing || preview || Venue.Now!=null || match.Friendly) return;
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
            aimAtRival=false;
            answerIndex=0;
            discarding=false;
            board.Preview(null);
            windChoices=null;
            selected = null;
            fusion = null;
            tribute = null;
            results=null;
            first = 0;
            options.Clear();
        }

        void Select(Card c, int seat = 0)
        {
            if (D.Ask != null || busy || c == null) return;
            if (selected == c) { ClearChoice(); return; }
            LowerHand(false);
            confirmEnd=false;
            focusTarget=hoverTarget=null;
            aimAtRival=false;
            selected = c;
            selectedAt=Time.unscaledTime;
            // Selecting a fighter to attack does not preview spending it as a gear.
            board.Preview(seat==0 && !D.Side[0].Field.Contains(c)?c:null);
            owner = seat;
            first = 0;
            options = seat == 0 ? match.Options(c).ToList() : new List<Session.Option>();
            GroupTributes();
            if(guided)options.RemoveAll(option=>c!=guideCard || (!option.Move.As.HasValue && option.Move.A!="attack"));
            else if(seat==0 && D.Me.Field.Contains(c))
            {
                // A defender's way back into battle must stay on the first page,
                // even when a skill offers one payment per card in the hand.
                int turn=options.FindIndex(o=>o.Move.A=="turn");
                if(c.Pos=="def" && turn>0)
                {
                    var choice=options[turn];
                    options.RemoveAt(turn);
                    options.Insert(0,choice);
                }
                for(int i=0;i<options.Count;i++)
                {
                    var o=options[i];
                    if(o.Move.A!="power" || o.Move.Id is not int id)continue;
                    int slot=D.Me.Hand.FindIndex(card=>card.Id==id);
                    if(slot<0)continue;
                    var pay=D.Me.Hand[slot];
                    if(!D.Me.Hand.Any(card=>card!=pay && card.Kind==pay.Kind && card.Slug==pay.Slug))continue;
                    options[i]=new Session.Option(o.Title,o.Move,o.Detail+"  ·  Hand "+(slot+1),o.Payment);
                }
            }
            Sound("card_pick");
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
            if (D.Winner != null || match.Over)
            {
                handPreview=null;
                if (campaign != null) ResolveIsland();
                if (match.Broken!=null)finishReason=match.Broken;
                Venue.Now?.Ended(D.Winner);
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
            if(page==Page.Away)return;
            // A desktop browser can advertise touch support even when every
            // press came from a mouse. Remember how Story was actually opened.
            if(Input.touchCount>0)shoreTouch=true;
            else if(Input.GetMouseButtonDown(0))shoreTouch=false;
            if (turned != (Screen.height > Screen.width))
            {
                turned = !turned;
                CancelStoryInput();
                if (turned) Hush();
            }
            // The menu can open between rival actions, when no coroutine is busy.
            bool frozen=turned || (page==Page.Duel && (paused || log));
            if(AudioListener.pause!=frozen)
            {
                AudioListener.pause=frozen;
                if(frozen && !turned)Hush();
            }
            bool faster=playingAttack?fastAttack:playingRival && fastRival;
            float speed=frozen?0:faster && busy && page==Page.Duel && !preview?1.5f:1;
            if(Time.timeScale!=speed)Time.timeScale=speed;
            if (turned || (page==Page.Island && island && !island.Ready)) return;
            if(abandonRun)
            {
                if(Input.GetKeyDown(KeyCode.Escape) || Input.GetMouseButtonDown(1))AnswerAbandonRun(false);
                return;
            }
#if DEVELOPMENT_BUILD || UNITY_EDITOR
            if(scanning)return;
#endif
            WarmDeckFan();
            if(page is Page.Player or Page.Rival or Page.PracticeDeck or Page.Browse)
                board.Lobby(art,focusDeck);
            else board.HideLobby();
            bool back=Input.GetKeyDown(KeyCode.Escape) || Input.GetMouseButtonDown(1);
            // A browser can deliver the release and Escape on adjacent input frames.
            // Consume the cancellation once, before the table can interpret it as Pause.
            if(back && page==Page.Duel && (cardPress!=null || Time.frameCount-readEndedFrame<=1))
            {
                if(cardPress!=null)cardPress.Cancelled=true;
                handPreview=null;
                return;
            }
            if(back && handPreview!=null)handPreview=null;
            else if ((!busy || paused || log) && back)
            {
                if(page==Page.Editor)EditorBack();
                else if(replaceDuel) replaceDuel=false;
                else if (log) log=false;
                else if (page==Page.Island && shoreHelp)ToggleShoreHelp();
                else if (page==Page.Island && island && island.Overview && !introduction) island.Overview=false;
                else if (page==Page.Album && albumCard!=null) albumCard=null;
                else if (page==Page.PracticeDeck || page==Page.Player || page==Page.Rival || page==Page.Browse) ClosePicker();
                else if (page==Page.Duel)
                {
                    if (paused) paused=false;
                    else if (pileSeat>=0) pileSeat=-1;
                    else if (discarding){discarding=false;first=0;}
                    else if (windChoices!=null) ClearChoice();
                    else if (fusion!=null) BackFromFusion();
                    else if (tribute!=null) BackFromTribute();
                    else if (selected!=null) ClearChoice();
                    else if (confirmEnd) confirmEnd=false;
                    else if (fieldVisible) LowerHand(false);
                    else if (extra) extra=false;
                    else if (Asked==null || campaign!=null && match.Human) paused=!paused;
                }
                else if (page!=Page.Home) { SaveIsland(); Home(); }
                return;
            }
            if(page is Page.Player or Page.Rival or Page.PracticeDeck or Page.Browse)
            {
                if(Input.GetKeyDown(KeyCode.LeftArrow))ShiftDeck(-1);
                if(Input.GetKeyDown(KeyCode.RightArrow))ShiftDeck(1);
            }
            if (page==Page.Island && !introduction && island && !campaign.Over)
            {
                if(Input.GetKeyDown(KeyCode.M)){UseStoryKeys();island.Overview=!island.Overview;}
                if(Input.GetKeyDown(KeyCode.H) || Input.GetKeyDown(KeyCode.F1)){UseStoryKeys();ToggleShoreHelp();}
            }
            if (page == Page.Island) { Walk(); return; }
            if(page==Page.Duel && board.IslandFight && openingTable)
                Unfold(Mathf.Clamp01(1-(meetingUntil-Time.unscaledTime)/1.08f));
            if (page != Page.Duel || paused || busy || log || pileSeat>=0 || openingTable || Time.unscaledTime<meetingUntil) return;
            // Optional scenery downloads may outlast a turn. The table can use prints
            // for missing rigs, so a slow background fetch cannot hold the rival indefinitely.
            if((match.Friendly ? match.Due : !match.Human && selected==null) && Time.time>=nextAction &&
                (board.Pieces.Active==0 || Time.time-nextAction>.85f))StartCoroutine(Act(null));
        }

        IEnumerator Act(Move move)
        {
            if (busy) yield break;
            playingRival=move==null && !match.Human;
            if(move!=null && D.Ask!=null && match.Human)answerAt=Time.unscaledTime;
            playingAttack=false;
            comebackUntil=0;
            busy = true;
            LowerHand(false);
            var paid=Materials(move);
            shown=new[]{new View(D,0),new View(D,1)};
            if(paid!=null)
            {
                var show=shown[D.Player];
                foreach(var material in paid)
                {
                    show.Committed.Add(material.Id);
                    if(!extra || D.Player!=0)continue;
                    int i=show.Hand.FindIndex(c=>c.Id==material.Id);
                    if(i>=0)show.Offered[material.Id]=MaterialBox(HandSlot(0,show.Hand.Count,i,true).box,true);
                }
            }
            if(fusion!=null)
            {
                var cards=shown[0].Hand;
                for(int i=0;i<cards.Count;i++)
                {
                    var c=cards[i];
                    if(!fusion.Chosen.Contains(c) && c!=fusion.Spell)continue;
                    shown[0].Offered[c.Id]=FusionSlot(cards.Count,i,c!=fusion.Spell,true);
                }
            }
            held=selected?.Id;
            // A chosen lane is a destination. Start from there only if the player
            // has already dragged the preview out of the hand.
            heldZone=move?.A=="summon" && move.To==DropZone?DropZone:null;
            inspectNext=null;
            extra = false;
            ClearChoice();
            var before = D.Player;
            int turn=D.Turn;
            bool firstChoice=before==0 && D.Ask==null && move!=null && move.A!="finish";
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
            if(firstChoice)actedTurn=turn;
            playingAttack=events.Any(e=>e.E=="battle" && e.P==0);
            Persist();
            yield return ShowMove(events,before,paid);
            board.Sync();
            shown=null;
            for(int i=0;i<2;i++)targetLife[i]=D.Side[i].Life;
            if(D.Winner!=null)
            {
                // A lethal spell may deliver damage on the final playback frame.
                // Let the receipt land and the visible counter reach zero.
                float settled=Mathf.Max(lifeAt[0],lifeAt[1])+CountTime+.22f;
                yield return new WaitForSeconds(Mathf.Max(.88f,settled-Time.time));
            }
            else if(!match.Human)yield return new WaitForSeconds(.18f);
            else
            {
                // A burn or payment can finish the move. Let the counter
                // reach its new value before offering End turn.
                float arrival=Mathf.Max(lifeAt[0],lifeAt[1])+CountTime-Time.time;
                if(arrival>0)yield return new WaitForSeconds(arrival);
                else yield return null;
            }
            busy=false;
            if(guided)
            {
                if(move?.A=="attack")
                {
                    int damage=events.Where(e=>e.E=="life" && e.P==1).Sum(e=>-(e.By??0));
                    decisive=guideCard;
                    finishPower=null;
                    finishReason="You fused "+Short(match.Name(guideCard))+" and dealt "+damage+" damage.";
                    page=Page.Result;
                    Sound("win");
                    yield break;
                }
                guideCard=D.Side[0].Field.First(c=>c!=null && D.Info(c).Role=="fusion");
                showUntil=0;
            }
            Ready();
            // Leave time to read changed stats before another rival play covers them.
            if(playingRival && !match.Human && events.Any(e=>e.E=="spell" && e.P==1))
                nextAction=Mathf.Max(nextAction,effectStart+1.61f);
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
