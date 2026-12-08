def video_writer():
    try:
        from imageio_ffmpeg import write_frames
        from PIL import Image
    except ModuleNotFoundError as exc:
        package = {"imageio_ffmpeg": "imageio-ffmpeg", "PIL": "Pillow"}.get(exc.name)
        if package is None:
            raise
        raise SystemExit(
            f"Video requires {package}. Use script/ci/mj_run.sh to install the pinned video dependencies."
        ) from None
    return write_frames
