FROM ros:jazzy@sha256:72ddfbf080e5aa3f12270626523dbfd8f38a2becb494ef19d40850196bf33adb AS jazzy
FROM ghcr.io/ycpss91255-lab/mujoco:v0.1.0-rc2@sha256:ceb0eb1d04a5e0c07c2b9e7a963ba88fb2b5086d1eceaf5e9d03339d98f7266c
USER root
COPY --from=jazzy /opt/ros/jazzy /opt/ros/jazzy
COPY --from=jazzy /usr/lib/python3/dist-packages /usr/lib/python3/dist-packages
ENV PATH="/opt/mujoco-venv/bin:$PATH" PYTHONPATH=/usr/lib/python3/dist-packages
RUN --mount=from=jazzy,source=/usr/lib/x86_64-linux-gnu,target=/jazzy-libs \
    cp -an /jazzy-libs/*.so* /usr/lib/x86_64-linux-gnu/ && ldconfig
