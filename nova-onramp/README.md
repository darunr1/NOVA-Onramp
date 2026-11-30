# NOVA Onramp reference implementation

This is a learning reference, not a verified submission. Review and understand each node and test on your own machine before submitting. The Dockerfile starts with ubuntu:jammy and compiles Humble from its upstream source repositories, including turtlesim, rather than installing ROS binary packages. Only required packages and their transitive dependencies are compiled. `ros-dev-tools` provides build tooling. The source manifest tracks upstream Humble branches rather than pinned commits.

## Windows / WSL2

Install WSL2 with Ubuntu, enable Docker Desktop WSL integration, and run commands from an Ubuntu terminal with WSLg (DISPLAY must be present). Extract this folder into your WSL home directory. From this directory:

```sh
docker version
echo "$DISPLAY"
docker compose build simulator
docker compose up --no-build
```

Move the pointer inside the TurtleSim canvas. Turtle 1 follows it. Turtle 2 alternates between pursuit and evasion every ten seconds. Pointer outside canvas stops turtle 1. Chase stops near 0.75 units; flee stops at 4 units or if blocked at a wall.

In another WSL terminal (same directory):

```sh
docker compose ps
docker compose exec behavior /bin/bash /entrypoint.sh ros2 node list
docker compose exec behavior /bin/bash /entrypoint.sh ros2 topic echo /chase_mode
docker compose exec simulator /bin/bash /entrypoint.sh ros2 topic echo /turtle2/cmd_vel
```

Stop with Ctrl+C and `docker compose down`. Rebuild after edits. If source compile is killed, change BUILD_JOBS default to 1 and increase Docker/WSL memory if available. If GUI forwarding fails, check WSLg and the X11 mount; Linux native X11 may additionally require Xauthority. If ROS discovery fails, check both services are on the same Compose bridge and use identical domain IDs and UDP profiles. The first build downloads/compiles many dependencies and needs substantial disk and RAM.

## References
- https://nova-utd.github.io/navigator/onboarding/onramp.html
- https://github.com/ros2/ros2_documentation/blob/humble/source/Installation/Alternatives/Ubuntu-Development-Setup.rst
- https://github.com/microsoft/wslg/blob/main/samples/container/Containers.md
