from setuptools import setup, find_packages

setup(
    name='ec_alert',
    version='0.1.0',
    description='Anomaly detection and alerting system for business KPIs, integrated with Mattermost.',
    author='EC DATA',
    author_email='datatech@elconfidencial.com',
    packages=find_packages(exclude=["tests*", "docs*"]),
    install_requires=[
        'croniter',
        'pytz',
        'requests',
        'importlib_resources==6.4.5',
        'python-dotenv',
        'db @ git+https://gitlab+deploy-token-1162749:TrEy-UkgC3U7xbGx1jjv@gitlab.com/ecdatos/db.git',
        'ec_mattermost @ git+https://gitlab+deploy-token-2241116:knBgS5YRQufa1G9Mm_MA@gitlab.com/ecdatos/mattermost.git',
    ],
    python_requires='>=3.8,<3.12',
    include_package_data=True,
    package_data={
        'ec_alert': ['queries/*.sql'],
    },
    zip_safe=False
)
