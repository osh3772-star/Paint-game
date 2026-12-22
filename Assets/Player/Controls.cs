using UnityEngine;
using UnityEngine.InputSystem;

public class Controls {
    public float mouse=.093f,stick=166;
    public bool invert,tilt;
    public float tiltScale;
    public readonly Gyro gyro=new();
    // Short motor pulses. The stronger one wins; every pulse ends on its own.
    public bool rumble=true;
    float low,high,until;
    public void Rumble(float heavy,float light,float time) {
        if(!rumble || Gamepad.current==null) return;
        low=Mathf.Max(low,heavy);high=Mathf.Max(high,light);until=Mathf.Max(until,Time.unscaledTime+time);
        Gamepad.current.SetMotorSpeeds(low,high);
    }
    public void Calm(bool now=false) {
        if(low+high<=0 || !now && Time.unscaledTime<until) return;
        low=high=until=0;Gamepad.current?.SetMotorSpeeds(0,0);
    }
    public string[] bindings;
    UnityEngine.InputSystem.Controls.ButtonControl Button(int i)=>Keyboard.current[bindings[i]] as UnityEngine.InputSystem.Controls.ButtonControl;
    public Orders Sample() {
        var k=Keyboard.current;var g=Gamepad.current;var m=Mouse.current;
        Orders o=default;
        if(k!=null) {
            o.move=new Vector2((k.dKey.isPressed?1:0)-(k.aKey.isPressed?1:0),(k.wKey.isPressed?1:0)-(k.sKey.isPressed?1:0));
            o.jump=Button(0)?.wasPressedThisFrame==true;o.jumpHeld=Button(0)?.isPressed==true;
            o.dive=Button(1)?.isPressed==true;
            o.sub=Button(2)?.wasPressedThisFrame==true;o.special=Button(3)?.wasPressedThisFrame==true;
            o.chart=Button(4)?.isPressed==true;o.center=Button(5)?.wasPressedThisFrame==true;
            o.ping=Button(6)?.wasPressedThisFrame==true?1:Button(7)?.wasPressedThisFrame==true?2:0;
        }
        if(m!=null) {
            o.look=m.delta.ReadValue()*mouse;
            o.shoot=m.leftButton.isPressed;
            o.dive|=m.rightButton.isPressed;
        }
        if(g!=null) {
            o.move+=g.leftStick.ReadValue();
            var s=g.rightStick.ReadValue();
            o.look+=s*(.4f+.6f*s.magnitude)*stick*Time.unscaledDeltaTime;
            o.jump|=g.buttonSouth.wasPressedThisFrame;o.jumpHeld|=g.buttonSouth.isPressed;o.dive|=g.leftTrigger.isPressed;
            o.shoot|=g.rightTrigger.isPressed;o.sub|=g.rightShoulder.wasPressedThisFrame;
            o.special|=g.rightStickButton.wasPressedThisFrame;o.chart|=g.leftShoulder.isPressed;
            o.center|=g.buttonNorth.wasPressedThisFrame;
            if(g.dpad.up.wasPressedThisFrame) o.ping=1;
            if(g.dpad.down.wasPressedThisFrame) o.ping=2;
        }
        if(tilt) o.look+=gyro.Sample(tiltScale);
        if(invert) o.look.y*=-1;
        o.move=Vector2.ClampMagnitude(o.move,1);
        return o;
    }
}
