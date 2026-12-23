FROM ghcr.io/ycpss91255-lab/mujoco:v0.1.0-rc2@sha256:ceb0eb1d04a5e0c07c2b9e7a963ba88fb2b5086d1eceaf5e9d03339d98f7266c
USER root
RUN apt-get update && apt-get install -y --no-install-recommends curl ffmpeg fonts-dejavu-core python3-pytest python3-matplotlib \
    && curl -fsSL https://raw.githubusercontent.com/ros/rosdistro/master/ros.key -o /usr/share/keyrings/ros.gpg \
    && echo 'deb [signed-by=/usr/share/keyrings/ros.gpg] http://packages.ros.org/ros2/ubuntu noble main' > /etc/apt/sources.list.d/ros2.list \
    && apt-get update && apt-get install -y --no-install-recommends ros-jazzy-ros-base \
    && rm -rf /var/lib/apt/lists/*
RUN /opt/mujoco-venv/bin/python -m pip install imageio-ffmpeg
ENV PATH="/opt/mujoco-venv/bin:$PATH" PYTHONPATH=/usr/lib/python3/dist-packages
USER user
