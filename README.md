# YANG——庆阳职业技术学院模型GPT

用一架纸飞机，从庆职双拱校门飞到南湖实训基地。可以在 Blender 里改楼体、换灯光、调整飞行速度，也可以单独取用一间教室、一间宿舍或一个实训室。

![纸飞机飞抵臻善楼](previews/08.png)

| [双拱校门](previews/02.png) | [南湖基地入口](previews/49.png) | [夜间运动场](previews/51.png) |
| --- | --- | --- |
| ![双拱校门](previews/02.png) | ![南湖入口](previews/49.png) | ![夜间运动场](previews/51.png) |

## 从这里开始

**[下载可编辑的 Blender 工程与脚本](https://github.com/noryslindgrenlud-oss/YANG-QYVTC-Model-GPT/archive/refs/heads/main.zip)** · [其他格式和高清图](https://github.com/noryslindgrenlud-oss/YANG-QYVTC-Model-GPT/releases/latest)

解压后，用 Blender 4.5 LTS 打开 [纸飞机校园巡游.blend](models/纸飞机校园巡游.blend)。鼠标移到三维视图，按空格播放或暂停。数字小键盘 0 切回跟随相机。播放不需要运行外部脚本。

时间轴有 52 个中文标记，全程 22,635 帧，30 帧/秒，约 12 分 35 秒。纸飞机在楼间加速，接近建筑正面时慢飞约 4 秒。默认实体视图便于流畅预览，按 F12 渲染当前帧可查看玻璃反射、阴影和夜间灯光。

| 跳转位置 | 帧号 | 适合查看 |
| --- | ---: | --- |
| [全景](previews/01.png) | 1 | 两区相对位置 |
| [臻善楼](previews/08.png) | 3330 | 校名、折纸机翼和跟随镜头 |
| [小吃街](previews/29.png) | 11595 | 第二餐厅档口长廊 |
| [南湖湖岸](previews/38.png) | 15510 | 暮色下的湖岸与实训楼 |
| [实训基地入口](previews/49.png) | 20130 | 正门、雨棚和入口照明 |
| [晚自习](previews/50.png) | 20895 | 教学楼分区亮灯 |
| [夜间运动场](previews/51.png) | 21585 | 跑道、草坪与看台灯光 |

## 取用模型

| 文件或目录 | 内容 |
| --- | --- |
| [models/campus.blend](models/campus.blend) | 庆职与南湖双区合并场景 |
| [models/maincampus.blend](models/maincampus.blend) · [南湖基地.blend](models/南湖基地.blend) | 两个独立校区场景 |
| [校园昼夜环境.blend](models/校园昼夜环境.blend) | 在第 1、2、3 帧对比晴日、夕照和蓝调 |
| [rooms](rooms/README.md) | 主校区 11 个空间和南湖 10 个实训室，每间均可单独打开 |
| [animation](animation/README.md) | 动画基础模型、航线、纸飞机、相机和昼夜环境脚本 |
| [飞行站点表](animation/飞行站点.csv) | 各站名称、慢飞起止帧、位置及观察目标 |
| [previews](previews) | 合入昼夜环境后的 10 张巡游预览 |

[发布页](https://github.com/noryslindgrenlud-oss/YANG-QYVTC-Model-GPT/releases/latest)另提供两个资源包。YANG-GLB.zip 包含双区、独立南湖和 21 个空间的通用三维模型。YANG-Renders.zip 包含 29 张外景与近景、36 张楼栋入口、63 张房间渲染图。完整解压后打开高清渲染图册.html 即可离线浏览 128 张原图。

## 制作说明

本项目是独立的校园可视化作品。两区按展示需要并列布置，建筑背面、房间位置、设备布局、远山和夜间灯光有示意成分。模型尺寸未经测绘核定，请勿用于施工、设备操作或实际导航。项目只发布建模成果，未收录校内原始照片、视频和检索数据库。

模型与动画在 Blender 中制作，使用程序化材质、分区窗灯和可编辑的关键帧。环境脚本由 Antigravity 辅助完成。高清静帧在最后一轮昼夜增强前生成，预览目录体现整合后的动画效果。

## 许可与署名

- 模型、动画数据、渲染图片与文档使用 [CC BY 4.0](LICENSES/CC-BY-4.0.txt)。使用或改编时请保留署名和许可链接，并说明所做修改。
- 脚本和图册代码使用 [MIT](LICENSES/MIT.txt)。分发时保留版权和许可声明。
- 项目中出现的校名、标识及第三方商标归各自权利人所有。项目不代表校方发布或背书。

可复制下面一行作为素材署名。

> 《YANG——庆阳职业技术学院模型GPT》 · [noryslindgrenlud-oss](https://github.com/noryslindgrenlud-oss/YANG-QYVTC-Model-GPT) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
