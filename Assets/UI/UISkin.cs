using System;
using UnityEngine;

// Built by Drift/UI/Build skin from Assets/Art/UI/UISkin.json. Only sprites listed here ship in the player.
public sealed class UISkin : ScriptableObject {
    [Serializable] public struct Entry {
        public string key;
        public Sprite sprite;
        // Source pixels per 1280×720 layout unit for sliced frames. 0 fits the sprite height to the drawn height.
        public float scale;
        // Lime and pink in the art follow the team colors.
        public bool team;
        // Source pixels of glow, shadow or margin outside the part that should fill the drawn rect (left, bottom, right, top).
        public Vector4 outset;
    }
    public Entry[] entries=Array.Empty<Entry>();
}
