cmake_minimum_required(VERSION 3.10)
project(multi_robot)

find_package(ament_cmake REQUIRED)
find_package(ament_cmake_python REQUIRED)

ament_python_install_package(${PROJECT_NAME})

install(PROGRAMS
  scripts/robot_pose.py
  scripts/robot_controller.py
  scripts/central_controller.py
  scripts/comm_graph.py
  scripts/consensus.py
  scripts/distance_logger.py
  scripts/plot_distances.py
  DESTINATION lib/${PROJECT_NAME}
)

install(DIRECTORY
  config
  launch
  rviz
  urdf
  worlds
  DESTINATION share/${PROJECT_NAME}
)

ament_package()
