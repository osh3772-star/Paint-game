using UnityEngine;
using static UnityEngine.Vector3;

internal static partial class IslandArt {
    public static Transform Buoy(Transform parent) {
        var m=new EnamelMesh();
        m.Barrel(zero,up*.23f,.31f,.42f,dark,12);
        m.Barrel(up*.23f,up*.48f,.43f,.29f,sun,12);
        m.Barrel(up*.48f,up*.57f,.3f,.2f,ivory,12);
        m.Barrel(up*.56f,up*.93f,.21f,.12f,red,9);
        m.Globe(up*.96f,one*.16f,neon,10);
        m.Hoop(up*.21f,.64f,.072f,neon,32,8);
        return m.Build(parent,"Courier buoy");
    }
    public static void Pennant(Transform parent,Vector3 at) {
        var m=new EnamelMesh();
        m.Barrel(zero,up*.76f,.08f,.08f,dark,6);
        m.Globe(up*.86f,new(.167f,.24f,.167f),neon,6);
        m.Build(parent,"Corner",at);
    }
    public static void Goal(Transform parent,Vector3 at,Color team) {
        var m=new EnamelMesh();
        m.Hoop(up*.023f,2.13f,.22f,ivory,48,8);
        m.Hoop(up*.022f,1.84f,.064f,neon,40);
        for(int i=-1;i<=1;i+=2) {
            var a=right*(2.2f*i);
            m.Barrel(a,a+up*3,.112f,.11f,dark,8);
            m.Globe(a+up*3,one*.24f,neon,8);
            m.Brick(a+up*2.76f-right*.31f*i,new(.68f,.3f,.22f),ivory);
        }
        m.Build(parent,"Uprights",at);
        Ring(parent,at,2.36f,0xffffff,8,.24f).GetComponent<MeshRenderer>().sharedMaterial=Coat.Get(team);
    }
}
