# 重建纸飞机巡游

播放时只需打开 [纸飞机校园巡游.blend](../models/纸飞机校园巡游.blend)。以下步骤供修改航线和灯光时使用。

使用 Blender 4.5 LTS，在本目录的副本里依次运行两条命令。请把 blender 替换成本机可执行文件的位置。若要保留已有修改，请先备份生成的同名文件。

```sh
blender --background --factory-startup --python-exit-code 1 --python animate.py
blender --background --factory-startup --python-exit-code 1 --python agmerge.py
```

- evening.blend 是未合入额外环境效果的基础场景。
- route.py 定义站点和路线。origami.py 生成纸飞机。animate.py 创建航线、姿态、跟随相机及时间轴，并输出基础动画和飞行站点表。
- agmerge.py 调用 sky.py，在 integrated 目录输出昼夜场景和巡游动画。sky.py 由 Antigravity 辅助生成，已调整灯光、昼夜时序和远景。
- 更改站点和时长后，请同步调整 sky.py 的帧号，检查飞机、建筑、树冠之间的距离和各站相机构图。不要直接覆盖原始场景。

源代码按 MIT 许可，模型与航线数据按 CC BY 4.0 许可。
