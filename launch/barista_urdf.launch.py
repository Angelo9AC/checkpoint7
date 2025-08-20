from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
import os
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():
    package_name = "barista_robot_description"
    urdf_file = "barista_robot_model.urdf"

    # Ruta absoluta del URDF
    urdf_path = os.path.join(
        get_package_share_directory(package_name),
        "urdf",
        urdf_file
    )

    # Preparar URDF absoluto para Gazebo
    with open(urdf_path, 'r') as f:
        urdf_text = f.read()
    mesh_path = os.path.join(get_package_share_directory(package_name), 'meshes')
    urdf_text_gazebo = urdf_text.replace(f'package://{package_name}/meshes/', mesh_path + '/')
    temp_urdf_path = os.path.join('/tmp', 'barista_robot_temp_for_gazebo.urdf')
    with open(temp_urdf_path, 'w') as f:
        f.write(urdf_text_gazebo)

    # Nodo de robot_state_publisher (para RViz y Gazebo)
    robot_state_pub_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        parameters=[{'robot_description': open(urdf_path).read()}]  # mantener package:// para RViz
    )

    # Nodo de joint_state_publisher
    joint_state_pub_node = Node(
        package='joint_state_publisher',
        executable='joint_state_publisher',
        name='joint_state_publisher',
        output='screen',
        parameters=[{'use_gui': False}]
    )

    # Lanzar Gazebo
    gazebo_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(get_package_share_directory('gazebo_ros'), 'launch', 'gazebo.launch.py')
        ),
    )

    # Nodo para spawn del robot en Gazebo
    spawn_entity_node = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=['-entity', 'barista_robot', '-file', temp_urdf_path],
        output='screen'
    )

    # Nodo para RViz (usa package:// para meshes)
    rviz_config_file = os.path.join(
        get_package_share_directory(package_name),
        'rviz',
        'rviz3.rviz'
    )
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        arguments=['-d', rviz_config_file]
    )

    return LaunchDescription([
        robot_state_pub_node,
        joint_state_pub_node,
        gazebo_launch,
        spawn_entity_node,
        rviz_node
    ])
