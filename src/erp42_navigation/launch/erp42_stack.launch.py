import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.substitutions import LaunchConfiguration
from launch.conditions import IfCondition
from launch_ros.actions import Node
from launch.launch_description_sources import PythonLaunchDescriptionSource

def generate_launch_description():
    pkg = get_package_share_directory('erp42_navigation')
    default_map = os.path.join(pkg, 'maps', 'osm_nav2_map.yaml')
    default_ekf = os.path.join(pkg, 'config', 'ekf.yaml')
    nav2_params = os.path.join(pkg, 'config', 'nav2.yaml')

    # 기존 옵션
    map_file = LaunchConfiguration('map_file')
    ekf_file = LaunchConfiguration('ekf_file')
    use_lanelet2 = LaunchConfiguration('use_lanelet2')
    use_localization = LaunchConfiguration('use_localization')
    use_navsat = LaunchConfiguration('use_navsat')
    use_nav2 = LaunchConfiguration('use_nav2')
    use_osm_visualizer = LaunchConfiguration('use_osm_visualizer')

    # ★ 재중심화 옵션 (map_centered → map)
    #  - tx, ty는 "부모(map_centered)에서 자식(map)으로 이동" 값입니다.
    #  - 현재 CSV 중심이 (-980554.371, 979953.310)이므로 tx=+980554.371, ty=-979953.310
    use_centered = LaunchConfiguration('use_centered')
    tx = LaunchConfiguration('tx')
    ty = LaunchConfiguration('ty')

    # OSM Visualizer Parameters
    osm_path = LaunchConfiguration('osm_path')
    marker_frame_id = LaunchConfiguration('marker_frame_id')
    centerize = LaunchConfiguration('centerize')
    origin_mode = LaunchConfiguration('origin_mode')
    scale = LaunchConfiguration('scale')
    path_frame_id = LaunchConfiguration('path_frame_id')
    way_id = LaunchConfiguration('way_id')
    direction = LaunchConfiguration('direction')
    downsample = LaunchConfiguration('downsample')

    declare_args = [
        DeclareLaunchArgument('map_file', default_value=default_map),
        DeclareLaunchArgument('ekf_file', default_value=default_ekf),
        DeclareLaunchArgument('use_lanelet2', default_value='false'),
        DeclareLaunchArgument('use_localization', default_value='false'),
        DeclareLaunchArgument('use_navsat', default_value='false'),
        DeclareLaunchArgument('use_nav2', default_value='true'),
        DeclareLaunchArgument('use_osm_visualizer', default_value='true'),
        # 재중심화 기본값(필요시 실행 때 바꿔주세요)
        DeclareLaunchArgument('use_centered', default_value='true'),
        DeclareLaunchArgument('tx', default_value='980554.371'),
        DeclareLaunchArgument('ty', default_value='-979953.310'),
        DeclareLaunchArgument('nav2_params_file', default_value=nav2_params),

        # OSM Visualizer Launch Arguments
        DeclareLaunchArgument('osm_path', default_value=os.path.join(pkg, 'maps', 'mymap.osm')),
        DeclareLaunchArgument('marker_frame_id', default_value='map_centered'),
        DeclareLaunchArgument('centerize', default_value='true'),
        DeclareLaunchArgument('origin_mode', default_value='mean'),
        DeclareLaunchArgument('scale', default_value='0.8'),
        DeclareLaunchArgument('path_frame_id', default_value='map_centered'),
        DeclareLaunchArgument('way_id', default_value='0'),
        DeclareLaunchArgument('direction', default_value='forward'),
        DeclareLaunchArgument('downsample', default_value='3'),
    ]

    # ★ 재중심화 TF: map_centered → map
    static_tf_center = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='static_tf_map_centered_to_map',
        # args: x y z roll pitch yaw parent child
        arguments=[tx, ty, '0', '0', '0', '0', 'map_centered', 'map'],
        condition=IfCondition(use_centered)
    )

    # (선택) Lanelet2 맵 공급 노드 - 없으면 꺼두세요.
    lanelet2_map_provider_node = Node(
        package='lanelet2_map_provider',
        executable='lanelet2_map_provider',
        name='lanelet2_map_provider',
        parameters=[{'map_file_name': map_file}],
        condition=IfCondition(use_lanelet2)
    )

    # (선택) EKF / NavSat - 센서 있을 때만 켭니다.
    ekf_node = Node(
        package='robot_localization',
        executable='ekf_node',
        name='ekf_filter_node',
        output='screen',
        parameters=[ekf_file],
        condition=IfCondition(use_localization)
    )

    navsat_node = Node(
        package='robot_localization',
        executable='navsat_transform_node',
        name='navsat_transform_node',
        output='screen',
        parameters=[ekf_file],
        remappings=[('/imu', '/imu/data'), ('/gps/fix', '/gps/fix')],
        condition=IfCondition(use_navsat)
    )

    # 편의용 정적 TF (센서 프레임 자리표시자)
    static_tf_imu = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='static_tf_imu',
        arguments=['0','0','0','0','0','0','base_link','imu_link']
    )
    static_tf_gps = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='static_tf_gps',
        arguments=['0','0','0','0','0','0','base_link','gps_link']
    )

    osm_map_marker_node = Node(
        package='erp42_navigation',
        executable='osm_map_marker',
        name='osm_map_marker',
        parameters=[
            {'osm_path': osm_path},
            {'frame_id': marker_frame_id},
            {'centerize': centerize},
            {'origin_mode': origin_mode},
            {'scale': scale}
        ],
        condition=IfCondition(use_osm_visualizer)
    )

    path_from_osm_node = Node(
        package='erp42_navigation',
        executable='path_from_osm',
        name='path_from_osm',
        parameters=[
            {'osm_path': osm_path},
            {'frame_id': path_frame_id},
            {'way_id': way_id},
            {'direction': direction},
            {'downsample': downsample}
        ],
        condition=IfCondition(use_osm_visualizer)
    )

    nav2_bringup_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(get_package_share_directory('nav2_bringup'), 'launch', 'bringup_launch.py')
        ),
        launch_arguments={
            'map': map_file,
            'params_file': LaunchConfiguration('nav2_params_file'),
        }.items(),
        condition=IfCondition(use_nav2)
    )

    return LaunchDescription(
        declare_args + [
            static_tf_center,          # ★ 재중심화 TF
            lanelet2_map_provider_node,
            ekf_node,
            navsat_node,
            static_tf_imu,
            static_tf_gps,
            osm_map_marker_node,
            path_from_osm_node,
            nav2_bringup_launch
        ]
    )

