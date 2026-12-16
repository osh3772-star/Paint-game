using UnityEngine;
using UnityEngine.InputSystem;

public class Controls {
    public float mouse=.093f,stick=166;
    public bool invert;
    public Orders Sample() {
        var k=Keyboard.current;var g=Gamepad.current;var m=Mouse.current;
        Orders o=default;
        if(k!=null) {
            o.move=new Vector2((k.dKey.isPressed?1:0)-(k.aKey.isPressed?1:0),(k.wKey.isPressed?1:0)-(k.sKey.isPressed?1:0));
            o.jump=k.spaceKey.wasPressedThisFrame;
            o.dive=k.leftShiftKey.isPressed;
            o.sub=k.eKey.wasPressedThisFrame;o.special=k.qKey.wasPressedThisFrame;
            o.chart=k.tabKey.isPressed;o.center=k.rKey.wasPressedThisFrame;
            o.ping=k.digit1Key.wasPressedThisFrame?1:k.digit2Key.wasPressedThisFrame?2:0;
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
            o.jump|=g.buttonSouth.wasPressedThisFrame;o.dive|=g.leftTrigger.isPressed;
            o.shoot|=g.rightTrigger.isPressed;o.sub|=g.rightShoulder.wasPressedThisFrame;
            o.special|=g.rightStickButton.wasPressedThisFrame;o.chart|=g.leftShoulder.isPressed;
            o.center|=g.buttonNorth.wasPressedThisFrame;
            if(g.dpad.up.wasPressedThisFrame) o.ping=1;
            if(g.dpad.down.wasPressedThisFrame) o.ping=2;
        }
        if(invert) o.look.y*=-1;
        o.move=Vector2.ClampMagnitude(o.move,1);
        return o;
    }
}
