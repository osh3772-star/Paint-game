using UnityEngine;
using System.Collections.Generic;
public sealed partial class Court {
    public readonly GameObject root=new GameObject("Arena");
    public readonly InkField field;
    readonly List<Bounds> blocked=new();
    public readonly Passage island;
    public readonly int arena;
    public Court(Color a,Color b,Passage passage=null,int layout=0) {
        field=new InkField(a,b);island=passage;arena=layout;
        if(passage!=null) {BuildIsland(passage);return;}
        Box(0,0,36,1,54,0,true,0);
        if(layout>0) OtherArena(layout);
        else BaseLayout();
        Physics.SyncTransforms();
        field.Seal(blocked);
    }
    void BaseLayout() {
        for(int sign=-1;sign<=1;sign+=2) {
            Box(0,sign*11,8,2.5f,4);
            Ramp(0,sign*15.5f,6,2.5f,5,sign);
            Box(sign*10,sign*5,5,2,8);
            Ramp(sign*10,sign*11,5,2,4,sign);
            Box(-sign*11,sign*14,4,1.35f,3);
            Box(sign*6,sign*20,3,1.2f,2);
            Box(-sign*6,sign*6,3,1.5f,2);
            Box(sign*15,-sign*1,2,1.65f,4,0,false);
            for(int i=0;i<5;i++) Box(sign*5.75f,sign*(12.45f-i*.6f),2.5f,(i+1)*.25f,.6f);
        }
        Box(0,0,4,1.7f,4);
    }
    void Ramp(float x,float z,float w,float rise,float run,float sign) {
        float angle=Mathf.Atan2(rise,run)*Mathf.Rad2Deg*sign;
        Box(x,z,w,.25f,Mathf.Sqrt(run*run+rise*rise),angle,true,rise*.5f);
    }
    void Box(float x,float z,float w,float h,float d,float angle=0,bool paint=true,float top=-1) {
        var go=new GameObject(paint?"Ceramic":"Steel");
        var t=go.transform;t.SetParent(root.transform,false);
        t.rotation=Quaternion.Euler(angle,0,0);
        t.position=new Vector3(x,top<0?h:top,z)-t.up*h*.5f;
        var box=go.AddComponent<BoxCollider>();
        box.size=new Vector3(w,h,d);
        if(field.faces.Count!=0) blocked.Add(new Bounds(new Vector3(x,0,z),new Vector3(w,1,d*Mathf.Cos(angle*Mathf.Deg2Rad))));
        if(paint) field.Add(box,top!=0 && angle==0);
        else {
            var steel=GameObject.CreatePrimitive(PrimitiveType.Cube);
            steel.GetComponent<Collider>().enabled=false;
            steel.transform.SetParent(t,false);steel.transform.localScale=box.size;
            steel.GetComponent<Renderer>().sharedMaterial=Coat.Get(new Color(.13f,.17f,.23f));
        }
    }
    public void Dispose() {field.Dispose();Object.Destroy(root);}
}
