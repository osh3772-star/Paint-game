using System;
[Serializable] public class Kit {
    public string title;
    public float period, cost, radius, range, spread, power;
}
[Serializable] public class Rules {
    public float duration,countdown,respawn,capacity;
    public Kit[] kits;
}
