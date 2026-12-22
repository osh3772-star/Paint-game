using UnityEngine;

public struct Orders {
    public Vector2 move,look;
    public bool jump,jumpHeld,shoot,dive,sub,special,chart,center;
    public int ping,travel;
}
public enum Form : byte { Walk, Skim, Flow, Climb, Slowed, Tumble, Spin }
public class Pilot {
    public int id, team, kit;
    public string name;
    public float yaw, pitch=14, vertical,tank,hp=100,cooldown,lockout,grace;
    public CharacterController body;
    public Transform root, walker, drop;
    public Vector3 velocity; public Vector3 Pos=>root.position;
    public Quaternion Facing=>Quaternion.Euler(0,yaw,0);
    public Quaternion Aim=>Quaternion.Euler(pitch,yaw,0);
    public float eyeHeight=1.19f;
    public Vector3 Eye=>Pos+Vector3.up*eyeHeight;
    public Form form;
    public bool Diving=>form==Form.Flow || form==Form.Climb || form==Form.Skim;
    public bool Hidden=>form==Form.Flow && velocity.sqrMagnitude<.5f;
    public bool grounded,localView;
    public int ground;
    public int shot,rounds,previousPoints,signal;
    public float meter,charge,signalTime,subtime,flight;
    public Vector3 tip,from,to;
    public bool held;
    public int activeTool=-1;
    // Weapon state that never leaves the machine that runs the weapon.
    public float bloom,rest,soak,dry;
    // Where the last packet put another player. The picture catches up between packets.
    public float turnTo,tiltTo,pace;
    public int combo;
    // Counters travel instead of timers, so a lost packet cannot swallow a hit.
    public int hits,wounds,foe=-1;
    // The ultimate in progress: which one, how long it has run and how much is left.
    public int cast=-1;
    public float castAge,castLeft;
    // Perks. beats: hits in a row. rush: roller momentum. stored: time a charge has spent under ink.
    // guard: what is left of the parasol. volley: rounds of the running burst. steady: straight shots after a tumble.
    public int beats,beatSeen,volley,tumbles;
    public float beatFor,rush,stored,guard=1,mend,steady,mire;
    float tumble,tumbleRest,bounceRest;
    Vector3 way;
    // Push from outside: a wave, a lunge, a shell. Fades by itself.
    public Vector3 shove;
    public bool Casting(int kind)=>cast==kind && castLeft>0;
    // Picture only: which way the last blow pushes the body.
    internal int Rolls(int limit)=>tumbleRest>0?Mathf.Max(0,limit-tumbles):limit;
    internal int flinched,bumps;internal Vector3 jolt,skipped;
    public int points,outs,assists,uses,downs;
    public bool left,correct;
    public Vector3 lastPoint;
    public float lastMove;
    public int killer=-1;
    public float dead,shield,hurt,flash;
    public float[] recent=new float[8];
    public bool Alive=>dead<=0;
    public bool firing,showingWarning,carrying;
    public Performer art;
    int finish;
    public bool AlternateWeapon=>kit switch {5=>(finish&1)!=0,7=>(finish&2)!=0,0=>(finish&4)!=0,_=>false};
    public int subLook {get;private set;}
    public void ApplyWeaponStyle(int code) {
        var look=Outfit.Read(code);
        finish=look.finish;subLook=look.sub;
        if(art is CrewPilot pilot)pilot.ChangeFinish(look.finish);
    }
    public Pilot(int seat,int t,Transform parent,Color color,Rules rules,int style=0,bool companion=false,bool machine=false) {
        var look=Outfit.Read(style);finish=look.finish;subLook=look.sub;
        id=seat;team=t;name="P"+(id+1);
        root=new GameObject(name).transform;
        root.SetParent(parent,false);
        root.gameObject.layer=8;
        body=root.gameObject.AddComponent<CharacterController>();
        body.height=1.62f;body.center=Vector3.up*.81f;body.radius=.35f;
        body.skinWidth=.035f;body.stepOffset=.32f;body.slopeLimit=49;
        tank=rules.capacity;
        if(!machine && SystemInfo.graphicsDeviceType!=UnityEngine.Rendering.GraphicsDeviceType.Null)
            art=companion?new Pico(this,color,style):new CrewPilot(this,color,style,rules);
    }
    public void Warp(Vector3 p) {
        body.enabled=false;root.position=p;body.enabled=true;
        vertical=want=wet=tumble=0;rising=false;velocity=shove=Vector3.zero;form=Form.Walk;body.height=1.62f;body.center=Vector3.up*.81f;
    }
    public void Show(float dt) {
        root.rotation=Facing;
        if(art==null) return;
        bool swim=Diving && flight<=0;
        bool reveal=swim && (!Hidden || localView);
        bool stand=!swim && form!=Form.Spin;
        if(walker.gameObject.activeSelf!=stand)walker.gameObject.SetActive(stand);
        if(drop.gameObject.activeSelf!=reveal)drop.gameObject.SetActive(reveal);
        art.Animate(dt);
    }
    // Known only to the machine that moves this pilot.
    float want,wet;
    bool rising;
    public void Move(Orders input,InkField field,Rules r,float dt) {
        if(Casting(2)) input.look*=r.ults[2].edge;
        yaw+=input.look.x;
        pitch=Mathf.Clamp(pitch-input.look.y,-60,71);
        if(input.center) pitch=14;
        var wish=Facing*new Vector3(input.move.x,0,input.move.y);
        grounded=Physics.Raycast(Pos+Vector3.up*.25f,Vector3.down,out var floor,.42f,1)&&vertical<=0;
        ground=grounded?field.Read(floor):0;
        grace=grounded?r.coyote:grace-dt;
        want=input.jump?r.jumpBuffer:want-dt;
        wet=grounded && ground==team?r.inkGrace:wet-dt;
        var old=form;
        form=ground!=0 && ground!=team?Form.Slowed:Form.Walk;
        shove=Vector3.MoveTowards(shove*Mathf.Exp(-5*dt),Vector3.zero,3*dt);
        mire-=dt;steady-=dt;tumbleRest-=dt;
        bool whale=Casting(2),spin=Casting(6) && castAge>=r.ults[6].wind;
        var perk=r.kits[kit].perk;
        if(kit==6 && !spin && want>0 && grace>0 && input.shoot && wish.sqrMagnitude>.09f && tumble<=0 && tank>=6 &&
           (tumbles<perk.limit || tumbleRest<=0)) {
            if(tumbleRest<=0) tumbles=0;
            tumble=perk.time;tumbles++;tumbleRest=perk.time+.75f;way=wish.normalized;
            want=0;tank-=6;lockout=perk.time;
        }
        bool rolling=tumble>0;
        if(rolling) {tumble-=dt;form=Form.Tumble;wish=way;if(tumble<=0) steady=.9f;}
        else if(spin) {
            // The shell keeps its own heading and is steered toward the view, so a bounce never turns the camera.
            var goal=(Facing*new Vector3(input.move.x*.8f,0,1)).normalized;
            bounceRest-=dt;
            way=old!=Form.Spin?goal:Vector3.RotateTowards(way,goal,(bounceRest>0?.5f:4.6f)*dt,0);
            form=Form.Spin;wish=way;
        }
        bool diving=input.dive && form!=Form.Slowed && !rolling && !spin && !whale;
        if(diving) {
            form=ground==team || old==Form.Flow && grounded && ground==0 && wet>0?Form.Flow:Form.Skim;
            var forward=Facing*Vector3.forward;
            if(input.move.y>.15f && Physics.Raycast(Pos+Vector3.up*.44f,forward,out var wall,.82f,1)
                && Mathf.Abs(wall.normal.y)<.3f && field.Read(wall)==team) {
                form=Form.Climb;
                wish=Vector3.ProjectOnPlane(wish,wall.normal)*.45f-wall.normal*.17f;
                vertical=r.climb;
            } else if(old==Form.Climb) {
                // Over the top with the stick forward. Letting go of the stick just lets go.
                if(input.move.y>.15f) {vertical=r.crest;velocity=forward*r.walk;}
                else vertical=Mathf.Min(vertical,0);
            }
        } else if(old==Form.Climb) vertical=Mathf.Min(vertical,r.climb*.3f);
        bool wasDive=old==Form.Flow||old==Form.Climb||old==Form.Skim;
        if(wasDive!=Diving) {
            lockout=r.switchDelay;
            body.height=Diving?.73f:1.62f;
            body.center=Vector3.up*body.height*.5f;
        }
        lockout-=dt;
        float sink=vertical;
        if(form!=Form.Climb) {
            if(grounded && vertical<=0) vertical=-2;
            // A press shortly before touching down still counts.
            if(want>0 && grace>0) {vertical=r.jump;grace=want=0;rising=true;}
            float before=vertical;
            if(vertical<=0) rising=false;
            vertical=Mathf.Max(-32,vertical-r.gravity*(vertical<=0?r.fall:rising && !input.jumpHeld?r.jumpCut:1)*dt);
            // The mean of both speeds gives the same jump at every frame rate.
            sink=(before+vertical)*.5f;
            // Follow the slope down instead of stepping off it every other frame.
            if(grounded && before<=0 && floor.normal.y>.62f)
                sink+=Mathf.Min(0,-(floor.normal.x*velocity.x+floor.normal.z*velocity.z)/floor.normal.y);
        } else rising=false;
        var flat=new Vector2(velocity.x,velocity.z);
        float strafe=kit<r.kits.Length && r.kits[kit].stride>0?r.kits[kit].stride:r.strafe;
        float speed=form switch {
            Form.Flow=>r.swim,
            // A leap keeps the speed of the swim but never gains any.
            Form.Skim=>grounded?r.crawl:Mathf.Max(r.crawl,Mathf.Min(flat.magnitude,r.glide)),
            Form.Slowed=>r.slow,Form.Climb=>r.climb,Form.Tumble=>perk.reach/perk.time,Form.Spin=>r.ults[6].speed,
            _=>whale?r.ults[2].speed:input.shoot && tank>1?strafe:input.shoot?r.strafe:r.walk};
        if(kit==1 && form==Form.Walk && input.shoot) speed*=1+perk.gain*rush;
        if(mire>0 && !rolling) speed*=r.subs[4].edge;
        if(carrying && !Diving) speed=Mathf.Max(speed,r.carryWalk);
        bool foot=grounded||form==Form.Climb;
        float grip=rolling?400:spin?46:foot?r.accel:r.airAccel;
        if(foot && Vector3.Dot(velocity,wish)<0) grip*=r.turnBoost;
        // The shell turns back at a brink with nothing below it.
        if(spin && grounded && !Physics.Raycast(Pos+way*1.5f+Vector3.up,Vector3.down,out _,9,1)) {
            for(int i=1;i<=6;i++) {
                var turned=Quaternion.Euler(0,(i&1)==0?-30*i:30*(i+1),0)*way;
                if(!Physics.Raycast(Pos+turned*1.6f+Vector3.up,Vector3.down,out _,9,1)) continue;
                way=turned;break;
            }
            wish=way;velocity=way*speed*.9f;bounceRest=.3f;bumps++;
        }
        velocity=Vector3.MoveTowards(velocity,wish*speed,dt*grip);
        var hit=body.Move((velocity+shove+Vector3.up*sink)*dt);
        // A spinning shell bounces off walls instead of grinding along them.
        if(spin && (hit&CollisionFlags.Sides)!=0 && Physics.SphereCast(Pos+Vector3.up*.7f,.3f,wish,out var side,1.1f,1) && Mathf.Abs(side.normal.y)<.4f) {
            way=Vector3.Reflect(way,side.normal);way.y=0;way.Normalize();
            velocity=way*speed*.9f;shove=side.normal*3;bounceRest=.34f;bumps++;
        }
    }
}

