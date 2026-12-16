using UnityEngine;

public struct Orders {
    public Vector2 move,look;
    public bool jump,shoot,dive,sub,special,chart,center;
    public int ping,travel;
}
public enum Form : byte { Walk, Skim, Flow, Climb, Slowed }
public class Pilot {
    public int id, team, kit;
    public string name;
    public float yaw, pitch=14, vertical,tank,hp=100,cooldown,lockout,grace;
    public CharacterController body;
    public Transform root, walker, drop;
    public Vector3 velocity; public Vector3 Pos=>root.position;
    public Quaternion Facing=>Quaternion.Euler(0,yaw,0);
    public Quaternion Aim=>Quaternion.Euler(pitch,yaw,0);
    public Vector3 Eye=>Pos+Vector3.up*1.19f;
    public Form form;
    public bool Diving=>form==Form.Flow || form==Form.Climb || form==Form.Skim;
    public bool Hidden=>form==Form.Flow && velocity.sqrMagnitude<.5f;
    public bool grounded;
    public int ground;
    public int shot,rounds,previousPoints,signal;
    public float meter,charge,signalTime,subtime,flight;
    public Vector3 tip,from,to;
    public bool held;
    public int points,outs,assists,uses,downs;
    public bool left,correct;
    public Vector3 lastPoint;
    public float lastMove;
    public int killer=-1;
    public float dead,shield,hurt,hit,flash;
    public float[] recent=new float[8];
    public bool Alive=>dead<=0;
    public bool firing;
    public Pilot(int seat,int t,Transform parent,Color color,Rules rules) {
        id=seat;team=t;name="P"+(id+1);
        root=new GameObject(name).transform;
        root.SetParent(parent,false);
        root.gameObject.layer=8;
        body=root.gameObject.AddComponent<CharacterController>();
        body.height=1.62f;body.center=Vector3.up*.81f;body.radius=.35f;
        body.skinWidth=.035f;body.stepOffset=.32f;body.slopeLimit=49;
        tank=rules.capacity;
        walker=Model(PrimitiveType.Capsule,root,new Vector3(.72f,.81f,.72f),color);
        drop=Model(PrimitiveType.Sphere,root,new Vector3(.78f,.39f,1.04f),color);
        drop.gameObject.SetActive(false);
    }
    static Transform Model(PrimitiveType type,Transform root,Vector3 scale,Color tint) {
        var g=GameObject.CreatePrimitive(type);
        g.GetComponent<Collider>().enabled=false;
        g.transform.SetParent(root,false);
        g.transform.localScale=scale;
        g.transform.localPosition=Vector3.up*(type==PrimitiveType.Sphere?.2f:.81f);
        g.GetComponent<Renderer>().sharedMaterial=Coat.Get(tint);
        return g.transform;
    }
    public void Warp(Vector3 p) {
        body.enabled=false;root.position=p;body.enabled=true;
        vertical=0;velocity=Vector3.zero;form=Form.Walk;body.height=1.62f;body.center=Vector3.up*.81f;
    }
    public void Show(float dt) {
        root.rotation=Facing;
        walker.gameObject.SetActive(!Diving);
        drop.gameObject.SetActive(Diving);
        var scale=Hidden?.04f:form==Form.Flow?.56f:1;
        drop.localScale=Vector3.Lerp(drop.localScale,new Vector3(.78f,.39f,1.04f)*scale,1-Mathf.Exp(-18*dt));
        drop.localRotation=Quaternion.Euler(form==Form.Climb?-85:0,0,0);
    }
    public void Move(Orders input,InkField field,Rules r,float dt) {
        yaw+=input.look.x;
        pitch=Mathf.Clamp(pitch-input.look.y,-60,71);
        if(input.center) pitch=14;
        var wish=Facing*new Vector3(input.move.x,0,input.move.y);
        grounded=Physics.Raycast(Pos+Vector3.up*.25f,Vector3.down,out var floor,.42f,1)&&vertical<=0;
        ground=grounded?field.Read(floor):0;
        grace=grounded?.09f:grace-dt;
        var old=form;
        form=ground!=0 && ground!=team?Form.Slowed:Form.Walk;
        bool diving=input.dive && form!=Form.Slowed;
        if(diving) {
            form=ground==team?Form.Flow:Form.Skim;
            var forward=Facing*Vector3.forward;
            if(input.move.y>.15f && Physics.Raycast(Pos+Vector3.up*.44f,forward,out var wall,.82f,1)
                && Mathf.Abs(wall.normal.y)<.3f && field.Read(wall)==team) {
                form=Form.Climb;
                wish=Vector3.ProjectOnPlane(wish,wall.normal)*.45f-wall.normal*.17f;
                vertical=r.climb;
            } else if(old==Form.Climb) {
                vertical=r.crest;
                velocity=forward*r.walk;
            }
        }
        bool wasDive=old==Form.Flow||old==Form.Climb||old==Form.Skim;
        if(wasDive!=Diving) {
            lockout=r.switchDelay;
            body.height=Diving?.73f:1.62f;
            body.center=Vector3.up*body.height*.5f;
        }
        lockout-=dt;
        if(form!=Form.Climb) {
            if(grounded && vertical<=0) vertical=-2;
            if(input.jump && grace>0) {vertical=r.jump;grace=0;}
            vertical=Mathf.Max(-32,vertical-r.gravity*dt);
        }
        float speed=form switch {
            Form.Flow=>r.swim, Form.Skim=>r.crawl,Form.Slowed=>r.slow,
            Form.Climb=>r.climb,_=>input.shoot?r.strafe:r.walk};
        velocity=Vector3.MoveTowards(velocity,wish*speed,dt*(grounded||form==Form.Climb?r.accel:r.airAccel));
        body.Move((velocity+Vector3.up*vertical)*dt);
    }
}

