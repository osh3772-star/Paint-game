using UnityEngine;
public sealed class Marker : MonoBehaviour {
    Vector3 from,to;
    float span,age,scale;
    bool vertical;
    static readonly string[] forms={"bomb","bounce-bomb","sticky-bomb","mine","smoke-canister"};
    public static int Appearance(int kit,int subLook)=>subLook==0?kit%4:subLook-1;
    public static string Model(int kit,int subLook)=>forms[Appearance(kit,subLook)];
    static readonly Mesh[] shapes=new Mesh[forms.Length];
    Transform payload;
    MeshFilter flight;
    Renderer[] flash;
    public void Begin(Vector3 start,Vector3 end,float time,bool high,float size,int kit,int subLook) {
        if(!payload) {
            flash=GetComponentsInChildren<Renderer>(true);
            payload=CastRig.Load("bomb",transform,Color.clear);
            flight=payload.GetComponentInChildren<MeshFilter>();
        }
        int index=high?4:Appearance(kit,subLook);
        if(!shapes[index]) shapes[index]=Resources.Load<GameObject>("Cast/"+forms[index]).GetComponentInChildren<MeshFilter>().sharedMesh;
        flight.sharedMesh=shapes[index];
        flight.GetComponent<MeshRenderer>().sharedMaterial=CastRig.Paint(forms[index],Color.clear);
        payload.gameObject.SetActive(true);
        payload.localScale=Vector3.one*(high?.445f:.31f);
        foreach(var r in flash) r.enabled=false;
        age=0;gameObject.SetActive(true);
        from=start;to=end;span=time;vertical=high;scale=size;
        transform.position=from;transform.localScale=Vector3.one;
    }
    void Update() {
        age+=Time.deltaTime;
        float t=Mathf.Clamp01(age/span);
        transform.position=Vector3.Lerp(from,to,t)+Vector3.up*(vertical?0:12*t*(1-t));
        payload.localRotation=Quaternion.Euler(t*315,t*170,20);
        if(age>=span) {
            if(payload.gameObject.activeSelf) {
                payload.gameObject.SetActive(false);
                foreach(var r in flash) r.enabled=true;
            }
            float a=(age-span)/.16f;
            transform.localScale=new Vector3(scale*2*a,.62f*(1-a),scale*2*a);
            if(a>=1) gameObject.SetActive(false);
        }
    }
}
