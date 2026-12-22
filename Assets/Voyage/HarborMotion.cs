using UnityEngine;

// Mechanical scenery uses one clock per site, keeping trains and rotating equipment in sync.
public sealed class HarborMotion : MonoBehaviour {
    string kind;
    Transform a,b,c;
    Transform[] wheels,doors,springs;
    Vector3[] doorRest,springRest;
    Vector3 origin,pa,pb;
    Quaternion rotation;
    float offset;
    MeshRenderer closeBody;
    public void Setup(string id) {
        kind=id;
        origin=transform.localPosition;
        rotation=transform.localRotation;
        offset=origin.x*.63f+origin.z*.31f;
        Transform Part(string n)=>transform.Find(n);
        switch(id) {
        case "PRP_Barrel_A":
            a=Part("Barrel_Lid");b=Part("Barrel_Lid/Barrel_Handle");break;
        case "PRP_Net_A":
            a=Part("Net_TrapA_Body");b=Part("Net_TrapB_Body");break;
        case "PRP_Float_A":
            a=Part("Float_Mast");b=a.Find("Float_ReflX");c=a.Find("Float_ReflY");break;
        case "SEA_Beacon_A":a=Part("Rotor");break;
        case "SEA_Ferry_A":a=Part("Radar");break;
        case "SEA_Crane_A":a=Part("Turn");break;
        case "ARN_Flag_A":a=Part("Vane");break;
        case "ARN_Zone_A":a=Part("Flag");break;
        case "ARN_Mast_A":a=Part("Head0");b=Part("Head1");c=Part("Head2");break;
        case "ARN_Speaker_A":a=Part("Cone0");b=Part("Cone1");break;
        case "ARN_Hangar_A":a=Part("DoorMain");b=Part("HoseReel");c=Part("PersonDoor");break;
        case "ARN_Garden_A":a=Part("DoorLeaf_L");b=Part("DoorLeaf_R");break;
        case "MOD_Pipe_A":a=Part("ValveHandle");break;
        case "ARN_Tram_A":
            a=Part("FanRotor_F");b=Part("FanRotor_B");
            closeBody=Part("Body").GetComponent<MeshRenderer>();
            wheels=new Transform[4];doors=new Transform[4];doorRest=new Vector3[4];
            springs=new Transform[8];springRest=new Vector3[8];
            for(int i=0;i<4;i++) {
                string side=i<2?"F":"B";
                wheels[i]=Part("Bogie_"+side+"/Axle_"+side+i%2);
                doors[i]=Part("Door_"+(i%2==0?"L_":"R_")+side);
                doorRest[i]=doors[i].localPosition;
                for(int j=0;j<2;j++) {
                    int ix=i*2+j;
                    springs[ix]=Part("Bogie_"+side+"/Suspension_"+side+i%2+(j==0?"_L":"_R"));
                    springRest[ix]=springs[ix].localPosition;
                }
            }
            break;
        }
        if(a) pa=a.localPosition;
        if(b) pb=b.localPosition;
    }
    void Update()=>Sample(Time.time);
    public void Sample(float time) {
        float t=time+offset;
        switch(kind) {
        case "Drifter":
            transform.localPosition=origin+rotation*Vector3.forward*(11.8f*Mathf.Sin(.061f*time))
                +Vector3.up*(.76f*Mathf.Sin(.42f*t));
            transform.localRotation=rotation*Quaternion.Euler(2.3f*Mathf.Sin(.41f*time),12*Mathf.Sin(.11f*time),3*Mathf.Sin(.32f*t));
            break;
        case "Buoy":
            transform.localPosition=origin+Vector3.up*(.094f*Mathf.Sin(1.84f*t));
            transform.localRotation=rotation*Quaternion.Euler(4.8f*Mathf.Sin(1.11f*t),0,6.2f*Mathf.Sin(1.88f*t));
            break;
        case "Sail":
            float leg=time*.021f+offset,swing=Mathf.Sin(leg);
            transform.localPosition=origin+rotation*new Vector3(4*Mathf.Cos(leg),.10f*Mathf.Sin(1.1f*t),34*swing);
            transform.localRotation=rotation*Quaternion.Euler(0,Mathf.Atan2(-4*Mathf.Sin(leg),34*Mathf.Cos(leg))*Mathf.Rad2Deg,0)
                *Quaternion.Euler(1.6f*Mathf.Sin(1.1f*t),0,4+2.4f*Mathf.Sin(.73f*t));
            break;
        case "SEA_Beacon_A":a.localRotation=Quaternion.Euler(0,time*52,0);break;
        case "SEA_Crane_A":a.localRotation=Quaternion.Euler(0,Mathf.Sin(t*.27f)*14,0);break;
        case "SEA_Ferry_A":
            a.localRotation=Quaternion.Euler(0,t*105,0);
            transform.localPosition=origin+Vector3.up*(.09f*Mathf.Sin(t*1.3f));
            transform.localRotation=rotation*Quaternion.Euler(Mathf.Sin(t)*.9f,0,Mathf.Sin(t*1.3f)*1.4f);
            break;
        case "PRP_Barrel_A":
            float lean=Mathf.SmoothStep(0,1,Mathf.Sin(t*1.64f));
            a.localRotation=Quaternion.Euler(0,0,-6*lean);
            b.localRotation=Quaternion.Euler(lean*18,0,0);
            break;
        case "PRP_Net_A":
            a.localRotation=Quaternion.Euler(3*Mathf.Sin(t*1.4f),0,0);
            b.localRotation=Quaternion.AngleAxis(2*Mathf.Sin(t*1.2f),new Vector3(-.38f,.64f,.66f));
            break;
        case "PRP_Float_A":
            a.localRotation=Quaternion.Euler(3*Mathf.Sin(t*1.7f),0,0);
            b.localRotation=c.localRotation=Quaternion.Euler(0,t*67,0);
            transform.localPosition=origin+Vector3.up*(.105f*Mathf.Sin(t*1.8f));
            transform.localRotation=rotation*Quaternion.Euler(3*Mathf.Sin(t),0,6*Mathf.Sin(t*1.8f));
            break;
        case "MOD_Pipe_A":a.localRotation=Quaternion.Euler(50*Mathf.Sin(t*.41f),0,0);break;
        case "ARN_Flag_A":
        case "ARN_Zone_A":a.localRotation=Quaternion.Euler(0,22*Mathf.Sin(t*1.6f)+4*Mathf.Sin(t*4.7f),0);break;
        case "ARN_Mast_A":
            float pitch=7*Mathf.Sin(t*.9f);
            a.localRotation=Quaternion.Euler(pitch,0,0);b.localRotation=Quaternion.Euler(-pitch,0,0);c.localRotation=a.localRotation;
            break;
        case "ARN_Speaker_A":
            a.localPosition=pa+Vector3.forward*(.014f*Mathf.Sin(time*25));
            b.localPosition=pb+Vector3.forward*(.012f*Mathf.Sin(time*37));
            break;
        case "ARN_Garden_A":
            float angle=42*Mathf.SmoothStep(0,1,Mathf.Sin(.5f*t));
            a.localRotation=Quaternion.Euler(0,angle,0);b.localRotation=Quaternion.Euler(0,-angle,0);
            break;
        case "ARN_Hangar_A":
            a.localPosition=pa+Vector3.right*(1.14f*Mathf.SmoothStep(0,1,Mathf.Sin(t*.36f)));
            b.localRotation=Quaternion.Euler(36*Mathf.Sin(t*.78f),0,0);
            c.localRotation=Quaternion.Euler(0,-34*Mathf.SmoothStep(0,1,Mathf.Sin(t*.53f)),0);
            break;
        case "ARN_Tram_A":
            // Five linked cars shuttle as one. Doors only slide when the carriage has stopped.
            float cycle=Mathf.Sin(time*.25f+Mathf.Sign(origin.z)*.8f);
            float distance=3.35f*(Mathf.SmoothStep(0,1,(cycle+.72f)/1.44f)*2-1);
            transform.localPosition=origin+rotation*Vector3.forward*distance;
            if(!closeBody.isVisible) break;
            a.localRotation=b.localRotation=Quaternion.Euler(0,time*174,0);
            float opening=.62f*Mathf.SmoothStep(0,1,(Mathf.Abs(cycle)-.74f)*5);
            for(int i=0;i<4;i++) {
                wheels[i].localRotation=Quaternion.Euler(distance*Mathf.Rad2Deg/.395f,0,0);
                doors[i].localPosition=doorRest[i]+Vector3.forward*(i<2?opening:-opening);
            }
            for(int i=0;i<8;i++) springs[i].localPosition=springRest[i]+Vector3.up*(.009f*Mathf.Sin(time*13+i/2)*(1-Mathf.Abs(cycle)));
            break;
        }
    }
}
