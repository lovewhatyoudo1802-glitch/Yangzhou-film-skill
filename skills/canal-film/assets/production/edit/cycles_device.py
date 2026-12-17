"""Prefer the original OptiX rendering path, with CPU fallback on unsupported hosts."""

import bpy
import os


def configure(scene):
    requested = os.environ.get("CANAL_CYCLES", "OPTIX").upper()
    if requested != "CPU":
        prefs = bpy.context.preferences.addons["cycles"].preferences
        try:
            prefs.compute_device_type = requested
            prefs.get_devices()
            for d in prefs.devices:
                d.use = d.type == requested
            if any(d.use for d in prefs.devices):
                scene.cycles.device = "GPU"
                return
        except (TypeError, ValueError, RuntimeError):
            pass
    scene.cycles.device = "CPU"
    print("Cycles CPU", flush=True)
