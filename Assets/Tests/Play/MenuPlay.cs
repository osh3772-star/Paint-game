using NUnit.Framework;
using UnityEngine;
using UnityEngine.TestTools;
using UnityEngine.SceneManagement;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.LowLevel;
using System.Collections;
using System.Reflection;
public class MenuPlay {
    Gamepad pad;
    IEnumerator Tap(GamepadButton key) {
        InputSystem.QueueStateEvent(pad,new GamepadState().WithButton(key));
        yield return null;yield return null;
        InputSystem.QueueStateEvent(pad,new GamepadState());
        yield return null;yield return null;
    }
    [UnityTest] public IEnumerator GamepadWalkthrough() {
        yield return SceneManager.LoadSceneAsync("Harbor");
        yield return null;
        pad=InputSystem.AddDevice<Gamepad>();
        var game=GameObject.Find("Harbor").GetComponent("Drift");
        string Where()=>game.GetType().GetProperty("Shown",BindingFlags.NonPublic|BindingFlags.Instance).GetValue(game).ToString();
        const GamepadButton A=GamepadButton.South,B=GamepadButton.East,D=GamepadButton.DpadDown;
        try {
            Assert.AreEqual("Title",Where());
            yield return Tap(A);
            Assert.AreEqual("Name",Where());
            yield return Tap(A);
            Assert.AreEqual("Input",Where());
            yield return Tap(A);
            yield return Tap(GamepadButton.Start);
            Assert.AreEqual("Name",Where());
            yield return Tap(D);yield return Tap(A);
            Assert.AreEqual("Hub",Where());
            yield return Tap(GamepadButton.DpadRight);
            yield return Tap(A);
            Assert.AreEqual("Chart",Where());
            yield return Tap(B);yield return Tap(GamepadButton.DpadLeft);
            yield return Tap(A);Assert.AreEqual("Main",Where());
            for(int i=0;i<7;i++) yield return Tap(D);
            yield return Tap(A);Assert.AreEqual("Settings",Where());
            yield return Tap(GamepadButton.DpadRight);
            yield return Tap(B);
            Assert.AreEqual("Main",Where());
            for(int i=0;i<3;i++) yield return Tap(D);
            yield return Tap(A);
            yield return new WaitForSecondsRealtime(.5f);
            Assert.AreEqual("Play",Where());
            yield return Tap(GamepadButton.Start);
            Assert.AreEqual("Pause",Where());
            yield return Tap(D);yield return Tap(A);Assert.AreEqual("Kit",Where());
            yield return Tap(B);
            Assert.AreEqual("Pause",Where());
            yield return Tap(B);
            Assert.AreEqual("Play",Where());
            yield return Tap(B);
            for(int i=0;i<3;i++) yield return Tap(D);
            yield return Tap(A);
            Assert.AreEqual("Main",Where());
        } finally {InputSystem.RemoveDevice(pad);}
    }
}
