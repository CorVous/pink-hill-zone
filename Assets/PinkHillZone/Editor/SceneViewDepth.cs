using UnityEditor;
using UnityEngine;

namespace PinkHillZone
{
    // Gives the Scene view a depth texture, so the fog stops at grass and buildings there as it does in the game.
    // The Scene view clears this setting whenever it redraws, so it's set again before each draw.
    // Editor only: nothing here goes into the world.
    [InitializeOnLoad]
    static class SceneViewDepth
    {
        static SceneViewDepth()
        {
            Camera.onPreCull += camera =>
            {
                if (camera.cameraType == CameraType.SceneView)
                    camera.depthTextureMode |= DepthTextureMode.Depth;
            };
        }
    }
}
