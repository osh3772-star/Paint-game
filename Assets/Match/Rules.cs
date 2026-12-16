using System;
[Serializable] public class Kit {
    public string title;
    public float period,cost,radius,range,spread,power;
}
[Serializable] public class Rules {
    public float duration,countdown,respawn,capacity;
    public float walk,swim,crawl,slow,strafe,climb,crest,jump,gravity,accel,airAccel,switchDelay,refill,dryRefill,burn;
    public float regeneration,recovery,shieldTime,protectedZ,spawnZ,dropY;
    public Kit[] kits;
}
