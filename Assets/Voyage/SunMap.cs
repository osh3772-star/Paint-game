using UnityEngine;

// Sun shadow of the course: R is the height below which a spot is shaded, G how far inside the outline it is.
public sealed class SunMap : MonoBehaviour {
    const int Density=16,W=36*Density,H=54*Density;
    // Horizontal travel towards the sun for each metre climbed. Matches SunDir in TideLight.hlsl.
    const float sx=-.69f,sz=.385f,none=-10;
    Texture2D map;
    public static void Bake(Transform parent) {
        if(!parent.TryGetComponent(out SunMap owner)) owner=parent.gameObject.AddComponent<SunMap>();
        owner.Fill(parent.GetComponentsInChildren<BoxCollider>());
    }
    void OnDestroy() {if(map) Destroy(map);}
    void Fill(BoxCollider[] solids) {
        var height=new float[W*H];var cover=new float[W*H];var weight=new float[W*H];
        System.Array.Fill(height,none);System.Array.Fill(weight,-1);
        float run=Mathf.Sqrt(sx*sx+sz*sz),px=-sz/run,pz=sx/run;
        var ex=new float[4];var ez=new float[4];var ed=new float[4];var slope=new float[4];
        foreach(var box in solids) {
            var t=box.transform;var up=t.up;
            if(up.y<.5f || box.isTrigger) continue;
            var half=box.size*.5f;
            var middle=t.TransformPoint(box.center+Vector3.up*half.y);
            Vector3 right=t.TransformVector(Vector3.right*half.x),ahead=t.TransformVector(Vector3.forward*half.z);
            float peak=middle.y+Mathf.Abs(right.y)+Mathf.Abs(ahead.y);
            if(peak<.01f) continue;
            for(int k=0;k<4;k++) {
                var side=k<2?right:ahead;var other=k<2?ahead:right;float sign=k%2==0?1:-1;
                var n=new Vector2(other.z,-other.x).normalized;
                if(n.x*side.x*sign+n.y*side.z*sign<0) n=-n;
                ex[k]=n.x;ez[k]=n.y;ed[k]=n.x*(middle.x+side.x*sign)+n.y*(middle.z+side.z*sign);
                slope[k]=n.x*sx+n.y*sz;
            }
            float gx=-up.x/up.y,gz=-up.z/up.y,rate=gx*sx+gz*sz-1;
            float reach=Mathf.Abs(right.x*px+right.z*pz)+Mathf.Abs(ahead.x*px+ahead.z*pz),axis=middle.x*px+middle.z*pz;
            float wide=Mathf.Abs(right.x)+Mathf.Abs(ahead.x),deep=Mathf.Abs(right.z)+Mathf.Abs(ahead.z);
            const float pad=.45f;
            int x0=Mathf.Max(0,(int)((middle.x-wide-pad+18)*Density)),x1=Mathf.Min(W,(int)((middle.x+wide-sx*peak+pad+18)*Density)+1);
            int y0=Mathf.Max(0,(int)((middle.z-deep-sz*peak-pad+27)*Density)),y1=Mathf.Min(H,(int)((middle.z+deep+pad+27)*Density)+1);
            for(int y=y0;y<y1;y++) for(int x=x0;x<x1;x++) {
                float u=(x+.5f)/Density-18,v=(y+.5f)/Density-27;
                float across=u*px+v*pz-axis,inside=reach-Mathf.Abs(across);
                if(inside<-.4f) continue;
                // Beside the shadow, use the height of its nearest spot, so filtering never sees a cliff.
                float held=Mathf.Clamp(across,-reach+.02f,reach-.02f)-across;
                u+=px*held;v+=pz*held;
                float enter=0,leave=peak+3;
                for(int k=0;k<4;k++) {
                    float gap=ex[k]*u+ez[k]*v-ed[k];
                    if(slope[k]>1e-5f) leave=Mathf.Min(leave,-gap/slope[k]);
                    else if(slope[k]<-1e-5f) enter=Mathf.Max(enter,-gap/slope[k]);
                    else if(gap>0) leave=-1;
                }
                bool missed=leave<enter;
                if(missed && leave<-.3f) continue;
                float top=middle.y+gx*(u-middle.x)+gz*(v-middle.z)+rate*(rate<0?enter:leave);
                float soft=.035f+.055f*Mathf.Min(enter,3);
                float c=missed?0:Mathf.SmoothStep(0,1,(inside/soft+1)*.5f);
                float score=c*Mathf.Clamp01(top*6+.3f);
                int i=y*W+x;
                if(score<weight[i]-.02f || score<=weight[i]+.02f && top<=height[i]) continue;
                weight[i]=score;height[i]=top;cover[i]=c;
            }
        }
        var packed=new ushort[W*H*2];
        for(int i=0;i<height.Length;i++) {packed[i*2]=Mathf.FloatToHalf(height[i]);packed[i*2+1]=Mathf.FloatToHalf(cover[i]);}
        if(map) Destroy(map);
        map=new Texture2D(W,H,TextureFormat.RGHalf,false,true){name="Sun map",wrapMode=TextureWrapMode.Clamp};
        map.SetPixelData(packed,0);map.Apply(false,true);
        Shader.SetGlobalTexture("_CourtSun",map);
    }
}
