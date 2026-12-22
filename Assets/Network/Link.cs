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
using System.Threading;

public enum Op : byte { Hello, Roster, Ready, Move, World, Start, Loaded, Go, Paint, Finish, Back, Change, Bye, State, Signal, Bloom, Heartbeat, Resume, Cast, Fade }
public class Seat {
    public int id,team,kit,look;
    public ulong peer;
    public string name,ticket;
    public bool ready,loaded,left,bot;
}
public sealed class Link {
    const int Version=1015;
    public string reason;
    public bool retryable;
    string invitation,password,roomId,ticket=Guid.NewGuid().ToString("N");
    bool direct;
    float opened,lastRx,nextBeat;
    bool updateRoster;
    float traceAt;
    public Link Fresh()=>new Link{invitation=invitation,password=password,roomId=roomId,direct=direct,ticket=ticket,
        nick=nick,kit=kit,look=look,delay=delay,loss=loss,room=room};
    public Task Reopen()=>Open(false,invitation,direct,password,true,string.IsNullOrEmpty(invitation)?roomId:null);
    public NetworkManager net;
    UnityTransport transport;
    public ISession session;
    public string code,error,room="Jelly Drift";
    public bool host,busy,closed,joined;
    public bool Connected=>net && net.IsListening && net.IsConnectedClient && !closed;
    public readonly Seat[] seats=new Seat[10];
    public int local=-1;
    public int total {get {int n=0;foreach(var s in seats) if(s!=null&&!s.left&&!s.bot)n++;return n;}}
    public int kbps,delay,loss;
    public int Rtt=>Connected && !host?(int)transport.GetCurrentRtt(0)+delay:0;
    public Action<Op,Seat,BinaryReader> receive;
    public Action<Seat> leaving;
    public string nick;
    public int kit,look,map,minutes=3,accent,rule;
    public bool withBots;
    public bool playing;
    int bytes;
    float marker,lastHello;
    readonly Queue<(float when,byte[] data,ulong target,bool reliable)> pending=new();
    static Task signing;
    public static Task Login() {
        if(signing==null || signing.IsFaulted || signing.IsCanceled ||
            signing.IsCompletedSuccessfully && !AuthenticationService.Instance.IsSignedIn) signing=Sign();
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
        busy=true;host=create;direct=lan;invitation=key;this.password=password;this.roomId=roomId;
        using var limit=new CancellationTokenSource(18000);
        try {
            if(!lan) {
                var task=Login();
                if(await Task.WhenAny(task,Task.Delay(15000,limit.Token))!=task) throw new TimeoutException();
                await task;
            }
            if(closed) return;
            var obj=new GameObject("Jelly Network");
            transport=obj.AddComponent<UnityTransport>();
            transport.HeartbeatTimeoutMS=500;transport.DisconnectTimeoutMS=6500;
            transport.ConnectTimeoutMS=850;transport.MaxConnectAttempts=8;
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
                var relay=new RelayTransport(net,transport,create);
                if(create) {
                    var opts=new SessionOptions {Name=room,IsPrivate=hidden,MaxPlayers=10,Password=string.IsNullOrEmpty(password)?null:password};
                    session=await MultiplayerService.Instance.CreateSessionAsync(opts.WithRelayNetwork().WithNetworkHandler(relay),limit.Token);
                } else {
                    var opts=new JoinSessionOptions {Password=string.IsNullOrEmpty(password)?null:password};
                    opts.WithNetworkHandler(relay);
                    session=roomId==null?await MultiplayerService.Instance.JoinSessionByCodeAsync(key.Trim().ToUpperInvariant(),opts,limit.Token):
                        await MultiplayerService.Instance.JoinSessionByIdAsync(roomId,opts,limit.Token);
                }
                code=session.Code;room=session.Name;this.roomId=session.Id;
                if(!string.IsNullOrWhiteSpace(code)) invitation=code;
            }
            if(closed) {await Cleanup();return;}
            if(net.CustomMessagingManager==null) throw new Exception("Network not started");
            net.CustomMessagingManager.OnUnnamedMessage+=Read;
            joined=true;opened=lastRx=Time.realtimeSinceStartup;
        } catch(Exception e) {
            Debug.LogWarning("Room: "+e.GetType().Name+(e is SessionException se?" ("+se.Error+")":""));
            Fault(create?"create":"join");
            await Close();
        } finally {busy=false;}
    }
    public void Fault(string kind,bool recover=false) {
        if(closed || error!=null) return;
        if(PeerCheck.Active) Debug.Log($"DRIFT fault={kind} t={Time.realtimeSinceStartup:F2} age={Time.realtimeSinceStartup-lastRx:F2} local={local} listening={net && net.IsListening}");
        reason=kind;retryable=!host && recover && local>=0;
        error=Describe(kind,false);
    }
    public static string Describe(string kind,bool en)=>kind switch {
        "create"=>en?"Unable to create a room. Check the connection.":"방을 만들지 못했습니다. 연결을 확인해 주세요.",
        "join"=>en?"Check the code, password and connection.":"참가에 실패했습니다. 코드와 비밀번호, 연결을 확인해 주세요.",
        "version"=>en?"Version mismatch. Use the same build.":"버전이 다릅니다. 같은 버전으로 접속해 주세요.",
        "full"=>en?"No free seats.":"빈자리가 없습니다.",
        "kick"=>en?"The host removed you from the room.":"방장이 대기실에서 내보냈습니다.",
        "end"=>en?"The host closed the room.":"방장이 방을 닫았습니다.",
        "timeout"=>en?"Connection timed out.":"연결 시간이 초과됐습니다.",
        "state"=>en?"Room data could not be synchronized.":"경기 정보를 동기화하지 못했습니다.",
        _=>en?"Connection to the room was lost.":"방과 연결이 끊겼습니다."
    };
    void Fail()=>Fault("lost",true);
    void Lost(ulong peer) {
        if(closed) return;
        if(PeerCheck.Active) Debug.Log($"DRIFT disconnect callback id={peer} local={net.LocalClientId} t={Time.realtimeSinceStartup:F2} host={host}");
        if(!host) {
            if(peer==0 || peer==net.LocalClientId || !Connected) Fault("lost",true);
            return;
        }
        Vacate(peer);
    }
    void Vacate(ulong peer) {
        foreach(var seat in seats) if(seat!=null && seat.peer==peer && peer!=0 && !seat.left) {
            leaving?.Invoke(seat);
            if(playing && seat.team>0) seat.left=true;
            else seats[seat.id]=null;
            updateRoster=true;
            if(PeerCheck.Active) Debug.Log($"DRIFT vacancy seat={seat.id} peer={peer} remaining={total}");
            break;
        }
    }
    public async Task Close(bool announce=true) {
        if(closed) return;
        if(announce && Connected && (host?total>1:local>=0 && error==null)) {
            int previousDelay=delay;delay=0;
            Write(Op.Bye,w=>w.Write(host?"end":"leave"));delay=previousDelay;
            closed=true;await Task.Delay(145);
        }
        closed=true;pending.Clear();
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
            if(net.CustomMessagingManager!=null) net.CustomMessagingManager.OnUnnamedMessage-=Read;
            if(net.IsListening && !net.ShutdownInProgress) net.Shutdown();
            for(int i=0;i<50 && net && net.ShutdownInProgress;i++) await Task.Delay(16);
            UnityEngine.Object.Destroy(net.gameObject);
        }
    }
    public void Tick() {
        if(!joined || closed) return;
        float now=Time.realtimeSinceStartup;
        if(PeerCheck.Active && RunCheck.Arg("-jdTrace")!=null && now>traceAt) {
            traceAt=now+2;
            Debug.Log($"DRIFT t={now:F2} conn={Connected} peer={net.LocalClientId} seat={local} total={total} rate={kbps} age={now-lastRx:F1}");
        }
        if(updateRoster) {updateRoster=false;Roster();}
        if(host && now>nextBeat) {
            nextBeat=now+1.4f;Write(Op.Heartbeat,null,false);
        }
        if(!host && (local<0 && now-opened>12 || now-lastRx>9.5f)) Fault("timeout",true);
        if(Time.realtimeSinceStartup-marker>=1) {kbps=bytes;bytes=0;marker=Time.realtimeSinceStartup;}
        while(pending.Count>0 && pending.Peek().when<=Time.realtimeSinceStartup) {
            var item=pending.Dequeue();
            Send(item.data,item.target,item.reliable);
        }
        if(!host && Connected && local<0 && Time.realtimeSinceStartup>=lastHello) {
            lastHello=Time.realtimeSinceStartup+1;
            Write(Op.Hello,w=>{w.Write(PeerCheck.Active && PeerCheck.Version==PeerCheck.Index?Version-1:Version);w.Write(ticket);w.Write(nick);w.Write(kit);w.Write(look);});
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
            if(!host) lastRx=Time.realtimeSinceStartup;
            if(type==Op.Heartbeat) return;
            Seat from=null;
            if(host) {
                foreach(var s in seats) if(s!=null && s.peer==sender && !s.left) from=s;
                if(type==Op.Hello) {
                    if(from!=null) {Roster();return;}
                    if(r.ReadInt32()!=Version) {Write(Op.Bye,w=>w.Write("version"),true,sender);return;}
                    string tag=r.ReadString();
                    if(tag.Length!=32) {Write(Op.Bye,w=>w.Write("state"),true,sender);return;}
                    var old=playing?Array.Find(seats,s=>s!=null && s.ticket==tag):null;
                    if(old!=null) {
                        if(PeerCheck.Active) Debug.Log($"DRIFT resuming peer={sender} seat={old.id} left={old.left}");
                        from=old;from.left=false;from.loaded=false;from.peer=sender;
                    } else {
                        int seat=Array.FindIndex(seats,playing?8:1,s=>s==null);
                        if(seat<0) {Write(Op.Bye,w=>w.Write("full"),true,sender);return;}
                        string name=r.ReadString();
                        int one=0,two=0;
                        foreach(var slot in seats) if(slot!=null && slot.team>0) {if(slot.team==1) one++;else two++;}
                        from=seats[seat]=new Seat{id=seat,peer=sender,ticket=tag,team=seat<8?(one<=two?1:2):0,
                            name=name.Substring(0,Math.Min(name.Length,12)),kit=Mathf.Clamp(r.ReadInt32(),0,7),look=Outfit.Read(r.ReadInt32()).Code};
                    }
                    Roster();
                    receive?.Invoke(type,from,r);
                    return;
                }
                if(from==null) return;
                if(type==Op.Bye) {Vacate(sender);return;}
                if(type==Op.Change && !playing) {
                    Change(from,r.ReadByte(),Mathf.Clamp(r.ReadByte(),0,7),r.ReadInt32());
                    return;
                }
                if(type==Op.Ready && !playing) {from.ready=r.ReadBoolean();Roster();return;}
            } else {
                if(type==Op.Bye) {Fault(r.ReadString());return;}
                if(type==Op.Roster) {
                    Array.Clear(seats,0,10);
                    map=r.ReadByte();minutes=r.ReadByte();accent=r.ReadByte();rule=r.ReadByte();withBots=r.ReadBoolean();
                    int n=r.ReadByte();
                    if(map>3 || rule>2 || minutes<1 || minutes>5 || accent>4 || n>10) throw new InvalidDataException();
                    for(int i=0;i<n;i++) {
                        var s=new Seat{id=r.ReadByte(),peer=r.ReadUInt64(),name=r.ReadString(),
                            team=r.ReadByte(),kit=r.ReadByte(),look=Outfit.Read(r.ReadInt32()).Code,ready=r.ReadBoolean(),left=r.ReadBoolean(),bot=r.ReadBoolean()};
                        if(s.kit>=8 || s.team>2 || s.id>=10 || seats[s.id]!=null || (s.id>=8)!=(s.team==0)) throw new InvalidDataException();
                        seats[s.id]=s;
                        if(!s.bot && s.peer==net.LocalClientId) local=s.id;
                    }
                    return;
                }
            }
            receive?.Invoke(type,from,r);
        } catch(Exception e) when(e is IOException || e is ArgumentException || e is IndexOutOfRangeException || e is InvalidDataException || e is FormatException) {
            if(host) net.DisconnectClient(sender); else Fault("state");
        }
    }
    public void Change(Seat s,int team,int choice,int style) {
        if(!host || team>2 || playing) return;
        s.kit=choice;s.look=Outfit.Read(style).Code;s.ready=false;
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
        Write(Op.Bye,w=>w.Write("kick"),true,s.peer);
        DisconnectSoon(s);
    }
    async void DisconnectSoon(Seat seat) {
        await Task.Delay(250+delay);
        if(!closed && Connected && seats[seat.id]==seat) net.DisconnectClient(seat.peer,"Removed");
    }
    public void Roster() {
        if(!host) return;
        Write(Op.Roster,w=>{
            w.Write((byte)map);w.Write((byte)minutes);w.Write((byte)accent);w.Write((byte)rule);w.Write(withBots);
            w.Write((byte)Array.FindAll(seats,s=>s!=null).Length);
            foreach(var s in seats) {
                if(s==null) continue;
                w.Write((byte)s.id);w.Write(s.peer);w.Write(s.name);w.Write((byte)s.team);
                w.Write((byte)s.kit);w.Write(s.look);w.Write(s.ready);w.Write(s.left);w.Write(s.bot);
            }
        });
    }
}
