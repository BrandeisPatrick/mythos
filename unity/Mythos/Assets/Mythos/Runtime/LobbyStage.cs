using Mythos.Rules;
using UnityEngine;

namespace Mythos
{
    public sealed partial class Board
    {
        string lobbyKey;
        Transform champion;
        Transform arena;
        Renderer lobbySky;
        public bool LobbyVisible => stage && lobbyKey!=null && arena && arena.childCount>0 &&
            champion && champion.childCount>0;

        public void HideLobby()
        {
            if(lobbyKey!=null && stage && stage.gameObject.activeSelf)stage.gameObject.SetActive(false);
        }

        public void Lobby(Art pictures,string deck)
        {
            if(!stage || lobbyKey!=deck)
            {
                ResetTable();
                duel=null;
                art=pictures;
                lobbyKey=deck;
                var info=Book.Data.Map("decks").Map(deck);
                stage=new GameObject("Duel lobby").transform;
                stage.SetParent(transform,false);
                arena=new GameObject(info.Text("place")).transform;
                arena.SetParent(stage,false);
                arena.localRotation=Quaternion.Euler(0,180,0);
                Pieces.Spawn("grounds/"+info.Text("ground"),arena);
                Shader.SetGlobalFloat(TableLight,.2f);
                Shader.SetGlobalFloat(CastShadows,1);
                ColorUtility.TryParseHtmlString(info.Text("color"),out var hue);
                Shader.SetGlobalColor(TableHue,hue);
                string id=info.Text("ace");
                var monster=Book.Monsters.Find(m=>m.Slug==id && !m.Old);
                champion=new GameObject(id).transform;
                champion.SetParent(stage,false);
                var box=monster.Data.Map("look");
                float high=(float)(double)monster.Data.List("max")[2];
                float wide=(float)box.Number("wide");
                float length=(float)box.Number("deep");
                float size=Mathf.Min(3.47f/Mathf.Max(1.5f,high),5.85f/Mathf.Max(wide,length));
                if(id=="clubossus")size*=.84f;
                champion.localScale=Vector3.one*size;
                champion.localRotation=Quaternion.Euler(0,167,0);
                champion.localPosition=new Vector3(0,.11f,0);
                Pieces.Spawn("monsters/"+id,champion);
                lobbySky=Plane("Sky",new Vector3(0,9,82),220,123,Color.white);
                lobbySky.transform.rotation=Quaternion.identity;
                lobbySky.sharedMaterial.mainTexture=art.Get("lit_"+deck.ToLowerInvariant());
            }
            // Browsing the album may evict the sky of a hidden lobby.
            if(!stage.gameObject.activeSelf)
                lobbySky.sharedMaterial.mainTexture=art.Get("lit_"+deck.ToLowerInvariant());
            if(!stage.gameObject.activeSelf)stage.gameObject.SetActive(true);
            const float span=7.82f,lift=.55f;
            Eye.fieldOfView=Mathf.Rad2Deg*2*Mathf.Atan(span/26);
            Eye.transform.rotation=Quaternion.Euler(10,0,0);
            Eye.transform.position=-Eye.transform.forward*13+Vector3.up*lift;
        }
    }
}
