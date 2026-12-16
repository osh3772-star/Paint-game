using System;
using System.Runtime.InteropServices;
using UnityEngine;
public sealed class Gyro : IDisposable {
    const uint PadSystem=0x2000;
    const int Angular=2;
    IntPtr device;
    bool armed,missing;
    float retry;
    readonly float[] omega=new float[3];
    public bool Active=>device!=IntPtr.Zero;
    [DllImport("SDL3",CallingConvention=CallingConvention.Cdecl)] static extern byte SDL_InitSubSystem(uint flags);
    [DllImport("SDL3",CallingConvention=CallingConvention.Cdecl)] static extern void SDL_QuitSubSystem(uint flags);
    [DllImport("SDL3",CallingConvention=CallingConvention.Cdecl)] static extern IntPtr SDL_GetGamepads(out int count);
    [DllImport("SDL3",CallingConvention=CallingConvention.Cdecl)] static extern void SDL_free(IntPtr memory);
    [DllImport("SDL3",CallingConvention=CallingConvention.Cdecl)] static extern IntPtr SDL_OpenGamepad(uint id);
    [DllImport("SDL3",CallingConvention=CallingConvention.Cdecl)] static extern void SDL_CloseGamepad(IntPtr pad);
    [DllImport("SDL3",CallingConvention=CallingConvention.Cdecl)] static extern void SDL_UpdateGamepads();
    [DllImport("SDL3",CallingConvention=CallingConvention.Cdecl)] static extern byte SDL_GamepadConnected(IntPtr pad);
    [DllImport("SDL3",CallingConvention=CallingConvention.Cdecl)] static extern byte SDL_SetGamepadSensorEnabled(IntPtr pad,int sensor,byte enabled);
    [DllImport("SDL3",CallingConvention=CallingConvention.Cdecl)] static extern byte SDL_GetGamepadSensorData(IntPtr pad,int sensor,[Out] float[] data,int count);
    public Vector2 Sample(float gain) {
        if(missing) return default;
        try {
            if(!Active && Time.unscaledTime>=retry) {
                retry=Time.unscaledTime+2;
                if(!armed) armed=SDL_InitSubSystem(PadSystem)!=0;
                if(!armed) return default;
                var ids=SDL_GetGamepads(out int n);
                for(int i=0;i<n;i++) {
                    var dev=SDL_OpenGamepad((uint)Marshal.ReadInt32(ids,i*4));
                    if(dev==IntPtr.Zero) continue;
                    if(SDL_SetGamepadSensorEnabled(dev,Angular,1)!=0) {device=dev;break;}
                    SDL_CloseGamepad(dev);
                }
                if(ids!=IntPtr.Zero) SDL_free(ids);
            }
            if(!Active) return default;
            SDL_UpdateGamepads();
            if(SDL_GamepadConnected(device)==0) {Dispose();return default;}
            if(SDL_GetGamepadSensorData(device,Angular,omega,3)==0) return default;
            var speed=new Vector2(-omega[1],omega[0]);
            return speed.sqrMagnitude<.0003f?Vector2.zero:speed*(gain*Mathf.Rad2Deg*Time.unscaledDeltaTime);
        } catch(Exception e) when(e is DllNotFoundException || e is EntryPointNotFoundException) {
            missing=true;return default;
        }
    }
    public void Dispose() {
        if(Active) SDL_CloseGamepad(device);
        if(armed) SDL_QuitSubSystem(PadSystem);
        device=IntPtr.Zero;armed=false;
    }
}
