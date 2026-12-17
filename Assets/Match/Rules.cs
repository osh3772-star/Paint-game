using System;
[Serializable] public class Kit {
    public string title,en;
    public int kind,volley;
    public float period,cost,radius,range,spread,power,wind;
}
[Serializable] public class Rules {
    public float duration,countdown,respawn,capacity;
    public float walk,swim,crawl,slow,strafe,climb,crest,jump,gravity,accel,airAccel,switchDelay,refill,dryRefill,burn;
    public float regeneration,recovery,shieldTime,protectedZ,spawnZ,dropY;
    public float seedCost,seedRadius,seedPower,seedTravel,seedReach,burstCells,burstRadius,burstPower,burstSpan,flyTime,flyHeight;
    public int burstCount;
    public float carryWalk,carryShield,carryDamage;
    public Kit[] kits;
}
