## How to run

### Install dependencies
```bash
sudo apt install libcap-dev
sudo apt install -y python3-picamera2
sudo apt-get install ffmpeg
sudo apt install -y python3-opencv
```

### Create virtual environment
- Create virtual environment ```python -m venv --system-site-packages venv```
- Run virtual environment ```source venv/bin/activate``` you should now see (venv) as prefix in your terminal.
- Install dependencies in virtual environment ```pip install requirements.txt -r```
- How to run exit virtual environment ```deactivate```