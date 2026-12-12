using UdonSharp;
using UnityEngine;
using VRC.SDK3.Rendering;

// The rolling fog needs a camera depth texture to sit correctly around avatars and props, and
// VRChat's cameras don't always have one. This asks for it on the player's view and the photo camera.
[UdonBehaviourSyncMode(BehaviourSyncMode.None)]
public class FogCameraDepth : UdonSharpBehaviour
{
    private void Start()
    {
        RequestDepth(VRCCameraSettings.ScreenCamera);
        RequestDepth(VRCCameraSettings.PhotoCamera);
    }

    public override void OnVRCCameraSettingsChanged(VRCCameraSettings camera)
    {
        if (camera == VRCCameraSettings.ScreenCamera || camera == VRCCameraSettings.PhotoCamera)
            RequestDepth(camera);
    }

    private void RequestDepth(VRCCameraSettings camera)
    {
        if (camera == null || !camera.Active)
            return;

        int current = (int)camera.DepthTextureMode;
        int wanted = current | (int)DepthTextureMode.Depth;
        if (wanted != current)
            camera.DepthTextureMode = (DepthTextureMode)wanted;
    }
}
