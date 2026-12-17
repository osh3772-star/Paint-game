using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using System.Globalization;
using System.Text.RegularExpressions;
using UnityEngine;
using UnityEditor;
using UnityEngine.Rendering;

// Only FBX files listed in the handoff can be imported. Blend files and supplied scripts stay outside Assets.
public static class ArtDelivery {
    const string Destination="Assets/Resources/Studio/Incoming";
    const string Source="Docs/AssetOrder.md";
    class Job {
        public string id;
        public int budget;
        public Vector3 size;
        public bool lod;
        public string[] nodes;
    }
    class Report { public int triangles;public Dictionary<string,Vector3> pivots=new(); }
    static readonly Regex NodePattern=new(@"\b(?:Wheel[LR]|Rotor|Muzzle|Signal|Turret|Wing[LR]|Bell|Arm[LR]|Core|Lid|Dock|Dish|Radar|Turn|Vane)\b");
    static List<Job> Jobs() {
        var result=new List<Job>();
        foreach(string line in File.ReadLines(Source)) {
            var v=line.Split('|');
            if(v.Length!=6 || !Regex.IsMatch(v[1].Trim(),@"^[A-Z]{3}_[A-Za-z]+_A$")) continue;
            var dims=v[2].Trim().Split('×').Select(value=>float.Parse(value,CultureInfo.InvariantCulture)).ToArray();
            result.Add(new Job{id=v[1].Trim(),size=new Vector3(dims[0],dims[2],dims[1]),
                budget=int.Parse(v[3].Trim(),CultureInfo.InvariantCulture),lod=v[4].Contains("★"),
                nodes=NodePattern.Matches(v[4]).Cast<Match>().Select(m=>m.Value).Distinct().ToArray()});
        }
        if(result.Count!=36 || result.Select(j=>j.id).Distinct().Count()!=36 || result.Count(j=>j.lod)!=9)
            throw new InvalidDataException("Invalid delivery catalogue. Check "+Source);
        return result;
    }
    static void Check(bool value,string msg) {if(!value) throw new InvalidDataException(msg);}
    static Report Inspect(Job job,string assetPath,Report high=null) {
        var model=AssetDatabase.LoadAssetAtPath<GameObject>(assetPath);
        Check(model,"model import failed");
        var root=model.transform;
        Check(root.localPosition.magnitude<.001f && Quaternion.Angle(root.localRotation,Quaternion.identity)<.1f,
            "root must have no position or rotation");
        var report=new Report();
        var meshes=model.GetComponentsInChildren<MeshRenderer>(true);
        Check(meshes.Length>0 && model.GetComponentInChildren<SkinnedMeshRenderer>(true)==null,"expected rigid mesh");
        Check(!model.GetComponentInChildren<Collider>(true) && !model.GetComponentInChildren<Light>(true) &&
            !model.GetComponentInChildren<Camera>(true),"collision, light or camera");
        var all=root.GetComponentsInChildren<Transform>(true);
        foreach(var item in all) {
            Check((item.localScale-Vector3.one).sqrMagnitude<.0001f,item.name+" scale must be one");
            if(item==root) continue;
            Check(item.parent==root && !report.pivots.ContainsKey(item.name),"duplicate or nested part "+item.name);
            report.pivots.Add(item.name,item.localPosition);
        }
        foreach(string name in job.nodes) {
            Check(report.pivots.ContainsKey(name),"missing socket or part "+name);
            var part=root.Find(name);
            bool socket=name=="Signal" || name=="Muzzle" || name=="Core" || name=="Dock";
            Check(socket==!part.GetComponent<MeshRenderer>(),"socket or rigid part mismatch "+name);
            Check(Quaternion.Angle(part.localRotation,Quaternion.identity)<.5f,"nonzero rest rotation on "+name);
        }
        if(meshes.Length>1 || !model.GetComponent<MeshRenderer>()) Check(root.Find("Body")!=null,"missing Body");
        var slots=new HashSet<string>();var bounds=meshes[0].bounds;
        foreach(var rend in meshes) {
            var shared=rend.GetComponent<MeshFilter>()?.sharedMesh;
            Check(shared && shared.vertexCount>0 && shared.HasVertexAttribute(VertexAttribute.Color),"missing vertex paint");
            Check(shared.HasVertexAttribute(VertexAttribute.Normal) && shared.HasVertexAttribute(VertexAttribute.TexCoord0),"missing normals or UV0");
            for(int j=0;j<shared.subMeshCount;j++) {
                Check(shared.GetTopology(j)==MeshTopology.Triangles,"non-triangles");
                report.triangles+=checked((int)shared.GetIndexCount(j)/3);
            }
            foreach(var mat in rend.sharedMaterials) {
                Check(mat && (mat.name=="Enamel" || mat.name=="Team"),"unrecognised material on "+rend.name);
                slots.Add(mat.name);
            }
            bounds.Encapsulate(rend.bounds);
        }
        Check(slots.Count is >=1 and <=2,"material count");
        int cap=high==null?job.budget:high.triangles*2/5;
        Check(report.triangles>0 && report.triangles<=cap,$"{report.triangles} triangles exceeds {cap}");
        for(int i=0;i<3;i++) {
            float tolerance=job.id.StartsWith("MOD_") && i==0?.0051f:job.size[i]*.0501f;
            Check(Mathf.Abs(job.size[i]-bounds.size[i])<=tolerance,$"size {bounds.size} vs {job.size}");
        }
        string id=job.id;
        float waterline=id=="SEA_Ferry_A"?.6f:id=="SEA_Wreck_A"?.7f:id=="PRP_Float_A"?.3f:0;
        if(id=="MOD_Pylon_A" || id=="MOD_Fascia_A") Check(Mathf.Abs(bounds.max.y)<.02f,"top origin");
        else if(id=="MOD_Pipe_A") Check(bounds.center.magnitude<.02f,"axis origin");
        else if(id.StartsWith("KIT_")) Check(Mathf.Abs(bounds.min.z)<.03f,"rear mount origin");
        else if(id=="COL_Star_A") Check(bounds.center.magnitude<.13f,"star rotation origin");
        else Check(Mathf.Abs(bounds.min.y+waterline)<.04f,"contact height");
        if(high!=null) {
            Check(high.pivots.Count==report.pivots.Count,"LOD pivot count");
            foreach(var pair in high.pivots)
                Check(report.pivots.TryGetValue(pair.Key,out var p) && (pair.Value-p).magnitude<.006f,"LOD pivot mismatch "+pair.Key);
        }
        return report;
    }
    [MenuItem("Drift/Art/Check incoming FBX")]
    public static void CheckIncoming()=>Run(false);
    [MenuItem("Drift/Art/Import validated FBX")]
    public static void ImportIncoming()=>Run(true);
    public static void TestIntake()=>Run(false,"QA/MockDelivery");
    static void Run(bool install,string testRoot=null) {
        var jobs=Jobs();
        string audition=testRoot;
        if(audition!=null && install) throw new InvalidOperationException("Test inputs cannot be installed");
        var roots=audition==null?new[]{"IncomingArt","../IncomingArt"}:new[]{audition};
        string temp="JDIntake"+Guid.NewGuid().ToString("N");
        string folder="Assets/Editor/"+temp;
        int passed=0,rejected=0,skipped=0;
        var report=new List<string>();
        try {
            foreach(var job in jobs) {
                string id=job.id;
                var incoming=roots.Select(r=>Path.Combine(r,id,"export",id+".fbx")).FirstOrDefault(File.Exists);
                if(incoming==null) continue;
                string final=Destination+"/"+id+".fbx";
                if(install && (File.Exists(final) || File.Exists(final.Replace(".fbx","_LOD1.fbx")))) {
                    skipped++;report.Add(id+" SKIP existing model");continue;
                }
                if(!AssetDatabase.IsValidFolder(folder)) AssetDatabase.CreateFolder("Assets/Editor",temp);
                try {
                    var paths=new List<string>();
                    string Stage(string file) {
                        Check(File.Exists(file),"missing "+Path.GetFileName(file));
                        var fileInfo=new FileInfo(file);
                        Check(fileInfo.Length>0 && fileInfo.Length<32*1024*1024,"size must be <32 MiB");
                        var dest=folder+"/"+Path.GetFileName(file);
                        File.Copy(file,dest);
                        AssetDatabase.ImportAsset(dest,ImportAssetOptions.ForceSynchronousImport);
                        paths.Add(dest);return dest;
                    }
                    Report first=Inspect(job,Stage(incoming));
                    Report low=job.lod?Inspect(job,Stage(Path.Combine(Path.GetDirectoryName(incoming),id+"_LOD1.fbx")),first):null;
                    if(install) {
                        if(!AssetDatabase.IsValidFolder(Destination)) AssetDatabase.CreateFolder("Assets/Resources/Studio","Incoming");
                        var moved=new List<(string path,string dst)>();
                        try {
                            foreach(var path in paths) {
                                var dst=Destination+"/"+Path.GetFileName(path);
                                var error=AssetDatabase.MoveAsset(path,dst);
                                if(!string.IsNullOrEmpty(error)) throw new IOException(error);
                                moved.Add((path,dst));
                            }
                        } catch {
                            foreach(var pair in moved) AssetDatabase.MoveAsset(pair.dst,pair.path);
                            throw;
                        }
                    }
                    passed++;report.Add($"{id} PASS {first.triangles}/{low?.triangles??0} tris, {job.nodes.Length} nodes");
                } catch(Exception e) {rejected++;report.Add(id+" REJECT "+e.Message);}
            }
        } finally {
            if(AssetDatabase.IsValidFolder(folder)) AssetDatabase.DeleteAsset(folder);
        }
        Directory.CreateDirectory("QA");
        File.WriteAllLines("QA/IncomingReport.txt",report);
        foreach(var line in report) Debug.Log("DRIFT "+line);
        Debug.Log($"DRIFT art listed={jobs.Count} valid={passed} rejected={rejected} protected={skipped} installed={(install?passed:0)}");
        if(rejected!=0 && audition==null) throw new InvalidDataException("See QA/IncomingReport.txt");
        if(audition!=null && (passed!=2 || rejected!=1)) throw new InvalidDataException("Unexpected acceptance results");
    }
}
