#ifndef JELLY_DRIFT_PAINT_LAYER
#define JELLY_DRIFT_PAINT_LAYER

// RG tangent slopes, B fluid height, A entrained air. Linear data, tiled with mipmaps.
TEXTURE2D(_InkFlow); SAMPLER(sampler_InkFlow);

// The ink is drawn as a 3 cm slab: a top sheet shifted towards the eye, a side wall where
// only the footprint is covered, and a shadow on the side away from the sun. The shift is
// capped at half a cell, so players never misjudge which ink they stand on.
struct Ink {half4 body,micro;half3 t,b;half2 left,right,down,up;float2 foot;half detail,wet,aa;};
Ink Soak(float3 p,float2 atlas,float3 normal,float3 view,float fade) {
    Ink k;
    // InkField uses 12 cells per metre in a 1024 atlas, including rotated gangways.
    // Four bilinear taps reconstruct a rounded edge and a derivative for EACH team.
    const float invSize=1.0/1024.0;
    float2 cell=atlas*1024;
    float2 dx=ddx(cell),dy=ddy(cell);
    float3 tx=ddx(p)*dy.y-ddy(p)*dx.y;
    tx*=sign(dx.x*dy.y-dy.x*dx.y);
    k.t=SafeNormalize(tx);
    k.b=cross(normal,k.t);
    float footprint=max(length(dx),length(dy));
    k.detail=fade*(1-smoothstep(.48,2.0,footprint));
    k.aa=clamp(.34*footprint,.034,.40);
    k.body=SAMPLE_TEXTURE2D(_InkFlow,sampler_InkFlow,cell*.0121);
    k.micro=SAMPLE_TEXTURE2D(_InkFlow,sampler_InkFlow,cell*.0378+k.body.rg*.017);
    k.foot=atlas+invSize*k.detail*((k.micro.rg-.5)*.34+(k.body.rg-.5)*.18);
    float2 lean=float2(dot(view,k.t),dot(view,k.b))/max(dot(view,normal),.35)*.38;
    lean*=min(1,.5/max(length(lean),1e-4));
    float2 tc=k.foot+lean*invSize*k.detail;
    float s=.54*invSize;
    k.left=SAMPLE_TEXTURE2D(_Field,sampler_Field,tc-float2(s,0)).rg;
    k.right=SAMPLE_TEXTURE2D(_Field,sampler_Field,tc+float2(s,0)).rg;
    k.down=SAMPLE_TEXTURE2D(_Field,sampler_Field,tc-float2(0,s)).rg;
    k.up=SAMPLE_TEXTURE2D(_Field,sampler_Field,tc+float2(0,s)).rg;
    k.wet=dot(k.left+k.right+k.down+k.up,.25);
    return k;
}
// From here on the ink hides the ground completely.
bool Covered(Ink k) {return k.wet>=.43+k.aa;}
float PaintLayer(inout float3 base,Ink k,float3 normal,float3 view,half open,half groove) {
    const float invSize=1.0/1024.0;
    half3 t=k.t,b=k.b;
    half4 body=k.body,micro=k.micro;
    half2 left=k.left,right=k.right,down=k.down,up=k.up;
    half2 amount=(left+right+down+up)*.25;
    half wet=k.wet,detail=k.detail,aa=k.aa;
    half2 under=half2(0,0);
    half cast=0;
    UNITY_BRANCH if(detail>.02 && _Economy<.5 && !Covered(k)) {
        under=SAMPLE_TEXTURE2D_LOD(_Field,sampler_Field,k.foot,0).rg;
        float2 toSun=normalize(float2(dot(SunDir,t),dot(SunDir,b))+1e-4);
        half2 lee=SAMPLE_TEXTURE2D_LOD(_Field,sampler_Field,k.foot+toSun*1.05*invSize,0).rg;
        cast=smoothstep(.22,.62,lee.r+lee.g)*detail*open;
    }
    half footing=under.r+under.g;
    half cover=0;
    UNITY_BRANCH if(max(max(wet,footing),cast)>=.04) {

    // Fluid creeps a little further along the seams of the floor.
    wet+=groove*.09*(1-smoothstep(.55,.9,wet))*step(.05,wet);
    half mask=smoothstep(.43-aa,.43+aa,wet);
    half wall=smoothstep(.36,.56,footing)*(1-mask);
    half team=smoothstep(-aa*1.45,aa*1.45,amount.g-amount.r);
    half2 owner=half2(1-team,team);
    half3 dye=lerp(_A.rgb,_B.rgb,team);
    half depth=max(amount.r,amount.g);
    half rim=1-smoothstep(.49,.93,depth);
    // A convex meniscus bends light towards the dry surface. At a boundary
    // between teams the two curved lips meet in a narrow, darker crease.
    half2 slope=half2(dot(left-right,owner),dot(down-up,owner));
    half2 waves=(body.rg-.5)*.44+(micro.rg-.5)*(.20+.16*groove);
    half air=micro.a*detail;
    half2 bend=slope*(.25+.80*rim)+waves*(.35+.65*detail);
    half3 n=normalize(normal+t*bend.x+b*bend.y);
    half3 reflected=reflect(-view,n);
    half fresnel=1-saturate(dot(n,view));
    fresnel*=fresnel;
    half light=saturate(dot(n,SunDir));
    half facing=saturate(dot(n,normal));
    half depthTint=.93+.16*light*open+.165*(body.b-.5)+.085*(micro.b-.5);
    half3 gel=dye*depthTint*lerp(half3(1,1,1),half3(.78,.82,1.02),_Night);
    gel*=1-(.225*rim+.34*(1-facing))*detail;
    gel+=dye*(1-light)*.095;
    // Slow swells, lit on the side of the sun, give the sheet its thickness from close by.
    half swell=dot(waves,half2(dot(SunDir,t),dot(SunDir,b)));
    gel*=1+detail*lerp(.45,1,open)*clamp(swell*1.5,-.15,.19);
    // Light passes through a thin lip, so the edge glows in its own hue on the sunny side.
    gel+=dye*rim*saturate(dot(n,SunDir)-.55)*.42*open*detail;
    gel*=lerp(half3(.60,.66,.80),half3(1,1,1),open);

    // The sky above, a narrow strip light and a compact sun reflection.
    // The streak breaks up on the wave slopes rather than repeating in a grid.
    half rich=0;
    half3 sky=lerp(half3(.62,.89,1),half3(.31,.49,.99),_Night);
    UNITY_BRANCH if(_Economy<.5) {rich=1;sky=SkyLow(reflected);}
    half skyCap=smoothstep(.03,.42,reflected.y);
    half strip=abs(reflected.y-.33+.2*reflected.x);
    half gleam=(1-smoothstep(.012,.077,strip))*lerp(.12+.31*fresnel,.05+.17*fresnel,rich);
    // A second, higher light for the floor at one's feet. The swells tear it into curls.
    half roof=1-smoothstep(0,.064,abs(reflected.y-.66+.30*reflected.x-.16*reflected.z));
    gel+=roof*roof*(dye*.33+.12)*detail*lerp(.35,1,open);
    // The sun is lowered for reflections only, which draws a longer path of light.
    half spec=saturate(dot(reflected,half3(-.7374,.5344,.4115)));
    half direct=smoothstep(.945,.997,spec)*open;
    half glint=smoothstep(.9935,.9995,spec)*open;
    half bead=air*(1-air)*4;
    half horizon=max(0,1-saturate(dot(normal,view)));
    // Reflections keep most of the pigment. A pale lane would hide whose turf it is.
    half3 tinted=lerp(sky,dye*1.28+sky*.10,.76);
    gel=lerp(gel,tinted,rich*min(.30,.42*fresnel*horizon));
    gel+=lerp(sky,tinted,.7)*(.038*skyCap+lerp(.21,.12,rich)*fresnel)*(.55+.45*light);
    gel+=lerp(sky,half3(1,1,1),.35)*(gleam*(.42+.58*detail)+.13*direct)+glint*lerp(.59,.95,rich);
    gel+=detail*(.50*rim*smoothstep(.72,.95,light)*lerp(.3,1,open)+.09*bead*skyCap);
    gel*=1-.10*air;
    UNITY_BRANCH if(rich*detail>.02) {
        half3 tiny=normalize(n+t*(micro.b-.5)*1.3+b*(body.a-.5)*1.1);
        half spark=smoothstep(.972,.997,dot(reflect(-view,tiny),half3(-.7374,.5344,.4115)));
        gel+=spark*smoothstep(.52,.84,micro.b)*detail*open*.55;
    }
    // Ground just outside the deposit: soft contact, then the shadow of the lip itself.
    base*=1-.14*smoothstep(.06,.41,wet)*detail;
    base*=1-half3(.40,.32,.20)*cast*(1-max(mask,wall));
    half3 side=(under.g>under.r?_B.rgb:_A.rgb)*(.50+.24*saturate(dot(SunDir,view-normal*dot(view,normal))+.3))
        *lerp(half3(.70,.78,.92),half3(1,1,1),open)*lerp(half3(1,1,1),half3(.72,.76,1),_Night);
    base=lerp(base,side,wall);
    base=lerp(base,gel,mask);
    cover=max(mask,wall);
    }
    return cover;
}
#endif
