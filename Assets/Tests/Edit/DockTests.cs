using NUnit.Framework;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;
using System;
using System.Linq;
using System.Collections.Generic;
using Object=UnityEngine.Object;

public class DockTests {
    const string Folder="Studio/Incoming/";
    static readonly Type art=Type.GetType("IslandArt, Assembly-CSharp",true);
    static IEnumerable<string> Models()=>System.IO.Directory.GetFiles("Assets/Resources/"+Folder,"*_A.fbx")
        .Select(f=>System.IO.Path.GetFileNameWithoutExtension(f)).OrderBy(k=>k);
    [Test] public void CompleteDelivery() {
        Assert.AreEqual(36,Models().Count());
        var shader=Resources.Load<Shader>("Dock");
        Assert.IsNotNull(shader);
        Assert.IsFalse(ShaderUtil.ShaderHasError(shader));
    }
    [TestCaseSource(nameof(Models))]
    public void DetailLevelsShareJointsAndPaint(string id) {
        var scene=new GameObject("Mount");
        try {
            int Count(GameObject obj) {
                int tris=0;
                Assert.IsNotNull(obj,id);
                Assert.AreEqual(0,obj.GetComponentsInChildren<Collider>().Length);
                foreach(var filter in obj.GetComponentsInChildren<MeshFilter>()) {
                    var m=filter.sharedMesh;
                    Assert.AreEqual(1,m.subMeshCount,m.name);
                    foreach(var channel in new[]{VertexAttribute.Normal,VertexAttribute.Tangent,VertexAttribute.TexCoord0,VertexAttribute.TexCoord1})
                        Assert.IsTrue(m.HasVertexAttribute(channel),id+" "+m.name+" "+channel);
                    tris+=(int)m.GetIndexCount(0)/3;
                }
                Assert.Greater(tris,0);return tris;
            }
            var a=Resources.Load<GameObject>(Folder+id);
            var b=Resources.Load<GameObject>(Folder+id+"_LOD1");
            int high=Count(a),low=Count(b);
            Assert.LessOrEqual(low,high*.4,id);
            foreach(var member in b.GetComponentsInChildren<MeshFilter>()) {
                var joint=a.transform.Find(member.name);
                Assert.IsNotNull(joint,id+" "+member.name);
                Assert.Less((joint.position-member.transform.position).magnitude,.006f,member.name);
                Assert.Less(Quaternion.Angle(Quaternion.identity,joint.localRotation),.1f);
                Assert.Less((joint.localScale-Vector3.one).magnitude,.001f);
            }
            var t=(Transform)art.GetMethod("Use").Invoke(null,new object[]{id,scene.transform,Vector3.one,Color.cyan,37f});
            var levels=t.GetComponent<LODGroup>().GetLODs();
            Assert.AreEqual(2,levels.Length);
            foreach(var r in levels.SelectMany(l=>l.renderers)) {
                var finish=r.sharedMaterial;
                Assert.AreEqual("Drift/Dock",finish.shader.name);
                Assert.IsNotNull(finish.GetTexture("_Paint"));
                Assert.IsNotNull(finish.GetTexture("_Surface"));
                Assert.IsTrue(r.transform.IsChildOf(t));
            }
            foreach(var r in levels[1].renderers)
                Assert.IsTrue(levels[0].renderers.Any(hi=>hi.transform==r.transform.parent),r.name);
            string[] joints=id switch {
                "BOS_Carillon_A"=>new[]{"Core","Muzzle","Bell","ArmL","ArmR"},
                "ENM_Skater_A"=>new[]{"Muzzle","WheelL","WheelR"},
                "ENM_Ray_A"=>new[]{"Muzzle","WingL","WingR"},
                "ENM_Puffer_A"=>new[]{"Turret/Muzzle"},
                "KIT_Sonar_A"=>new[]{"Dish/Signal"},
                "KIT_Pulse_A"=>new[]{"Rotor","Muzzle"},
                "KIT_Shield_A"=>new[]{"Signal"},
                "OBJ_Coffer_A"=>new[]{"Lid","Dock"},
                "OBJ_Relay_A" or "OBJ_Exit_A"=>new[]{"Rotor","Signal"},
                "PRP_Barrel_A"=>new[]{"Barrel_Lid/Barrel_Handle"},
                "PRP_Net_A"=>new[]{"Net_TrapA_Body","Net_TrapB_Body"},
                "PRP_Float_A"=>new[]{"Float_Mast/Float_ReflX","Float_Mast/Signal"},
                "SEA_Crane_A"=>new[]{"Turn/Dock"},
                _=>Array.Empty<string>()
            };
            foreach(var name in joints) Assert.IsNotNull(t.Find(name),name);
            if(id=="OBJ_Coffer_A") {
                var lid=t.Find("Lid");
                Assert.Less((lid.localPosition-new Vector3(0,.622f,-.4f)).magnitude,.002f);
                var hinge=lid.position;
                var mesh=lid.GetComponent<MeshRenderer>();
                float y=mesh.bounds.center.y;
                lid.localRotation=Quaternion.Euler(-105,0,0);
                Assert.Greater(mesh.bounds.center.y,y+.17f);
                Assert.Less((lid.position-hinge).magnitude,.001f);
                Assert.Less(mesh.bounds.min.y,.66f+t.position.y);
            }
            Debug.Log($"DOCK PASS {id} tris={high}/{low} draws={levels[0].renderers.Length}/{levels[1].renderers.Length}");
        } finally {
            Object.DestroyImmediate(scene);
            art.GetMethod("Release").Invoke(null,null);
        }
    }
}
