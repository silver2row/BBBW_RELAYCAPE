# WIP Programs for the BealgeBone Black Wireless

` WIP `

# BBBW_RELAYCAPE
More Source for the Beagleboard.org, am335x BBBW and Relay Cape.

# WIP

```
kernel: 7.3.x from beagleboard.org and their bb-imager-rs set of tools.
```

You can find this image and more at:

https://github.com/beagleboard/bb-imager-rs and here also...

https://www.beagleboard.org/distros

There is a Specification for specific kernels, i.e. please see below.

`https://docs.beagleboard.org/latest/boards/capes/cape-interface-spec.html`

```
one can use this item of interest in promoting a .dtso on the BBB/BBBW/am335x board:

https://github.com/beagleboard/BeagleBoard-DeviceTrees

```

You can find that file on the board under /opt/source/ and/or by searching the /boot/dtbs/<YOUR_KERNEL>/overlays/.

1. I am currently trying to adjust it to suit the am335x on the BeagleBone Black Wireless
2. "The Relay Cape is working well." I have that last sentence in quotation marks. The reason being...
   - I cannot figure out what to do with it now. Either the relay-jp1 boots to an offboard LED
   - at `/sys/class/leds/relay*`/brightness or the offboard LED does not show signs of life.
3. Additional steps may need to take place and I will report back once I configure things correctly.

Please let me know how it goes. 

P.S. Also...a few things to note here:

Also, this is something I have noticed that I did discuss earlier:

```
Note: If you specifically need to use gpiod v2 on the newer kernels
instead of sysfs, you would have to disable the leds-gpio
and/or not load the .dtbo in uEnv.txt. The node in your board's Device
Tree overlay makes it so the kernel does not release the pin(s).

That sentence is a not an educated guess so far...
As I wired things correctly for my circuit, I found that the
LED does not turn on during boot. It was my poor wiring that
caused the LED to turn on by default at boot...
```

You can either change the DTS file and/or remove the Relay Cape .dtso file from uEnv.txt in /boot/.

Either way, oh and, you can use gpiod v2 now with kernel 7.3.x from beagleboard.org. The findings through
research can help or you can use the `second_app.py` file in the /src/ files for testing purposes. 
