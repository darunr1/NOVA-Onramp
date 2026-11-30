FROM ubuntu:jammy
ARG DEBIAN_FRONTEND=noninteractive
ARG BUILD_JOBS=2
RUN apt-get update && apt-get install -y --no-install-recommends locales curl ca-certificates software-properties-common git build-essential && locale-gen en_US.UTF-8 && add-apt-repository -y universe
ENV LANG=en_US.UTF-8 LC_ALL=en_US.UTF-8
RUN set -eux; version=$(curl -fsSL https://api.github.com/repos/ros-infrastructure/ros-apt-source/releases/latest | python3 -c 'import json,sys; print(json.load(sys.stdin)["tag_name"])'); curl -fsSL -o /tmp/ros2-apt-source.deb "https://github.com/ros-infrastructure/ros-apt-source/releases/download/${version}/ros2-apt-source_${version}.jammy_all.deb"; dpkg -i /tmp/ros2-apt-source.deb; rm /tmp/ros2-apt-source.deb; apt-get update; apt-get upgrade -y; apt-get install -y ros-dev-tools python3-pip python3-xlib python3-flake8-docstrings python3-pytest-cov python3-flake8-blind-except python3-flake8-builtins python3-flake8-class-newline python3-flake8-comprehensions python3-flake8-deprecated python3-flake8-import-order python3-flake8-quotes python3-pytest-repeat python3-pytest-rerunfailures
WORKDIR /opt/ros2_humble
RUN mkdir src && vcs import src --input https://raw.githubusercontent.com/ros2/ros2/humble/ros2.repos
RUN rosdep init && rosdep update --rosdistro humble && apt-get update && rosdep install --from-paths src --ignore-src -y --rosdistro humble --skip-keys 'fastcdr rti-connext-dds-6.0.1 urdfdom_headers'
# Compile the required ROS core, middleware, CLI, launch and simulator packages.
RUN CMAKE_BUILD_PARALLEL_LEVEL=${BUILD_JOBS} colcon build --merge-install --parallel-workers ${BUILD_JOBS} --packages-up-to turtlesim rclpy rmw_fastrtps_cpp ros2run ros2launch ros2topic ros2node ros2service ros2interface ros2pkg rosidl_default_generators --cmake-args -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=OFF
WORKDIR /ws
COPY src/ src/
RUN bash -c 'source /opt/ros2_humble/install/setup.bash && colcon build --merge-install --cmake-args -DBUILD_TESTING=OFF'
COPY entrypoint.sh /entrypoint.sh
COPY udp.xml /udp.xml
ENV RMW_IMPLEMENTATION=rmw_fastrtps_cpp ROS_DOMAIN_ID=42 ROS_LOCALHOST_ONLY=0 FASTRTPS_DEFAULT_PROFILES_FILE=/udp.xml QT_QPA_PLATFORM=xcb QT_X11_NO_MITSHM=1
ENTRYPOINT ["/bin/bash", "/entrypoint.sh"]
CMD ["bash"]
