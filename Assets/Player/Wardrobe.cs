using UnityEngine;

// Slots store choices. A player contains one head shell, one active hairstyle and exactly one top.
public static class Wardrobe {
    static readonly string[] body={"Inkling","InklingVariant","Octoling"};
    static readonly string[] cut={"locks-gold","locks-ivory","locks-violet","hair-bob","hair-long","hair-spiky","hair-twintail"};
    static readonly string[] top={"shirt-coral","shirt-reef","shirt-dune","outfit-hoodie","outfit-jacket","outfit-sailor","outfit-sport"};
    public static string Body(Outfit o)=>body[o.body];
    public static string Hair(Outfit o)=>cut[o.hair==0?o.body:o.hair+2];
    public static string Top(Outfit o)=>top[o.clothes==0?o.body:o.clothes+2];
    public static string Fit(Outfit o)=>o.hat switch {
        1=>o.phones==0?"Hat":"HatPhones",
        2=>o.phones==0?"Helm":"HelmPhones",
        _=>o.phones==0?"Bare":"Phones"
    };
    public static CastRig Make(Transform parent,Color team,Outfit o) {
        team.a=.54f;
        var rig=new CastRig(Body(o),parent,team,o.tone);
        var head=rig["Head"].Mount();
        CastRig.Wear(Hair(o),Fit(o),head,team);
        if(o.hat!=0)CastRig.Wear(o.hat==1?"cap-snapback":"helmet-horn","Bare",head,Color.clear);
        if(o.phones!=0)CastRig.Wear(o.phones==1?"headphones-pink":"headphones-dj",o.hat==0?"Bare":"Hat",head,Color.clear);
        if(o.glasses!=0)CastRig.Wear(o.glasses==1?"glasses-round":"glasses-star","Bare",head,Color.clear);
        rig.Dress(Top(o),team);
        return rig;
    }
}
