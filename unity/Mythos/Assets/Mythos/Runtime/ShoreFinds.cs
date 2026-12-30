using System.Collections.Generic;
using System.IO;
using System.IO.Compression;
using Mythos.Rules;
using UnityEngine;

namespace Mythos
{
    sealed partial class IslandView
    {
        readonly Mesh[] finds=new Mesh[7];
        MeshFilter heldFind;
        Vector3 findOrigin;
        float findStart,findSide;

        IEnumerable<int> LoadFinds()
        {
            var data=Resources.Load<TextAsset>("ShoreProps");
            using var zip=new GZipStream(new MemoryStream(data.bytes),CompressionMode.Decompress);
            using var r=new BinaryReader(new BufferedStream(zip,32768));
            if(r.ReadUInt32()!=0x3150534D || r.ReadByte()!=finds.Length)
                throw new InvalidDataException("Expected seven shore objects.");
            for(int j=0;j<finds.Length;j++)
            {
                int n=r.ReadUInt16(),triangles=r.ReadUInt16();
                var v=new Vector3[n];
                var normals=new Vector3[n];
                var colors=new Color32[n];
                for(int i=0;i<n;i++)
                {
                    // Blender is Z-up. Reverse the winding after swapping Y and Z.
                    int x=r.ReadInt16(),z=r.ReadInt16(),y=r.ReadInt16();
                    v[i]=new Vector3(x,y,z)*.0001f;
                    x=r.ReadSByte();z=r.ReadSByte();y=r.ReadSByte();
                    normals[i]=new Vector3(x,y,z).normalized;
                    colors[i]=new Color32(r.ReadByte(),r.ReadByte(),r.ReadByte(),r.ReadByte());
                }
                var indices=new int[triangles*3];
                for(int i=0;i<indices.Length;i+=3)
                {
                    indices[i]=r.ReadUInt16();
                    indices[i+2]=r.ReadUInt16();
                    indices[i+1]=r.ReadUInt16();
                }
                finds[j]=new Mesh { name="Shore "+j,vertices=v,normals=normals,colors32=colors,triangles=indices };
                meshes.Add(finds[j]);
                yield return j;
            }
            var display=new GameObject("Keepsake");
            display.transform.SetParent(transform,false);
            heldFind=display.AddComponent<MeshFilter>();
            var render=display.AddComponent<MeshRenderer>();
            render.sharedMaterial=townCloth;
            render.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;
            render.receiveShadows=false;
            display.SetActive(false);
        }

        public void Receive(int site)
        {
            if(!heldFind || site<0 || site>=finds.Length)return;
            heldFind.sharedMesh=finds[site];
            heldFind.gameObject.SetActive(true);
            findOrigin=Heroes[0].position;
            findStart=Time.time;
            findSide=Partner>0 && Partner<Heroes.Length && Heroes[Partner].position.x>findOrigin.x?-1:1;
            ShowFind();
        }

        void HideFind()
        {
            if(heldFind && heldFind.gameObject.activeSelf)heldFind.gameObject.SetActive(false);
        }

        // A single object comes from the traveler's wrist and settles back into
        // the satchel. The island clock, combat shortcuts and movement stay live.
        void ShowFind()
        {
            if(!heldFind || !heldFind.gameObject.activeSelf)return;
            float t=Time.time-findStart;
            if(t>=2.35f || Overview || Introduction || (Heroes[0].position-findOrigin).sqrMagnitude>.37f)
            {
                HideFind();
                return;
            }
            if(mapBlend>.035f)
            {
                findStart=Time.time;
                heldFind.transform.localScale=Vector3.one*.0001f;
                return;
            }
            float open=Motion.Ease(t,0,.51f),fold=Motion.Ease(t,1.86f,2.35f);
            float reach=open*(1-fold);
            var camera=Eye.transform;
            bool left=Vector3.Dot(Heroes[0].right,camera.right)*findSide<0;
            var wrist=actors[0].Receive(reach,left);
            float size=Eye.orthographicSize;
            var centre=Heroes[0].position+Vector3.up*.38f;
            // Hold the scale clear of the lantern at the shrine in the close view.
            float spread=heldFind.sharedMesh==finds[0]?Mathf.Lerp(.405f,.557f,nearBlend):.405f;
            var raised=centre+camera.right*(findSide*size*spread)+
                camera.up*(size*(.122f+.022f*Mathf.Sin(t*4)))-camera.forward*size*.73f;
            var at=Vector3.Lerp(Vector3.Lerp(wrist,centre,fold),raised,reach);
            var pose=Quaternion.Euler(7*Mathf.Sin(4*t),81*(1-open)-56*fold+13*Mathf.Sin(3*t),
                findSide*(10+15*(1-open)-11*fold));
            heldFind.transform.SetPositionAndRotation(at,camera.rotation*pose);
            float span=Mathf.Lerp(.217f,.32f,nearBlend);
            heldFind.transform.localScale=Vector3.one*(size*span*Mathf.Max(.0001f,reach));
        }
    }

    public sealed partial class MythosGame
    {
        // Same order as the seven objects in ShoreProps.
        static readonly string[] FindNames={
            "Dragon scale","Seed lantern","Sun compass","Winged bell",
            "Fairground ticket","Morning buns","Lantern"
        };
        int pressedVisit=-1,lastVisit=-1;
        bool revisiting;
        float visitUntil;

        string VisitHint(int site)
        {
            if(site==Campaign.Fairground)
            {
                if(campaign.TicketPunched)return "Ticket used at the bakery.";
                if(!QuayOpen)return "Duel station unavailable.";
                return campaign.ShowTicket?"Bakery at Duel station":"Take a ticket for the bakery.";
            }
            if(site==Campaign.NeonCity)
            {
                if(campaign.ShowTicket)return "Show your ticket at the bakery.";
                if(campaign.TicketPunched)return "Ticket accepted.";
                return campaign.Visited(site)?"Bakery visited.":"Visit the bakery.";
            }
            if(site>=StationSite)return campaign.Visited(site)?"Sight visited.":"Mark this sight as visited.";
            return FindNames[site];
        }

        string VisitReply(int site)
        {
            if(site<StationSite && revisiting && lastVisit==site)return FindNames[site];
            int total=StationSite+TerrainMap.Names.Length,visited=0;
            for(int i=0;i<total;i++)if(campaign.Visited(i))visited++;
            string progress=visited+"/"+total+" places visited";
            if(site>=StationSite)return TerrainMap.Names[site-StationSite]+"\n"+progress;
            if(site==Campaign.Fairground)
                return "Ticket collected · "+progress+"\n"+
                    (QuayOpen?"Visit the bakery at Duel station.":"Duel station unavailable.");
            if(site==Campaign.NeonCity && campaign.TicketPunched)return "Ticket accepted · Morning buns\n"+progress;
            return FindNames[site]+"\n"+progress;
        }

        string VisitLabel(int site)
        {
            if(site<0 || island.Path.Count>0 || campaign.Grace<11.99f || campaign.Over)return null;
            if(FindBaker(site))return island.Overview?"Walk to baker":"Find baker";
            if(site==Campaign.NeonCity && campaign.ShowTicket)return "Show ticket";
            if(!campaign.Visited(site))return site switch {
                Campaign.Fairground=>"Take ticket",
                Campaign.NeonCity=>"Visit bakery",
                _=>site<StationSite?"Inspect":"Mark visited"
            };
            return site<StationSite && Time.unscaledTime>=visitUntil?"Look again":null;
        }

        // Leave one thumb free for each action. A passing rival must never
        // turn the ticket control into a challenge between press and release.
        Rect VisitButton => new Rect(w*.5f-521,h-120,148,108);
        Rect DuelButton => new Rect(w*.5f+373,h-120,148,108);
        bool FindBaker(int site) => site==Campaign.Fairground && campaign.ShowTicket && QuayOpen;

        // The loaves in storefront(10) are also a target. Don't put the label
        // over pedestrians, and give a passing duelist's crest priority.
        Rect BakeryWindow()
        {
            var window=MapPosition(new Vector3(-17.54f,1.43f,1.62f));
            return Square(window.x,window.y,Mathf.Max(82,h*.5f/board.Eye.orthographicSize));
        }

        bool PressVisit(Vector2 point)
        {
            // The closest rival can change between press and release.
            pressedVisit=-1;
            int site=ShoreLocation().Site;
            if(VisitLabel(site)==null)return false;
            bool shop=!island.Overview && IslandView.AtStation(campaign);
            if(!VisitButton.Contains(point) && !(shop && BakeryWindow().Contains(point) && RivalAt(point)<0))return false;
            pressedVisit=site;
            return true;
        }

        void VisitMessage(int site)
        {
            var box=new Rect(w*.5f-204,h-204,408,83);
            Fill(box,Opacity(Carbon,.66f),22);
            Text(Inset(box,11),VisitReply(site),22,White,TextAnchor.MiddleCenter,normal,fit:true);
        }

        void VisitControl(int site,bool shop)
        {
            if(campaign.Grace<11.99f || island.Path.Count>0)return;
            if(Time.unscaledTime<visitUntil && lastVisit==site)
                VisitMessage(site);
            if(VisitLabel(site) is string label)
            {
                bool hit=ShoreButton(VisitButton,VisitSign(site),label,true);
                if(shop && Tap(BakeryWindow()))hit=true;
                if(hit && pressedVisit==site)Explore(site);
            }
        }

        void Explore(int site)
        {
            if(VisitLabel(site)==null)return;
            if(FindBaker(site))
            {
                warnedSite=-1;
                showSights=false;
                if(island.Overview)ChooseSite(StationSite);
                else island.Overview=true;
                Sound("tap");
                return;
            }
            bool first=campaign.Visit(site);
            if(first)SaveIsland();
            revisiting=!first;
            island.Overview=false;
            island.Receive(site);
            lastVisit=site;
            visitUntil=Time.unscaledTime+3.9f;
            Sound("card_pick");
        }
    }
}
