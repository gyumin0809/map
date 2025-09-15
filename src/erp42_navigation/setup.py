from setuptools import setup, find_packages
import os
from glob import glob

package_name = 'erp42_navigation'

setup(
    name=package_name,
    version='0.0.1',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', [f'resource/{package_name}']),
        (f'share/{package_name}', ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
        (os.path.join('share', package_name, 'maps'), glob('maps/*')),
        (os.path.join('share', package_name, 'config'), glob('config/*')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='soo',
    maintainer_email='kimsoo04172@gmail.com',
    description='ERP42 navigation: OSM/C SV map visualizer and launch files',
    license='MIT',
    entry_points={
    'console_scripts': [
        'osm_map_marker=erp42_navigation.osm_map_marker_node:main',
        'csv_map_marker=erp42_navigation.csv_map_marker_node:main',
        'csv_any_marker=erp42_navigation.csv_any_marker_node:main',
        'path_from_osm=erp42_navigation.path_from_osm_node:main',
    ],
},
)
