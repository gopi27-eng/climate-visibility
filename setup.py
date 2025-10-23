from setuptools import setup, find_packages

setup(
    name='climate_visibility_classifier',  # Change to your project name
    version='0.1.0',
    author='Gopi Borra',
    author_email='nicky.gopi27@gmail.com',
    description='A machine learning classifier for climate visibility',
    long_description=open('README.md').read(),
    packages=find_packages(where='src'),
    package_dir={'': 'src'},
    include_package_data=True,
    
    
    python_requires='>=3.13',
)