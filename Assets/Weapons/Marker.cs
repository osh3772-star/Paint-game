using UnityEngine;
public sealed class Marker : MonoBehaviour {
    Vector3 from,to;
    float span,age,scale;
    bool vertical;
    public void Begin(Vector3 start,Vector3 end,float time,bool high,float size) {
        age=0;gameObject.SetActive(true);
        from=start;to=end;span=time;vertical=high;scale=size;
        transform.position=from;transform.localScale=Vector3.one;
    }
    void Update() {
        age+=Time.deltaTime;
        float t=Mathf.Clamp01(age/span);
        transform.position=Vector3.Lerp(from,to,t)+Vector3.up*(vertical?0:12*t*(1-t));
        if(age>=span) {
            float a=(age-span)/.16f;
            transform.localScale=new Vector3(scale*2*a,.62f*(1-a),scale*2*a);
            if(a>=1) gameObject.SetActive(false);
        }
    }
}
