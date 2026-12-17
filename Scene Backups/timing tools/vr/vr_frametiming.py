# vr_frametiming.py <out.csv> : every SteamVR frame's real GPU/CPU timings (OpenVR GetFrameTimings, read from SteamVR's own
# openvr_api.dll as a background app; nothing is injected into VRChat). Runs until <out.csv>.stop exists or SteamVR quits.
import ctypes as C, sys, os, time
DLL = r"C:\Program Files (x86)\Steam\steamapps\common\SteamVR\bin\win64\openvr_api.dll"
class Pose(C.Structure):
    _fields_ = [('m', C.c_float * 12), ('v', C.c_float * 3), ('av', C.c_float * 3), ('r', C.c_int), ('valid', C.c_bool), ('conn', C.c_bool)]
F = ['PreSubmitGpuMs', 'PostSubmitGpuMs', 'TotalRenderGpuMs', 'CompositorRenderGpuMs', 'CompositorRenderCpuMs', 'CompositorIdleCpuMs',
     'ClientFrameIntervalMs', 'PresentCallCpuMs', 'WaitForPresentCpuMs', 'SubmitFrameMs', 'WaitGetPosesCalledMs', 'NewPosesReadyMs',
     'NewFrameReadyMs', 'CompositorUpdateStartMs', 'CompositorUpdateEndMs', 'CompositorRenderStartMs']
class T(C.Structure):
    _fields_ = [('size', C.c_uint32), ('frame', C.c_uint32), ('presents', C.c_uint32), ('mispresented', C.c_uint32), ('dropped', C.c_uint32),
                ('reproj', C.c_uint32), ('t', C.c_double)] + [(f, C.c_float) for f in F] + [('pose', Pose), ('vs1', C.c_uint32), ('vs2', C.c_uint32)]
class T2(C.Structure):
    _fields_ = T._fields_ + [('transfer', C.c_float), ('pad', C.c_uint32)]
def main(out):
    vr = C.CDLL(DLL); err = C.c_int(0)
    vr.VR_InitInternal.restype = C.c_void_p; vr.VR_InitInternal(C.byref(err), 3)   # 3 = background app (never starts SteamVR)
    if err.value: sys.exit('VR_Init error %d (SteamVR not running?)' % err.value)
    vr.VR_GetGenericInterface.restype = C.c_void_p
    p = vr.VR_GetGenericInterface(b'FnTable:IVRCompositor_027', C.byref(err))
    if not p: sys.exit('no IVRCompositor_027: %d' % err.value)
    tab = C.cast(p, C.POINTER(C.c_void_p))
    get = C.WINFUNCTYPE(C.c_bool, C.c_void_p, C.c_uint32)(tab[8])   # GetFrameTiming(timing*, framesAgo)
    cls = None
    for k in (T2, T):
        a = k(); a.size = C.sizeof(k)
        if get(C.byref(a), 0): cls = k; break
    if cls is None: print('waiting for a first frame', flush=True)
    last = 0; f = open(out, 'w', buffering=1); f.write('wall,frame,presents,mispresented,dropped,reproj,t,' + ','.join(F) + '\n')
    while not os.path.exists(out + '.stop'):
        rows = []
        for ago in range(0, 100):
            got = None
            for k in ((cls,) if cls else (T2, T)):
                a = k(); a.size = C.sizeof(k)
                if get(C.byref(a), ago): got = a; cls = k; break
            if got is None or got.frame <= last: break
            rows.append(got)
        # the newest 3 frames' GPU numbers may not be final: leave them for the next poll
        for a in reversed(rows[3:]):
            last = a.frame; wall = time.time()
            f.write('%.3f,%d,%d,%d,%d,%d,%.5f,' % (wall, a.frame, a.presents, a.mispresented, a.dropped, a.reproj, a.t) + ','.join('%.3f' % getattr(a, x) for x in F) + '\n')
        time.sleep(0.2)
    f.close(); os.remove(out + '.stop')
main(sys.argv[1])
