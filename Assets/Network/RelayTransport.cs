using System;
using System.Threading;
using System.Threading.Tasks;
using Unity.Netcode;
using Unity.Netcode.Transports.UTP;
using Unity.Services.Multiplayer;

// MPS can request a stop on transport loss, on leave and again on session disposal.
// Keep the owner scoped to this link so a late stop cannot affect a new room.
internal sealed class RelayTransport:INetworkHandler {
    readonly NetworkManager manager;
    readonly UnityTransport transport;
    readonly bool host;
    Task closing;
    public RelayTransport(NetworkManager owner,UnityTransport utp,bool create) {
        manager=owner;transport=utp;host=create;
    }
    public Task StartAsync(NetworkConfiguration config)=>StartAsync(config,CancellationToken.None);
    public async Task StartAsync(NetworkConfiguration config,CancellationToken token) {
        token.ThrowIfCancellationRequested();
        if(!manager || !transport || config.Type!=NetworkType.Relay || (config.Role==NetworkRole.Client)==host)
            throw new InvalidOperationException("Relay role does not match the room");
        if(manager.IsListening && manager.IsConnectedClient) return;
        if(closing!=null) await closing;
        closing=null;
        transport.SetRelayServerData(config.RelayServerData);
        if(!(host?manager.StartHost():manager.StartClient())) throw new InvalidOperationException("Network initialization failed");
        try {
            for(int i=0;i<450;i++) {
                token.ThrowIfCancellationRequested();
                if(!manager || !manager.IsListening || manager.ShutdownInProgress) throw new InvalidOperationException("Transport stopped");
                if(manager.IsConnectedClient) return;
                await Task.Delay(20,token);
            }
            throw new TimeoutException("No response from relay");
        } catch {await StopAsync();throw;}
    }
    public Task StopAsync()=>closing??=Stop();
    async Task Stop() {
        if(!manager) return;
        if(manager.IsListening && !manager.ShutdownInProgress) manager.Shutdown();
        for(int i=0;i<125 && manager && manager.ShutdownInProgress;i++) await Task.Delay(16);
    }
}
