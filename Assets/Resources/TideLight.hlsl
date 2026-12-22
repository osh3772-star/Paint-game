#ifndef JELLY_DRIFT_TIDE_LIGHT
#define JELLY_DRIFT_TIDE_LIGHT

// One sun, one sky and one haze for every material. Colours match Panorama.shader.
float _Night, _Economy, _CourtShade;
TEXTURE2D(_CourtSun); SAMPLER(sampler_CourtSun);
TEXTURE2D(_TideSky); SAMPLER(sampler_TideSky);
static const half3 SunDir=half3(-.5414,.7846,.3021);

// Sun map (SunMap.cs): height below which a spot is in shade, and how far inside the outline it is.
half SunOpen(float3 p,float3 n) {
    // The push along the normal keeps sunlit walls from shadowing themselves.
    float2 at=p.xz+n.xz*.11;
    half open=1;
    if(_CourtShade>.5 && all(abs(at)<float2(17.95,26.95))) {
        float2 map=SAMPLE_TEXTURE2D_LOD(_CourtSun,sampler_CourtSun,at/float2(36,54)+.5,0).rg;
        open=1-map.g*smoothstep(.02,.17,map.r-p.y);
    }
    return open;
}
half3 SkyHorizon() {
    float afterglow=4*_Night*(1-_Night);
    return lerp(lerp(half3(.67,.927,1),half3(.24,.105,.45),_Night),half3(1,.444,.29),afterglow*.77);
}
// Reflected sky. The fixed level blurs the clouds and hides the seam of atan2.
half3 SkyLow(float3 d) {
    half h=saturate(d.y);
    half3 mid=lerp(half3(.064,.536,.99),half3(.087,.087,.382),_Night);
    half3 zenith=lerp(half3(.018,.258,.87),half3(.012,.024,.137),_Night);
    half3 c=lerp(SkyHorizon(),mid,smoothstep(-.08,.30,h));
    c=lerp(c,zenith,smoothstep(.15,.69,h));
    float2 uv=float2(atan2(d.x,d.z)/6.283185+.5,h*1.39);
    half4 bank=SAMPLE_TEXTURE2D_LOD(_TideSky,sampler_TideSky,uv,2.4);
    half3 cloud=lerp(half3(.62,.80,1.04),half3(1.05,1.03,1.02),bank.g);
    cloud=lerp(cloud,half3(.25,.25,.62),_Night);
    return lerp(c,cloud,bank.r*(1-smoothstep(.58,.86,h))*.85);
}
// Aerial perspective. 'keep' holds players and droplets clearer than the scenery.
half3 Atmos(half3 c,float3 p,half keep) {
    float3 v=p-_WorldSpaceCameraPos;
    float d=length(v);
    float f=1-exp(-max(0,d-18)*.0150);
    f*=lerp(1,.52,saturate((p.y-2)*.05));
    half3 air=lerp(SkyHorizon(),half3(.34,.72,.97),.74*saturate(1-1.6*_Night));
    half toward=pow(saturate(dot(v/max(d,.001),SunDir)*.5+.5),6);
    air+=lerp(half3(.12,.09,.03),half3(.05,.08,.20),_Night)*toward;
    return lerp(c,air,saturate(f)*keep);
}
#endif
