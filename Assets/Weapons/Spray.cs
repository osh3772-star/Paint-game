using UnityEngine;
public partial class Drift {
    readonly RaycastHit[] strikes=new RaycastHit[16];
    void Spray(Pilot p) {
        var kit=cfg.kits[p.kit];
        if(p.tank<kit.cost) return;
        p.cooldown=kit.period;
        if(!(p==me && infinite)) p.tank-=kit.cost;
        var origin=p.Eye;
        var aim=Quaternion.LookRotation(Shoulder.Target(p,kit.range)-origin);
        Vector2 spread=Random.insideUnitCircle*kit.spread;
        var dir=aim*Quaternion.Euler(spread.x,spread.y,0)*Vector3.forward;
        audioBank.Play(Cue.Spray,p.Pos,p==me?.9f:.46f);
        float reach=kit.range;
        bool surface=Physics.Raycast(origin,dir,out var hit,reach,1);
        if(surface) reach=hit.distance;
        Pilot target=null;
        int n=Physics.SphereCastNonAlloc(origin,.13f,dir,strikes,reach,1<<8);
        for(int i=0;i<n;i++) {
            if(strikes[i].distance>=reach) continue;
            foreach(var q in crew) if(q.body==strikes[i].collider && q.team!=p.team && q.Alive) {
                target=q;reach=strikes[i].distance;break;
            }
        }
        if(target!=null) Hurt(target,p,kit.power);
        else if(surface) {
            p.points+=field.Splat(hit,p.team,kit.radius);
            audioBank.Play(Cue.Plop,hit.point,.57f);
        }
        if(Physics.Raycast(p.Pos+Vector3.up*.38f,Vector3.down,out var drip,.84f,1))
            p.points+=field.Splat(drip,p.team,.49f);
    }
}
