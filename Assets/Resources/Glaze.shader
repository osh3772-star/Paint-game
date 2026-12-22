Shader "Drift/Glaze" {
 Properties { _Field("Surface",2D)="black"{} _Contact("Contact",2D)="black"{} _A("A",Color)=(1,.3,0,1) _B("B",Color)=(0,.3,1,1) }
 SubShader {
 Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" }
 Pass {
 HLSLPROGRAM
 #pragma vertex vert
 #pragma fragment frag
 #pragma target 3.5
 #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
 TEXTURE2D(_Field); SAMPLER(sampler_Field);
 TEXTURE2D(_Contact); SAMPLER(sampler_Contact);
 TEXTURE2D(_TideSurface); SAMPLER(sampler_TideSurface);
 TEXTURE2D(_TideMarks); SAMPLER(sampler_TideMarks);
 TEXTURE2D(_TideMural); SAMPLER(sampler_TideMural);
 CBUFFER_START(UnityPerMaterial)
 float4 _A, _B;
 CBUFFER_END
 float _Coast, _Zone, _District;
 float4 _Riders[8];
 // Two stones, wall, its dark band, three mural paints, trim. Kit: paving, two murals, their glow.
 // Bond: width and height of a course, joint, gloss.
 float4 _CourtTint[8], _CourtKit, _CourtBond;
 TEXTURE2D(_TideRelief); SAMPLER(sampler_TideRelief);
 #include "TideLight.hlsl"
 #include "PaintLayer.hlsl"
 struct V {float4 p:POSITION; float2 uv:TEXCOORD1; float4 panel:TEXCOORD2; float3 n:NORMAL;};
 struct F {float4 p:SV_POSITION; centroid float2 uv:TEXCOORD0; float4 panel:TEXCOORD1; float3 n:TEXCOORD2;float3 w:TEXCOORD3;};
 F vert(V i) {
    F o;o.w=TransformObjectToWorld(i.p.xyz);o.p=TransformWorldToHClip(o.w);
    o.uv=i.uv;o.panel=i.panel;o.n=TransformObjectToWorldNormal(i.n);return o;
 }
 // Metre-scale screen antialiasing prevents stripes from buzzing as the camera runs.
 float Band(float d,float width,float aa) {return 1-smoothstep(width-aa,width+aa,abs(d));}
 float Crosshatch(float t,float aa) {return Band(frac(t)-.5,.25,aa);}
 float Paving(float2 uv,float kind,out float2 which,out float tone) {
    float2 f,j,id;
    UNITY_BRANCH if(kind<.5) {
        id=floor(uv*.448);f=frac(uv*.448)-.5;j=(.5-abs(f))*2.232;
    } else if(kind<1.5) {
        const float2 s=float2(1,1.7320508);
        float2 q=uv*.769;
        float4 c=floor(float4(q,q-s*.5)/s.xyxy)+.5;
        float4 h=float4(q-c.xy*s,q-(c.zw+.5)*s);
        bool first=dot(h.xy,h.xy)<dot(h.zw,h.zw);
        f=first?h.xy:h.zw;id=first?c.xy:c.zw+17.5;
        float2 a=float2(abs(f.x),dot(abs(f),s*.5));
        which=a.x>a.y?float2(-sign(f.x),0):-sign(f)*s*.5;
        tone=frac(dot(id,float2(.723,.319)));
        return (.5-max(a.x,a.y))*1.3;
    } else if(kind<2.5) {
        float2 t=uv/float2(2.4,1.2);t.x+=.5*fmod(abs(floor(t.y)),2);
        id=floor(t);f=frac(t)-.5;j=(.5-abs(f))*float2(2.4,1.2);
    } else {
        float2 c=floor(uv/.96);f=frac(uv/.96);
        bool turn=fmod(abs(c.x+c.y),2)>.5;
        if(turn) f=f.yx;
        float row=floor(f.y*3);
        f=float2(f.x,frac(f.y*3))-.5;j=(.5-abs(f))*float2(.96,.32);
        which=j.x<j.y?float2(-sign(f.x),0):float2(0,-sign(f.y));
        if(turn) which=which.yx;
        tone=frac(dot(c,float2(.723,.319))+row*.37);
        return min(j.x,j.y);
    }
    which=j.x<j.y?float2(-sign(f.x),0):float2(0,-sign(f.y));
    tone=frac(dot(id,float2(.723,.319)));
    return min(j.x,j.y);
 }
 // Four layers of paint from the strip of one wall painting. They are stored as distances, so
 // the edge is as sharp as the pixel at any size.
 half4 Mural(float2 at,float2 dx,float2 dy,float row,float tall,float px) {
    float2 scale=float2(.125,1)/tall;
    float2 uv=at*scale;
    uv.y=(row+clamp(uv.y,.015,.985))*.125;
    scale.y*=.125;
    half4 d=SAMPLE_TEXTURE2D_GRAD(_TideMural,sampler_TideMural,uv,dx*scale,dy*scale);
    return saturate((d-.5)/max(px*12.8/tall,.03)+.5);
 }
 // The slopes on screen come from outside, because ink decides per pixel whether this runs.
 float3 Sector(float3 p,float3 n,float4 face,float3 view,float2 uv,half open,float4 qd,float4 sd,float4 ud,out half groove) {
    // Relief in world axes, and lips in the axes of the panel.
    half2 bump=0,lip=0;
    half gloss=.42;
    groove=0;
    float2 q=face.xy;
    float2 size=face.zw;
    float2 dist=size*.5-abs(q);
    float edge=min(dist.x,dist.y);
    float2 qx=qd.xy,qy=qd.zw,sx=sd.xy,sy=sd.zw;
    float2 aa=max(.0015,(abs(qx)+abs(qy))*.53);
    float px=max(aa.x,aa.y);
    float detail=1-smoothstep(.016,.073,px);
    float rel=1-smoothstep(.058,.19,px);
    half4 grit=SAMPLE_TEXTURE2D_GRAD(_TideSurface,sampler_TideSurface,uv*.237,ud.xy*.237,ud.zw*.237);
    half3 enamel=half3(.84,.91,.865);
    half3 steel=half3(.038,.073,.102);
    half3 navy=half3(.016,.032,.065);
    half3 warm=half3(1,.52,.021);
    half3 guide=_CourtTint[7].rgb,deep=_CourtTint[3].rgb;
    half3 light=SunDir;
    half3 c=0;
    half sheen=.3;
    half3 glow=0;
    half worn=saturate(.81+.42*(grit.r-.4));
    half3 trim=lerp(steel,guide,.64);
    half up=n.y>.5;
    bool coast=_Coast>.5;
    bool deck=coast && up && min(size.x,size.y)>3.35;
    bool gangway=coast && up && abs(size.x-4.2)<.04;
    bool ramp=!coast && up && n.y<.999;
    bool plaza=!coast && up && size.x>35;
    UNITY_BRANCH if(plaza || (up && !ramp && !deck && !gangway)) {
        float style=_CourtKit.x;
        float2 which;float pattern;
        float jointDist=Paving(uv,style,which,pattern);
        float fine=style>2.5?1-smoothstep(.03,.15,px):rel;
        if(style>2.5) pattern=lerp(.5,pattern,fine);
        float seam=Band(jointDist,.012,px)*fine;
        c=lerp(_CourtTint[1].rgb,_CourtTint[0].rgb,pattern)*(.91+.18*grit.r);
        c*=1-.25*seam;
        c+=.05*detail*Band(jointDist-.032,.009,px);
        bump-=which*Band(jointDist-.026,.021,px)*(style>2.5?.42:.68)*fine;
        groove=seam;
        if(style<.5) {
            float2 corner=(.5-abs(frac(uv*.448)-.5))*2.232;
            float bolt=Band(length(corner-.113),.027,px)*rel;
            c*=1-.46*bolt;
            groove=max(groove,bolt);
        } else if(style<1.5) c=lerp(c,_CourtTint[4].rgb*.42,Band(jointDist,.02+.16*saturate(grit.r-.32),max(px,.02))*smoothstep(.42,.60,grit.r)*fine*.35);
        else if(style<2.5 && detail>.01) {
            float2 cell=uv*7.1,at=floor(cell);
            float4 h=frac(sin(dot(at,float2(12.99,78.23)))*float4(4375.85,2741.3,6143.7,1753.1));
            float2 away=abs(frac(cell)-.5-(h.xy-.5)*.5);
            float chip=1-smoothstep(.0,px*7.1,max(away.x+away.y*.5,away.y)-.05-.17*h.z*h.z);
            half3 tone=h.w<.4?_CourtTint[3].rgb:h.w<.62?_CourtTint[4].rgb:h.w<.76?_CourtTint[5].rgb:enamel;
            c=lerp(c,tone,chip*detail*.15);
        }
        if(plaza) {
            float2 field=abs(p.xz);
            float z=field.y;
            float r=length(p.xz);
            half3 accent=p.z<0?_A.rgb:_B.rgb;
            // The start area reads as a manufactured turntable. The territory
            // underneath stays neutral, even on teams with similar pigments.
            float2 offset=float2(p.x,z-23.4);
            float radial=length(offset);
            float border=1-smoothstep(20.92,21.04,z);
            c=lerp(lerp(steel,deep,.35)*(.93+grit.g*.22)+.045,c,border);
            float over=field.x-15.09;
            UNITY_BRANCH if(over>-.1 && z<21.1) {
                bool board=style<.5;
                float2 pitch=board?float2(.36,3.1):style>2.5?1.42:.71;
                float2 plank=p.xz/pitch;
                if(board) plank.y+=frac(floor(plank.x)*.37);
                float2 slot=(.5-abs(frac(plank)-.5))*pitch;
                float lane=min(slot.x,slot.y),mix2=frac(dot(floor(plank),float2(.717,.39)));
                half3 side=board?lerp(half3(.40,.335,.255),half3(.56,.485,.385),mix2)*(.76+.46*grit.b)
                    :lerp(deep,_CourtTint[1].rgb,.70)*(.90+.17*mix2)*(.91+.18*grit.r);
                half gap=Band(lane,.013,px)*rel;
                side*=1-.34*gap;
                half here=smoothstep(-px,px,over)*border;
                c=lerp(c,side,here);
                groove=lerp(groove,gap,here);
                bump*=1-here;
            }
            UNITY_BRANCH if(_Economy<.5 && z>18.2 && z<20.0) {
                float s=p.z<0?1:-1;
                half4 m=Mural(float2(s*p.x,19.86-z),s*sx,s*sy,_CourtKit.y,1.54,px);
                half on=smoothstep(-px,px,19.86-z)*smoothstep(-px,px,z-18.32)*(1-smoothstep(14.6-px,14.6+px,field.x));
                half3 art=lerp(c,deep,.34);
                art=lerp(art,lerp(c,_CourtTint[4].rgb,.34),m.r);
                art=lerp(art,lerp(c,_CourtTint[5].rgb,.34),m.g);
                art=lerp(art,lerp(c,enamel,.34),m.b);
                c=lerp(c,art*(.90+.2*grit.r),on*worn);
            }
            UNITY_BRANCH if(r<5+px) {
                c=lerp(c,lerp(c,_CourtTint[4].rgb*.9,.16),(1-smoothstep(4.44-px,4.44+px,r))*worn);
                c=lerp(c,navy,Band(r-4.74,.184,px));
                c=lerp(c,guide,Band(r-4.75,.098,px));
                c=lerp(c,enamel,Band(r-4.442,.039,px));
            }
            UNITY_BRANCH if(z>20.3-aa.y) {
                c=lerp(c,guide,.41*Band(z-20.62,.31,aa.y));
                c=lerp(c,enamel,Band(z-20.99,.046,aa.y));
                c=lerp(c,accent,Band(radial-2.59,.157,px));
                c=lerp(c,enamel,Band(radial-2.846,.037,px));
                // Launch ring: four lit segments that ink covers like any other floor.
                UNITY_BRANCH if(radial<3.2) {
                    float quarter=abs(frac(atan2(offset.x,offset.y)*.63662)-.5);
                    half seg=1-smoothstep(.452,.468,quarter);
                    half ring=Band(radial-.90,.108,px)*seg;
                    c=lerp(c,navy,Band(radial-.90,.150,px));
                    c=lerp(c,accent,ring);
                    c=lerp(c,enamel,Band(radial-1.075,.018,px));
                    c=lerp(c,navy,Band(radial-1.72,.022,px)*rel);
                    half spoke=Band(frac(atan2(offset.x,offset.y)*3.8197)-.5,.030/max(radial*.262,.1),px*3)*Band(radial-2.08,.20,px);
                    c=lerp(c,accent,spoke*rel);
                    glow+=accent*(ring+.6*spoke)*.55;
                }
                c=lerp(c,enamel,.83*Band(z-23.44,.042,aa.y)*step(3.04,field.x));
            }
            UNITY_BRANCH if(field.x>14.1-aa.x) {
                float lane=abs(field.x-14.97);
                c=lerp(c,trim,worn*Band(lane,.118,aa.x)*step(z,20.95));
                c=lerp(c,enamel,worn*Band(lane,.038,aa.x)*step(z,20.95));
                float ticks=Band(field.x-14.46,.26,aa.x)*Band(frac(z*.84),.083,aa.y)*step(z,17.9);
                c=lerp(c,enamel,ticks*rel);
            }
            c=lerp(c,steel,Band(z,.088,aa.y));
            c=lerp(c,enamel,Band(z,.041,aa.y)*Crosshatch(p.x*.62,aa.x));
            c=lerp(c,enamel,Band(field.x-6.83,.034,aa.x)*step(z,18.0)*Crosshatch(z*.43,aa.y)*rel);
            // Safety bands stop exactly at the fall boundary.
            UNITY_BRANCH if(edge<.8+px) {
                c=lerp(c,steel,Band(edge,.752,px));
                c=lerp(c,enamel,Band(edge-.62,.043,px));
                half3 hazard=lerp(navy,warm,Crosshatch((p.x+p.z)*.98,px));
                c=lerp(c,hazard,Band(edge-.285,.173,px));
            }
            sheen=.21;
        } else {
            c*=lerp(half3(.80,.80,.80),_CourtTint[2].rgb*1.35,.38);
            c=lerp(c,lerp(steel,deep,.5),Band(edge,.126,px));
            c=lerp(c,guide,Band(edge-.18,.038,px));
            c=lerp(c,enamel,Band(edge-.32,.024,px)*detail);
            c=lerp(c,enamel*1.1,Band(dist.x-.195,.07,px)*Band(dist.y-.195,.07,px));
        }
    } else if(ramp || gangway || deck) {
        // Local coordinates rotate with the gangways. Timber strips on the
        // passenger islands give way to slate tread plates in industrial ports.
        bool timber=deck && (_District<4.5 || abs(_District-6)<.5 || abs(_District-8)<.5);
        float2 pitch=timber?float2(.343,3.4):float2(1.32,1.05);
        float2 board=q/pitch;
        board.y+=timber?frac(floor(board.x)*.36):0;
        float2 gap=abs(frac(board+.5)-.5)*pitch;
        float seam=min(gap.x,gap.y);
        float grain=frac(dot(floor(board),float2(.717,.39)));
        half3 wood=lerp(half3(.47,.335,.205),half3(.70,.565,.390),grain);
        half3 plate=lerp(half3(.181,.248,.305),half3(.356,.436,.449),grain*.52);
        if(deck) plate=plate*.80+half3(.105,.100,.082);
        if(ramp) plate*=lerp(half3(1,1,1),_CourtTint[1].rgb*2.6,.45);
        c=timber?wood*(.75+.50*grit.b):plate*(.90+.17*grit.r);
        c*=1-.64*Band(seam,.014,px)*rel;
        c+=.083*detail*Band(seam-.032,.01,px);
        if(!gangway) {
            float2 which=frac(board+.5)-.5;
            lip-=(gap.x<gap.y?float2(sign(which.x),0):float2(0,sign(which.y)))*Band(seam-.024,.019,px)*.7*rel;
        }
        groove=Band(seam,.016,px)*rel;
        if(ramp || gangway) {
            float side=dist.x;
            float across=abs(q.x);
            float forward=gangway?q.y:q.y*sign(n.z);
            float arrow=abs(frac((forward+.67*across)*.629+.48)-.5);
            c=lerp(c,steel,.38);
            c=lerp(c,trim,Band(side,.46,aa.x));
            c=lerp(c,enamel,Band(side-.483,.043,aa.x));
            c=lerp(c,navy,Band(side-.237,.145,aa.x));
            float dash=Crosshatch((q.y+.69*across)*2.24,aa.y*2);
            c=lerp(c,ramp?guide:warm,Band(side-.237,.145,aa.x)*dash*rel);
            float middle=Band(across,min(size.x*.24,.968),aa.x);
            float print=middle*Band(arrow,.08,.82*px)*smoothstep(.04,.47,dist.y);
            if(ramp)c=lerp(c,enamel,print*worn);
            else c=lerp(c,guide,worn*Band(across-.58,.042,aa.x));
            c*=1-.22*grit.a*detail;
            glow+=guide*Band(side-.483,.023,aa.x)*.42;
            sheen=.11;
        } else {
            c=lerp(c,navy,Band(edge,.235,px));
            c=lerp(c,guide,Band(edge-.139,.059,px));
            c=lerp(c,enamel,Band(edge-.294,.031,px));
            c*=1-.46*Band(length(gap-.081),.018,px)*detail;
            sheen=.12;
        }
    } else {
        float width=size.x;
        float height=size.y;
        float foot=q.y+height*.5;
        float cap=height-foot;
        float3 seat=p-float3(n.z,0,-n.x)*q.x;
        float key=frac(dot(round((seat.xz)*40),float2(.7548777,.5698403)));
        bool broad=abs(n.y)<.5 && height>1.14 && width>(coast?1.7:2.55);
        float2 inset=dist-float2(.16,.19);
        float bevel=min(inset.x,inset.y);
        float2 brick=float2(q.x,foot)/_CourtBond.xy;
        brick.x+=.5*fmod(floor(brick.y),2);
        float2 inner=frac(brick)-.5;
        float2 joint=(.5-abs(inner))*_CourtBond.xy;
        float fine=1-smoothstep(.10,.42,px/_CourtBond.y);
        float course=Band(min(joint.x,joint.y),_CourtBond.z,px)*fine;
        c=_CourtTint[2].rgb*lerp(1,.93+.14*frac(dot(floor(brick),float2(.371,.733))),fine);
        c*=1-.24*course;
        lip+=(joint.x<joint.y?float2(sign(inner.x),0):float2(0,sign(inner.y)))*Band(min(joint.x,joint.y)-_CourtBond.z*1.7,_CourtBond.z*1.3,px)*.55*fine;
        groove=course;
        half3 band=lerp(deep,_CourtTint[2].rgb,.25);
        gloss=_CourtBond.w;
        UNITY_BRANCH if(broad && key<.76) {
            float tall=height-.46;
            float row=frac(key*8.77)<.5?_CourtKit.y:_CourtKit.z;
            half4 m=Mural(float2(key*37-q.x,foot-.27),float2(-qx.x,qx.y),float2(-qy.x,qy.y),row,tall,px);
            half paint=.60+.12*worn;
            c=lerp(c,deep,m.a*paint);
            c=lerp(c,_CourtTint[4].rgb,m.r*paint);
            c=lerp(c,_CourtTint[5].rgb,m.g*paint);
            c=lerp(c,_CourtTint[6].rgb,m.b*paint);
            c*=1-.14*course;
            glow+=(_CourtTint[4].rgb*m.r+_CourtTint[5].rgb*m.g*.8+_CourtTint[6].rgb*m.b*.62+c*.4)*_CourtKit.w;
        } else if(broad) {
            float rib=frac(q.x/.27)-.5;
            float slim=1-smoothstep(.03,.13,px);
            c=lerp(lerp(deep,_CourtTint[2].rgb,.38),guide,.10)*lerp(1,.90+.18*smoothstep(.06,.17,abs(rib)),slim);
            lip=float2(sign(rib)*smoothstep(.05,.13,abs(rib))*(1-smoothstep(.17,.25,abs(rib)))*.9*slim,0);
            float bar=abs(frac((q.x+foot)*.62)-.5);
            c=lerp(c,guide,worn*Band(foot-.55,.13,aa.y)*Band(bar,.25,px));
            groove=0;gloss=.5;
        } else if(height>.46 && width>.74) {
            float stamp=min(1.47,min(width*.79,height*.72));
            float2 st=float2(-q.x,q.y)/stamp+.5;
            float2 flip=float2(-1,1)/stamp;
            half4 logo=SAMPLE_TEXTURE2D_GRAD(_TideMarks,sampler_TideMarks,st,qx*flip,qy*flip);
            half print=(width<3.6?logo.r:logo.a)*step(max(abs(st.x-.5),abs(st.y-.5)),.492);
            c=lerp(c,_CourtTint[6].rgb,print*worn*.92);
            glow+=print*guide*.36;
        }
        c=lerp(lerp(steel,deep,.45),c,smoothstep(-.042,.022,bevel));
        c=lerp(c,navy,Band(bevel-.031,.019,px));
        c=lerp(c,guide,Band(cap-.131,.052,aa.y));
        c=lerp(c,enamel,Band(cap-.046,.023,aa.y));
        c=lerp(c,enamel*.66,Band(foot-.244,.025,aa.y));
        lip-=(inset.x<inset.y?float2(sign(q.x),0):float2(0,sign(q.y)))*Band(bevel-.012,.026,px)*.8*rel;
        c+=Band(length(abs(dist-.106)),.027,px)*.34*detail;
        c*=.90+.19*grit.r;
        c*=.42+.58*smoothstep(-.04,.45,foot);
        sheen=.28;
    }
    UNITY_BRANCH if(_Economy<.5 && detail>.01) {
        half4 relief=SAMPLE_TEXTURE2D_GRAD(_TideRelief,sampler_TideRelief,uv*.71,ud.xy*.71,ud.zw*.71);
        bump+=(relief.rg-.5)*.62*detail;
        gloss*=.55+.9*relief.a;
        c*=lerp(1,.88+.24*relief.b,detail);
    }
    half3 bt=abs(n.y)>.5 || abs(n.x)<=.5?half3(1,0,0):half3(0,0,1);
    half3 bb=abs(n.y)>.5?half3(0,0,1):half3(0,1,0);
    half3 ft=abs(n.y)>.5?half3(1,0,0):half3(n.z,0,-n.x);
    half3 fb=abs(n.y)>.5?half3(0,0,-1):half3(0,1,0);
    half3 m=normalize(n+bt*bump.x+bb*bump.y+ft*lip.x+fb*lip.y);
    // Curved highlight on the edges without increasing the simulation mesh.
    half bevel=Band(edge,.037,px)*rel;
    half sunlit=smoothstep(-.34,.71,dot(m,light))*lerp(.03,1,open);
    half3 shade=lerp(half3(.408,.560,.752),half3(1.12,1.063,.963),sunlit);
    half spec=pow(saturate(dot(m,SafeNormalize(light+view))),lerp(16,58,gloss))*lerp(.7,1.5,gloss)*open;
    half rim=1-saturate(dot(m,view));
    c=c*shade+(.055*rim*rim+spec*.42)*sheen;
    c+=bevel*(.058+.164*saturate(dot(n,light))*open);
    c*=lerp(half3(1,1,1),half3(.51,.60,.82),_Night);
    // Glazed tiles pick up the sky at low angles.
    half graze=pow(1-saturate(dot(n,view)),4)*(.30+.55*gloss)*.30;
    UNITY_BRANCH if(_Economy<.5 && graze>.012) c=lerp(c,SkyLow(reflect(-view,normalize(lerp(n,m,.35)))),graze*lerp(.45,1,open));
    return c+glow*_Night;
 }
 half4 frag(F i):SV_Target {
    float3 p=i.w;
    float2 uv=abs(i.n.y)>.5?p.xz:float2(p.x+p.z,p.y);
    float3 view=normalize(_WorldSpaceCameraPos-p);
    float fade=1-smoothstep(8,34,distance(_WorldSpaceCameraPos,p));
    half open=SunOpen(p,i.n),groove=0;
    float4 qd=float4(ddx(i.panel.xy),ddy(i.panel.xy)),sd=float4(ddx(p.xz),ddy(p.xz)),ud=float4(ddx(uv),ddy(uv));
    Ink ink=Soak(p,i.uv,i.n,view,fade);
    float3 base=0;
    UNITY_BRANCH if(!Covered(ink)) base=Sector(p,i.n,i.panel,view,uv,open,qd,sd,ud,groove);
    float mask=PaintLayer(base,ink,i.n,view,open,groove);
    if(_Zone>.5 && i.n.y>.6) {
        float d=max(abs(p.x),abs(p.z));
        float3 borderInk=_Zone<1.5?float3(.83,1,.07):(_Zone<2.5?_A.rgb:_B.rgb);
        if(d<5) base=lerp(base,borderInk,(1-mask)*.13);
        if(abs(d-5)<.17) base=float3(.022,.035,.068);
        if(abs(d-5)<.10) base=borderInk+.2;
        if(abs(d-4.73)<.035 && frac((p.x+p.z)*1.4)<.6) base=1;
    }
    if(i.n.y>.5) {
        // Project each rider towards the same lee side as the scenery. The
        // contact circle stays anchored while the head follows the elevation.
        float shadow=0;
        [unroll] for(int j=0;j<8;j++) {
            float4 rider=_Riders[j];
            float3 delta=p-rider.xyz;
            float2 offset=delta.xz+float2(.69,-.385)*delta.y;
            if(dot(offset,offset)>5.8) continue;
            float2 along=float2(dot(offset,float2(.874,-.487)),dot(offset,float2(.487,.874)));
            float2 stem=float2(along.x-clamp(along.x,0,.95*rider.w),along.y);
            float body=1-smoothstep(.046,.218,dot(stem,stem));
            float2 head=along-float2(.994*rider.w,0);
            float crest=1-smoothstep(.08,.249,dot(head,head));
            float feet=1-smoothstep(.015,.177,dot(delta.xz,delta.xz));
            float project=max(body,crest)*(1-smoothstep(.25,1.31,abs(delta.y)));
            shadow=max(shadow,(.54*project+.41*feet*saturate(1-abs(delta.y)*2.4))*rider.w);
        }
        if((_Coast>.5 && min(i.panel.z,i.panel.w)>3.35) || (_Coast<.5 && i.panel.z>35)) {
            half contact=SAMPLE_TEXTURE2D(_Contact,sampler_Contact,p.xz/float2(36,54)+.5).r;
            base*=1-contact*.59*half3(.79,.66,.46);
        }
        base*=1-shadow*lerp(.42,1,open)*half3(.86,.739,.51);
    }
    base=Atmos(base,p,.46);
    return half4(base,1);
 }
 ENDHLSL
 }
 }
}
