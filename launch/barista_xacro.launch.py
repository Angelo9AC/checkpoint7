from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
import os
from ament_index_python.packages import get_package_share_directory
import subprocess

def generate_launch_description():
    package_name = "barista_robot_description"
    xacro_file = os.path.join(
        get_package_share_directory(package_name),
        'xacro',
        'barista_robot_model.urdf.xacro'
    )

    # Genera URDF como string para robot_state_publisher (RViz)
    robot_description_text = subprocess.check_output(['xacro', xacro_file]).decode()
    robot_description = {'robot_description': robot_description_text}

    # Prepara URDF temporal para Gazebo (rutas absolutas a meshes)
    urdf_temp_path = '/tmp/barista_robot_temp_for_gazebo.urdf'
    mesh_path = os.path.join(get_package_share_directory(package_name), 'meshes') + '/'
    urdf_gazebo = robot_description_text.replace(
        f'package://{package_name}/meshes/', mesh_path
    )
    with open(urdf_temp_path, 'w') as f:
        f.write(urdf_gazebo)

    # RViz config
    rviz_config_file = os.path.join(get_package_share_directory(package_name), 'rviz', 'rviz3.rviz')

    # Lanzar Gazebo
    gazebo_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(get_package_share_directory('gazebo_ros'), 'launch', 'gazebo.launch.py')
        ),
    )

    # Nodo de robot_state_publisher
    robot_state_pub_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        parameters=[robot_description]
    )

    # Nodo de joint_state_publisher
    joint_state_pub_node = Node(
        package='joint_state_publisher',
        executable='joint_state_publisher',
        name='joint_state_publisher',
        output='screen',
        parameters=[{'use_gui': False}]
    )

    # Nodo para spawn del robot en Gazebo
    spawn_entity_node = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=['-entity', 'barista_robot', '-file', urdf_temp_path],
        output='screen'
    )

    # Nodo para RViz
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
