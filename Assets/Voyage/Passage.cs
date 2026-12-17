using System;
using System.Collections.Generic;
using UnityEngine;

// A connected route defines the playable slabs, safe lanes, objectives and spawn positions.
public sealed class Passage {
    public enum Unit { Skater, Puffer, Ray, Carillon }
    public struct Pier {
        public Vector3 at;
        public float w,d;
        public Pier(float x,float z,float width,float depth,float y) {
            at=new Vector3(x,y,z);w=width;d=depth;
        }
    }
    public readonly List<Pier> piers=new();
    public readonly List<(int a,int b)> lanes=new();
    public readonly List<(Unit kind,Vector3 at)> patrol=new();
    public readonly List<Vector3> relays=new(),stars=new(),heals=new();
    public readonly List<(Vector3 at,Vector3 size)> cover=new();
    public readonly int id;
    public Vector3 vault,exit,home;
    int Add(float x,float z,float w,float d,float y=0) {
        piers.Add(new Pier(x,z,w,d,y));return piers.Count-1;
    }
    public Vector3 Point(int i,float x=0,float z=0)=>piers[i].at+new Vector3(x,0,z);
    void Path(params int[] route) {
        for(int i=1;i<route.Length;i++) lanes.Add((route[i-1],route[i]));
    }
    void Block(int i,float x,float z,float w,float d,float h) {
        cover.Add((Point(i,x,z),new Vector3(w,h,d)));
    }
    void Enemy(Unit type,int i,float x=0,float z=0)=>patrol.Add((type,Point(i,x,z)));
    void Signal(int i,float x=0,float z=0)=>relays.Add(Point(i,x,z));
    void Star(int i,float x=0,float z=0)=>stars.Add(Point(i,x,z));
    void Heal(int i,float x=0,float z=0)=>heals.Add(Point(i,x,z));
    // x,z fit the same map as the arenas. Links are level or ramped on one axis.
    public Passage(int island) {
        id=island;
        Add(0,-22,10,8);
        const Unit S=Unit.Skater,P=Unit.Puffer,R=Unit.Ray;
        switch(island) {
        case 0:
            Add(0,-10,14,9);
            Add(0,3,13,10,.8f);
            Add(-12,3,7,9,.8f);
            Add(12,3,7,9,1.5f);
            Add(0,19,13,12);
            Path(0,1,2,5);Path(3,2,4);
            Signal(1,-1,-1);Signal(2,1,2);
            Star(1,4,3);Star(3,-1,0);Star(4,1,1);
            vault=Point(5,-4,2);Heal(2,-4,2);
            Block(1,-4,2,2,1,1.2f);Block(5,4,-2,2,2,1.6f);
            Enemy(S,2,-2,-1);Enemy(P,5,2,1);
            break;
        case 1:
            Add(0,-11,11,8);
            Add(-12,-11,8,8,.65f);
            Add(12,-11,8,8);
            Add(-12,3,9,12,.65f);
            Add(12,3,9,12,.8f);
            Add(0,3,9,11);
            Add(0,19,14,11,1.1f);
            Path(0,1,2,4,6,5,3,1);Path(6,7);
            Star(2,-1,-2);Star(5,1,3);Star(7,4,2);
            vault=Point(3,2,-1);Heal(4,-2,2);Heal(6,0,-3);
            Block(1,0,2,3,1.5f,1.7f);Block(4,2,3,2,1.6f,2);Block(5,2,-2,2,1,1.5f);
            Enemy(S,2);Enemy(S,3);Enemy(P,4,-1,-1);Enemy(P,5,-1,1);Enemy(S,6,0,1);
            break;
        case 2:
            Add(0,-10,10,8,.5f);
            Add(12,-10,8,9,1.3f);
            Add(-12,-10,8,8);
            Add(-12,4,8,11,1.2f);
            Add(12,4,8,11,.5f);
            Add(0,4,10,9,1.8f);
            Add(0,19,10,12,1.8f);
            Add(-12,19,8,9,.65f);
            Add(12,19,8,9,.5f);
            Path(0,1,2,5,9,7,8,4,3,1);Path(4,6,5);Path(6,7);
            Signal(2);Signal(4);Signal(7,0,-1);
            Star(3,-2,-1);Star(6,2,-1);Star(9,1,2);
            vault=Point(8);Heal(5,1,2);Heal(4,-2,-3);
            Block(1,0,2,3,1,1.75f);Block(7,3,2,2,1.25f,2);Block(5,-1,-2,2,1,1.7f);
            Enemy(P,2,2,2);Enemy(S,3);Enemy(S,4,2,-2);Enemy(R,6);Enemy(P,9,-1,-2);
            break;
        case 3:
            Add(0,-10,12,8);
            Add(0,3,16,12,1.1f);
            Add(-14,3,6,11,1.1f);
            Add(14,3,6,11,1.1f);
            Add(0,19,11,10);
            Path(0,1,2,5);Path(3,2,4);
            Signal(2);Star(3);Star(4);Star(1,-4,-1);
            vault=Point(5,3,3);Heal(2,-5,2);Heal(2,5,-2);
            Block(2,-4,-3.7f,3,1.5f,1.45f);Block(2,4,3.7f,3,1.5f,1.45f);
            Enemy(S,3);Enemy(S,4);Enemy(P,5,-2);Enemy(R,5,3);
            break;
        case 4:
            Add(0,-11,9,8);
            Add(-12,-11,8,8,1.1f);
            Add(-12,3,8,11,1.1f);
            Add(-12,19,8,11,2.2f);
            Add(0,3,10,11,2.2f);
            Add(12,3,8,11,1.3f);
            Add(12,19,8,10,.4f);
            Add(12,-11,8,9,.8f);
            Add(0,19,10,11,1.4f);
            Path(0,1,2,3,4,9,7,6,8,1);Path(3,5,6);Path(5,9);
            Signal(3);Signal(7);vault=Point(5);
            Star(4,-1,1);Star(8,2,-1);Star(9,-2,3);
            Heal(2,-1,-2);Heal(6,2,3);
            Block(5,-2,-3,2,1.2f,1.6f);Block(7,-2,-3,2,1,1.4f);Block(3,2,-3,2,1,1.5f);
            Enemy(S,1,1,2);Enemy(P,3,-2,2);Enemy(R,4);Enemy(S,6);Enemy(R,7,1,1);Enemy(P,5,2,3);
            break;
        case 5:
            Add(0,-11,9,8);
            Add(-12,-11,9,9,.9f);
            Add(12,-11,9,9,.9f);
            Add(0,4,33,14,.55f);
            Add(0,20,14,10,1.2f);
            Path(0,1,2,4,3,1);Path(1,4,5);
            Signal(2);Signal(3);Star(4,-13,4);Star(4,13,4);Star(1,2,-2);
            vault=Point(5,-4,2);Heal(4,-9,-4);Heal(4,9,-4);
            Block(4,-6,1,2,2,2.1f);Block(4,6,1,2,2,2.1f);
            Enemy(S,2,2,2);Enemy(S,3,-2,2);Enemy(P,4,-13,1);Enemy(P,4,13,1);
            Enemy(Unit.Carillon,4,0,3);
            break;
        default:throw new ArgumentOutOfRangeException(nameof(island));
        }
        home=Point(0,0,-1);
        exit=Point(island switch {2=>7,4=>9,_=>piers.Count-1},0,1);
    }
    public (Vector3 a,Vector3 b) DeckEnds(int a,int b) {
        var u=piers[a];var v=piers[b];
        bool alongX=Mathf.Approximately(u.at.z,v.at.z);
        var left=u.at;var right=v.at;
        if(alongX) {
            float sign=Mathf.Sign(right.x-left.x);
            left.x+=sign*u.w*.5f;right.x-=sign*v.w*.5f;
        } else {
            float sign=Mathf.Sign(right.z-left.z);
            float x=Mathf.Abs(u.at.x)>Mathf.Abs(v.at.x)?u.at.x:v.at.x;
            left.x=right.x=x;
            left.z+=sign*u.d*.5f;right.z-=sign*v.d*.5f;
        }
        return (left,right);
    }
}
