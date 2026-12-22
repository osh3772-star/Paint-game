#ifndef JELLY_DRIFT_GEAR
#define JELLY_DRIFT_GEAR

// Moulded plastic, metal and clear ink chambers of the hand tools.
// UV2.x: 0 enamel, 1 team dye, 2 chamber along z, 3 chamber along y, 4 glows when hot, 5 metal, 6 pale dye. UV2.y: gloss.
half3 GearChamber(F i,float3 n,float3 v,half3 l,half open,float3 pixel) {
    // UV carries radius and half length, UV2.y the offset of twin pods.
    float r=i.uv.x,half_=i.uv.y,twin=i.uv.w;
    float3 centre=TransformObjectToWorld(float3(0,0,0));
    float3 axis=TransformObjectToWorldDir(i.uv.z>2.5?float3(0,1,0):float3(0,0,1));
    float3 side=TransformObjectToWorldDir(float3(1,0,0));
    float size=length(TransformObjectToWorldDir(float3(0,0,1),false));
    float reach=size*(r+max(0,half_-r)*abs(axis.y)+twin*abs(side.y));
    float2 slope=_Ink.yz;
    float level=(2*saturate(_Ink.x)-1)*reach*.94;
    float3 at=i.w-centre;
    float ripple=_Ink.w*size*.006*sin(at.x*95/size+_Time.y*21)*sin(at.z*83/size-_Time.y*17);
    float gap=at.y-dot(at.xz,slope)-level-ripple;
    float aa=max(pixel.y+dot(pixel.xz,abs(slope)),.0004);
    half wet=1-smoothstep(-aa,aa,gap);
    half face=saturate(dot(n,v)),edge=1-face;
    half lit=smoothstep(-.35,.75,dot(n,l))*lerp(.55,1,open);
    half depth=saturate((at.y-dot(at.xz,slope)-level)/(-1.7*reach));
    half3 ink=_Team.rgb*(.60+.46*lit)*lerp(1.12,.80,depth)+_Team.rgb*edge*.10;
    // A few bubbles climb along the wall and stop under the surface.
    float2 cell=float2(atan2(dot(at,side),dot(at,cross(axis,side)))*1.9,at.y/size*34-_Time.y*(.7+2.4*_Ink.w));
    float2 id=floor(cell),f=frac(cell)-.5;
    float h=frac(sin(dot(id,float2(12.98,78.23)))*43758.5);
    float2 off=(float2(h,frac(h*7.3))-.5)*.5;
    float bead=length(f-off),rad=.10+.13*frac(h*3.7);
    half bubble=(1-smoothstep(rad*.75,rad,bead))*step(.70,h)*(1-smoothstep(.25,.7,pixel.y/size*34));
    ink+=bubble*(.10+.22*smoothstep(rad*.2,rad*.8,bead));
    // Looking down through the empty part: the surface of the ink, or the far wall.
    half3 sky=SkyLow(reflect(-v,n));
    half3 empty=lerp(half3(.60,.76,.86),half3(.86,.95,1),lit)*lerp(.55,1,open)*lerp(1,.5,_Night);
    empty=lerp(empty,_Team.rgb,.13);
    float fall=v.y-dot(v.xz,slope);
    if(fall>.02) {
        float3 q=TransformWorldToObject(i.w-v*(gap/fall));
        q.x=abs(q.x)-twin;
        float a=i.uv.z>2.5?q.y:q.z,b=i.uv.z>2.5?q.z:q.y;
        float far=max(0,abs(a)-max(0,half_-r)*step(i.uv.z,2.5));
        float inside=sqrt(q.x*q.x+b*b+(i.uv.z>2.5?0:far*far))/r;
        half seen=1-smoothstep(.93,.99,inside);
        half3 top=_Team.rgb*1.12+.10+.16*smoothstep(.80,.93,inside);
        empty=lerp(empty,top,seen*step(0,gap));
    }
    half3 c=lerp(empty,ink,wet);
    c+=(1-smoothstep(aa,aa*2+.0035*size,abs(gap)))*(.16+.30*_Team.rgb);
    half gleam=saturate(dot(n,normalize(l+v)));
    float3 up=normalize(axis*.001+cross(v,cross(float3(0,1,0),v)));
    float lane=dot(n,normalize(cross(up,v)));
    c+=(smoothstep(.34,.40,lane)-smoothstep(.56,.62,lane))*.13+(smoothstep(-.70,-.66,lane)-smoothstep(-.78,-.74,lane))*.10;
    c+=smoothstep(.975,.992,gleam)*.55;
    c+=sky*edge*edge*.42;
    return c*lerp(.52,1,smoothstep(.0,.24,face));
}
half4 GearPaint(F i) {
    half3 tex=SAMPLE_TEXTURE2D(_MainTex,sampler_MainTex,i.uv.xy).rgb*i.base;
    float3 n=normalize(i.n),v=normalize(_WorldSpaceCameraPos-i.w);
    n*=dot(n,v)<0?-1:1;
    half3 l=normalize(SunDir+.42*v);
    half open=SunOpen(i.w,0);
    half kind=i.uv.z;
    half3 c;
    float3 pixel=abs(ddx(i.w))+abs(ddy(i.w));
    UNITY_BRANCH if(kind>1.5 && kind<3.5) c=GearChamber(i,n,v,l,open,pixel);
    else {
        half gloss=saturate(i.uv.w);
        half dye=step(abs(kind-1),.4),pale=step(5.5,kind),hot=step(abs(kind-4),.4),metal=step(abs(kind-5),.4);
        half3 paint=tex*lerp(half3(1,1,1),_Team.rgb*1.04,dye);
        paint=lerp(paint,tex*(.56*_Team.rgb+.44),pale);
        half d=dot(n,l),face=saturate(dot(n,v)),edge=1-face;
        half3 shade=lerp(half3(.50,.52,.78),half3(.60,.50,.62),dye);
        half3 light=lerp(shade,half3(1.06,1.04,1.0),smoothstep(-.34,.22,d));
        light*=lerp(.96,1.13,smoothstep(.25,.9,d));
        light+=saturate(-n.y)*half3(.05,.04,.05);
        c=paint*light*lerp(half3(.62,.70,.86),half3(1,1,1),open);
        half3 sky=SkyLow(reflect(-v,n));
        half fresnel=.05+.95*pow(edge,4);
        half3 plain=lerp(dot(sky,half3(.3,.5,.2)).xxx,sky,.35);
        half3 mirror=c*plain*2.1+.10*plain*light;
        c=lerp(c,mirror,metal*.62);
        c+=sky*gloss*(fresnel*.34+.035)*lerp(.6,1,open);
        half h=saturate(dot(n,normalize(l+v)));
        half3 glint=lerp(half3(1,.97,.92),half3(.62,.84,1),_Night);
        c+=glint*gloss*open*(.50*smoothstep(.978,.993,h)+.13*smoothstep(.86,.985,h));
        c+=paint*.16*pow(edge,3);
        half pulse=_Heat*(.86+.14*sin(_Time.y*23));
        c=lerp(c,_Team.rgb*1.15+.55*pulse,hot*pulse*.88);
        c*=1-.26*(1-smoothstep(.05,.27,face));
        c=lerp(c,c*half3(.66,.75,1.03)+edge*edge*half3(.07,.05,.11),_Night*.72);
    }
    if(i.w.y>39.97 && i.w.y<40.046) c*=.46+.54*smoothstep(.11,.568,length(i.w.xz));
    return half4(Atmos(c,i.w,.42),1);
}
#endif
