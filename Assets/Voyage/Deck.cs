using System.Collections.Generic;
using UnityEngine;

public sealed partial class Court {
    void BuildIsland(Passage area) {
        root.name="Passage "+(area.id+1);
        foreach(var p in area.piers) {
            Box(p.at.x,p.at.z,p.w,1.1f,p.d,0,true,p.at.y);
        }
        foreach(var edge in area.lanes) {
            var ends=area.DeckEnds(edge.a,edge.b);
            var delta=ends.b-ends.a;
            var midpoint=(ends.a+ends.b)*.5f;
            var gameObject=new GameObject("Gangway");
            var t=gameObject.transform;
            t.SetParent(root.transform,false);
            t.rotation=Quaternion.LookRotation(delta,Vector3.up);
            t.position=midpoint-t.up*.135f;
            var collider=gameObject.AddComponent<BoxCollider>();
            collider.size=new Vector3(4.2f,.27f,delta.magnitude);
            field.Add(collider,false);
        }
        var elevated=new List<Bounds>();
        foreach(var item in area.cover) {
            var s=item.size;var p=item.at;
            Box(p.x,p.z,s.x,s.y,s.z,0,true,p.y+s.y);
            elevated.Add(new Bounds(p,s));
        }
        Physics.SyncTransforms();
        field.BakeCeiling(root.GetComponentsInChildren<BoxCollider>());
        field.Seal(elevated);
    }
}
public partial class Drift {
    bool AtSea=>court?.island!=null;
    void ChangeStage(Passage to) {
        if(fitting!=null) fitting.root.gameObject.SetActive(false);
        DropPodium();crew.Clear();me=null;opened=false;destination=0;
        notice=null;noticeTime=0;debugPanel=false;Time.timeScale=1;
        ArrayClear();dabs.Clear();blooms.Clear();ClearFeats();finishing=false;sendIn=0;
        sources=null;chartRefresh=0;current=-1;skyline=null;
        foreach(var pool in markers) pool.Clear();
        court.root.SetActive(false);
        court.Dispose();
        RaidReset();
        court=new Court(Tint(1),Tint(2),to,mapIndex);
        field=court.field;
        splashes?.Reset(field.a,field.b);
        if(to!=null && splashes!=null) {
            Shader.SetGlobalFloat("_Night",to.id switch {1=>.15f,2=>.02f,3=>.86f,4=>.5f,5=>.68f,_=>0});
            IslandArt.Scenery(court.root.transform,to);
        }
    }
}
