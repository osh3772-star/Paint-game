using UnityEngine;

// Slots store choices. A player contains one head shell, one active hairstyle and exactly one top.
public static class Wardrobe {
    static readonly string[] body={"Inkling","InklingVariant","Octoling","Popo"};
    static readonly string[] cut={"locks-gold","locks-ivory","locks-violet","hair-bob","hair-long","hair-spiky","hair-twintail","locks-popo"};
    static readonly string[] top={"shirt-coral","shirt-reef","shirt-dune","outfit-hoodie","outfit-jacket","outfit-sailor","outfit-sport","outfit-popo"};
    public static string Body(Outfit o)=>body[o.body];
    public static string Hair(Outfit o)=>cut[o.body==3?7:o.hair==0?o.body:o.hair+2];
    public static string Top(Outfit o)=>top[o.body==3?7:o.clothes==0?o.body:o.clothes+2];
    public static string Fit(Outfit o)=>o.body==3?o.hat==0?"Bare":"Hat":o.hat switch {
        1=>o.phones==0?"Hat":"HatPhones",
        2=>o.phones==0?"Helm":"HelmPhones",
        _=>o.phones==0?"Bare":"Phones"
    };
    public static CastRig Make(Transform parent,Color team,Outfit o) {
        team.a=.54f;
        var rig=new CastRig(Body(o),parent,team,o.tone);
        var head=rig["Head"].Mount();
        // Scale the skull after creating the socket so all fitted parts follow it.
        rig["Head"].bone.localScale*=1.035f;
        rig.BindHair(CastRig.Wear(Hair(o),Fit(o),head,team));
        // Popo's crest is wider than a head of hair: hats perch on top of it, headphones go around it.
        void Put(string id,string fit,Vector3 at,float scale) {
            var t=CastRig.Wear(id,fit,head,Color.clear);
            if(o.body==3) {t.localPosition=at;t.localScale=Vector3.one*scale;}
        }
        if(o.hat!=0)Put(o.hat==1?"cap-snapback":"helmet-horn","Bare",o.hat==1?new Vector3(0,.235f,.02f):new Vector3(0,.215f,-.01f),o.hat==1?1.02f:1.04f);
        if(o.phones!=0)Put(o.phones==1?"headphones-pink":"headphones-dj",o.hat==0||o.body==3?"Bare":"Hat",new Vector3(0,.035f,-.035f),1.12f);
        if(o.glasses!=0)Put(o.glasses==1?"glasses-round":"glasses-star","Bare",new Vector3(0,-.012f,.035f),1.16f);
        rig.Dress(Top(o),team);
        return rig;
    }
}
