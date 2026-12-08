"""Headless MuJoCo cameras and image-based acceptance measurements."""

import math
from pathlib import Path

import mujoco
import numpy as np

from . import drive, interaction
from .model_a import xyz


PARTS = {
    "base": ((.8, .5, .3), (0, 0, .15), "red"),
    "mast": ((.12, .4, 1.2), (.34, 0, .75), "blue"),
    "fork_left": ((.6, .08, .05), (.6, -.12, .075), "yellow"),
    "fork_right": ((.6, .08, .05), (.6, .12, .075), "yellow"),
}


def camera(eye, target, fovy):
    backward = np.asarray(eye) - target
    backward /= np.linalg.norm(backward)
    right = np.cross((0, 0, 1), backward)
    right /= np.linalg.norm(right)
    up = np.cross(backward, right)
    return f'<camera name="view" pos="{xyz(eye)}" xyaxes="{xyz((*right, *up))}" fovy="{fovy}"/>'


def frame_statistics(rgb):
    pixels = rgb.astype(float)
    luminance = pixels @ (0.2126, 0.7152, 0.0722)
    return dict(mean_lum=float(luminance.mean()), nonblack_frac=float((luminance > 12).mean()),
                channel_std=float(pixels.std(axis=(0,1)).min()),
                lum_span=float(np.ptp(luminance)))


def _png(path, rgb):
    from PIL import Image

    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(rgb).save(path)


def visual(output):
    colors = dict(red=".8 .12 .1 1", blue=".12 .32 .8 1", yellow=".96 .7 .1 1",
                  light=".62 .62 .64 1", dark=".29 .29 .31 1")
    materials = "".join(f'<material name="{key}" rgba="{rgba}"/>' for key, rgba in colors.items())
    tiles = "".join(f'<geom type="box" size=".5 .5 .01" pos="{x+.5} {y+.5} -.01" '
                    f'material="{"dark" if (x+y)%2 else "light"}"/>'
                    for x in range(-6,6) for y in range(-6,6))
    geom = "".join(f'<geom name="{name}" type="box" size="{xyz(d/2 for d in dims)}" '
                   f'pos="{xyz(pos)}" material="{material}"/>'
                   for name, (dims,pos,material) in PARTS.items())
    width, height, fovy = 1280, 720, 45.8
    view = camera((5.5,-5.5,3.6), (.25,0,.55), fovy)
    lights = ('<light directional="true" pos="0 0 5" dir=".5 .5 -1" diffuse=".75 .75 .75"/>'
              '<light directional="true" pos="0 0 5" dir="-.5 0 -1" ambient=".35 .35 .35" diffuse=".1 .1 .1"/>')
    model = drive.model(tiles+geom+lights+view, assets=materials,
                        visual=f'<visual><global offwidth="{width}" offheight="{height}"/></visual>')
    data = mujoco.MjData(model)
    mujoco.mj_forward(model, data)
    view_data = data.camera("view")
    projection = math.tan(math.radians(fovy/2))
    parts = []
    for name, (dims, pos, _) in PARTS.items():
        center = data.geom(name).xpos
        local = (center-view_data.xpos) @ view_data.xmat.reshape(3,3)
        parts.append(dict(name=name, pose_err_m=float(np.max(np.abs(center-pos))),
                          dim_err_m=float(np.max(np.abs(model.geom(name).size*2-dims))),
                          ndc=[float(local[0]/(-local[2]*projection*width/height)),
                               float(local[1]/(-local[2]*projection))]))
    with mujoco.Renderer(model, height, width) as renderer:
        renderer.update_scene(data, camera="view")
        rgb = renderer.render()
    png = output / "209-frame.png"
    _png(png, rgb)
    return dict(width=width, height=height, fovy_deg=fovy), dict(
        inventory=dict(cubes=model.ngeom, lights=model.nlight, cameras=model.ncam, materials=model.nmat),
        parts=parts, frame=frame_statistics(rgb), png=str(png)), dict(png=[str(png)])


class PushCapture:
    width, height, fovy = 960, 540, 27
    camera_xml = (camera((-.8,-7,2.6), (1.1,0,.3), fovy)
                  + '<light directional="true" dir=".3 .4 -1" diffuse=".65 .65 .65" '
                    'ambient=".35 .35 .35"/>')
    assets = ('<material name="marker" rgba="0 1 0 1" emission="1"/>'
              '<texture name="ground_grid" type="2d" builtin="checker" rgb1=".24 .24 .24" '
              'rgb2=".64 .64 .64" width="128" height="128"/>'
              '<material name="grid" texture="ground_grid" texrepeat="1 1" texuniform="true"/>')
    scale = 2
    visual = '<visual><global offwidth="1920" offheight="1080"/></visual>'

    def __init__(self, k, output):
        self.k = k
        self.output = output
        dt = drive.stable_step(k, 1)
        self.ticks = set(np.rint(np.linspace(0, 4.98, 32)/dt).astype(int))
        self.renderer = None
        self.frames, self.stats, self.images = [], [], []

    def __call__(self, t, model, data, cmd, actual, cube, speed, *, steady, in_contact):
        from PIL import Image, ImageDraw

        if self.renderer is None:
            self.renderer = mujoco.Renderer(model, self.height*self.scale, self.width*self.scale)

        def render():
            self.renderer.update_scene(data, camera="view")
            return self.renderer.render()

        def marker_center(pixels):
            red, green, blue = np.moveaxis(pixels.astype(int), -1, 0)
            green_mask = (green > red+50) & (green > blue+50)
            columns = np.nonzero(green_mask)[1]
            return float(columns.mean()/self.scale) if columns.size else None

        measured = render()
        frame = Image.fromarray(measured).resize((self.width,self.height), Image.Resampling.LANCZOS)
        self.stats.append(frame_statistics(np.asarray(frame)))
        # A second render puts the very same marker on the actual plate face.
        # The difference of the segmented marker centroids cancels its width
        # and the perspective offset from the near-side plate silhouette.
        data.mocap_pos[0, 0] = actual + 0.05
        mujoco.mj_forward(model, data)
        aligned = render()
        reference_x, aligned_x = marker_center(measured), marker_center(aligned)
        gap = abs(reference_x-aligned_x) if reference_x is not None and aligned_x is not None else None
        data.mocap_pos[0, 0] = cmd + 0.05
        view = data.camera("view")

        def project(x):
            local = (np.array((x,-.502,.58))-view.xpos) @ view.xmat.reshape(3,3)
            return self.width/2 + self.height/2*local[0]/(-local[2]*math.tan(math.radians(self.fovy/2)))

        expected_gap = project(cmd+.05) - project(cmd+.05-.8/math.sqrt(self.k))
        draw = ImageDraw.Draw(frame)
        draw.rectangle((0,0,self.width,54), fill=(15,23,36))
        draw.text((12,8), f"k = {self.k:.0e} N/m | t = {t:.2f} s", fill="white")
        draw.text((12,31), f"cmd_x {cmd:.5f} m | actual_x {actual:.5f} m | back-off {(cmd-actual)*1000:.3f} mm"
                  f" | cube_x {cube:.4f} m | cube speed {speed:.3f} m/s", fill="white")
        png = self.output / f"D1-{self.k:.0e}-{len(self.frames):02}.png"
        _png(png, np.asarray(frame))
        self.frames.append(dict(i=len(self.frames), t_s=t, k=self.k, cmd_x_m=cmd, actual_x_m=actual,
                                backoff_mm=(cmd-actual)*1000, cube_x_m=cube, cube_speed_mps=speed,
                                png=str(png), steady=steady, in_contact=in_contact, gap_px=gap, expected_gap_px=expected_gap))
        self.images.append(frame)


def viz(output):
    from imageio_ffmpeg import write_frames
    from PIL import Image

    captures = [PushCapture(k, output / "D1-frames") for k in (10000,1000000)]
    for capture in captures:
        try:
            interaction.trial(capture.k, "noFF", "push", capture=capture)
        finally:
            if capture.renderer:
                capture.renderer.close()
    mp4, gif = output / "D1-viz.mp4", output / "D1-viz.gif"
    size = (1920,540)
    writer = write_frames(str(mp4), size, fps=8, quality=7, macro_block_size=2,
                          codec="libx264", output_params=["-movflags", "+faststart"])
    writer.send(None)
    images = []
    try:
        for left, right in zip(*(capture.images for capture in captures), strict=True):
            combined = Image.new("RGB",size)
            combined.paste(left, (0,0))
            combined.paste(right, (960,0))
            writer.send(combined.tobytes())
            images.append(combined.resize((960,270)))
    finally:
        writer.close()
    images[0].save(gif, save_all=True, append_images=images[1:], duration=125, loop=0)
    return dict(width=960,height=540,k=[10000,1000000]), dict(
        frames=[p for capture in captures for p in capture.frames],
        frame_checks=[p for capture in captures for p in capture.stats], mp4=str(mp4), gif=str(gif)), dict(
        mp4=str(mp4), gif=str(gif), png=[p["png"] for capture in captures for p in capture.frames])
