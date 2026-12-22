using UnityEngine;
public sealed class Marker : MonoBehaviour {
    Vector3 from,to;
    float span,age,scale,drip;
    byte mode;
    bool liquid,high;
    Vector3 plump;
    public System.Action<Vector3,float> landed;
    static Mesh drop;
    Splashes splashes;
    int team;
    static readonly string[] forms={"bomb","bounce-bomb","sticky-bomb","mine","smoke-canister"};
    public static string Model(int kind)=>forms[kind];
    static readonly Mesh[] shapes=new Mesh[forms.Length];
    Transform payload;
    MeshFilter flight;
    public void Begin(Vector3 start,Vector3 end,float time,byte way,float size,int index,Splashes spray,int owner,bool bucket=false) {
        splashes=spray;team=owner;
        if(!payload) {
            payload=CastRig.Load("bomb",transform,Color.clear);
            flight=payload.GetComponentInChildren<MeshFilter>();
        }
        high=way is 1 or 4;
        if(!shapes[index]) shapes[index]=Resources.Load<GameObject>("Cast/"+forms[index]).GetComponentInChildren<MeshFilter>().sharedMesh;
        liquid=bucket;
        if(liquid && !drop) drop=FluidMesh.Drop();
        flight.sharedMesh=liquid?drop:shapes[index];
        flight.GetComponent<MeshRenderer>().sharedMaterial=liquid?spray.FlightInk(team):CastRig.Paint(forms[index],spray.Pigment(team));
        payload.gameObject.SetActive(true);
        payload.localScale=liquid?new Vector3(.62f,1.05f,.62f):Vector3.one*(high?.445f:.31f);
        plump=high?way==4?new Vector3(.62f,2.2f,.62f):new Vector3(.74f,1.35f,.74f):new Vector3(.62f,1.05f,.62f);
        age=0;gameObject.SetActive(true);
        from=start;to=end;span=time;mode=way;scale=size;
        transform.position=from;transform.localScale=Vector3.one;
    }
    void Update() {
        age+=Time.deltaTime;
        float t=Mathf.Clamp01(age/span);
        if(mode==2) {
            // A bubble that swells and trembles before it pops.
            float swell=Mathf.Lerp(.12f,.62f,1-(1-t)*(1-t)),wobble=.09f*Mathf.Sin(age*46)*t;
            transform.position=to+Vector3.up*(.18f+swell*.3f);
            payload.localRotation=Quaternion.identity;
            payload.localScale=new Vector3(swell*(1+wobble),swell*(1.05f-wobble),swell*(1+wobble));
        } else {
            transform.position=Vector3.Lerp(from,to,mode==4?t*t:t)+Vector3.up*(high?0:(mode==3?5.2f:12)*t*(1-t));
            payload.localRotation=mode==4?Quaternion.FromToRotation(Vector3.up,to-from)*Quaternion.Euler(0,age*900,0):liquid?Quaternion.FromToRotation(Vector3.up,to-from+Vector3.up*(12-24*t)):Quaternion.Euler(t*315,t*170,20);
            if(liquid) {
                // A thrown bucketful wobbles and sheds drops on the way.
                float wobble=.13f*Mathf.Sin(age*31);
                payload.localScale=plump+new Vector3(wobble,-wobble,-wobble*.5f)*(high?.5f:1);
            }
            if((drip-=Time.deltaTime)<0) {
                drip=mode==4?.016f:liquid?.03f:.05f;splashes.Trail(transform.position,team,mode==4?.42f:liquid?.16f:mode==1?.2f:.1f);
                if(mode==4) splashes.Glint(transform.position,.55f,.2f);
            }
            if(mode==4 && t<1) splashes.Ring(to,team,scale,t);
        }
        if(age>=span) {
            if(payload.gameObject.activeSelf) {
                payload.gameObject.SetActive(false);
                splashes.Blast(to,team,scale);landed?.Invoke(to,scale);
                if(mode==4) splashes.Firework(to,team,scale);
            }
            if(age-span>=.16f) gameObject.SetActive(false);
        }
    }
}
