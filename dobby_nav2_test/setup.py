from setuptools import setup

package_name = 'dobby_nav2_test'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/srv', ['srv/ChangeRange.srv']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='harco',
    maintainer_email='harco@todo.todo',
    description='TODO: Package description',
    license='TODO: License declaration',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'sequence_node = dobby_nav2_test.nav2_sequence:main',
            'test_node = dobby_nav2_test.nav2_param_test:main',
            'change_param_node = dobby_nav2_test.nav2_change_param:main',
            'change_pallet_node = dobby_nav2_test.nav2_change_pallet:main',
            'test_sequence = dobby_nav2_test.nav2_sequence_test:main'
        ],
    },
)
