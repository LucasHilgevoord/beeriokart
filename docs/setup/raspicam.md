# Raspi Camera setup
To connect a camera to the raspberry pi first make sure the connected camera is recognized.
![connect_camera](/../assets/setup/connect_camera.gif)

To see if a camera is connected run 
```bash
vcgencmd get_camera
``` 
the expected output is `supported=1 detected=1, libcamera interfaces=0` when a camera is connected.

Another way to see if a camera is recognized is by looking at all connected video devices. 
```bash
ls /dev/video*
``` 
this will output all connected video devices. By default the connected device is called `/dev/video0`.

If the camera is connected run 
```bash
libcamera-still -o test_image.jpg
```

to see if the connection between the libcamera library and the camera was successful. If this shows an error then your raspberry or camera might be using the `legacy camera stack`. In this case try taking a picture using (This means your Raspberry OS is outdated. Support for the legacy stack is not included in this project)
```bash
raspistill -o test_image.jpg
```
