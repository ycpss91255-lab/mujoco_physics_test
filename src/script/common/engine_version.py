def engine_version(engine=None):
    if engine is None:
        import mujoco as engine
    return {"mujoco": engine.__version__}
