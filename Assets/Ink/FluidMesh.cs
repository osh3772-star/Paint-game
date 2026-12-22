using UnityEngine;
using static UnityEngine.Mathf;

// Model-space profiles for the three instanced spray meshes. +Y points along a
// drop's velocity, out of the impact plane or out of the floor under a swimmer.
static class FluidMesh {
    static Mesh Finish(string name,Vector3[] points,int[] faces,Color32[] tint) {
        var mesh=new Mesh{name=name,vertices=points,triangles=faces,colors32=tint};
        mesh.RecalculateNormals();
        mesh.UploadMeshData(true);
        return mesh;
    }

    // Red carries ambient occlusion. Green carries the aerated lip of the liquid.
    static Color32 Wet(float light,float foam=0,float cream=0)=>new((byte)(255*Clamp01(light)),(byte)(255*Clamp01(foam)),(byte)(255*Clamp01(cream)),255);

    public static Mesh Drop() {
        const int sides=8;
        Vector2[] profile={new(.145f,-.34f),new(.39f,-.06f),new(.5f,.16f),new(.385f,.39f)};
        int top=sides*profile.Length+1;
        var points=new Vector3[top+1];
        var tint=new Color32[points.Length];
        var faces=new int[6*sides*profile.Length];
        points[0]=Vector3.down*.5f;points[top]=Vector3.up*.5f;
        tint[0]=Wet(.8f);tint[top]=Wet(1,.08f);
        int at=0;
        for(int i=0;i<sides;i++) {
            float angle=2*PI*i/sides;
            var normal=new Vector3(Sin(angle),0,Cos(angle));
            for(int j=0;j<profile.Length;j++) {
                int x=1+j*sides+i,y=1+j*sides+(i+1)%sides;
                points[x]=normal*profile[j].x+Vector3.up*profile[j].y;
                tint[x]=Wet(.87f+.04f*j);
                if(j==0) {faces[at++]=0;faces[at++]=y;faces[at++]=x;}
                if(j+1==profile.Length) {faces[at++]=x;faces[at++]=y;faces[at++]=top;}
                else {
                    faces[at++]=x;faces[at++]=y;faces[at++]=x+sides;
                    faces[at++]=y;faces[at++]=y+sides;faces[at++]=x+sides;
                }
            }
        }
        return Finish("Ink droplet",points,faces,tint);
    }

    static void Strip(int[] faces,ref int at,int a,int b,int steps,bool reverse) {
        if(reverse)(a,b)=(b,a);
        for(int i=0;i<steps;i++,a++,b++) {
            faces[at++]=a;faces[at++]=b;faces[at++]=a+1;
            faces[at++]=a+1;faces[at++]=b;faces[at++]=b+1;
        }
    }

    public static Mesh Crown() {
        // Uneven fingers lean away from the impact. The lip rolls inward at the
        // top. Both faces belong to the profile so backface culling can stay on.
        const int count=56;
        Vector2[] profile={new(1.04f,-.06f),new(.959f,.34f),new(1,.92f),new(.965f,1),new(.86f,.39f),new(.57f,-.07f)};
        int stride=profile.Length;
        var points=new Vector3[count*stride];
        var tint=new Color32[points.Length];
        var faces=new int[count*6*(stride-1)];
        int at=0;
        for(int i=0;i<count;i++) {
            float a=i*2*PI/count;
            var n=new Vector3(Sin(a),0,Cos(a));
            float wave=.52f+.29f*Cos(7*a)+.13f*Sin(11*a)+.15f*Cos(3*a+.4f);
            float height=.14f+.94f*wave*wave;
            float radius=.835f+.116f*wave+.045f*Sin(5*a);
            for(int j=0;j<stride;j++) {
                int k=i*stride+j;
                float t=profile[j].y;
                points[k]=n*(profile[j].x*radius+.064f*t*wave)+Vector3.up*(height*t);
                tint[k]=Wet(.56f+.52f*t,SmoothStep(0,.73f,t*t)*wave);
            }
            Strip(faces,ref at,i*stride,(i+1)%count*stride,stride-1,false);
        }
        return Finish("Ink crown",points,faces,tint);
    }

    // Four long points and four short ones around a bright core, faced to the lens by the caller.
    public static Mesh Star() {
        const int count=16;
        var points=new Vector3[count*2+1];
        var tint=new Color32[points.Length];
        var faces=new int[count*9];
        tint[0]=new Color32(255,255,255,255);
        for(int i=0;i<count;i++) {
            float a=i*2*PI/count,far=i%4==0?1:i%4==2?.42f:.17f;
            var d=new Vector3(Cos(a),Sin(a),0);
            points[1+i]=d*.13f;points[1+count+i]=d*far;
            tint[1+i]=new Color32(255,255,255,235);tint[1+count+i]=new Color32(255,255,255,0);
            int next=(i+1)%count,k=i*9;
            faces[k]=0;faces[k+1]=1+next;faces[k+2]=1+i;
            faces[k+3]=1+i;faces[k+4]=1+next;faces[k+5]=1+count+i;
            faces[k+6]=1+next;faces[k+7]=1+count+next;faces[k+8]=1+count+i;
        }
        return Finish("Impact star",points,faces,tint);
    }

    // A closed or open lathe: rows of a profile turned around +Y, shaped by a callback.
    static Mesh Lathe(string name,int around,int rows,System.Func<float,int,(Vector3 at,Color32 dye)> shape) {
        var points=new Vector3[(around+1)*rows];var tint=new Color32[points.Length];var faces=new int[around*(rows-1)*6];
        int at=0;
        for(int i=0;i<=around;i++) {
            float a=2*PI*(i%around)/around;
            for(int j=0;j<rows;j++) (points[i*rows+j],tint[i*rows+j])=shape(a,j);
            if(i<around) Strip(faces,ref at,i*rows,(i+1)*rows,rows-1,false);
        }
        var mesh=new Mesh{name=name,vertices=points,triangles=faces,colors32=tint};
        mesh.RecalculateNormals();
        var normals=mesh.normals;
        for(int j=0;j<rows;j++) {
            var n=(normals[j]+normals[around*rows+j]).normalized;
            normals[j]=normals[around*rows+j]=n;
        }
        mesh.normals=normals;mesh.UploadMeshData(true);
        return mesh;
    }
    // A snail shell on its side axis: x is the axle, a cream line winds into the raised eye on both faces,
    // ribs cross the back.
    public static Mesh Shell() {
        const int face=17,rows=face*2+11;
        return Lathe("Rolling shell",60,rows,(a,j)=>{
            float side=j<rows/2?-1:1;int k=side<0?j:rows-1-j;
            if(k<face) {
                float r=.012f+.86f*k/(face-1f),line=Clamp01(2.8f*Cos(2*PI*2.4f*Pow(r,.8f)-a*side)-1.35f)*SmoothStep(0,1,r*7);
                float body=.5f-.5f*Cos(2*PI*2.4f*Pow(r,.8f)-a*side);
                float ring=.5f*r;
                var at=new Vector3(side*(.27f+.15f*Pow(1-r,1.3f)+.045f*body*(1-.5f*r)),Cos(a)*ring,Sin(a)*ring);
                return (at,Wet(.62f+.38f*body,0,line));
            }
            float s=(j-face+1f)/12f*2-1,turn=s*1.12f,rib=Clamp01(2.6f*Cos(5*a+1.5f*s)-1.2f)*Clamp01(3.4f*(1-Abs(s)));
            float far=.5f*(.86f+.16f*(Cos(turn)-.436f)/.564f)+.03f*rib;
            return (new Vector3(.30f*Sin(turn),Cos(a)*far,Sin(a)*far),Wet(.9f,0,rib));
        });
    }
    // A pool that climbs into a twister. The ridges wind the way it turns.
    public static Mesh Spout() {
        Vector2[] line={new(1,.0f),new(.86f,.035f),new(.68f,.06f),new(.5f,.085f),new(.34f,.15f),new(.23f,.27f),new(.17f,.42f),new(.155f,.57f),new(.185f,.72f),
            new(.27f,.86f),new(.40f,.97f),new(.44f,1),new(.36f,.965f),new(.2f,.84f),new(.05f,.7f)};
        return Lathe("Maelstrom",64,line.Length,(a,j)=>{
            var c=line[j];
            float wind=3*a+(j<5?9*c.x:4.4f-7.5f*(c.y-.15f)),ridge=.5f+.5f*Cos(wind);
            float r=c.x*(1+(j<4?.02f:.17f)*(ridge-.5f)),y=c.y+(j>0 && j<5?.05f*ridge*(1.1f-c.x):j>=10?.05f*Cos(4*a):0);
            return (new Vector3(Sin(a)*r,y,Cos(a)*r),Wet(.42f+.55f*ridge,.6f*ridge,j==0?.5f:j is >=10 and <=11?.55f+.45f*ridge:Clamp01(3.2f*ridge-2.35f)));
        });
    }
    // One link of the whale jet: a barrel along +Y, foaming at the front.
    public static Mesh Barrel() {
        // Closed at both ends: the one who fires looks straight along it.
        Vector2[] line={new(.02f,-.52f),new(.6f,-.51f),new(.93f,-.44f),new(1,-.16f),new(1.01f,.14f),new(.97f,.40f),new(.72f,.48f),new(.02f,.5f)};
        return Lathe("Jet",24,line.Length,(a,j)=>{
            float twist=3*a-line[j].y*5.2f-(j==0?0:2.2f*(1-line[j].x)),r=line[j].x*(1+.05f*Cos(twist));
            return (new Vector3(Sin(a)*r,line[j].y,Cos(a)*r),Wet(.74f+.035f*j,.4f*Clamp01(Cos(twist)),j is 0 or 7?.6f:Clamp01(2.6f*Cos(twist)-1.75f)));
        });
    }
    public static Mesh Dome() {
        const int rows=16;
        return Lathe("Dome",36,rows,(a,j)=>{
            float e=Lerp(-.10f,PI*.5f,j/(rows-1f));
            return (new Vector3(Sin(a)*Cos(e),Sin(e),Cos(a)*Cos(e)),Wet(1));
        });
    }
    // A flying crescent, its back to +Z.
    public static Mesh Moon() {
        const int count=25,sides=6;
        var points=new Vector3[count*sides];var tint=new Color32[points.Length];var faces=new int[(count-1)*sides*6];
        int at=0;
        for(int i=0;i<count;i++) {
            float s=-1+2f*i/(count-1),a=s*1.42f,wide=.5f*Pow(Max(0,1-s*s),.7f)+.008f,thick=.11f*Pow(Max(0,1-s*s),.5f)+.004f;
            var outside=new Vector3(Sin(a),0,Cos(a)*.86f-.3f);var way=new Vector3(Sin(a),0,Cos(a)).normalized;
            for(int j=0;j<sides;j++) {
                float t=j*2*PI/sides;
                points[i*sides+j]=outside-way*(wide*(.5f-.5f*Cos(t)))+Vector3.up*(Sin(t)*thick);
                tint[i*sides+j]=Wet(.84f+.14f*Cos(t),j is 1 or 5?.5f:.05f,j==0?1:j is 1 or 5?.34f:0);
            }
            if(i==0) continue;
            for(int j=0;j<sides;j++) {
                int x=(i-1)*sides+j,y=(i-1)*sides+(j+1)%sides;
                faces[at++]=x;faces[at++]=x+sides;faces[at++]=y;faces[at++]=y;faces[at++]=x+sides;faces[at++]=y+sides;
            }
        }
        return Finish("Crescent",points,faces,tint);
    }

    public static Mesh Wake() {
        const int count=17;
        Vector2[] profile={new(1,-.16f),new(.4f,.72f),new(0,1),new(-.38f,.77f),new(-1.28f,-.14f)};
        int stride=profile.Length;
        var points=new Vector3[count*2*stride];
        var tint=new Color32[points.Length];
        var faces=new int[(count-1)*2*6*(stride-1)];
        int at=0;
        for(int side=0;side<2;side++) for(int i=0;i<count;i++) {
            float t=i/(count-1f),sign=side==0?-1:1,crest=Sin(PI*t);
            float x=.085f+.59f*Sqrt(t);
            float height=(.01f+crest)*(.81f+.17f*Sin(17*t+side))*(1-.42f*t);
            int first=(side*count+i)*stride;
            for(int j=0;j<stride;j++) {
                float y=profile[j].y;
                points[first+j]=new Vector3(sign*(x+profile[j].x*(crest+.02f)*.155f),height*y,.28f-1.45f*t);
                tint[first+j]=Wet(.60f+.44f*y,Clamp01(y*y)*height*.82f);
            }
            if(i>0)Strip(faces,ref at,first-stride,first,stride-1,side==0);
        }
        return Finish("Split wake",points,faces,tint);
    }
}
