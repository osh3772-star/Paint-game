# Executed in Atelier.py. All geometry is outside the collision course.
def stadium(night):
    banner='53F5E6' if night else 'FF5651'
    metal='3C4174' if night else '3D6379'
    trim='84D7EB' if night else salt
    objects=[]
    for i in range(4):
        a=pi*.5*i; ca,sa=cos(a),sin(a)
        p=Part(('Garden' if night else 'Pier')+'Side'+str(i))
        def pt(x,y,z):return (ca*x-sa*y,sa*x+ca*y,z)
        def block(x,y,z,w,d,h,c,b=.04):
            p.box(pt(x,y,z),(w,d,h),c,b,(0,0,90*i),1)
        def bar(x,y,z,u,v,w,r,c):
            p.rod(pt(x,y,z),pt(u,v,w),r,c,8)
        span=18 if i%2==0 else 27
        reach=45-span
        # Lower retaining walls and illuminated bumpers leave all fall lanes open.
        block(0,reach+.11,-.72,span*2,.22,1.23,metal)
        block(0,reach+.243,-.34,span*2,.12,.16,banner)
        for x in range(-span+2,span,3):
            block(x,reach+.36,-.65,1.52,.38,.62,ink,.09)
            block(x,reach+.34,-.36,.23,.42,.24,trim,.05)
        # Freestanding race beacons, suspended ribbon, observation gantries.
        for sign in [-1,1]:
            x=sign*(span*.64+.55)
            y=reach+3
            bar(x,y,-3,x,y,6.37,.146,metal)
            p.tube(pt(x,y,1.34),(.23,.23,2.13),banner,n=10)
            p.ball(pt(x,y,6.38),(.33,.33,.33),sun,n=10)
            block(x,y,4.67,.83,.27,2.32,trim,.07)
            for j in range(3):block(x,y-.16,4.15+j*.53,.52,.112,.244,banner,.035)
            bar(x,y,6.28,-sign*.02,y,5.3,.026,ink)
            for j in range(1,10):
                t=j/10
                block(x*t,y,5.06+t*.985,.57,.046,.53,R.choice([sun,trim,banner,teal]),0)
        for j in range(7):
            u=(j-3)*7.6
            v=reach+R.uniform(11,18)
            if night:
                high=R.uniform(2.3,7.6)
                p.tube(pt(u,v,high*.5-1.5),(2.19,2.19,3+high),metal,n=12,taper=.73)
                p.hoop(pt(u,v,high-.14),1.76,.145,teal,n=16)
                p.ball(pt(u,v,high+.8),(2.41,2.41,2.8),'344292',n=14)
                for k in range(7):
                    phi=k*tau/7
                    p.ball(pt(u+cos(phi)*1.43,v+sin(phi)*1.43,high+2.42),(.85,.93,2.51),
                        R.choice(['28CAA9','268995','2C637D']),(0,47,math.degrees(phi+a)),10)
                p.ball(pt(u,v,high+4.1),(1.15,1.15,1.29),'FE70C6',n=12)
                for k in range(5):
                    theta=k*tau/5
                    p.ball(pt(u+cos(theta),v+sin(theta),high+4.22),(.56,.56,.64),'F5B2FE',n=10)
            else:
                high=R.uniform(2,8)
                block(u,v,high*.5-1.35,6.38,5,high+3,R.choice([trim,'5D9DAF','D3E6DC','FFA86C']),.2)
                block(u,v,high+.18,6.78,5.35,.57,R.choice([metal,banner,teal]),.11)
                for level in range(int(high/1.4)):
                    block(u,v-2.46,high-1.13-1.38*level,5.7,.25,.83,ink,.08)
                    for k in range(4):block(u-2.13+1.42*k,v-2.6,high-1.11-1.38*level,1.12,.1,.57,'6CBCD1',.04)
                p.tube(pt(u+1,v,high+1.18),(.72,.72,1.65),trim,n=12)
                p.tube(pt(u+1,v,high+2.08),(.77,.77,.33),metal,n=12)
                bar(u-1,v,high,u-1,v,high+3,.08,metal)
        # Floating rafts carrying cargo or glow reeds.
        for j in [-1,1]:
            x=j*span*.38;y=reach+7
            block(x,y,-1.27,9,4,.67,ink,.23)
            block(x,y,-.86,8.65,3.78,.33,sun,.1)
            for k in range(3):
                u=x+(k-1)*2.58
                if night:
                    for t in range(4):
                        h=1.0+R.random()*3
                        b=u+R.uniform(-.98,.98);c=y+R.uniform(-1,1)
                        bar(b,c,-.888-.02*t-.007*k,b,c,h,.074,teal)
                        p.ball(pt(b,c,h),(.31,.31,.61),R.choice([sun,teal,'FF619A']),n=10)
                else:
                    block(u,y,.31,2.28,2.8,2.07,R.choice([banner,metal,teal]),.08)
                    for t in range(5):block(u-.87+t*.428,y-1.43,.32,.12,.126,1.77,trim,.022)
        if i%2==0 and not night:
            # Rotating-looking wheel on the opposite dock.
            xc,yc,zc=-10,reach+23,11
            for x in [-6,6]:bar(xc+x,yc,-3,xc,yc+(x*.001),zc,.43,metal)
            for radius in [8.1,9]:
                p.hoop(pt(xc,yc,zc),radius,.215,banner,(90,0,90*i),40)
            for k in range(15):
                x,y=9*cos(k*tau/15),9*sin(k*tau/15)
                bar(xc+x*.112,yc,zc+y*.112,xc+x,yc,zc+y,.083,trim)
                block(xc+x,yc-.5,zc+y-.56,1.43,1.58,1.41,[banner,sun,teal][k%3],.21)
                block(xc+x,yc-1.25,zc+y-.45,1.07,.18,.55,ink,.05)
            p.tube(pt(xc,yc,zc),(1.6,1.6,1.38),trim,(90,0,90*i),20)
        elif night:
            for k in range(3):
                p.hoop(pt(0,reach+22+k*2,0),21-k*2,.24,teal if k==0 else metal,(90,0,90*i),40)
            for j in range(12):
                q=(j+.5)*pi/12
                p.ball(pt(cos(q)*21,reach+22,sin(q)*21),(.4,.4,.4),sun,n=8)
        else:
            # Signal tower and wind turbine.
            x,y=7,reach+24
            p.tube(pt(x,y,6.6),(2.9,2.9,19),salt,n=18,taper=.58)
            for j in range(3):p.tube(pt(x,y,6+j*3.2),(2.4-.2*j,2.4-.2*j,1.28),banner,n=18,taper=.98)
            p.tube(pt(x,y,16.35),(2.32,2.32,1.1),ink,n=16)
            p.tube(pt(x,y,17.7),(1.67,1.67,1.78),sun,n=16)
            p.tube(pt(x,y,19.13),(2.21,2.21,1.29),banner,n=16,taper=.2)
        objects.append(p)
    # Round islands and a far ring of silhouettes for depth.
    far=Part('Nocturne' if night else 'Coast')
    for j in range(42):
        t=j*tau/42;dist=R.uniform(59,82)
        pos=(dist*cos(t),dist*sin(t),-5)
        far.ball(pos,(R.uniform(6,14),R.uniform(6,13),R.uniform(12,27)),R.choice(['242846','2B4167'] if night else ['6FBAC2','75C0A1','72B3CB']),n=10)
    far.box((0,0,-4.4),(181,181,1.1),metal,0)
    objects.append(far)
    save('MAP_Atrium_A' if night else 'MAP_SunPier_A',objects,(0,205 if night else 0,0))
stadium(False)
stadium(True)
# Hangar for the main menu
bay=Part("Carousel")
bay.tube((0,0,-.18),(2.6,2.6,.34),ink,n=48)
bay.tube((0,0,-.014),(2.48,2.48,.058),edge,n=48)
bay.hoop((0,0,.016),2.18,.04,teal,n=48)
for j in range(32):
    a=j*tau/32
    bay.box((1.98*cos(a),1.98*sin(a),.024),(.22,.037,.024),leaf if j%4==0 else ice,0,(0,0,math.degrees(a)))
for x in [-1,1]:
    bay.rod((x*1.75,1.25,-.2),(x*1.75,1.25,4),.125,ice)
    for j in range(4):bay.box((x*1.75,1.098,.77+j*.68),(.17,.12,.52),sun,.03)
bay.hoop((0,1.4,1.24),1.28,.088,teal,(90,0,0),44)
# Elevated station with floating block piers and signal lanterns.
for j in range(12):
    a=j*tau/12
    loc=(1.28*cos(a),1.36,1.24+1.28*sin(a))
    bay.ball(loc,(.105,.103,.104),leaf if j%3==0 else ice,n=10)
for k in [-1,1]:
    bay.box((k*1.75,1.22,2.48),(.57,.34,.29),ink,.085,n=2)
    bay.ball((k*1.75,1.038,2.48),(.095,.073,.094),sun,n=12)
    bay.box((k*1.75,1.22,.193),(.44,.38,.36),ink,.06,n=2)
    bay.box((k*1.75,1.22,.342),(.45,.39,.111),teal,.048)
for j in range(21):
    u=(j-10)*1.48; v=R.uniform(10.5,13.2); h=R.uniform(.57,2.85)
    c=R.choice([teal,edge,'5676B4',ice,'548BAC'])
    bay.box((u,v,h*.5-1.18),(1.41,1.56,h+1.2),c,.121)
    bay.box((u,v,h-.548),(1.488,1.65,.125),ice,.043)
    for m in range(3):
        bay.box((u,v-.796,h-.79-m*.29),(1.028,.084,.154),ink,.032)
        bay.box((u-.245,v-.844,h-.788-m*.29),(.417,.037,.077),teal if j%3 else sun,.012)
    if j%3==1:
        bay.rod((u,v,h-.65),(u,v,h+.37),.036,ink)
        bay.ball((u,v,h+.337),(.117,.117,.117),sun,n=12)
for k in range(8):
    u=(k-3.5)*4
    bay.ball((u,19,-3),(3.63,2.1,R.uniform(4.4,6.8)),R.choice(['4E899B','6FBAC2','5F9FB0']),n=10)
save('MAP_Showroom_A',[bay],(9,-8,0))

