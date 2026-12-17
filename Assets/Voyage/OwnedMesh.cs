using UnityEngine;
public sealed class OwnedMesh:MonoBehaviour {
    public Mesh value;
    void OnDestroy() {if(value) Destroy(value);}
}
