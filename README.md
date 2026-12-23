# Vision-guided pick and place on a UR5e

**Junwei Zhu** · MSc dissertation project · Nanyang Technological University, Singapore  
[中文说明](README.zh-CN.md) · [Full-resolution video](demo.mp4) · [Trial data](trials.csv) · [Python analysis](review_trials.py)

<table>
<tr>
<td align="center" width="32%"><a href="demo.mp4"><img src="demo.gif" width="230" alt="A real UR5e approaches an orange, grasps it, lifts it and releases it at a red cross."></a></td>
<td valign="middle">

### From a camera view to a grasp

The wrist camera sees an orange on the table. The UR5e moves above it, takes another look and aligns the gripper. The arm then lowers the gripper, closes it around the fruit and carries it to the red cross.

**What I built**  
I connected an existing segmentation model to depth-based localisation, implemented the approach and grasp sequence, and checked how gripper measurements affected execution on the physical robot.

**Hardware**  
UR5e arm · OnRobot RG2 gripper · Intel RealSense RGB-D wrist camera

**Software**  
Python · NumPy · OpenCV · YOLO11n-seg · URScript

</td>
</tr>
</table>

The 19.5-second clip shows one hardware demonstration at original speed. The audio was removed and the sides were cropped. The clip illustrates the task independently of the five trials below.

## How the robot moves

![Gripper and orange at four stages of the pick-and-place sequence](sequence.png)

1. **Locate the orange.** A pretrained [Ultralytics YOLO11](https://docs.ultralytics.com/models/yolo11/) instance segmentation model supplies a mask. Aligned depth and camera intrinsics give 3D points. Hand–eye calibration and the measured flange pose place those points in the robot base frame.
2. **Approach a region.** The robot moves under Cartesian velocity control toward a sphere of radius 30 mm centred 200 mm above the estimated orange centre. This first goal leaves room for a second observation.
3. **Recheck and grasp.** After the arm settles, another view guides horizontal alignment. A further observation guides descent. The workflow checks gripper opening and state before proceeding to lift.
4. **Transfer and release.** The arm lifts the fruit, moves it to the marked location, releases it and retracts the empty gripper.

The orange was visible at the start. The operator confirmed the approach and grasp stages separately. The hardware runs used discrete observations at stops. Earlier simulation work used ROS 2 and Gazebo.

## Does a second view change the arrival decision?

All five recorded approaches on 12 November 2026 ended inside the region defined by the first estimate. I then held the recorded tool position fixed and recomputed its distance to the centre estimated from a second view. **Three of the five decisions changed.** This comparison was performed offline and sent no new motion commands.

![Initial and revised distances for five trials. H1, H3 and H4 cross the 30 mm boundary.](region-check.png)

| Trial | First estimate (mm) | Second estimate (mm) | Recorded outcome |
|:--|--:|--:|:--|
| H1 | 28.963 | 30.369 | Released and retracted |
| H2 | 29.036 | 27.972 | Released and retracted |
| H3 | 29.013 | 31.151 | Stopped during descent |
| H4 | 28.977 | 30.525 | Released and retracted |
| H5 | 28.981 | 29.248 | Stopped before lift |

In H3, the width estimate left the calibrated interval. In H5, the measured opening differed from the closure record. H1 and H4 still completed despite their changed arrival decisions. These observations separate sensitivity to camera viewpoint from the reasons for the two stops.

Completion means the program recorded retraction after release. Five runs provide limited evidence about repeatability. Placement accuracy was not independently measured.

## Reproduce the comparison

Download this repository and run the following commands from its root with Python 3.9 or later. The analysis uses only the standard library. It reads the small [trial table](trials.csv) and never connects to a robot.

```bash
python review_trials.py
python -m unittest -v
```

The first command reports five arrivals under the initial estimate, two under the revised estimate, three changed decisions and three recorded completions. The second checks the counts, the inclusive boundary and input validation.

```bash
python review_trials.py --radius-mm 32
```

This changes the offline threshold. The recorded outcomes stay fixed. A wider threshold alone cannot predict how the physical arm would move.

## Scope and credits

The public code reproduces the analysis from rounded, de-identified distances. The hardware controller, calibration files and full session logs remain private. The segmentation model, sensor SDK and robot platform are third-party components. My contribution covers their integration with the manipulation workflow, physical experiments and analysis.

[Junwei Zhu](https://github.com/hhzhu22) · [中文项目说明](README.zh-CN.md)
