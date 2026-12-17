using UnityEngine;
public sealed class Shoulder {
    static readonly Vector3 aimOffset=new(.42f,.445f,0);
    float height=1.45f,distance=4.15f;
    public void Follow(Camera cam,Pilot p,float dt) {
        height=Mathf.Lerp(height,p.Diving?.94f:1.52f,1-Mathf.Exp(-12*dt));
        var anchor=p.Pos+Vector3.up*height;
        var boom=p.Aim*(aimOffset+Vector3.back*4.08f);
        float reach=boom.magnitude;
        if(Physics.SphereCast(anchor,.2f,boom.normalized,out var hit,reach,1))
            reach=Mathf.Max(.08f,hit.distance-.08f);
        distance=Mathf.Min(reach,Mathf.Lerp(distance,reach,1-Mathf.Exp(-12*dt)));
        cam.transform.SetPositionAndRotation(anchor+boom.normalized*distance,p.Aim);
        cam.nearClipPlane=.055f;
        cam.fieldOfView=Mathf.Lerp(cam.fieldOfView,p.form==Form.Flow?72:64,1-Mathf.Exp(-9*dt));
    }
    public static Vector3 Target(Pilot p,float range) {
        var aim=p.Aim;
        Vector3 origin=p.Pos+Vector3.up*1.52f+aim*aimOffset;
        var forward=aim*Vector3.forward;
        return Physics.Raycast(origin,forward,out var h,range,1)?h.point:origin+forward*range;
    }
}
