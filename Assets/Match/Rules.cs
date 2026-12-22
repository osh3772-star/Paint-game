using System;
// A weapon's own trick. Its note says what gain, time, limit and reach do.
[Serializable] public class Perk {public string title,en,note,noteEn;public float gain,time,limit,reach;}
// A thrown skill or an ultimate. cells: paint that fills the gauge. wind: fuse or wind-up. hold: seconds it stays.
// rate: seconds between beats, or units per second. edge: small damage, or the share that still gets through.
[Serializable] public class Skill {
    public string title,en,note,noteEn;
    public float cells,cost,radius,power,time,reach,speed,width,rate,hold,wind,edge;
    public int count;
}
[Serializable] public class Kit {
    public string title,en;
    public int kind,volley;
    public float period,cost,radius,range,spread,power,wind,fan,altPeriod,altRange;
    // tight: cone of the first shot, spread: cone after bloom. bloomUp per shot, recover per second.
    // stride: walking speed while firing. full / fade: distance with full damage, share left at the end.
    // rest: pause before the tank refills. flight: drop speed in metres per second (picture only).
    // quick: share of the period between the fast beats of a burst. finish: power of a combo's last hit.
    public float tight,bloomUp,recover,stride,full,fade,rest,flight,quick,finish;
    public int sub,ult;
    public Perk perk,altPerk;
}
[Serializable] public class Rules {
    public float duration,countdown,respawn,capacity;
    public float walk,swim,crawl,slow,strafe,climb,crest,jump,gravity,accel,airAccel,switchDelay,refill,dryRefill,burn;
    public float regeneration,recovery,shieldTime,protectedZ,spawnZ,dropY;
    public float flyTime,flyHeight;
    // refill is the rate after soakTime seconds under ink, refillStart the rate on entry.
    public float refillStart,soakTime,seedRest,airSpread,blastCore,blastEdge,shake,frameGive;
    // jumpCut: gravity multiplier after the button is let go on the way up, so a tap is a hop.
    // fall: gravity multiplier on the way down. glide: speed a leap out of ink may keep in the air.
    // turnBoost: extra braking when the stick is thrown the other way. inkGrace: seconds a swimmer
    // survives over a pinhole in the paint.
    public float jumpBuffer,coyote,jumpCut,fall,turnBoost,glide,inkGrace;
    public float carryWalk,carryShield,carryDamage;
    public Kit[] kits;
    public Skill[] subs,ults;
    public int SubOf(Pilot p)=>p.subLook==0?kits[p.kit].sub:p.subLook-1;
}
