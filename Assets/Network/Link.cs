using UnityEngine;
using Unity.Netcode;
using Unity.Netcode.Transports.UTP;
using Unity.Collections;
using Unity.Services.Core;
using Unity.Services.Authentication;
using Unity.Services.Multiplayer;
using System;
using System.Collections.Generic;
using System.Threading.Tasks;
using System.IO;

public enum Op : byte { Hello, Roster, Ready, Move, World, Start, Loaded, Go, Paint, Finish, Back, Change, Bye, State, Signal, Bloom }
public class Seat {
    public int id,team,kit,look;
    public ulong peer;
    public string name;
    public bool ready,loaded,left;
}
public sealed class Link {
    const int Version=1001;
    public NetworkManager net;
    UnityTransport transport;
    public ISession session;
    public string code,error,room="Jelly Drift";
    public bool host,busy,closed,joined;
    public bool Connected=>net && net.IsListening && net.IsConnectedClient && !closed;
    public readonly Seat[] seats=new Seat[10];
    public int local=-1;
    public int total {get {int n=0;foreach(var s in seats) if(s!=null&&!s.left)n++;return n;}}
    public int kbps,delay,loss;
    public int Rtt=>Connected && !host?(int)transport.GetCurrentRtt(0)+delay:0;
    public Action<Op,Seat,BinaryReader> receive;
    public Action<Seat> leaving;
    public string nick;
    public int kit,look,map,minutes=3,accent;
    public bool playing;
    int bytes;
    float marker,lastHello;
    readonly Queue<(float when,byte[] data,ulong target,bool reliable)> pending=new();
    static Task signing;
    public static Task Login() {
        if(signing==null || signing.IsFaulted || signing.IsCanceled) signing=Sign();
        return signing;
    }
    static async Task Sign() {
        var options=new InitializationOptions();
        string peer=RunCheck.Arg("-jdPeer");
        if(peer!=null) options.SetProfile("jdtest"+peer);
        if(UnityServices.State!=ServicesInitializationState.Initialized) await UnityServices.InitializeAsync(options);
        if(!AuthenticationService.Instance.IsSignedIn) await AuthenticationService.Instance.SignInAnonymouslyAsync();
    }
    public async Task Open(bool create,string key=null,bool lan=false,string password=null,bool hidden=true,string roomId=null) {
        busy=true;host=create;
        try {
            if(!lan) await Login();
            if(closed) return;
            var obj=new GameObject("Jelly Network");
            transport=obj.AddComponent<UnityTransport>();
            net=obj.AddComponent<NetworkManager>();
            net.NetworkConfig=new NetworkConfig{NetworkTransport=transport,EnableSceneManagement=false,
                TickRate=30,EnableNetworkLogs=false};
            net.LogLevel=LogLevel.Error;
            net.OnClientDisconnectCallback+=Lost;
            net.OnTransportFailure+=Fail;
            if(host) {local=0;seats[0]=new Seat{id=0,peer=0,team=1,name=nick,kit=kit,look=look};}
            if(lan) {
                transport.SetConnectionData(create?"127.0.0.1":key,17837,create?"0.0.0.0":null);
                if(!(create?net.StartHost():net.StartClient())) throw new Exception("Transport unavailable");
                code="LAN";
            } else {
                if(create) {
                    var opts=new SessionOptions {Name=room,IsPrivate=hidden,MaxPlayers=10,Password=string.IsNullOrEmpty(password)?null:password};
                    session=await MultiplayerService.Instance.CreateSessionAsync(opts.WithRelayNetwork());
                } else {
                    var opts=new JoinSessionOptions {Password=string.IsNullOrEmpty(password)?null:password};
                    session=roomId==null?await MultiplayerService.Instance.JoinSessionByCodeAsync(key.Trim().ToUpperInvariant(),opts):
                        await MultiplayerService.Instance.JoinSessionByIdAsync(roomId,opts);
                }
                code=session.Code;room=session.Name;
            }
            if(closed) {await Cleanup();return;}
            if(net.CustomMessagingManager==null) throw new Exception("Network not started");
            net.CustomMessagingManager.OnUnnamedMessage+=Read;
            joined=true;
        } catch(Exception e) {
            Debug.LogWarning("Room: "+e.GetType().Name+" "+e.Message);
            error=create?"방을 만들지 못했습니다. 연결을 확인해 주세요.":"참가에 실패했습니다. 코드와 비밀번호를 확인해 주세요.";
            await Close();
        } finally {busy=false;}
    }
    void Fail()=>error="네트워크 연결이 끊겼습니다.";
    void Lost(ulong peer) {
        if(closed) return;
        if(!host) {error??="방장이 방을 닫았거나 연결이 끊겼습니다.";return;}
        foreach(var seat in seats) if(seat!=null && seat.peer==peer && peer!=0) {
            leaving?.Invoke(seat);
            if(playing) seat.left=true;
            else seats[seat.id]=null;
            break;
        }
        Roster();
    }
    public async Task Close() {
        if(closed) return;
        closed=true;
        await Cleanup();
    }
    async Task Cleanup() {
        if(session!=null) {
            var s=session;session=null;
            try {if(s.IsHost) await s.AsHost().DeleteAsync();else await s.LeaveAsync();}
            catch(Exception e) {Debug.LogWarning("Room close: "+e.GetType().Name);}
        }
        if(net) {
            net.OnClientDisconnectCallback-=Lost;net.OnTransportFailure-=Fail;
            if(net.IsListening) net.Shutdown();
            UnityEngine.Object.Destroy(net.gameObject);
        }
    }
    public void Tick() {
        if(!joined || closed) return;
        if(Time.realtimeSinceStartup-marker>=1) {kbps=bytes;bytes=0;marker=Time.realtimeSinceStartup;}
        while(pending.Count>0 && pending.Peek().when<=Time.realtimeSinceStartup) {
            var item=pending.Dequeue();
            Send(item.data,item.target,item.reliable);
        }
        if(!host && Connected && local<0 && Time.realtimeSinceStartup>=lastHello) {
            lastHello=Time.realtimeSinceStartup+1;
            Write(Op.Hello,w=>{w.Write(Version);w.Write(nick);w.Write(kit);w.Write(look);});
        }
    }
    public void Write(Op type,Action<BinaryWriter> body=null,bool reliable=true,ulong target=ulong.MaxValue) {
        if(!Connected) return;
        using var buf=new MemoryStream(512);
        using var writer=new BinaryWriter(buf);
        writer.Write((byte)type);body?.Invoke(writer);
        var data=buf.ToArray();
        if(!reliable && loss>0 && UnityEngine.Random.Range(0,100)<loss) return;
        if(delay>0) pending.Enqueue((Time.realtimeSinceStartup+delay*.0005f,data,target,reliable));
        else Send(data,target,reliable);
    }
    void Send(byte[] data,ulong target,bool reliable) {
        if(!Connected) return;
        using var w=new FastBufferWriter(data.Length,Allocator.Temp);
        w.WriteBytesSafe(data);
        var delivery=reliable?NetworkDelivery.ReliableSequenced:NetworkDelivery.UnreliableSequenced;
        if(!host) {
            net.CustomMessagingManager.SendUnnamedMessage(0,w,delivery);bytes+=data.Length;
        } else foreach(ulong id in net.ConnectedClientsIds) {
            if(id==0 || target!=ulong.MaxValue && target!=id) continue;
            net.CustomMessagingManager.SendUnnamedMessage(id,w,delivery);bytes+=data.Length;
        }
    }
    void Read(ulong sender,FastBufferReader reader) {
        if(closed || !host && sender!=0 || reader.Length<1 || reader.Length>8192) return;
        byte[] data=new byte[reader.Length];
        reader.ReadBytesSafe(ref data,data.Length);
        bytes+=data.Length;
        using var r=new BinaryReader(new MemoryStream(data));
        try {
            Op type=(Op)r.ReadByte();
            Seat from=null;
            if(host) {
                foreach(var s in seats) if(s!=null && s.peer==sender && !s.left) from=s;
                if(type==Op.Hello) {
                    if(from!=null) {Roster();return;}
                    if(r.ReadInt32()!=Version) {Write(Op.Bye,w=>w.Write("버전이 다릅니다."),true,sender);return;}
                    int seat=Array.FindIndex(seats,playing?8:1,s=>s==null);
                    if(seat<0) {Write(Op.Bye,w=>w.Write("빈자리가 없습니다."),true,sender);return;}
                    string name=r.ReadString();
                    from=seats[seat]=new Seat{id=seat,peer=sender,team=seat<8?(Array.FindAll(seats,q=>q!=null && q.team==1).Length<=Array.FindAll(seats,q=>q!=null && q.team==2).Length?1:2):0,
                        name=name.Substring(0,Math.Min(name.Length,12)),kit=Mathf.Clamp(r.ReadInt32(),0,7),look=r.ReadInt32()};
                    Roster();
                    receive?.Invoke(type,from,r);
                    return;
                }
                if(from==null) return;
                if(type==Op.Change && !playing) {
                    Change(from,r.ReadByte(),Mathf.Clamp(r.ReadByte(),0,7),r.ReadInt32());
                    return;
                }
                if(type==Op.Ready && !playing) {from.ready=r.ReadBoolean();Roster();return;}
            } else {
                if(type==Op.Bye) {error=r.ReadString();return;}
                if(type==Op.Roster) {
                    Array.Clear(seats,0,10);
                    map=r.ReadByte();minutes=r.ReadByte();accent=r.ReadByte();
                    int n=r.ReadByte();
                    for(int i=0;i<n;i++) {
                        var s=new Seat{id=r.ReadByte(),peer=r.ReadUInt64(),name=r.ReadString(),
                            team=r.ReadByte(),kit=r.ReadByte(),look=r.ReadInt32(),ready=r.ReadBoolean(),left=r.ReadBoolean()};
                        seats[s.id]=s;
                        if(s.peer==net.LocalClientId) local=s.id;
                    }
                    return;
                }
            }
            receive?.Invoke(type,from,r);
        } catch(Exception e) when(e is IOException || e is ArgumentException || e is IndexOutOfRangeException) {
            error="방 데이터 형식이 다릅니다.";
        }
    }
    public void Change(Seat s,int team,int choice,int style) {
        if(!host || team>2 || playing) return;
        s.kit=choice;s.look=style;s.ready=false;
        if(s.team!=team && s.id!=0 || s.id==0 && team!=0) {
            int occupied=Array.FindAll(seats,v=>v!=null && v.team==team).Length;
            if(occupied<(team==0?2:4)) {
                if(team==0 || s.team==0) {
                    int next=Array.FindIndex(seats,team==0?8:0,team==0?2:8,v=>v==null);
                    if(next>=0) {seats[s.id]=null;s.id=next;seats[next]=s;s.team=team;}
                } else s.team=team;
            }
        }
        Roster();
    }
    public void Kick(Seat s) {
        if(!host || s.id==0) return;
        Write(Op.Bye,w=>w.Write("방장이 대기실에서 내보냈습니다."),true,s.peer);
        net.DisconnectClient(s.peer,"Room closed by host");
    }
    public void Roster() {
        if(!host) return;
        Write(Op.Roster,w=>{
            w.Write((byte)map);w.Write((byte)minutes);w.Write((byte)accent);
            w.Write((byte)Array.FindAll(seats,s=>s!=null).Length);
            foreach(var s in seats) {
                if(s==null) continue;
                w.Write((byte)s.id);w.Write(s.peer);w.Write(s.name);w.Write((byte)s.team);
                w.Write((byte)s.kit);w.Write(s.look);w.Write(s.ready);w.Write(s.left);
            }
        });
    }
}
