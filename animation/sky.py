# -*- coding: utf-8 -*-
"""
庆阳职业技术学院与南湖基地 · 昼夜环境及纸飞机巡游增强脚本 (Blender 4.5)
文件位置: result/sky.py

功能概述:
1. 自然天空与三维云层:
   - 在保留现有 World('Sky') 节点与原有关键帧的前提下，增量接入多层程序化云系漂移、
     夕照西向暖霞光带、地平线大气融合与夜间天顶微星闪烁，使幕墙玻璃与南湖水面反射随时间自然变化。
   - 在安全视距环带构建 18 组有机立体中低空积云与 8 条高空卷层云，避开全部静态机位与 52 段巡游视线，
     支持实体模式(Solid)与渲染模式(Cycles / EEVEE)同步昼夜变色及微风缓慢漂移。
2. 远景细节与无接缝地平线:
   - 补充 360° 无缝大地衔接裙边（自动避让南湖下沉湖盆与两区地面）、三层空气透视黄土塬脊沟壑轮廓、
     外围防护林带剪影、环场空气透视薄雾环以及远方庆阳城区天际微光点阵，消除环绕断边与背景接缝。
3. 夜间教室照明、室内细节与走廊连续光影:
   - 自动识别现有场景窗灯网格（或建筑外窗玻璃面/立面参数回退），按教学区、实训区、宿舍区与南湖基地分区，
     生成亮灯、局部半亮与熄灯暗部三种状态，叠加吊顶双排 LED 灯管、半拉窗帘/百叶、课桌椅排布剪影、
     外层深色窗框压条及楼梯间/走廊连续光带，并配置教学楼与南湖实训楼窗外柔和漫射补光。
4. 夜间运动场与蓝色球场灯光:
   - 依托田径场四角高杆、北看台挑篷前沿灯架（不遮挡看台校名标识）与南侧边线补光位，布置多束定向聚光灯、
     高杆 LED 灯头排架、柔和体积光束锥、看台踏步暖光洗墙及跑道外围低位引导灯，兼顾跑道草坪覆盖、
     明暗衰减与栏杆/桁架投影；同步补充生活区八片蓝色球场围网灯杆与场地投光。
5. 夜间校园、南湖湖岸倒影与飞行段环境变化:
   - 补充庆职双拱校门与南湖入口玻璃雨棚控光洗墙（控制泛光、保持校名与铭牌清晰可读）、两区主干道路灯、
     第二餐厅小吃街档口招牌暖光背衬、南湖滨湖步道与主校湖边木亭驳岸低位掠水灯（强化夕照与夜景水面波光倒影），
     以及挂载于飞行控制器的无影微柔伴飞轮廓补光，确保纸飞机折脊与翼尖在夜航段依然清晰立体。
   - 完整保留原有纸飞机姿态、曲线路径、相机、119 盏既有灯光与 52 个时间轴标记；自动兼容静态三帧版(1..3)
     与 22635 帧长动画版（长动画版在楼间巡航段平滑过渡时段与分区亮灯，正面慢飞展示段保持光照稳定）。
   - 幂等可复用：重复运行仅清理并重建本脚本生成的 `AG · *` 集合与节点，不保存、不渲染、不导出视频。
"""

import bpy
import math
import random


# ==============================================================================
# 可调参数配置 (修改后可在 Blender 脚本编辑器内直接重新运行本脚本，自动幂等更新)
# ==============================================================================
CONFIG = {
    "RANDOM_SEED": 20261229,
    "CAMPUS_CENTER": (96.0, 78.0, 0.0),

    # 1. 天空与三维云层参数
    "CLOUD_CUMULUS_COUNT": 0,          # 环场立体中低空积云簇数量
    "CLOUD_CIRRUS_COUNT": 8,            # 高空卷层云丝带数量
    "CLOUD_RING_RADIUS": (640.0, 1120.0),
    "CLOUD_CUMULUS_Z": (168.0, 292.0),  # 积云高度区间(米)，高于远山(173m)且避开俯视视线
    "CLOUD_CIRRUS_Z": (348.0, 468.0),   # 高空卷云高度区间(米)
    "CLOUD_DRIFT_VECTOR": (108.0, 62.0, 0.0),  # 长动画全程微风漂移位移(米)
    "WORLD_CLOUD_STRENGTH_DAY": 0.55,   # 世界天空程序云层白天混合强度
    "WORLD_SUNSET_GLOW": 0.85,          # 世界天空夕照西向晚霞增益
    "WORLD_NIGHT_STAR_STRENGTH": 0.26,  # 夜间高仰角微星亮度

    # 2. 远景塬坡、林带与大气薄雾参数
    "ENABLE_HORIZON_TERRAIN": True,
    "RIDGE_HEIGHT_SCALE": 1.0,          # 远景三层黄土塬脊高度倍率
    "DISTANT_TREE_GROUPS": 44,          # 外围防护林带树丛组数
    "HAZE_ALPHA": (0.13, 0.22, 0.16),   # 地平线空气透视薄雾透明度 (晴日, 夕照, 蓝调)
    "CITY_LIGHT_CLUSTERS": 40,          # 远方城区夜景天际微光簇数量
    "CITY_LIGHT_EMISSION": 3.4,         # 远城微光夜间自发光强度

    # 3. 夜间教室内景与走廊照明参数
    "CLASSROOM_MAX_BAYS": 3800,         # 参与精细内景叠加的最大窗格数(覆盖两区全部教学楼、实训楼与宿舍组团)
    "CLASSROOM_LIT_RATIO": 0.48,        # 全亮晚自习教室比例
    "CLASSROOM_PARTIAL_RATIO": 0.27,    # 局部照明/值班半亮教室比例 (其余约 25% 保持熄灯暗部层次)
    "CLASSROOM_CURTAIN_RATIO": 0.45,    # 带半拉窗帘/百叶帘的亮灯窗比例
    "CLASSROOM_DESK_RATIO": 0.72,       # 显示课桌椅剪影轮廓的亮灯窗比例
    "CLASSROOM_TUBE_EMISSION": 5.8,     # 教室吊顶 LED 灯管夜间自发光强度
    "CLASSROOM_ROOM_EMISSION": 2.35,    # 教室内景背板夜间自发光基准
    "CORRIDOR_EMISSION": 2.05,          # 楼梯间与走廊连续照明自发光基准
    "FACADE_SPILL_ENERGY": 170.0,       # 教学楼/实训楼窗外漫射面光能量(W)

    # 4. 运动场与蓝色球场照明参数
    "STADIUM_MAST_SPOT_ENERGY": 13500.0,   # 田径场高杆主聚光灯夜间单束能量(W)
    "STADIUM_CANOPY_SPOT_ENERGY": 7400.0, # 看台挑篷前沿投光灯夜间单束能量(W)
    "STADIUM_STEP_AREA_ENERGY": 320.0,     # 看台座席与栏杆暖色洗墙灯能量(W)
    "STADIUM_BEAM_ALPHA_NIGHT": 0.016,     # 高杆灯柔和空气光束锥夜间透明度(控制泛光不过曝)
    "TRACK_BOLLARD_ENERGY": 38.0,          # 跑道外围低位引导草坪灯能量(W)
    "BLUE_COURT_SPOT_ENERGY": 6400.0,      # 生活区八片蓝色球场夜间聚光灯能量(W)

    # 5. 校园路灯、小吃街、校门雨棚、南湖倒影与纸飞机伴飞补光参数
    "STREETLAMP_ENERGY": 215.0,            # 校园与南湖主干道路灯单盏能量(W)
    "GATE_CANOPY_ENERGY": 290.0,           # 庆职校门与南湖入口雨棚控光补光能量(W)
    "SNACK_SIGN_EMISSION": 2.15,           # 小吃街档口招牌灯箱夜间柔和背光(保留立体字可读性)
    "SNACK_ARCADE_ENERGY": 115.0,          # 小吃街长廊餐桌暖色漫射补光(W)
    "LAKE_REFLECTION_ENERGY": 145.0,       # 南湖湖岸与主校木亭掠水倒影灯能量(W)
    "LAKE_BOLLARD_ENERGY": 52.0,           # 滨湖步道低位栈道灯能量(W)
    "ENABLE_PLANE_RIM_LIGHT": True,        # 是否启用纸飞机夜间微柔伴飞轮廓补光
    "PLANE_RIM_LIGHT_ENERGY": 1.45,        # 纸飞机夜间伴飞柔光能量(W，无阴影，仅照亮机身折脊)
}


# ==============================================================================
# 52 个飞行站点表 (源自 input/飞行站点.csv，用于视线避让核验与长动画分段稳定光照控制)
# 字段: (编号, 名称, 类型, 慢飞开始帧, 慢飞结束帧, 机位XYZ, 目标XYZ)
# ==============================================================================
FLIGHT_STATIONS = (
    (1, '庆职与南湖 · 全景', '全景', 1, 150, (-160.0, -330.0, 243.0), (83.0, 61.0, 5.0)),
    (2, '庆职双拱校门', '校门', 781, 900, (-9.0, -173.0, 10.0), (0.0, -137.0, 5.0)),
    (3, '校门门卫室东', '楼栋', 1171, 1290, (21.0, -152.0, 6.0), (23.0, -136.0, 2.5)),
    (4, '校门门卫室西', '楼栋', 1561, 1680, (-21.0, -152.0, 6.0), (-23.0, -136.0, 2.5)),
    (5, '前院左横厅', '楼栋', 1981, 2100, (-74.0, -128.0, 7.0), (-75.0, -116.0, 4.0)),
    (6, '前院左楼', '楼栋', 2401, 2520, (-46.0, -78.0, 12.0), (-64.0, -74.0, 6.0)),
    (7, '前院左内厅', '楼栋', 2836, 2955, (-74.0, -19.0, 15.0), (-69.0, -36.0, 5.0)),
    (8, '臻善楼', '楼栋', 3271, 3390, (-14.0, -63.0, 14.0), (0.0, -12.0, 11.0)),
    (9, '湖边木亭', '配景', 3661, 3780, (15.0, -90.0, 7.0), (29.0, -90.0, 3.0)),
    (10, '知行楼临湖翼', '楼栋', 4036, 4155, (41.0, -76.0, 14.0), (59.0, -73.0, 6.0)),
    (11, '前院外厅', '楼栋', 4426, 4545, (84.0, -88.0, 8.0), (84.0, -104.0, 5.0)),
    (12, '前院右后翼', '楼栋', 4786, 4905, (82.0, -73.0, 14.0), (93.0, -74.0, 4.8)),
    (13, '前院右连廊', '楼栋', 5131, 5250, (82.0, -62.0, 10.0), (84.0, -43.0, 6.0)),
    (14, '东院前翼', '楼栋', 5566, 5685, (79.0, 9.0, 10.0), (80.0, -6.0, 5.5)),
    (15, '东院长翼', '楼栋', 5926, 6045, (71.0, 19.0, 10.0), (93.0, 19.0, 7.0)),
    (16, '东院后翼', '楼栋', 6271, 6390, (81.0, 25.0, 10.0), (80.0, 44.0, 7.0)),
    (17, '臻善楼 · 北门', '补充立面', 6721, 6840, (-0.3, 18.65, 4.3), (0.0, 11.6, 1.65)),
    (18, '林带侧阅读厅', '楼栋', 7111, 7230, (2.0, 50.0, 8.0), (0.0, 33.0, 3.0)),
    (19, '西侧长楼', '楼栋', 7546, 7665, (-66.0, 14.0, 11.0), (-85.0, 14.0, 7.0)),
    (20, '生活区左侧低楼', '楼栋', 7951, 8070, (-82.0, 58.0, 13.0), (-77.0, 69.0, 4.2)),
    (21, '生活区左前楼', '楼栋', 8386, 8505, (-77.0, 125.0, 13.0), (-79.0, 106.0, 7.0)),
    (22, '生活区左外翼', '楼栋', 8731, 8850, (-71.0, 122.0, 14.0), (-93.0, 124.0, 7.0)),
    (23, '生活区左后楼', '楼栋', 9076, 9195, (-79.0, 120.0, 14.0), (-80.0, 141.0, 7.0)),
    (24, '蓝色球场', '运动区', 9511, 9630, (-28.0, 75.0, 27.0), (0.0, 116.0, 0.0)),
    (25, '林带侧横楼', '楼栋', 10006, 10125, (78.0, 121.0, 14.0), (78.0, 103.0, 7.0)),
    (26, '球场侧长楼', '楼栋', 10366, 10485, (84.0, 132.0, 14.0), (65.0, 132.0, 7.0)),
    (27, '外侧长楼', '楼栋', 10726, 10845, (73.0, 128.0, 14.0), (93.0, 132.0, 7.0)),
    (28, '第二餐厅 · 小吃街', '楼栋', 11176, 11295, (0.0, 141.0, 8.0), (0.0, 160.0, 3.0)),
    (29, '第二餐厅 · 档口长廊', '补充立面', 11536, 11655, (18.0, 151.0, 3.2), (15.0, 160.0, 2.2)),
    (30, '食堂侧超市', '楼栋', 11971, 12090, (87.0, 173.2, 5.3), (96.0, 175.0, 3.0)),
    (31, '食堂圆厅', '楼栋', 12361, 12480, (56.0, 168.0, 10.0), (73.0, 179.0, 6.0)),
    (32, '第一餐厅', '楼栋', 12751, 12870, (52.0, 207.0, 10.0), (74.0, 207.0, 6.0)),
    (33, '运动场附房', '楼栋', 13126, 13245, (70.0, 224.0, 7.0), (65.0, 221.0, 2.8)),
    (34, '在建裙房', '楼栋', 13501, 13620, (54.0, 239.0, 13.0), (78.0, 242.0, 9.0)),
    (35, '在建高层', '楼栋', 13891, 14010, (32.0, 265.0, 27.0), (78.0, 262.0, 22.0)),
    (36, '田径场看台', '楼栋', 14326, 14445, (-27.0, 250.0, 15.0), (-28.0, 295.0, 8.0)),
    (37, '跑道与球场', '运动区', 14776, 14925, (-91.0, 229.0, 11.0), (-9.0, 236.0, 1.0)),
    (38, '南湖湖岸', '配景', 15451, 15570, (120.0, 143.0, 31.0), (181.0, 90.0, 5.0)),
    (39, '湖西副楼', '楼栋', 15886, 16005, (142.0, 68.0, 13.0), (161.0, 73.0, 7.0)),
    (40, '湖西连廊', '楼栋', 16276, 16395, (181.0, 63.0, 10.0), (182.0, 79.0, 5.0)),
    (41, '湖畔实训楼', '楼栋', 16696, 16815, (204.0, 119.0, 16.0), (209.0, 97.0, 8.0)),
    (42, '西实训楼前厅', '楼栋', 17146, 17265, (205.0, 43.0, 12.0), (207.0, 61.0, 6.0)),
    (43, '外侧配套楼', '楼栋', 17686, 17805, (193.0, -99.0, 13.0), (192.0, -72.0, 8.0)),
    (44, '天窗辅楼', '楼栋', 18211, 18330, (288.0, -2.0, 8.0), (292.0, 15.0, 3.0)),
    (45, '公共实训西翼', '楼栋', 18631, 18750, (232.0, 33.0, 11.0), (234.0, 56.0, 7.0)),
    (46, '公共实训主楼', '楼栋', 18991, 19110, (251.0, 49.0, 13.0), (249.0, 79.0, 8.0)),
    (47, '公共实训东翼', '楼栋', 19366, 19485, (275.0, 47.0, 12.0), (284.0, 67.0, 8.0)),
    (48, '室外高处作业实训院', '实训院', 19711, 19830, (274.0, 44.0, 8.7), (277.0, 61.0, 4.0)),
    (49, '入口塔楼及主门', '楼栋', 20071, 20190, (261.0, 33.0, 8.4), (263.0, 58.0, 5.0)),
    (50, '晚自习 · 教学楼', '夜景', 20821, 20970, (-24.0, -42.0, 15.0), (-20.0, -11.0, 12.0)),
    (51, '夜间运动场', '夜景', 21511, 21660, (-95.0, 185.0, 28.0), (-12.0, 248.0, 1.0)),
    (52, '两区夜色', '全景', 22456, 22635, (155.0, 407.0, 235.0), (74.0, 50.0, 4.0)),
)

AG_TAG = "ag_sky_generated"
AG_ROOT_COLLECTION = "AG · 昼夜与巡游增强"
AG_WORLD_PREFIX = "AG_World_"


# ==============================================================================
# 基础三维几何与纯标准库数学工具 (仅用 bpy 与 Python 标准库)
# ==============================================================================
def clamp(v, lo, hi):
    return lo if v < lo else (hi if v > hi else v)


def lerp(a, b, t):
    return a + (b - a) * t


def lerp_rgba(c0, c1, t):
    return (
        lerp(c0[0], c1[0], t),
        lerp(c0[1], c1[1], t),
        lerp(c0[2], c1[2], t),
        lerp(c0[3], c1[3], t),
    )


def smoothstep(edge0, edge1, x):
    if abs(edge1 - edge0) < 1e-9:
        return 1.0 if x >= edge1 else 0.0
    t = clamp((x - edge0) / (edge1 - edge0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def vec_sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def vec_add(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def vec_scale(a, s):
    return (a[0] * s, a[1] * s, a[2] * s)


def vec_dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def vec_len(a):
    return math.sqrt(a[0] * a[0] + a[1] * a[1] + a[2] * a[2])


def vec_norm(a):
    l = vec_len(a)
    if l < 1e-9:
        return (0.0, 0.0, 1.0)
    return (a[0] / l, a[1] / l, a[2] / l)


def aim_neg_z_euler(src, dst):
    """
    计算 Blender XYZ 欧拉角，使局部 -Z 轴精确对准 (dst - src) 方向。
    适用于 SpotLight / AreaLight / 体积光束锥体。
    """
    d = vec_norm(vec_sub(dst, src))
    horiz = math.hypot(d[0], d[1])
    rx = math.atan2(horiz, -d[2])
    rz = math.atan2(-d[0], d[1]) if horiz > 1e-7 else 0.0
    return (rx, 0.0, rz)


def spatial_hash(x, y, z, salt=0):
    """确定性空间哈希，返回 [0, 1) 浮点数，保证重复运行结果完全一致。"""
    n = (
        int(round(x * 13.7)) * 73856093
        ^ int(round(y * 17.3)) * 19349663
        ^ int(round(z * 23.1)) * 83492791
        ^ (salt * 2654435761)
    )
    return ((n & 0x7FFFFFFF) % 100003) / 100003.0


def fbm_2d(x, y, seed=0.0):
    """纯数学平滑分形波函数，用于生成黄土塬脊沟壑与云团有机轮廓。"""
    v = 0.0
    amp = 0.5
    freq = 1.0
    for i in range(4):
        px = x * freq + seed * (1.7 + i * 0.9)
        py = y * freq - seed * (2.3 + i * 0.7)
        n = math.sin(px) * math.cos(py) + 0.5 * math.sin(px * 1.41 + py * 0.93 + 1.3)
        v += amp * (n / 1.5)
        freq *= 2.07
        amp *= 0.48
    return v


def dist_point_to_segment_xy(px, py, ax, ay, bx, by):
    vx = bx - ax
    vy = by - ay
    denom = vx * vx + vy * vy
    if denom < 1e-9:
        return math.hypot(px - ax, py - ay)
    t = clamp(((px - ax) * vx + (py - ay) * vy) / denom, 0.0, 1.0)
    cx = ax + t * vx
    cy = ay + t * vy
    return math.hypot(px - cx, py - cy)


def dist_point_to_ray_3d(pt, origin, target):
    ab = vec_sub(target, origin)
    ap = vec_sub(pt, origin)
    denom = vec_dot(ab, ab)
    if denom < 1e-9:
        return vec_len(ap), 0.0
    t = clamp(vec_dot(ap, ab) / denom, 0.0, 1.0)
    closest = vec_add(origin, vec_scale(ab, t))
    return vec_len(vec_sub(pt, closest)), t


# ==============================================================================
# Blender 4.5 安全节点与动画曲线适配工具
# ==============================================================================
def set_socket(node, candidate_names, value):
    """兼容 Blender 4.5 节点端口名称设置默认值。"""
    if isinstance(candidate_names, str):
        candidate_names = (candidate_names,)
    for name in candidate_names:
        sock = node.inputs.get(name)
        if sock is not None:
            try:
                sock.default_value = value
                return sock
            except Exception:
                pass
    return None


def get_socket(node, candidate_names):
    if isinstance(candidate_names, str):
        candidate_names = (candidate_names,)
    for name in candidate_names:
        sock = node.inputs.get(name)
        if sock is not None:
            return sock
    return None


def new_color_mix_node(nodes, name, loc, blend_type="MIX"):
    """兼容 Blender 4.5 ShaderNodeMix(RGBA) 与 ShaderNodeMixRGB，精确返回 RGBA 端口。"""
    try:
        nd = nodes.new("ShaderNodeMix")
        nd.data_type = "RGBA"
        nd.blend_type = blend_type
        nd.clamp_factor = True
        fac_in = next((s for s in nd.inputs if s.name == "Factor" and s.type == "VALUE"), nd.inputs[0])
        c1_in = next(s for s in nd.inputs if s.name == "A" and s.type == "RGBA")
        c2_in = next(s for s in nd.inputs if s.name == "B" and s.type == "RGBA")
        c_out = next(s for s in nd.outputs if s.name == "Result" and s.type == "RGBA")
    except Exception:
        nd = nodes.new("ShaderNodeMixRGB")
        nd.blend_type = blend_type
        nd.use_clamp = True
        fac_in = nd.inputs["Fac"]
        c1_in = nd.inputs["Color1"]
        c2_in = nd.inputs["Color2"]
        c_out = nd.outputs["Color"]
    nd.name = name
    nd.label = name
    nd.location = loc
    nd[AG_TAG] = True
    return nd, fac_in, c1_in, c2_in, c_out


def configure_transparent_material(mat, blended=True):
    """兼容 Blender 4.5 EEVEE Next 与 Cycles 透明表面属性设置。"""
    if hasattr(mat, "surface_render_method"):
        try:
            mat.surface_render_method = "BLENDED" if blended else "DITHERED"
        except Exception:
            pass
    elif hasattr(mat, "blend_method"):
        try:
            mat.blend_method = "BLEND" if blended else "HASHED"
        except Exception:
            pass


def set_ray_visibility(obj, camera=True, diffuse=True, glossy=True, transmission=True, volume=True, shadow=True):
    """安全设置物体光线可见性（例如云层、薄雾、窗面透视层不投射干扰阴影）。"""
    mapping = (
        ("visible_camera", camera),
        ("visible_diffuse", diffuse),
        ("visible_glossy", glossy),
        ("visible_transmission", transmission),
        ("visible_volume_scatter", volume),
        ("visible_shadow", shadow),
    )
    for attr, val in mapping:
        if hasattr(obj, attr):
            try:
                setattr(obj, attr, val)
            except Exception:
                pass


def apply_smooth_shading(mesh):
    """兼容 Blender 4.5 平滑着色（不使用已移除的 use_auto_smooth）。"""
    if hasattr(mesh, "shade_smooth"):
        try:
            mesh.shade_smooth()
            return
        except Exception:
            pass
    for poly in mesh.polygons:
        poly.use_smooth = True


def iter_all_fcurves_from_anim_data(anim_data):
    """同时兼容传统 Action.fcurves 与 Blender 4.4/4.5 Slotted Action channelbags。"""
    if anim_data is None or anim_data.action is None:
        return
    act = anim_data.action
    yielded = set()
    if hasattr(act, "fcurves"):
        try:
            for fc in act.fcurves:
                yielded.add(fc.as_pointer() if hasattr(fc, "as_pointer") else id(fc))
                yield fc
        except Exception:
            pass
    if hasattr(act, "layers"):
        try:
            for layer in act.layers:
                for strip in getattr(layer, "strips", ()):
                    for bag in getattr(strip, "channelbags", ()):
                        for fc in getattr(bag, "fcurves", ()):
                            ptr = fc.as_pointer() if hasattr(fc, "as_pointer") else id(fc)
                            if ptr not in yielded:
                                yielded.add(ptr)
                                yield fc
        except Exception:
            pass


def polish_fcurves(id_block, interpolation="BEZIER", handle_type="AUTO_CLAMPED"):
    """将刚写入的关键帧手柄设为 AUTO_CLAMPED，防止灯光能量或自发光在过渡前出现负值下冲。"""
    if id_block is None:
        return
    anim_data = getattr(id_block, "animation_data", None)
    for fc in iter_all_fcurves_from_anim_data(anim_data):
        for kp in fc.keyframe_points:
            kp.interpolation = interpolation
            if interpolation == "BEZIER":
                try:
                    kp.handle_left_type = handle_type
                    kp.handle_right_type = handle_type
                except Exception:
                    pass
        try:
            fc.update()
        except Exception:
            pass


# ==============================================================================
# 幂等清理模块 (支持重复执行而不产生冗余副本，绝不触碰原有物体与时间轴)
# ==============================================================================
def ensure_collection(name, parent_col):
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
    if col.name not in parent_col.children:
        parent_col.children.link(col)
    col[AG_TAG] = True
    return col


def cleanup_previous_ag_enhancements(scene):
    """仅移除带有 ag_sky_generated 标记或 AG · 前缀的增量内容，恢复世界节点接入点。"""
    # 1. 恢复 World 节点树增量节点
    if scene.world and scene.world.use_nodes and scene.world.node_tree:
        world = scene.world
        nt = world.node_tree
        bg = nt.nodes.get("Background")
        saved_node_name = world.get("ag_orig_bg_node", "")
        saved_sock_name = world.get("ag_orig_bg_sock", "Color")
        orig_src = (
            (nt.nodes.get(saved_node_name) if saved_node_name else None)
            or nt.nodes.get("Mix (Legacy).001")
            or nt.nodes.get("Mix (Legacy)")
            or nt.nodes.get("Sky Texture")
        )
        if orig_src is not None and (orig_src.name.startswith(AG_WORLD_PREFIX) or orig_src.get(AG_TAG)):
            orig_src = None
        ag_nodes = [n for n in nt.nodes if n.name.startswith(AG_WORLD_PREFIX) or n.get(AG_TAG)]
        if ag_nodes:
            for n in ag_nodes:
                nt.nodes.remove(n)
            if bg is not None and orig_src is not None:
                out_sock = orig_src.outputs.get(saved_sock_name) or orig_src.outputs.get("Color")
                in_sock = bg.inputs.get("Color")
                if out_sock is not None and in_sock is not None and not in_sock.is_linked:
                    nt.links.new(out_sock, in_sock)
        # 清理残留 AG_World FCurves (兼容传统 Action 与 Blender 4.5 Slotted Action)
        if nt.animation_data and nt.animation_data.action:
            act = nt.animation_data.action
            if hasattr(act, "fcurves"):
                for fc in [f for f in list(act.fcurves) if AG_WORLD_PREFIX in getattr(f, "data_path", "")]:
                    try:
                        act.fcurves.remove(fc)
                    except Exception:
                        pass
            if hasattr(act, "layers"):
                for layer in act.layers:
                    for strip in getattr(layer, "strips", ()):
                        for bag in getattr(strip, "channelbags", ()):
                            for fc in [f for f in list(getattr(bag, "fcurves", ())) if AG_WORLD_PREFIX in getattr(f, "data_path", "")]:
                                try:
                                    bag.fcurves.remove(fc)
                                except Exception:
                                    pass

    # 2. 移除增量物体
    objs_to_remove = [
        obj for obj in list(bpy.data.objects)
        if obj.get(AG_TAG) or obj.name.startswith("AG · ")
    ]
    meshes_to_check = set()
    lights_to_check = set()
    for obj in objs_to_remove:
        if obj.type == "MESH" and obj.data is not None:
            meshes_to_check.add(obj.data)
        elif obj.type == "LIGHT" and obj.data is not None:
            lights_to_check.add(obj.data)
        bpy.data.objects.remove(obj, do_unlink=True)

    for me in meshes_to_check:
        if me.users == 0 or me.get(AG_TAG) or me.name.startswith("AG · "):
            try:
                bpy.data.meshes.remove(me)
            except Exception:
                pass

    for lt in lights_to_check:
        if lt.users == 0 or lt.get(AG_TAG) or lt.name.startswith("AG · "):
            try:
                bpy.data.lights.remove(lt)
            except Exception:
                pass

    # 3. 移除增量集合
    cols_to_remove = [
        col for col in list(bpy.data.collections)
        if col.get(AG_TAG) or col.name.startswith("AG · ")
    ]
    for col in cols_to_remove:
        try:
            bpy.data.collections.remove(col)
        except Exception:
            pass

    # 4. 移除增量材质与孤立 Action
    mats_to_remove = [
        mat for mat in list(bpy.data.materials)
        if mat.get(AG_TAG) or mat.name.startswith("AG · ")
    ]
    for mat in mats_to_remove:
        try:
            bpy.data.materials.remove(mat)
        except Exception:
            pass

    acts_to_remove = [
        act for act in list(bpy.data.actions)
        if (act.users == 0 and (act.get(AG_TAG) or act.name.startswith("AG · ")))
    ]
    for act in acts_to_remove:
        try:
            bpy.data.actions.remove(act)
        except Exception:
            pass


# ==============================================================================
# 双模式时间轴映射器 (兼容 1..3 静态三帧版、1..22635 巡游动画版与通用帧区间)
# ==============================================================================
class TimelineMapper:
    """
    自动识别当前场景时间轴模式:
    - STATIC_3   : 如 evening.blend (frames 1..3 -> 1=晴日, 2=夕照, 3=蓝调夜景)
    - TOUR_22635 : 如 纸飞机校园巡游.blend (frames 1..22635, 52 站点慢飞段稳定 + 楼间平滑渐变)
    - GENERIC    : 如 campus.blend (默认 1..250 等任意区间，按比例平滑映射三时段)
    """

    def __init__(self, scene):
        self.scene = scene
        self.f_start = int(scene.frame_start)
        self.f_end = int(scene.frame_end)
        span = max(0, self.f_end - self.f_start)

        if span <= 10 and span >= 2:
            self.mode = "STATIC_3"
            self.f_day = self.f_start
            self.f_sunset = self.f_start + max(1, span // 2)
            self.f_night = self.f_end
        elif self.f_end >= 15000:
            self.mode = "TOUR_22635"
            self.f_day = 1
            self.f_sunset = 12751
            self.f_night = 19711
        else:
            self.mode = "GENERIC"
            self.f_day = self.f_start
            self.f_sunset = self.f_start + int(round(span * 0.52))
            self.f_night = self.f_end

    def master_tri_schedule(self, v_day, v_sunset, v_night, zone="GLOBAL"):
        """
        根据时段返回 (frame, value) 序列。
        在 TOUR_22635 模式下，所有时段渐变与分区亮灯都严格安排在两个站点的『楼间巡航窗口』内，
        确保正面慢飞展示段光照平稳、不跳闪，同时与既有场景曝光及太阳高度曲线严格同步:
          - GLOBAL       : 与原场景世界天空/太阳同步 (1..8850 晴日 -> 12751..14925 夕照 -> 19711..22635 蓝调)
          - SNACK_STREET : 小吃街与生活区餐饮段在抵达站点28(f11161)前巡航窗口提前暖亮
          - ZONE_CORRIDOR: 走廊、楼梯间与道路庭院灯在夕照向暮色过渡初段(f14895->15886)率先亮起
          - ZONE_NANHU   : 南湖基地实训楼在飞越湖岸进入建筑群巡航段(f15540->18631)分区渐亮
          - ZONE_TEACH   : 主校教学楼群晚自习在傍晚渐亮并在站点50(f20821 晚自习·教学楼)前达到最佳层次
          - ZONE_DORM    : 学生公寓组团傍晚分区亮灯
          - ZONE_STADIUM : 运动场高杆灯在站点37夕照微预热，入夜亮起并在站点51(f21511 夜间运动场)前满功率展示
          - LAKE_SHORE   : 南湖湖岸与木亭掠水灯在站点38(f15421 南湖湖岸)前亮起暖金倒影，入夜转为温润夜色
        """
        if self.mode == "STATIC_3":
            return [
                (self.f_day, v_day),
                (self.f_sunset, v_sunset),
                (self.f_night, v_night),
            ]

        if self.mode == "GENERIC":
            if self.f_end <= self.f_start:
                return [(self.f_start, v_day)]
            s = self.f_end - self.f_start
            return [
                (self.f_start, v_day),
                (self.f_start + int(s * 0.35), v_day),
                (self.f_start + int(s * 0.55), v_sunset),
                (self.f_start + int(s * 0.66), v_sunset),
                (self.f_start + int(s * 0.88), v_night),
                (self.f_end, v_night),
            ]

        # TOUR_22635 精细分段阶梯曲线 (变化均落在相邻慢飞段之间的巡航帧区间)
        ef = max(22635, self.f_end)
        if zone == "SNACK_STREET":
            return [
                (1, v_day),
                (10845, v_day),                                  # 站点27结束，楼间转向小吃街
                (11150, lerp(v_day, v_sunset, 0.88)),            # 站点28(f11161)前暖光亮起并保持稳定
                (12870, v_sunset),                               # 餐饮区展示稳定
                (15850, lerp(v_sunset, v_night, 0.55)),
                (18600, v_night),
                (ef, v_night),
            ]
        if zone == "ZONE_CORRIDOR":
            return [
                (1, v_day),
                (9630, v_day),
                (12751, v_sunset),
                (14925, v_sunset),                               # 站点37结束
                (15850, lerp(v_sunset, v_night, 0.62)),          # 跨南湖巡航段率先亮起公共走廊与路灯
                (18180, v_night),
                (ef, v_night),
            ]
        if zone == "ZONE_NANHU":
            return [
                (1, v_day),
                (10845, v_day),
                (12751, lerp(v_day, v_sunset, 0.75)),
                (15570, v_sunset),                               # 站点38南湖湖岸结束
                (16660, lerp(v_sunset, v_night, 0.48)),          # 站点41湖畔实训楼前第一批亮灯稳定
                (16815, lerp(v_sunset, v_night, 0.48)),          # 站点41展示期间保持恒定
                (18595, lerp(v_sunset, v_night, 0.90)),          # 站点45公共实训西翼前基本全亮
                (19485, lerp(v_sunset, v_night, 0.92)),          # 主楼/东西翼展示稳定
                (19710, v_night),                                # 站点48/49主门夜景稳定
                (ef, v_night),
            ]
        if zone == "ZONE_TEACH":
            return [
                (1, v_day),
                (9630, v_day),
                (12751, v_sunset),
                (14925, v_sunset),
                (18595, lerp(v_sunset, v_night, 0.78)),
                (20190, lerp(v_sunset, v_night, 0.88)),          # 站点49南湖主门结束，返航主校教学楼
                (20810, v_night),                                # 站点50(f20821 晚自习·教学楼)前达到满层次并锁定
                (ef, v_night),
            ]
        if zone == "ZONE_DORM":
            return [
                (1, v_day),
                (10845, v_day),
                (12751, v_sunset),
                (14925, v_sunset),
                (17650, lerp(v_sunset, v_night, 0.65)),
                (19711, v_night),
                (ef, v_night),
            ]
        if zone == "ZONE_STADIUM":
            return [
                (1, v_day),
                (12480, v_day),
                (14290, v_sunset),                               # 站点36/37田径场黄昏段柔和预热并锁定
                (14925, v_sunset),
                (18595, lerp(v_sunset, v_night, 0.68)),
                (20970, lerp(v_sunset, v_night, 0.82)),          # 站点50结束，飞往夜间运动场途中升至全场展示亮度
                (21500, v_night),                                # 站点51(f21511 夜间运动场)及站点52全景锁定
                (ef, v_night),
            ]
        if zone == "LAKE_SHORE":
            return [
                (1, v_day),
                (11950, v_day),
                (15410, lerp(v_sunset, v_night, 0.42)),          # 站点38(f15421 南湖湖岸)前亮起暖色驳岸波光并保持稳定
                (15545, lerp(v_sunset, v_night, 0.42)),
                (16660, lerp(v_sunset, v_night, 0.75)),
                (19711, v_night),
                (ef, v_night),
            ]

        # GLOBAL 默认与既有场景 6 锚点完全对齐，同时在慢飞展示窗口平稳过渡
        return [
            (1, v_day),
            (8850, v_day),
            (12751, v_sunset),
            (14925, v_sunset),
            (19711, v_night),
            (ef, v_night),
        ]

    def key_float(self, target, prop_name, v_day, v_sunset, v_night, zone="GLOBAL", id_owner=None):
        sched = self.master_tri_schedule(float(v_day), float(v_sunset), float(v_night), zone=zone)
        for frame, val in sched:
            setattr(target, prop_name, val)
            target.keyframe_insert(data_path=prop_name, frame=frame)
        polish_fcurves(id_owner if id_owner is not None else target)

    def key_socket_float(self, socket, v_day, v_sunset, v_night, zone="GLOBAL", nodetree=None):
        if socket is None:
            return
        sched = self.master_tri_schedule(float(v_day), float(v_sunset), float(v_night), zone=zone)
        for frame, val in sched:
            socket.default_value = val
            socket.keyframe_insert(data_path="default_value", frame=frame)
        polish_fcurves(nodetree)

    def key_rgba(self, target, prop_name, c_day, c_sunset, c_night, zone="GLOBAL", id_owner=None):
        s_r = self.master_tri_schedule(c_day[0], c_sunset[0], c_night[0], zone=zone)
        s_g = self.master_tri_schedule(c_day[1], c_sunset[1], c_night[1], zone=zone)
        s_b = self.master_tri_schedule(c_day[2], c_sunset[2], c_night[2], zone=zone)
        s_a = self.master_tri_schedule(c_day[3], c_sunset[3], c_night[3], zone=zone)
        for idx in range(len(s_r)):
            frame = s_r[idx][0]
            rgba = (s_r[idx][1], s_g[idx][1], s_b[idx][1], s_a[idx][1])
            setattr(target, prop_name, rgba)
            target.keyframe_insert(data_path=prop_name, frame=frame)
        polish_fcurves(id_owner if id_owner is not None else target)

    def key_socket_rgba(self, socket, c_day, c_sunset, c_night, zone="GLOBAL", nodetree=None):
        if socket is None:
            return
        s_r = self.master_tri_schedule(c_day[0], c_sunset[0], c_night[0], zone=zone)
        s_g = self.master_tri_schedule(c_day[1], c_sunset[1], c_night[1], zone=zone)
        s_b = self.master_tri_schedule(c_day[2], c_sunset[2], c_night[2], zone=zone)
        s_a = self.master_tri_schedule(c_day[3], c_sunset[3], c_night[3], zone=zone)
        for idx in range(len(s_r)):
            frame = s_r[idx][0]
            socket.default_value = (s_r[idx][1], s_g[idx][1], s_b[idx][1], s_a[idx][1])
            socket.keyframe_insert(data_path="default_value", frame=frame)
        polish_fcurves(nodetree)

    def key_night_only_visibility(self, obj, turn_on_at_sunset=True):
        """
        对纯夕照/夜景叠加层（如体积光束锥、窗内剪影层、远城微光），在纯晴日帧隐藏视图与渲染，
        避免实体模式(Solid)白天遮挡玻璃或线框杂乱，进入黄昏前自动开启并由材质透明度平滑接管。
        """
        if self.mode == "STATIC_3":
            vis_sched = [
                (self.f_day, True),
                (self.f_sunset, not turn_on_at_sunset),
                (self.f_night, False),
            ]
        elif self.mode == "TOUR_22635":
            on_frame = 10845 if turn_on_at_sunset else 14925
            vis_sched = [
                (1, True),
                (on_frame - 1, True),
                (on_frame, False),
                (max(22635, self.f_end), False),
            ]
        else:
            on_frame = self.f_start + int((self.f_end - self.f_start) * (0.36 if turn_on_at_sunset else 0.58))
            vis_sched = [
                (self.f_start, True),
                (max(self.f_start, on_frame - 1), True),
                (on_frame, False),
                (self.f_end, False),
            ]

        for frame, hidden in vis_sched:
            obj.hide_viewport = hidden
            obj.hide_render = hidden
            obj.keyframe_insert(data_path="hide_viewport", frame=frame)
            obj.keyframe_insert(data_path="hide_render", frame=frame)
        polish_fcurves(obj, interpolation="CONSTANT")


# ==============================================================================
# 航线走廊与全相机视线安全卫士 (确保新增灯杆、林木、云团零穿模、零挡镜头)
# ==============================================================================
class SafetyGuard:
    def __init__(self, scene):
        self.low_flight_points = []
        self.sight_rays = []

        # 1. 采集 52 个站点机位与视线线段
        for st in FLIGHT_STATIONS:
            pos = st[5]
            tgt = st[6]
            self.sight_rays.append((pos, tgt))
            if pos[2] < 38.0:
                self.low_flight_points.append(pos)

        # 2. 若当前场景含有飞行路径曲线，直接采样全部控制点与插值线段
        route_obj = (
            scene.objects.get("航线 | Tab 编辑路线")
            or bpy.data.objects.get("航线 | Tab 编辑路线")
        )
        if route_obj is not None and route_obj.type == "CURVE" and route_obj.data is not None:
            mw = route_obj.matrix_world
            for spline in route_obj.data.splines:
                pts = []
                if spline.type == "BEZIER":
                    for bp in spline.bezier_points:
                        co = mw @ bp.co
                        pts.append((co.x, co.y, co.z))
                else:
                    for pt in spline.points:
                        co = mw @ pt.co.xyz
                        pts.append((co.x, co.y, co.z))
                for idx, p in enumerate(pts):
                    if p[2] < 38.0:
                        self.low_flight_points.append(p)
                    if idx > 0 and (pts[idx - 1][2] < 38.0 or p[2] < 38.0):
                        mx = 0.5 * (pts[idx - 1][0] + p[0])
                        my = 0.5 * (pts[idx - 1][1] + p[1])
                        mz = 0.5 * (pts[idx - 1][2] + p[2])
                        self.low_flight_points.append((mx, my, mz))

        # 3. 采集全部静态俯视与重点相机视线，防止高空云团遮挡鸟瞰镜头
        center_main = (0.0, 60.0, 10.0)
        center_nanhu = (255.0, 65.0, 10.0)
        for obj in scene.objects:
            if obj.type == "CAMERA":
                loc = (obj.location.x, obj.location.y, obj.location.z)
                if loc[2] > 45.0:
                    self.sight_rays.append((loc, center_main))
                    self.sight_rays.append((loc, center_nanhu))

    def is_ground_pole_safe(self, x, y, pole_height=10.0, min_clearance=5.8):
        """检查地面新增灯杆或远景树丛是否远离低空航线与站点视线。"""
        for px, py, pz in self.low_flight_points:
            if pz <= pole_height + 5.5:
                if math.hypot(x - px, y - py) < min_clearance:
                    return False
        for st in FLIGHT_STATIONS:
            pos, tgt = st[5], st[6]
            if min(pos[2], tgt[2]) <= pole_height + 4.5:
                if dist_point_to_segment_xy(x, y, pos[0], pos[1], tgt[0], tgt[1]) < min_clearance * 0.82:
                    return False
        return True

    def ensure_cloud_clear(self, cx, cy, cz, cloud_radius):
        """若云团靠近鸟瞰机位或全景机位视线锥，自动向侧面与高处微移让开。"""
        x, y, z = cx, cy, cz
        safe_r = cloud_radius + 38.0
        for _ in range(6):
            conflict = False
            for origin, target in self.sight_rays:
                d, t = dist_point_to_ray_3d((x, y, z), origin, target)
                if 0.02 < t < 0.98 and d < safe_r:
                    conflict = True
                    # 沿背离校区中心方向外推并略微抬升
                    ox = x - CONFIG["CAMPUS_CENTER"][0]
                    oy = y - CONFIG["CAMPUS_CENTER"][1]
                    ol = max(1.0, math.hypot(ox, oy))
                    x += (ox / ol) * (safe_r - d + 25.0)
                    y += (oy / ol) * (safe_r - d + 25.0)
                    z += 16.0
                    break
            if not conflict:
                break
        return x, y, z


# ==============================================================================
# 模块一: 世界天空着色器增量增强 + 多层次三维立体云团
# ==============================================================================
def enhance_world_sky_shader(scene, mapper):
    """
    在不重命名、不删除原有 World('Sky') 任何节点与既有 FCurves 的前提下，
    在原输出节点与 Background 之间串入:
      1) 双尺度程序化云层与风速缓慢漂移 (AG_World_Cloud*)
      2) 夕照西向地平线暖金晚霞光带 (AG_World_Sunset*)
      3) 蓝调夜景高仰角微星点阵 (AG_World_Star*)
    使建筑玻璃与南湖湖面反射随昼夜平滑演化。
    """
    world = scene.world
    if world is None:
        world = bpy.data.worlds.new("Sky")
        scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nodes = nt.nodes
    links = nt.links

    bg = nodes.get("Background")
    if bg is None:
        return

    # 寻找接入 Background.Color 的上游输出端口
    bg_color_in = bg.inputs.get("Color")
    if bg_color_in is None:
        return

    upstream_socket = None
    if bg_color_in.is_linked:
        old_link = bg_color_in.links[0]
        upstream_socket = old_link.from_socket
        if not upstream_socket.node.name.startswith(AG_WORLD_PREFIX):
            world["ag_orig_bg_node"] = upstream_socket.node.name
            world["ag_orig_bg_sock"] = upstream_socket.name
        links.remove(old_link)
    else:
        src_node = nodes.get("Mix (Legacy).001") or nodes.get("Mix (Legacy)") or nodes.get("Sky Texture")
        if src_node is not None and not src_node.name.startswith(AG_WORLD_PREFIX):
            upstream_socket = src_node.outputs.get("Color")
            world["ag_orig_bg_node"] = src_node.name
            world["ag_orig_bg_sock"] = "Color"

    def new_wnode(bl_idname, suffix, loc):
        nd = nodes.new(bl_idname)
        nd.name = AG_WORLD_PREFIX + suffix
        nd.label = suffix
        nd.location = loc
        nd[AG_TAG] = True
        return nd

    # 若在无 Sky Texture 的空白世界场景运行，自动补建物理大气天空基底并赋予三时段太阳高度动画
    if upstream_socket is None:
        sky_fallback = new_wnode("ShaderNodeTexSky", "FallbackSky", (-480, 40))
        if hasattr(sky_fallback, "sky_type"):
            try:
                sky_fallback.sky_type = "NISHITA"
            except Exception:
                pass
        if hasattr(sky_fallback, "sun_elevation"):
            mapper.key_float(sky_fallback, "sun_elevation", 0.65, 0.036, 0.012, id_owner=nt)
        if hasattr(sky_fallback, "sun_rotation"):
            mapper.key_float(sky_fallback, "sun_rotation", 2.22, 1.89, 1.50, id_owner=nt)
        if hasattr(sky_fallback, "dust_density"):
            mapper.key_float(sky_fallback, "dust_density", 1.43, 1.92, 1.10, id_owner=nt)
        _, nf_fac, nf_c1, nf_c2, nf_out = new_color_mix_node(
            nodes, AG_WORLD_PREFIX + "NightTint", (-220, 40), blend_type="MIX"
        )
        links.new(sky_fallback.outputs["Color"], nf_c1)
        nf_c2.default_value = (0.06, 0.11, 0.24, 1.0)
        mapper.key_socket_float(nf_fac, 0.0, 0.0, 0.88, nodetree=nt)
        upstream_socket = nf_out

    # 天空射线方向分解
    tex_coord = new_wnode("ShaderNodeTexCoord", "TexCoord", (-880, -340))
    sep_xyz = new_wnode("ShaderNodeSeparateXYZ", "SepDir", (-680, -340))
    links.new(tex_coord.outputs["Generated"], sep_xyz.inputs["Vector"])

    # 地平线仰角遮罩 (仅在 Z > 0.015 的上半球渐显云层，彻底消除地平线硬接缝)
    elev_ramp = new_wnode("ShaderNodeMapRange", "HorizonMask", (-470, -260))
    elev_ramp.clamp = True
    set_socket(elev_ramp, "From Min", 0.012)
    set_socket(elev_ramp, "From Max", 0.165)
    set_socket(elev_ramp, "To Min", 0.0)
    set_socket(elev_ramp, "To Max", 1.0)
    links.new(sep_xyz.outputs["Z"], elev_ramp.inputs["Value"])

    # 空气透视投射映射 (将球面方向压平为云盖平面坐标并加入随时间微风偏移)
    cloud_map = new_wnode("ShaderNodeMapping", "CloudDrift", (-680, -540))
    set_socket(cloud_map, "Scale", (2.2, 2.6, 0.55))
    links.new(tex_coord.outputs["Generated"], cloud_map.inputs["Vector"])

    # 动画云层随微风缓慢移动
    loc_sock = cloud_map.inputs.get("Location")
    if loc_sock is not None:
        if mapper.mode == "TOUR_22635":
            loc_sock.default_value = (0.0, 0.0, 0.0)
            loc_sock.keyframe_insert(data_path="default_value", frame=1)
            loc_sock.default_value = (0.82, 0.46, 0.06)
            loc_sock.keyframe_insert(data_path="default_value", frame=max(22635, mapper.f_end))
            polish_fcurves(nt, interpolation="LINEAR")
        elif mapper.mode == "STATIC_3":
            for idx, fr in enumerate((mapper.f_day, mapper.f_sunset, mapper.f_night)):
                loc_sock.default_value = (idx * 0.18, idx * 0.11, 0.0)
                loc_sock.keyframe_insert(data_path="default_value", frame=fr)
            polish_fcurves(nt, interpolation="LINEAR")

    noise_main = new_wnode("ShaderNodeTexNoise", "CumulusNoise", (-470, -520))
    set_socket(noise_main, "Scale", 3.4)
    set_socket(noise_main, "Detail", 6.5)
    set_socket(noise_main, "Roughness", 0.56)
    set_socket(noise_main, "Distortion", 0.22)
    links.new(cloud_map.outputs["Vector"], noise_main.inputs["Vector"])

    cloud_ramp = new_wnode("ShaderNodeValToRGB", "CloudShape", (-250, -520))
    cr_elems = cloud_ramp.color_ramp.elements
    cr_elems[0].position = 0.47
    cr_elems[0].color = (0.0, 0.0, 0.0, 1.0)
    cr_elems[1].position = 0.77
    cr_elems[1].color = (1.0, 1.0, 1.0, 1.0)
    links.new(noise_main.outputs["Fac"], cloud_ramp.inputs["Fac"])

    cloud_mask_mul = new_wnode("ShaderNodeMath", "CloudMaskMul", (-20, -400))
    cloud_mask_mul.operation = "MULTIPLY"
    links.new(cloud_ramp.outputs["Color"], cloud_mask_mul.inputs[0])
    links.new(elev_ramp.outputs["Result"], cloud_mask_mul.inputs[1])

    cloud_gain = new_wnode("ShaderNodeMath", "CloudStrength", (170, -400))
    cloud_gain.operation = "MULTIPLY"
    links.new(cloud_mask_mul.outputs["Value"], cloud_gain.inputs[0])
    mapper.key_socket_float(
        cloud_gain.inputs[1],
        CONFIG["WORLD_CLOUD_STRENGTH_DAY"],
        CONFIG["WORLD_CLOUD_STRENGTH_DAY"] * 1.18,
        CONFIG["WORLD_CLOUD_STRENGTH_DAY"] * 0.42,
        zone="GLOBAL",
        nodetree=nt,
    )

    # 云层混合节点 (兼容 Blender 4.5 ShaderNodeMix RGBA 与 ShaderNodeMixRGB)
    _, cm_fac, cm_c1, cm_c2, cm_out = new_color_mix_node(
        nodes, AG_WORLD_PREFIX + "CloudMix", (370, -240), blend_type="MIX"
    )
    links.new(cloud_gain.outputs["Value"], cm_fac)
    links.new(upstream_socket, cm_c1)
    mapper.key_socket_rgba(
        cm_c2,
        (2.35, 2.55, 2.82, 1.0),   # 晴日洁白受光云面
        (2.95, 1.48, 0.74, 1.0),   # 夕照金橙火烧云底
        (0.11, 0.16, 0.30, 1.0),   # 蓝调静谧暗蓝夜云
        zone="GLOBAL",
        nodetree=nt,
    )

    # 夕照地平线暖霞环带 (0 < Z < 0.28 时提供柔和琥珀金霞光，白天与深夜归零)
    sunset_band = new_wnode("ShaderNodeMapRange", "SunsetBand", (-250, -220))
    sunset_band.clamp = True
    set_socket(sunset_band, "From Min", 0.28)
    set_socket(sunset_band, "From Max", 0.005)
    set_socket(sunset_band, "To Min", 0.0)
    set_socket(sunset_band, "To Max", 1.0)
    links.new(sep_xyz.outputs["Z"], sunset_band.inputs["Value"])

    sunset_mul = new_wnode("ShaderNodeMath", "SunsetStrength", (170, -220))
    sunset_mul.operation = "MULTIPLY"
    links.new(sunset_band.outputs["Result"], sunset_mul.inputs[0])
    mapper.key_socket_float(
        sunset_mul.inputs[1],
        0.04,
        CONFIG["WORLD_SUNSET_GLOW"] * 0.42,
        0.10,
        zone="GLOBAL",
        nodetree=nt,
    )

    _, sa_fac, sa_c1, sa_c2, sa_out = new_color_mix_node(
        nodes, AG_WORLD_PREFIX + "HorizonGlow", (570, -220), blend_type="MIX"
    )
    links.new(sunset_mul.outputs["Value"], sa_fac)
    links.new(cm_out, sa_c1)
    mapper.key_socket_rgba(
        sa_c2,
        (0.76, 0.87, 1.00, 1.0),   # 白天地平线微淡天青雾色
        (2.85, 1.18, 0.44, 1.0),   # 夕照地平线暖琥珀金霞
        (0.08, 0.14, 0.30, 1.0),   # 夜间地平线幽蓝城市微霞
        zone="GLOBAL",
        nodetree=nt,
    )

    # 蓝调夜景高仰角微星闪烁 (仅 Z > 0.22 且仅在蓝调夜景段微显)
    star_vor = new_wnode("ShaderNodeTexVoronoi", "StarField", (-470, -720))
    set_socket(star_vor, "Scale", 145.0)
    set_socket(star_vor, "Randomness", 1.0)
    links.new(tex_coord.outputs["Generated"], star_vor.inputs["Vector"])

    star_ramp = new_wnode("ShaderNodeValToRGB", "StarPinpoint", (-250, -720))
    sr_el = star_ramp.color_ramp.elements
    sr_el[0].position = 0.0
    sr_el[0].color = (1.0, 1.0, 1.0, 1.0)
    sr_el[1].position = 0.055
    sr_el[1].color = (0.0, 0.0, 0.0, 1.0)
    dist_out = star_vor.outputs.get("Distance") or star_vor.outputs[0]
    links.new(dist_out, star_ramp.inputs["Fac"])

    star_zenith = new_wnode("ShaderNodeMapRange", "StarZenithMask", (-250, -880))
    star_zenith.clamp = True
    set_socket(star_zenith, "From Min", 0.18)
    set_socket(star_zenith, "From Max", 0.55)
    links.new(sep_xyz.outputs["Z"], star_zenith.inputs["Value"])

    star_mask = new_wnode("ShaderNodeMath", "StarMask", (-20, -760))
    star_mask.operation = "MULTIPLY"
    links.new(star_ramp.outputs["Color"], star_mask.inputs[0])
    links.new(star_zenith.outputs["Result"], star_mask.inputs[1])

    star_gain = new_wnode("ShaderNodeMath", "StarGain", (170, -760))
    star_gain.operation = "MULTIPLY"
    links.new(star_mask.outputs["Value"], star_gain.inputs[0])
    mapper.key_socket_float(
        star_gain.inputs[1],
        0.0,
        0.0,
        CONFIG["WORLD_NIGHT_STAR_STRENGTH"],
        zone="GLOBAL",
        nodetree=nt,
    )

    _, st_fac, st_c1, st_c2, st_out = new_color_mix_node(
        nodes, AG_WORLD_PREFIX + "StarAdd", (760, -220), blend_type="ADD"
    )
    links.new(star_gain.outputs["Value"], st_fac)
    links.new(sa_out, st_c1)
    st_c2.default_value = (0.82, 0.90, 1.00, 1.0)

    links.new(st_out, bg_color_in)


def make_cloud_material(name, mapper, is_cirrus=False):
    """创建兼顾 Cycles/EEVEE 柔和边缘与实体模式(Solid)昼夜变色的云团材质。"""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat[AG_TAG] = True
    configure_transparent_material(mat, blended=not is_cirrus)

    nt = mat.node_tree
    nodes = nt.nodes
    links = nt.links
    nodes.clear()

    out = nodes.new("ShaderNodeOutputMaterial")
    out.location = (620, 0)

    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (280, 40)
    set_socket(bsdf, "Roughness", 0.92)
    set_socket(bsdf, "Specular IOR Level", 0.08)
    set_socket(bsdf, ("Subsurface Weight", "Subsurface"), 0.35)

    # 利用几何法线 Z 分量塑造『云顶洁白受光、云底天青/晚霞暖影』的立体体积感
    geom = nodes.new("ShaderNodeNewGeometry")
    geom.location = (-460, 120)
    sep = nodes.new("ShaderNodeSeparateXYZ")
    sep.location = (-280, 120)
    links.new(geom.outputs["Normal"], sep.inputs["Vector"])

    remap = nodes.new("ShaderNodeMapRange")
    remap.location = (-100, 120)
    remap.clamp = True
    set_socket(remap, "From Min", -0.65)
    set_socket(remap, "From Max", 0.75)
    links.new(sep.outputs["Z"], remap.inputs["Value"])

    _, cmx_fac, cmx_c1, cmx_c2, cmx_out = new_color_mix_node(
        nodes, "AG_CloudColorMix", (85, 140), blend_type="MIX"
    )
    links.new(remap.outputs["Result"], cmx_fac)

    # 云底阴影色 (c1) 与云顶亮面色 (c2) 随昼夜平滑变化
    if not is_cirrus:
        c_bot_day, c_bot_sun, c_bot_ngt = (0.55, 0.68, 0.84, 1.0), (0.92, 0.42, 0.22, 1.0), (0.04, 0.06, 0.12, 1.0)
        c_top_day, c_top_sun, c_top_ngt = (0.97, 0.98, 1.00, 1.0), (0.98, 0.68, 0.40, 1.0), (0.08, 0.12, 0.22, 1.0)
        em_day, em_sun, em_ngt = 0.42, 0.58, 0.045
        al_day, al_sun, al_ngt = 0.88, 0.86, 0.62
        vp_day, vp_sun, vp_ngt = (0.93, 0.96, 1.00, 0.90), (0.96, 0.58, 0.34, 0.88), (0.09, 0.13, 0.23, 0.68)
    else:
        c_bot_day, c_bot_sun, c_bot_ngt = (0.72, 0.82, 0.95, 1.0), (0.96, 0.52, 0.30, 1.0), (0.05, 0.08, 0.16, 1.0)
        c_top_day, c_top_sun, c_top_ngt = (0.99, 0.99, 1.00, 1.0), (1.00, 0.76, 0.50, 1.0), (0.10, 0.15, 0.26, 1.0)
        em_day, em_sun, em_ngt = 0.48, 0.65, 0.04
        al_day, al_sun, al_ngt = 0.52, 0.56, 0.34
        vp_day, vp_sun, vp_ngt = (0.95, 0.97, 1.00, 0.55), (0.98, 0.66, 0.42, 0.58), (0.10, 0.14, 0.25, 0.36)

    mapper.key_socket_rgba(cmx_c1, c_bot_day, c_bot_sun, c_bot_ngt, nodetree=nt)
    mapper.key_socket_rgba(cmx_c2, c_top_day, c_top_sun, c_top_ngt, nodetree=nt)
    links.new(cmx_out, get_socket(bsdf, "Base Color"))
    em_col_sock = get_socket(bsdf, ("Emission Color", "Emission"))
    if em_col_sock is not None:
        links.new(cmx_out, em_col_sock)

    mapper.key_socket_float(get_socket(bsdf, "Emission Strength"), em_day, em_sun, em_ngt, nodetree=nt)

    # 边缘菲涅尔柔化透明度，使立体云团轮廓蓬松自然无生硬几何边
    layer_wt = nodes.new("ShaderNodeLayerWeight")
    layer_wt.location = (-280, -140)
    set_socket(layer_wt, "Blend", 0.38)
    edge_inv = nodes.new("ShaderNodeMapRange")
    edge_inv.location = (-90, -140)
    edge_inv.clamp = True
    set_socket(edge_inv, "From Min", 0.18)
    set_socket(edge_inv, "From Max", 0.92)
    set_socket(edge_inv, "To Min", 1.0)
    set_socket(edge_inv, "To Max", 0.06)
    links.new(layer_wt.outputs["Facing"], edge_inv.inputs["Value"])

    alpha_mul = nodes.new("ShaderNodeMath")
    alpha_mul.location = (95, -140)
    alpha_mul.operation = "MULTIPLY"
    links.new(edge_inv.outputs["Result"], alpha_mul.inputs[0])
    mapper.key_socket_float(alpha_mul.inputs[1], al_day, al_sun, al_ngt, nodetree=nt)
    links.new(alpha_mul.outputs["Value"], get_socket(bsdf, "Alpha"))

    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    # 实体模式(Solid)视口颜色同步昼夜动画
    mapper.key_rgba(mat, "diffuse_color", vp_day, vp_sun, vp_ngt, id_owner=mat)
    return mat


def generate_uv_ellipsoid_data(center, radii, u_seg=14, v_seg=9, seed=0.0, flat_bottom=True):
    """生成带有机分形起伏与平底积云特征的单个云朵团块顶点和三角/四边面。"""
    cx, cy, cz = center
    rx, ry, rz = radii
    verts = []
    faces = []

    # 底部极点
    b_z = -rz * (0.42 if flat_bottom else 0.92)
    verts.append((cx, cy, cz + b_z))

    for vi in range(1, v_seg):
        phi = -0.5 * math.pi + math.pi * (vi / v_seg)
        c_phi = math.cos(phi)
        s_phi = math.sin(phi)
        for ui in range(u_seg):
            theta = 2.0 * math.pi * (ui / u_seg)
            nx = c_phi * math.cos(theta)
            ny = c_phi * math.sin(theta)
            nz = s_phi
            # 有机隆起扰动
            disp = 1.0 + 0.19 * fbm_2d(nx * 2.1 + ny * 0.7, nz * 2.2 - nx * 0.6, seed=seed)
            z_local = nz * rz * disp
            if flat_bottom and z_local < 0.0:
                z_local *= 0.44
            verts.append((cx + nx * rx * disp, cy + ny * ry * disp, cz + z_local))

    # 顶部极点
    t_disp = 1.0 + 0.14 * math.sin(seed * 3.7)
    verts.append((cx, cy, cz + rz * t_disp))
    top_idx = len(verts) - 1

    # 底部扇面
    for ui in range(u_seg):
        u_next = (ui + 1) % u_seg
        faces.append((0, 1 + u_next, 1 + ui))

    # 中间环带四边面
    for vi in range(v_seg - 2):
        row0 = 1 + vi * u_seg
        row1 = 1 + (vi + 1) * u_seg
        for ui in range(u_seg):
            u_next = (ui + 1) % u_seg
            faces.append((row0 + ui, row0 + u_next, row1 + u_next, row1 + ui))

    # 顶部扇面
    last_row = 1 + (v_seg - 2) * u_seg
    for ui in range(u_seg):
        u_next = (ui + 1) % u_seg
        faces.append((last_row + ui, last_row + u_next, top_idx))

    return verts, faces


def build_clouds(scene, col_sky, mapper, guard, rng):
    """构建环场立体中低空积云组与高空卷层云带。"""
    enhance_world_sky_shader(scene, mapper)

    mat_cumulus = make_cloud_material("AG · 云层材质 · 立体积云", mapper, is_cirrus=False)
    mat_cirrus = make_cloud_material("AG · 云层材质 · 高空卷云", mapper, is_cirrus=True)

    cx0, cy0, _ = CONFIG["CAMPUS_CENTER"]
    r_min, r_max = CONFIG["CLOUD_RING_RADIUS"]
    z_min, z_max = CONFIG["CLOUD_CUMULUS_Z"]
    n_cumulus = int(CONFIG["CLOUD_CUMULUS_COUNT"])

    drift_parent = bpy.data.objects.new("AG · 云层微风漂移控制器", None)
    drift_parent.empty_display_type = "PLAIN_AXES"
    drift_parent.empty_display_size = 12.0
    drift_parent[AG_TAG] = True
    col_sky.objects.link(drift_parent)

    dx, dy, dz = CONFIG["CLOUD_DRIFT_VECTOR"]
    if mapper.mode == "TOUR_22635":
        drift_parent.location = (0.0, 0.0, 0.0)
        drift_parent.keyframe_insert(data_path="location", frame=1)
        drift_parent.location = (dx, dy, dz)
        drift_parent.keyframe_insert(data_path="location", frame=max(22635, mapper.f_end))
        polish_fcurves(drift_parent, interpolation="LINEAR")
    elif mapper.mode == "STATIC_3":
        for idx, fr in enumerate((mapper.f_day, mapper.f_sunset, mapper.f_night)):
            drift_parent.location = (dx * 0.14 * idx, dy * 0.14 * idx, 0.0)
            drift_parent.keyframe_insert(data_path="location", frame=fr)
        polish_fcurves(drift_parent, interpolation="LINEAR")

    # 1. 中低空蓬松积云簇
    for i in range(n_cumulus):
        base_angle = (2.0 * math.pi * i / n_cumulus) + rng.uniform(-0.11, 0.11)
        dist = rng.uniform(r_min, r_max)
        px = cx0 + dist * math.cos(base_angle)
        py = cy0 + dist * math.sin(base_angle)
        pz = rng.uniform(z_min, z_max)

        main_w = rng.uniform(68.0, 125.0)
        main_d = main_w * rng.uniform(0.55, 0.78)
        main_h = main_w * rng.uniform(0.34, 0.48)
        px, py, pz = guard.ensure_cloud_clear(px, py, pz, main_w * 1.35)

        all_verts = []
        all_faces = []
        puffs = rng.randint(5, 8)
        for p_idx in range(puffs):
            if p_idx == 0:
                off = (0.0, 0.0, 0.0)
                rad = (main_w, main_d, main_h)
            else:
                ang = (2.0 * math.pi * p_idx / (puffs - 1)) + rng.uniform(-0.35, 0.35)
                r_off = main_w * rng.uniform(0.38, 0.78)
                off = (
                    r_off * math.cos(ang),
                    r_off * 0.65 * math.sin(ang),
                    main_h * rng.uniform(-0.22, 0.32),
                )
                scale_f = rng.uniform(0.45, 0.78)
                rad = (main_w * scale_f, main_d * scale_f, main_h * scale_f * rng.uniform(0.82, 1.18))

            v_sub, f_sub = generate_uv_ellipsoid_data(
                off, rad, u_seg=14, v_seg=9, seed=i * 7.3 + p_idx * 2.1, flat_bottom=True
            )
            base_v = len(all_verts)
            all_verts.extend(v_sub)
            for f in f_sub:
                all_faces.append(tuple(base_v + idx for idx in f))

        me_name = f"AG · 积云网格 {i + 1:02d}"
        me = bpy.data.meshes.new(me_name)
        me[AG_TAG] = True
        me.from_pydata(all_verts, [], all_faces)
        me.update()
        apply_smooth_shading(me)
        me.materials.append(mat_cumulus)

        obj = bpy.data.objects.new(f"AG · 立体积云 {i + 1:02d}", me)
        obj[AG_TAG] = True
        obj.parent = drift_parent
        obj.location = (px, py, pz)
        obj.rotation_euler = (0.0, 0.0, base_angle + 0.5 * math.pi + rng.uniform(-0.25, 0.25))
        # 不向校园建筑投射杂乱云斑阴影，保持门头窗台日照落影方向一致清晰
        set_ray_visibility(obj, shadow=False)
        col_sky.objects.link(obj)

    # 2. 高空纤薄卷层云丝带
    cz_min, cz_max = CONFIG["CLOUD_CIRRUS_Z"]
    n_cirrus = int(CONFIG["CLOUD_CIRRUS_COUNT"])
    for j in range(n_cirrus):
        ang = (2.0 * math.pi * j / max(1, n_cirrus)) + 0.24 + rng.uniform(-0.18, 0.18)
        dist = rng.uniform(r_min + 110.0, r_max + 150.0)
        px = cx0 + dist * math.cos(ang)
        py = cy0 + dist * math.sin(ang)
        pz = rng.uniform(cz_min, cz_max)
        w = rng.uniform(150.0, 240.0)
        px, py, pz = guard.ensure_cloud_clear(px, py, pz, w)

        all_verts = []
        all_faces = []
        for s_idx in range(3):
            off = ((s_idx - 1) * w * 0.42, rng.uniform(-18.0, 18.0), s_idx * 4.5)
            rad = (w * rng.uniform(0.65, 0.95), w * rng.uniform(0.18, 0.28), rng.uniform(9.0, 16.0))
            v_sub, f_sub = generate_uv_ellipsoid_data(
                off, rad, u_seg=12, v_seg=7, seed=100.0 + j * 5.1 + s_idx, flat_bottom=False
            )
            base_v = len(all_verts)
            all_verts.extend(v_sub)
            for f in f_sub:
                all_faces.append(tuple(base_v + idx for idx in f))

        me = bpy.data.meshes.new(f"AG · 高空卷云网格 {j + 1:02d}")
        me[AG_TAG] = True
        me.from_pydata(all_verts, [], all_faces)
        me.update()
        apply_smooth_shading(me)
        me.materials.append(mat_cirrus)

        obj = bpy.data.objects.new(f"AG · 高空卷云 {j + 1:02d}", me)
        obj[AG_TAG] = True
        obj.parent = drift_parent
        obj.location = (px, py, pz)
        obj.rotation_euler = (0.04, -0.03, ang + 0.5 * math.pi)
        set_ray_visibility(obj, shadow=False)
        col_sky.objects.link(obj)


# ==============================================================================
# 模块二: 远景细节补齐 —— 无缝大地裙边、三层黄土塬脊、外围防护林带、薄雾环与远城微光
# ==============================================================================
def make_aerial_ridge_material(name, mapper, c_day, c_sunset, c_night, em_day, em_sunset, em_night):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat[AG_TAG] = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    set_socket(bsdf, "Roughness", 0.94)
    set_socket(bsdf, "Specular IOR Level", 0.06)

    mapper.key_socket_rgba(
        get_socket(bsdf, "Base Color"),
        (*c_day, 1.0),
        (*c_sunset, 1.0),
        (*c_night, 1.0),
        nodetree=nt,
    )
    mapper.key_socket_rgba(
        get_socket(bsdf, ("Emission Color", "Emission")),
        (*c_day, 1.0),
        (*c_sunset, 1.0),
        (*c_night, 1.0),
        nodetree=nt,
    )
    mapper.key_socket_float(
        get_socket(bsdf, "Emission Strength"),
        em_day,
        em_sunset,
        em_night,
        nodetree=nt,
    )
    mapper.key_rgba(
        mat,
        "diffuse_color",
        (*c_day, 1.0),
        (*c_sunset, 1.0),
        (*c_night, 1.0),
        id_owner=mat,
    )
    return mat


def campus_clearance_z(x, y):
    """
    确保远景衔接地形在庆职主校区与南湖基地内部及下沉湖盆处下潜至安全标高以下，
    彻底杜绝地面闪烁(Z-fighting)或穿入南湖水面(Z=-5.2m..0.0m)。
    """
    # 主校区核心范围 X[-135..128], Y[-175..325]
    in_main = (-145.0 <= x <= 132.0) and (-185.0 <= y <= 332.0)
    # 南湖基地及湖盆范围 X[122..355], Y[-108..182]
    in_nanhu = (120.0 <= x <= 360.0) and (-112.0 <= y <= 188.0)
    if in_nanhu:
        return -6.4
    if in_main:
        return -2.6
    # 计算距两区包络边界的过渡缓冲距离
    dx_m = max(-145.0 - x, 0.0, x - 360.0)
    dy_m = max(-185.0 - y, 0.0, y - 332.0)
    d_edge = math.hypot(dx_m, dy_m)
    return lerp(-3.2, -0.65, smoothstep(0.0, 120.0, d_edge))


def build_distant_horizon(scene, col_horizon, mapper, guard, rng):
    if not CONFIG["ENABLE_HORIZON_TERRAIN"]:
        return

    cx0, cy0, _ = CONFIG["CAMPUS_CENTER"]
    h_scale = float(CONFIG["RIDGE_HEIGHT_SCALE"])

    # 1. 360° 无缝远景大地衔接裙边 (消除两区外侧环绕断边)
    mat_skirt = make_aerial_ridge_material(
        "AG · 远景材质 · 塬面原野",
        mapper,
        c_day=(0.18, 0.24, 0.14),
        c_sunset=(0.24, 0.16, 0.10),
        c_night=(0.022, 0.032, 0.052),
        em_day=0.05,
        em_sunset=0.08,
        em_night=0.015,
    )
    radii_skirt = (240.0, 340.0, 480.0, 680.0, 960.0, 1340.0)
    ang_steps = 84
    sk_verts = []
    sk_faces = []
    for ri, rad in enumerate(radii_skirt):
        for ai in range(ang_steps):
            th = 2.0 * math.pi * ai / ang_steps
            x = cx0 + rad * math.cos(th)
            y = cy0 + rad * math.sin(th)
            base_z = campus_clearance_z(x, y)
            if rad >= 480.0:
                undul = (3.5 + (rad - 480.0) * 0.016) * (0.5 + 0.5 * fbm_2d(x * 0.004, y * 0.004, seed=1.9))
                z = max(base_z, -1.0 + undul * smoothstep(340.0, 620.0, rad))
            else:
                z = base_z
            sk_verts.append((x, y, z))

    for ri in range(len(radii_skirt) - 1):
        r0 = ri * ang_steps
        r1 = (ri + 1) * ang_steps
        for ai in range(ang_steps):
            an = (ai + 1) % ang_steps
            sk_faces.append((r0 + ai, r0 + an, r1 + an, r1 + ai))

    me_sk = bpy.data.meshes.new("AG · 远景大地衔接环网格")
    me_sk[AG_TAG] = True
    me_sk.from_pydata(sk_verts, [], sk_faces)
    me_sk.update()
    apply_smooth_shading(me_sk)
    me_sk.materials.append(mat_skirt)
    ob_sk = bpy.data.objects.new("AG · 远景大地衔接裙边", me_sk)
    ob_sk[AG_TAG] = True
    set_ray_visibility(ob_sk, shadow=False)
    col_horizon.objects.link(ob_sk)

    # 2. 三层空气透视黄土塬脊与沟壑环带 (庆阳董志塬平顶台塬+侵蚀沟壑特征)
    ridge_specs = (
        ("近层塬坡", 560.0, 720.0, 26.0 * h_scale, (0.20, 0.27, 0.22), (0.34, 0.21, 0.15), (0.028, 0.044, 0.075), 0.09, 0.16, 0.025, 3.1),
        ("中层山梁", 810.0, 1020.0, 58.0 * h_scale, (0.29, 0.39, 0.46), (0.48, 0.27, 0.22), (0.036, 0.056, 0.102), 0.15, 0.24, 0.038, 7.7),
        ("远层天际岭", 1080.0, 1340.0, 106.0 * h_scale, (0.44, 0.56, 0.69), (0.64, 0.36, 0.29), (0.048, 0.074, 0.138), 0.24, 0.34, 0.055, 13.4),
    )
    seg_n = 108
    for label, r_in, r_out, peak_h, cd, cs, cn, ed, es, en, sd in ridge_specs:
        mat_r = make_aerial_ridge_material(
            f"AG · 远山空气透视 · {label}", mapper, cd, cs, cn, ed, es, en
        )
        rv = []
        rf = []
        r_mid = 0.5 * (r_in + r_out)
        rings = (
            (r_in, 0.0),
            (lerp(r_in, r_mid, 0.55), 0.68),
            (r_mid, 1.0),
            (lerp(r_mid, r_out, 0.45), 0.92),  # 平顶台塬宽脊特征
            (r_out, 0.0),
        )
        for rad_base, h_weight in rings:
            for ai in range(seg_n):
                th = 2.0 * math.pi * ai / seg_n
                cs_t, sn_t = math.cos(th), math.sin(th)
                n_val = fbm_2d(cs_t * 2.8, sn_t * 2.8, seed=sd)
                gully = abs(fbm_2d(cs_t * 7.2, sn_t * 7.2, seed=sd + 4.2))
                # 平顶塬面截断 + 沟壑下切
                plateau = clamp(0.62 + 0.52 * n_val, 0.25, 1.05) - 0.26 * gully
                rad = rad_base + 24.0 * n_val
                x = cx0 + rad * cs_t
                y = cy0 + rad * sn_t
                z = -3.0 + max(0.0, peak_h * h_weight * plateau)
                rv.append((x, y, z))

        for ri in range(len(rings) - 1):
            row0 = ri * seg_n
            row1 = (ri + 1) * seg_n
            for ai in range(seg_n):
                an = (ai + 1) % seg_n
                rf.append((row0 + ai, row0 + an, row1 + an, row1 + ai))

        me_r = bpy.data.meshes.new(f"AG · {label}网格")
        me_r[AG_TAG] = True
        me_r.from_pydata(rv, [], rf)
        me_r.update()
        apply_smooth_shading(me_r)
        me_r.materials.append(mat_r)

        ob_r = bpy.data.objects.new(f"AG · 远景塬脊 · {label}", me_r)
        ob_r[AG_TAG] = True
        set_ray_visibility(ob_r, shadow=False)
        col_horizon.objects.link(ob_r)

    # 3. 外围防护林带与两区过渡绿廊剪影 (单网格合并，极低开销遮挡场地边界硬线)
    mat_trees = make_aerial_ridge_material(
        "AG · 远景材质 · 防护林冠",
        mapper,
        c_day=(0.11, 0.19, 0.11),
        c_sunset=(0.17, 0.12, 0.08),
        c_night=(0.016, 0.026, 0.042),
        em_day=0.03,
        em_sunset=0.05,
        em_night=0.01,
    )
    tv = []
    tf = []
    n_groups = int(CONFIG["DISTANT_TREE_GROUPS"])
    for gi in range(n_groups):
        ang = 2.0 * math.pi * gi / max(1, n_groups) + rng.uniform(-0.05, 0.05)
        dist = rng.uniform(330.0, 520.0)
        gx = cx0 + dist * math.cos(ang)
        gy = cy0 + dist * math.sin(ang)
        if campus_clearance_z(gx, gy) < -1.8:
            continue
        if not guard.is_ground_pole_safe(gx, gy, pole_height=14.0, min_clearance=18.0):
            continue

        trees_in_cluster = rng.randint(4, 7)
        for ti in range(trees_in_cluster):
            tx = gx + rng.uniform(-22.0, 22.0)
            ty = gy + rng.uniform(-22.0, 22.0)
            if campus_clearance_z(tx, ty) < -1.8:
                continue
            th_h = rng.uniform(7.5, 13.5)
            cr_r = th_h * rng.uniform(0.30, 0.44)
            # 六棱圆锥防护杨/松树冠
            base_idx = len(tv)
            tv.append((tx, ty, th_h))  # 树顶
            sides = 6
            for si in range(sides):
                sa = 2.0 * math.pi * si / sides
                tv.append((tx + cr_r * math.cos(sa), ty + cr_r * math.sin(sa), th_h * 0.46))
            for si in range(sides):
                sa = 2.0 * math.pi * si / sides + 0.26
                tv.append((tx + cr_r * 1.18 * math.cos(sa), ty + cr_r * 1.18 * math.sin(sa), 0.2))
            for si in range(sides):
                sn = (si + 1) % sides
                tf.append((base_idx, base_idx + 1 + si, base_idx + 1 + sn))
                tf.append((base_idx + 1 + si, base_idx + 1 + sides + si, base_idx + 1 + sides + sn, base_idx + 1 + sn))

    # 补充主校区与南湖基地之间南北远侧的生态衔接林带 (避开湖岸航线)
    corridor_Anchors = ((126.0, -145.0), (138.0, -172.0), (118.0, 215.0), (142.0, 245.0))
    for ax, ay in corridor_Anchors:
        for ti in range(6):
            tx = ax + rng.uniform(-16.0, 16.0)
            ty = ay + rng.uniform(-16.0, 16.0)
            if not guard.is_ground_pole_safe(tx, ty, pole_height=11.0, min_clearance=14.0):
                continue
            th_h = rng.uniform(6.5, 10.5)
            cr_r = th_h * 0.36
            base_idx = len(tv)
            tv.append((tx, ty, th_h))
            for si in range(6):
                sa = 2.0 * math.pi * si / 6
                tv.append((tx + cr_r * math.cos(sa), ty + cr_r * math.sin(sa), 0.4))
            for si in range(6):
                sn = (si + 1) % 6
                tf.append((base_idx, base_idx + 1 + si, base_idx + 1 + sn))

    if tv:
        me_tr = bpy.data.meshes.new("AG · 远景防护林带网格")
        me_tr[AG_TAG] = True
        me_tr.from_pydata(tv, [], tf)
        me_tr.update()
        apply_smooth_shading(me_tr)
        me_tr.materials.append(mat_trees)
        ob_tr = bpy.data.objects.new("AG · 远景防护林带", me_tr)
        ob_tr[AG_TAG] = True
        col_horizon.objects.link(ob_tr)

    # 4. 360° 环场地平线空气透视薄雾环 (上下双向渐隐透明，消除远山与天幕接缝)
    mat_haze = bpy.data.materials.new("AG · 远景材质 · 地平线空气薄雾")
    mat_haze.use_nodes = True
    mat_haze[AG_TAG] = True
    configure_transparent_material(mat_haze, blended=True)
    h_nt = mat_haze.node_tree
    h_nodes = h_nt.nodes
    h_links = h_nt.links
    h_nodes.clear()

    h_out = h_nodes.new("ShaderNodeOutputMaterial")
    h_out.location = (520, 0)
    h_bsdf = h_nodes.new("ShaderNodeBsdfPrincipled")
    h_bsdf.location = (220, 0)
    set_socket(h_bsdf, "Roughness", 1.0)
    set_socket(h_bsdf, "Specular IOR Level", 0.0)

    h_tc = h_nodes.new("ShaderNodeTexCoord")
    h_tc.location = (-460, -80)
    h_sep = h_nodes.new("ShaderNodeSeparateXYZ")
    h_sep.location = (-280, -80)
    h_links.new(h_tc.outputs["Generated"], h_sep.inputs["Vector"])

    # 垂直钟形柔化曲线: 底部和顶部均透明，中部地平线交界处柔和过渡
    h_ramp = h_nodes.new("ShaderNodeValToRGB")
    h_ramp.location = (-80, -80)
    el = h_ramp.color_ramp.elements
    el[0].position = 0.0
    el[0].color = (0.0, 0.0, 0.0, 1.0)
    mid_el = h_ramp.color_ramp.elements.new(0.28)
    mid_el.color = (1.0, 1.0, 1.0, 1.0)
    el[1].position = 1.0
    el[1].color = (0.0, 0.0, 0.0, 1.0)
    h_links.new(h_sep.outputs["Z"], h_ramp.inputs["Fac"])

    h_mul = h_nodes.new("ShaderNodeMath")
    h_mul.location = (80, -100)
    h_mul.operation = "MULTIPLY"
    h_links.new(h_ramp.outputs["Color"], h_mul.inputs[0])
    ha_d, ha_s, ha_n = CONFIG["HAZE_ALPHA"]
    mapper.key_socket_float(h_mul.inputs[1], ha_d, ha_s, ha_n, nodetree=h_nt)
    h_links.new(h_mul.outputs["Value"], get_socket(h_bsdf, "Alpha"))

    hc_d = (0.66, 0.79, 0.94, 1.0)
    hc_s = (0.94, 0.54, 0.30, 1.0)
    hc_n = (0.07, 0.11, 0.21, 1.0)
    mapper.key_socket_rgba(get_socket(h_bsdf, "Base Color"), hc_d, hc_s, hc_n, nodetree=h_nt)
    mapper.key_socket_rgba(get_socket(h_bsdf, ("Emission Color", "Emission")), hc_d, hc_s, hc_n, nodetree=h_nt)
    mapper.key_socket_float(get_socket(h_bsdf, "Emission Strength"), 0.55, 0.75, 0.18, nodetree=h_nt)
    h_links.new(h_bsdf.outputs["BSDF"], h_out.inputs["Surface"])
    mapper.key_rgba(mat_haze, "diffuse_color", (0.70, 0.82, 0.95, 0.08), (0.94, 0.55, 0.32, 0.12), (0.08, 0.12, 0.22, 0.08), id_owner=mat_haze)

    hz_v = []
    hz_f = []
    hz_seg = 72
    r_haze = 1245.0
    for z_h in (-6.0, 42.0, 148.0):
        for ai in range(hz_seg):
            th = 2.0 * math.pi * ai / hz_seg
            hz_v.append((cx0 + r_haze * math.cos(th), cy0 + r_haze * math.sin(th), z_h))
    for ri in range(2):
        r0 = ri * hz_seg
        r1 = (ri + 1) * hz_seg
        for ai in range(hz_seg):
            an = (ai + 1) % hz_seg
            hz_f.append((r0 + ai, r0 + an, r1 + an, r1 + ai))

    me_hz = bpy.data.meshes.new("AG · 空气透视薄雾环网格")
    me_hz[AG_TAG] = True
    me_hz.from_pydata(hz_v, [], hz_f)
    me_hz.update()
    apply_smooth_shading(me_hz)
    me_hz.materials.append(mat_haze)
    ob_hz = bpy.data.objects.new("AG · 空气透视薄雾环", me_hz)
    ob_hz[AG_TAG] = True
    set_ray_visibility(ob_hz, glossy=False, shadow=False)
    col_horizon.objects.link(ob_hz)

    # 5. 远方庆阳城区夜景天际微光点阵 (仅夕照与蓝调夜景点亮，丰富高空全景天际层次)
    mat_city_warm = make_aerial_ridge_material(
        "AG · 远景材质 · 远城暖金灯火",
        mapper,
        c_day=(0.25, 0.25, 0.25),
        c_sunset=(1.00, 0.68, 0.34),
        c_night=(1.00, 0.72, 0.38),
        em_day=0.0,
        em_sunset=CONFIG["CITY_LIGHT_EMISSION"] * 0.35,
        em_night=CONFIG["CITY_LIGHT_EMISSION"],
    )
    cv = []
    cf = []
    n_city = int(CONFIG["CITY_LIGHT_CLUSTERS"])
    for ci in range(n_city):
        ang = 2.0 * math.pi * ci / max(1, n_city) + rng.uniform(-0.06, 0.06)
        base_r = rng.uniform(730.0, 1080.0)
        bx = cx0 + base_r * math.cos(ang)
        by = cy0 + base_r * math.sin(ang)
        tx_dir = -math.sin(ang)
        ty_dir = math.cos(ang)
        dots = rng.randint(5, 10)
        for di in range(dots):
            s_along = (di - 0.5 * dots) * rng.uniform(10.0, 22.0)
            lx = bx + tx_dir * s_along + rng.uniform(-12.0, 12.0)
            ly = by + ty_dir * s_along + rng.uniform(-12.0, 12.0)
            lz = rng.uniform(16.0, 34.0)
            hw = rng.uniform(1.8, 3.8)
            hh = rng.uniform(1.1, 2.4)
            b_idx = len(cv)
            cv.extend([
                (lx - tx_dir * hw, ly - ty_dir * hw, lz),
                (lx + tx_dir * hw, ly + ty_dir * hw, lz),
                (lx + tx_dir * hw, ly + ty_dir * hw, lz + hh),
                (lx - tx_dir * hw, ly - ty_dir * hw, lz + hh),
            ])
            cf.append((b_idx, b_idx + 1, b_idx + 2, b_idx + 3))

    if cv:
        me_ct = bpy.data.meshes.new("AG · 远城天际灯火网格")
        me_ct[AG_TAG] = True
        me_ct.from_pydata(cv, [], cf)
        me_ct.update()
        me_ct.materials.append(mat_city_warm)
        ob_ct = bpy.data.objects.new("AG · 远城天际灯火", me_ct)
        ob_ct[AG_TAG] = True
        set_ray_visibility(ob_ct, shadow=False)
        mapper.key_night_only_visibility(ob_ct, turn_on_at_sunset=True)
        col_horizon.objects.link(ob_ct)


# ==============================================================================
# 模块三: 夜间教室照明、室内灯管/窗帘/桌椅剪影/窗框层次及走廊连续光影
# ==============================================================================
def make_window_overlay_material(
    name, mapper, base_rgb, em_rgb, em_sunset, em_night, alpha_sunset, alpha_night, zone="ZONE_TEACH", roughness=0.45
):
    """
    创建白天完全透明(不改变原有玻璃反射和日照落影)、黄昏至夜间按分区渐显的教室细节材质。
    """
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat[AG_TAG] = True
    configure_transparent_material(mat, blended=True)

    nt = mat.node_tree
    nodes = nt.nodes
    links = nt.links
    nodes.clear()

    out = nodes.new("ShaderNodeOutputMaterial")
    out.location = (520, 0)

    transp = nodes.new("ShaderNodeBsdfTransparent")
    transp.location = (80, 110)

    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (60, -70)
    set_socket(bsdf, "Base Color", (*base_rgb, 1.0))
    set_socket(bsdf, "Roughness", roughness)
    set_socket(bsdf, "Specular IOR Level", 0.35)
    set_socket(bsdf, ("Emission Color", "Emission"), (*em_rgb, 1.0))
    mapper.key_socket_float(
        get_socket(bsdf, "Emission Strength"),
        0.0,
        em_sunset,
        em_night,
        zone=zone,
        nodetree=nt,
    )

    mix_sh = nodes.new("ShaderNodeMixShader")
    mix_sh.location = (320, 20)
    links.new(transp.outputs["BSDF"], mix_sh.inputs[1])
    links.new(bsdf.outputs["BSDF"], mix_sh.inputs[2])
    mapper.key_socket_float(
        mix_sh.inputs[0],
        0.0,
        alpha_sunset,
        alpha_night,
        zone=zone,
        nodetree=nt,
    )
    links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])

    # 实体模式视口颜色与透明度同步
    vp_rgb = em_rgb if em_night > 0.15 else base_rgb
    mapper.key_rgba(
        mat,
        "diffuse_color",
        (vp_rgb[0], vp_rgb[1], vp_rgb[2], 0.0),
        (vp_rgb[0], vp_rgb[1], vp_rgb[2], clamp(alpha_sunset * 0.85, 0.0, 1.0)),
        (vp_rgb[0], vp_rgb[1], vp_rgb[2], clamp(alpha_night, 0.0, 1.0)),
        zone=zone,
        id_owner=mat,
    )
    return mat


def classify_campus_zone(x, y):
    """根据世界坐标将窗格划归至南湖实训区、生活宿舍区或庆职教学实训区。"""
    if x > 132.0:
        return "ZONE_NANHU"
    if y > 50.0:
        return "ZONE_DORM"
    return "ZONE_TEACH"


def extract_scene_window_bays(scene):
    """
    三级自适应窗格提取:
    1) 优先从既有『教室、走廊与宿舍 | 分区窗灯』提取真实窗面中心、外法线、宽高；
    2) 同时补充扫描主要教学楼与南湖实训主楼的外窗玻璃面，确保亮灯、半亮与熄灯暗部及走廊楼梯间齐全；
    3) 若在纯建筑空场景运行且未命中窗灯对象，自动使用经核实的建筑立面参数生成窗格阵列。
    返回列表项: (center_xyz, normal_xyz, right_xyz, width, height, is_corridor_or_stair)
    """
    bays = []
    seen_grid = set()

    def register_bay(cx, cy, cz, nx, ny, w, h, is_corr=False):
        hl = math.hypot(nx, ny)
        if hl < 0.35 or w < 0.55 or h < 0.55 or w > 18.0 or h > 16.0 or cz < 0.6:
            return
        unx, uny = nx / hl, ny / hl
        key = (
            int(round(cx * 1.0)),
            int(round(cy * 1.0)),
            int(round(cz * 1.0)),
            int(round(unx * 2.0)),
            int(round(uny * 2.0)),
        )
        if key in seen_grid:
            return
        seen_grid.add(key)
        right = (-uny, unx, 0.0)
        bays.append(((cx, cy, cz), (unx, uny, 0.0), right, w, h, is_corr))

    # Tier 1: 直接读取既有分区窗灯网格的真实窗面多边形
    win_obj = scene.objects.get("教室、走廊与宿舍 | 分区窗灯") or bpy.data.objects.get("教室、走廊与宿舍 | 分区窗灯")
    if win_obj is not None and win_obj.type == "MESH" and win_obj.data is not None:
        me = win_obj.data
        mw = win_obj.matrix_world
        verts = me.vertices
        for poly in me.polygons:
            if poly.loop_total < 4:
                continue
            n_w = (mw.to_3x3() @ poly.normal).normalized()
            if abs(n_w.z) > 0.28:
                continue
            hl = math.hypot(n_w.x, n_w.y)
            if hl < 1e-5:
                continue
            rx, ry = -n_w.y / hl, n_w.x / hl
            us, zs = [], []
            c_w = mw @ poly.center
            for vi in poly.vertices:
                co = mw @ verts[vi].co
                dx, dy, dz = co.x - c_w.x, co.y - c_w.y, co.z - c_w.z
                us.append(dx * rx + dy * ry)
                zs.append(dz)
            w = max(us) - min(us)
            h = max(zs) - min(zs)
            is_stair = (h > 3.2 and w < 3.6) or (abs(c_w.x) > 45.5 and -13.0 <= c_w.y <= 13.0)
            register_bay(c_w.x, c_w.y, c_w.z, n_w.x, n_w.y, w, h, is_corr=is_stair)

    # Tier 2: 补充重点建筑连续走廊、楼梯间与晚自习主立面规则窗格 (臻善楼、东西院、知行楼、南湖主楼及湖畔楼)
    # 坐标均由模型世界包围盒精确校核，紧贴真实外墙面外侧 0.03m
    curated_facades = (
        # (x0, y0, x1, y1, nx, ny, z_floors, bay_step, bay_w, bay_h, is_corr)
        # 臻善楼南立面(站点08 & 站点50晚自习特写主视角 Y=-11.22) + 双端连续楼梯间
        (-43.0, -11.23, 43.0, -11.23, 0.0, -1.0, (2.3, 6.3, 10.3, 14.3, 18.3), 4.8, 3.2, 2.2, False),
        (-49.5, -11.23, -46.5, -11.23, 0.0, -1.0, (4.2, 10.2, 16.2), 3.2, 2.5, 4.8, True),
        (46.5, -11.23, 49.5, -11.23, 0.0, -1.0, (4.2, 10.2, 16.2), 3.2, 2.5, 4.8, True),
        # 臻善楼北立面走廊窗带 (Y=+11.23, 站点17)
        (-40.0, 11.23, 40.0, 11.23, 0.0, 1.0, (2.4, 6.4, 10.4, 14.4), 5.2, 3.6, 1.9, True),
        # 西侧长楼东立面 (X=-84.28, 站点19) & 东院长翼西立面 (X=92.28, 站点15)
        (-84.27, -14.0, -84.27, 42.0, 1.0, 0.0, (2.3, 6.1, 9.9, 13.7), 5.0, 3.3, 2.1, False),
        (92.27, -2.0, 92.27, 40.0, -1.0, 0.0, (2.3, 6.1, 9.9, 13.7), 5.0, 3.3, 2.1, False),
        # 前院左楼东立面 (X=-63.28, 站点06) & 知行楼临湖翼西立面 (X=57.78, 站点10)
        (-63.27, -96.0, -63.27, -52.0, 1.0, 0.0, (2.4, 6.3, 10.2, 14.1, 17.8), 4.8, 3.1, 2.1, False),
        (57.77, -97.0, 57.77, -48.0, -1.0, 0.0, (2.4, 6.3, 10.2, 14.1, 17.8), 4.8, 3.1, 2.1, False),
        # 南湖公共实训主楼南立面 (Y=79.08, 站点46) & 西翼东立面(X=242.52) & 东翼西立面(X=283.48)
        (228.0, 79.07, 298.0, 79.07, 0.0, -1.0, (2.4, 6.3, 10.2, 13.6), 5.4, 3.5, 2.15, False),
        (242.53, 58.5, 242.53, 76.5, 1.0, 0.0, (2.4, 6.3, 10.2), 4.8, 3.1, 2.05, False),
        (283.47, 58.5, 283.47, 76.5, -1.0, 0.0, (2.4, 6.3, 10.2), 4.8, 3.1, 2.05, False),
        # 南湖湖畔实训楼临湖北立面 (Y=96.62, 站点41) & 连廊连续光带 (Y=78.98, 站点40)
        (195.5, 96.63, 222.0, 96.63, 0.0, 1.0, (2.3, 6.0, 9.5), 4.6, 3.1, 2.0, False),
        (172.5, 78.97, 191.5, 78.97, 0.0, -1.0, (2.2, 5.6), 4.2, 3.2, 1.75, True),
        # 生活区前排与后排宿舍组团及东侧公寓排楼 (兼容无预设窗灯的 campus.blend 场景)
        (-104.0, 107.23, -53.0, 107.23, 0.0, 1.0, (2.3, 6.3, 10.3, 14.3, 18.3), 4.6, 2.6, 1.85, False),
        (-105.0, 140.27, -54.0, 140.27, 0.0, -1.0, (2.3, 6.3, 10.3, 14.3, 18.3), 4.6, 2.6, 1.85, False),
        (65.0, 103.5, 90.0, 103.5, 0.0, -1.0, (2.3, 6.2, 10.1, 14.0), 4.8, 2.7, 1.85, False),
        # 南湖湖西副楼 (X=160.58) 与外侧配套楼 (Y=-72.32)
        (160.57, 56.0, 160.57, 89.0, -1.0, 0.0, (2.3, 6.0, 9.5), 4.8, 3.0, 1.95, False),
        (167.0, -72.33, 217.0, -72.33, 0.0, -1.0, (2.3, 6.2, 10.1, 13.5), 5.0, 3.2, 2.0, False),
    )

    for x0, y0, x1, y1, nx, ny, floors, step, bw, bh, is_c in curated_facades:
        seg_len = math.hypot(x1 - x0, y1 - y0)
        cnt = max(1, int(seg_len / max(0.5, step)))
        for idx in range(cnt + 1):
            t = 0.5 if cnt == 0 else idx / cnt
            bx = lerp(x0, x1, t)
            by = lerp(y0, y1, t)
            for fz in floors:
                register_bay(bx, by, fz, nx, ny, bw, bh, is_corr=is_c)

    return bays


def append_panel_quad(verts, faces, center, right, normal, offset_n, u0, u1, v0, v1):
    """在窗格局部坐标系 (right, up=Z, normal) 生成单个外向四边面。"""
    cx = center[0] + normal[0] * offset_n
    cy = center[1] + normal[1] * offset_n
    cz = center[2]
    rx, ry, _ = right
    idx = len(verts)
    verts.extend([
        (cx + rx * u0, cy + ry * u0, cz + v0),
        (cx + rx * u1, cy + ry * u1, cz + v0),
        (cx + rx * u1, cy + ry * u1, cz + v1),
        (cx + rx * u0, cy + ry * u0, cz + v1),
    ])
    faces.append((idx, idx + 1, idx + 2, idx + 3))


def build_night_classrooms(scene, col_classroom, mapper):
    """
    构建分区夜间教室照明、室内灯管、窗帘百叶、课桌椅轮廓、窗框分格与走廊连续光带，
    并布置主要教学楼和实训楼立面窗外柔和漫射补光。
    """
    bays = extract_scene_window_bays(scene)
    max_bays = int(CONFIG["CLASSROOM_MAX_BAYS"])
    if len(bays) > max_bays:
        # 按三大分区均衡分层抽样，确保教学楼、宿舍区与南湖基地均完整覆盖
        by_z = {"ZONE_TEACH": [], "ZONE_DORM": [], "ZONE_NANHU": []}
        for b in bays:
            by_z[classify_campus_zone(b[0][0], b[0][1])].append(b)
        total_n = max(1, len(bays))
        sampled = []
        for zk in ("ZONE_TEACH", "ZONE_DORM", "ZONE_NANHU"):
            quota = max(1, int(round(max_bays * (len(by_z[zk]) / total_n))))
            sampled.extend(by_z[zk][:quota])
        bays = sampled[:max_bays]

    room_em = float(CONFIG["CLASSROOM_ROOM_EMISSION"])
    tube_em = float(CONFIG["CLASSROOM_TUBE_EMISSION"])
    corr_em = float(CONFIG["CORRIDOR_EMISSION"])

    # 按分区构建成套材质，使主校教学楼、宿舍区、南湖基地与公共走廊在黄昏错落渐亮
    zones = ("ZONE_TEACH", "ZONE_DORM", "ZONE_NANHU")
    zone_labels = {
        "ZONE_TEACH": "庆职教学区",
        "ZONE_DORM": "生活宿舍区",
        "ZONE_NANHU": "南湖实训区",
    }

    mat_corr = make_window_overlay_material(
        "AG · 夜窗材质 · 走廊楼梯间连续暖光",
        mapper,
        base_rgb=(0.98, 0.84, 0.62),
        em_rgb=(1.00, 0.83, 0.58),
        em_sunset=corr_em * 0.48,
        em_night=corr_em,
        alpha_sunset=0.46,
        alpha_night=0.80,
        zone="ZONE_CORRIDOR",
    )

    for z_key in zones:
        z_name = zone_labels[z_key]
        z_bays = [b for b in bays if classify_campus_zone(b[0][0], b[0][1]) == z_key]
        if not z_bays:
            continue

        m_bright = make_window_overlay_material(
            f"AG · 夜窗材质 · {z_name}全亮内景",
            mapper,
            base_rgb=(0.98, 0.91, 0.76),
            em_rgb=(1.00, 0.90, 0.72),
            em_sunset=room_em * 0.36,
            em_night=room_em,
            alpha_sunset=0.44,
            alpha_night=0.82,
            zone=z_key,
        )
        m_partial = make_window_overlay_material(
            f"AG · 夜窗材质 · {z_name}局部半亮",
            mapper,
            base_rgb=(0.94, 0.74, 0.48),
            em_rgb=(0.98, 0.72, 0.44),
            em_sunset=room_em * 0.18,
            em_night=room_em * 0.46,
            alpha_sunset=0.28,
            alpha_night=0.64,
            zone=z_key,
        )
        m_tubes = make_window_overlay_material(
            f"AG · 夜窗材质 · {z_name}吊顶灯管",
            mapper,
            base_rgb=(0.98, 0.99, 1.00),
            em_rgb=(0.97, 0.98, 1.00),
            em_sunset=tube_em * 0.35,
            em_night=tube_em,
            alpha_sunset=0.52,
            alpha_night=0.94,
            zone=z_key,
        )
        m_curtain = make_window_overlay_material(
            f"AG · 夜窗材质 · {z_name}背光窗帘",
            mapper,
            base_rgb=(0.36, 0.31, 0.25),
            em_rgb=(0.45, 0.36, 0.26),
            em_sunset=0.14,
            em_night=0.32,
            alpha_sunset=0.45,
            alpha_night=0.88,
            zone=z_key,
            roughness=0.85,
        )
        m_silhouette = make_window_overlay_material(
            f"AG · 夜窗材质 · {z_name}桌椅与窗框",
            mapper,
            base_rgb=(0.045, 0.052, 0.068),
            em_rgb=(0.03, 0.035, 0.048),
            em_sunset=0.0,
            em_night=0.015,
            alpha_sunset=0.50,
            alpha_night=0.94,
            zone=z_key,
            roughness=0.35,
        )

        # 各几何层顶点容器 (分层微偏移，完全无共面重叠，且阴影光线跳过以保证 Cycles 白天纯净)
        v_bright, f_bright = [], []
        v_part, f_part = [], []
        v_corr, f_corr = [], []
        v_tube, f_tube = [], []
        v_curt, f_curt = [], []
        v_silh, f_silh = [], []

        lit_r = float(CONFIG["CLASSROOM_LIT_RATIO"])
        part_r = float(CONFIG["CLASSROOM_PARTIAL_RATIO"])
        curt_r = float(CONFIG["CLASSROOM_CURTAIN_RATIO"])
        desk_r = float(CONFIG["CLASSROOM_DESK_RATIO"])

        for center, normal, right, w, h, is_corr in z_bays:
            hw = 0.5 * w
            hh = 0.5 * h
            h_state = spatial_hash(center[0], center[1], center[2], salt=11)
            h_detail = spatial_hash(center[0], center[1], center[2], salt=37)
            h_desk = spatial_hash(center[0], center[1], center[2], salt=73)

            if is_corr:
                # 楼梯间与公共走廊保持连续照明 + 栏杆横档剪影
                append_panel_quad(v_corr, f_corr, center, right, normal, 0.012, -hw * 0.96, hw * 0.96, -hh * 0.95, hh * 0.95)
                append_panel_quad(v_tube, f_tube, center, right, normal, 0.018, -hw * 0.62, hw * 0.62, hh * 0.62, hh * 0.72)
                # 走廊护栏横杆剪影
                append_panel_quad(v_silh, f_silh, center, right, normal, 0.025, -hw * 0.96, hw * 0.96, -hh * 0.24, -hh * 0.16)
                continue

            # 普通教室/实训室/宿舍窗三态分配: 全亮 / 局部半亮 / 熄灯暗部(直接跳过发光背板，保留原始深色暗部层次)
            if h_state < lit_r:
                room_mode = "BRIGHT"
                append_panel_quad(v_bright, f_bright, center, right, normal, 0.012, -hw * 0.95, hw * 0.95, -hh * 0.94, hh * 0.94)
            elif h_state < lit_r + part_r:
                room_mode = "PARTIAL"
                # 局部照明仅照亮教室内侧半幅或后排，形成真实明暗过渡
                if h_detail < 0.5:
                    append_panel_quad(v_part, f_part, center, right, normal, 0.012, -hw * 0.95, hw * 0.25, -hh * 0.94, hh * 0.94)
                else:
                    append_panel_quad(v_part, f_part, center, right, normal, 0.012, -hw * 0.25, hw * 0.95, -hh * 0.94, hh * 0.94)
            else:
                # 约 25% 教室保持熄灯暗部状态，不添加任何发光面
                continue

            # 1) 吊顶双排 LED 灯管 (位于窗格上方 64%~80% 处，透过玻璃清晰可见灯具线条)
            tube_y0 = hh * 0.64
            tube_y1 = hh * 0.73
            if room_mode == "BRIGHT":
                append_panel_quad(v_tube, f_tube, center, right, normal, 0.017, -hw * 0.76, -hw * 0.10, tube_y0, tube_y1)
                append_panel_quad(v_tube, f_tube, center, right, normal, 0.017, hw * 0.10, hw * 0.76, tube_y0, tube_y1)
            else:
                # 局部照明仅开单组灯管
                if h_detail < 0.5:
                    append_panel_quad(v_tube, f_tube, center, right, normal, 0.017, -hw * 0.74, -hw * 0.08, tube_y0, tube_y1)
                else:
                    append_panel_quad(v_tube, f_tube, center, right, normal, 0.017, hw * 0.08, hw * 0.74, tube_y0, tube_y1)

            # 2) 半拉窗帘或上卷百叶帘 (位于 +0.021m 层)
            if h_detail < curt_r:
                cw = hw * (0.34 + 0.18 * (h_detail / max(0.01, curt_r)))
                if int(h_detail * 100) % 2 == 0:
                    append_panel_quad(v_curt, f_curt, center, right, normal, 0.021, -hw * 0.94, -hw * 0.94 + cw, -hh * 0.92, hh * 0.92)
                else:
                    append_panel_quad(v_curt, f_curt, center, right, normal, 0.021, hw * 0.94 - cw, hw * 0.94, -hh * 0.92, hh * 0.92)

            # 3) 适量课桌椅与显示器/讲台轮廓剪影 (位于窗格下部 -0.94.. -0.34 区间, +0.023m 层)
            if z_key != "ZONE_DORM" and h_desk < desk_r and w >= 1.4:
                n_desks = 3 if w >= 2.6 else 2
                span_u = 1.68 * hw
                step_u = span_u / n_desks
                for di in range(n_desks):
                    du0 = -0.84 * hw + di * step_u + step_u * 0.10
                    du1 = du0 + step_u * 0.76
                    du_mid = 0.5 * (du0 + du1)
                    # 课桌面与桌腿暗影基座
                    append_panel_quad(v_silh, f_silh, center, right, normal, 0.023, du0, du1, -hh * 0.94, -hh * 0.56)
                    # 椅背/学生书本或实训屏立面剪影
                    append_panel_quad(
                        v_silh, f_silh, center, right, normal, 0.0235,
                        du_mid - step_u * 0.22, du_mid + step_u * 0.22, -hh * 0.56, -hh * 0.30
                    )

            # 4) 最外层深色窗框中梃与上亮窗横梁 (+0.028m 层，压在灯具、窗帘、桌椅前方形成真实窗框遮挡关系)
            mull_half = clamp(w * 0.014, 0.016, 0.032)
            append_panel_quad(v_silh, f_silh, center, right, normal, 0.028, -mull_half, mull_half, -hh * 0.95, hh * 0.95)
            append_panel_quad(v_silh, f_silh, center, right, normal, 0.028, -hw * 0.95, hw * 0.95, hh * 0.36 - mull_half, hh * 0.36 + mull_half)

        layer_defs = (
            (f"AG · 夜间教室 · {z_name}亮灯背板", v_bright, f_bright, m_bright),
            (f"AG · 夜间教室 · {z_name}局部半亮", v_part, f_part, m_partial),
            (f"AG · 夜间教室 · {z_name}走廊连续光", v_corr, f_corr, mat_corr),
            (f"AG · 夜间教室 · {z_name}吊顶灯管", v_tube, f_tube, m_tubes),
            (f"AG · 夜间教室 · {z_name}窗帘百叶", v_curt, f_curt, m_curtain),
            (f"AG · 夜间教室 · {z_name}窗框与桌椅轮廓", v_silh, f_silh, m_silhouette),
        )
        for ob_name, lv, lf, lmat in layer_defs:
            if not lv:
                continue
            me = bpy.data.meshes.new(ob_name + "网格")
            me[AG_TAG] = True
            me.from_pydata(lv, [], lf)
            me.update()
            me.materials.append(lmat)
            ob = bpy.data.objects.new(ob_name, me)
            ob[AG_TAG] = True
            set_ray_visibility(ob, shadow=False, volume=False)
            mapper.key_night_only_visibility(ob, turn_on_at_sunset=True)
            col_classroom.objects.link(ob)

    # 5. 重点教学楼与南湖实训主楼窗外柔和漫射面光 (照亮窗台、挑檐、行道树冠与院落步道)
    spill_e = float(CONFIG["FACADE_SPILL_ENERGY"])
    facade_spills = (
        # (名称, 位置XYZ, 目标XYZ, 宽, 高, 暖白色RGB, 能量倍率, 分区)
        ("臻善楼南侧晚自习窗光 · 西翼", (-24.0, -13.2, 11.5), (-24.0, -28.0, 2.0), 26.0, 9.0, (1.00, 0.86, 0.66), 1.25, "ZONE_TEACH"),
        ("臻善楼南侧晚自习窗光 · 东翼", (24.0, -13.2, 11.5), (24.0, -28.0, 2.0), 26.0, 9.0, (1.00, 0.86, 0.66), 1.15, "ZONE_TEACH"),
        ("臻善楼北侧走廊漫射光", (0.0, 13.0, 9.5), (0.0, 26.0, 2.0), 32.0, 7.0, (1.00, 0.84, 0.62), 0.85, "ZONE_CORRIDOR"),
        ("西侧长楼院内窗外漫射光", (-82.5, 14.0, 9.5), (-68.0, 14.0, 1.5), 28.0, 7.5, (1.00, 0.86, 0.66), 0.95, "ZONE_TEACH"),
        ("东院长翼院内窗外漫射光", (90.5, 19.0, 9.5), (76.0, 19.0, 1.5), 28.0, 7.5, (1.00, 0.86, 0.66), 0.95, "ZONE_TEACH"),
        ("前院左楼东立面窗外漫射光", (-61.5, -74.0, 10.5), (-46.0, -74.0, 1.5), 26.0, 8.0, (1.00, 0.85, 0.65), 0.90, "ZONE_TEACH"),
        ("知行楼临湖翼窗外漫射光", (56.0, -73.0, 10.5), (40.0, -73.0, 1.0), 26.0, 8.0, (1.00, 0.85, 0.65), 0.95, "ZONE_TEACH"),
        ("南湖公共实训主楼前院窗光", (263.0, 77.5, 9.0), (263.0, 60.0, 1.5), 42.0, 7.5, (1.00, 0.88, 0.70), 1.25, "ZONE_NANHU"),
        ("南湖湖畔实训楼临湖窗光", (208.5, 98.2, 7.5), (208.5, 118.0, 0.2), 22.0, 6.0, (1.00, 0.85, 0.64), 1.05, "ZONE_NANHU"),
        ("南湖连廊与副楼庭院窗光", (179.0, 77.2, 5.5), (179.0, 62.0, 1.0), 16.0, 4.0, (1.00, 0.83, 0.60), 0.75, "ZONE_CORRIDOR"),
    )
    for sp_name, loc, tgt, sx, sy, col_rgb, mult, z_tag in facade_spills:
        lt = bpy.data.lights.new(f"AG · {sp_name}", type="AREA")
        lt[AG_TAG] = True
        lt.color = col_rgb
        lt.shape = "RECTANGLE"
        lt.size = sx
        lt.size_y = sy
        if hasattr(lt, "use_shadow"):
            lt.use_shadow = True
        mapper.key_float(lt, "energy", 0.0, spill_e * mult * 0.28, spill_e * mult, zone=z_tag, id_owner=lt)

        ob = bpy.data.objects.new(f"AG · {sp_name}", lt)
        ob[AG_TAG] = True
        ob.location = loc
        ob.rotation_euler = aim_neg_z_euler(loc, tgt)
        col_classroom.objects.link(ob)


# ==============================================================================
# 模块四: 夜间运动场(跑道、足球草坪、看台栏杆投影、体积光束)与八片蓝色球场照明
# ==============================================================================
def make_volumetric_beam_material(name, mapper, rgb, alpha_sunset, alpha_night, zone="ZONE_STADIUM"):
    """高杆投光灯柔和空气光束材质（边缘与远端双向衰减，绝不过曝遮挡草坪细节）。"""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat[AG_TAG] = True
    configure_transparent_material(mat, blended=True)

    nt = mat.node_tree
    nodes = nt.nodes
    links = nt.links
    nodes.clear()

    out = nodes.new("ShaderNodeOutputMaterial")
    out.location = (560, 0)

    transp = nodes.new("ShaderNodeBsdfTransparent")
    transp.location = (140, 110)

    em = nodes.new("ShaderNodeEmission")
    em.location = (140, -50)
    set_socket(em, "Color", (*rgb, 1.0))
    set_socket(em, "Strength", 1.8)

    # 结合视角掠射柔化 + 局部 Z 轴距离衰减 (灯头处亮、落地前自然消散无硬切边)
    tc = nodes.new("ShaderNodeTexCoord")
    tc.location = (-520, -120)
    sep = nodes.new("ShaderNodeSeparateXYZ")
    sep.location = (-340, -120)
    links.new(tc.outputs["Generated"], sep.inputs["Vector"])

    dist_fade = nodes.new("ShaderNodeMapRange")
    dist_fade.location = (-160, -80)
    dist_fade.clamp = True
    set_socket(dist_fade, "From Min", 0.05)
    set_socket(dist_fade, "From Max", 0.96)
    set_socket(dist_fade, "To Min", 0.0)
    set_socket(dist_fade, "To Max", 1.0)
    links.new(sep.outputs["Z"], dist_fade.inputs["Value"])

    lw = nodes.new("ShaderNodeLayerWeight")
    lw.location = (-340, -280)
    set_socket(lw, "Blend", 0.45)
    rim_fade = nodes.new("ShaderNodeMapRange")
    rim_fade.location = (-160, -280)
    rim_fade.clamp = True
    set_socket(rim_fade, "From Min", 0.15)
    set_socket(rim_fade, "From Max", 0.85)
    set_socket(rim_fade, "To Min", 1.0)
    set_socket(rim_fade, "To Max", 0.0)
    links.new(lw.outputs["Facing"], rim_fade.inputs["Value"])

    fade_mul = nodes.new("ShaderNodeMath")
    fade_mul.location = (0, -180)
    fade_mul.operation = "MULTIPLY"
    links.new(dist_fade.outputs["Result"], fade_mul.inputs[0])
    links.new(rim_fade.outputs["Result"], fade_mul.inputs[1])

    gain_mul = nodes.new("ShaderNodeMath")
    gain_mul.location = (160, -180)
    gain_mul.operation = "MULTIPLY"
    links.new(fade_mul.outputs["Value"], gain_mul.inputs[0])
    mapper.key_socket_float(gain_mul.inputs[1], 0.0, alpha_sunset, alpha_night, zone=zone, nodetree=nt)

    mix_sh = nodes.new("ShaderNodeMixShader")
    mix_sh.location = (360, 20)
    links.new(gain_mul.outputs["Value"], mix_sh.inputs[0])
    links.new(transp.outputs["BSDF"], mix_sh.inputs[1])
    links.new(em.outputs["Emission"], mix_sh.inputs[2])
    links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])

    mapper.key_rgba(
        mat,
        "diffuse_color",
        (rgb[0], rgb[1], rgb[2], 0.0),
        (rgb[0], rgb[1], rgb[2], alpha_sunset * 0.6),
        (rgb[0], rgb[1], rgb[2], alpha_night * 0.8),
        zone=zone,
        id_owner=mat,
    )
    return mat


def create_truncated_cone_mesh(name, r_top, r_bot, length, segs=18):
    """创建沿局部 -Z 轴投射的无底盖开口圆台体积光束网格(顶在 Z=0, 底在 Z=-length)。"""
    verts = []
    faces = []
    for si in range(segs):
        a = 2.0 * math.pi * si / segs
        verts.append((r_top * math.cos(a), r_top * math.sin(a), 0.0))
    for si in range(segs):
        a = 2.0 * math.pi * si / segs
        verts.append((r_bot * math.cos(a), r_bot * math.sin(a), -length))
    for si in range(segs):
        sn = (si + 1) % segs
        faces.append((si, sn, segs + sn, segs + si))
    me = bpy.data.meshes.new(name)
    me[AG_TAG] = True
    me.from_pydata(verts, [], faces)
    me.update()
    apply_smooth_shading(me)
    return me


def append_box(verts, faces, cx, cy, z0, z1, hx, hy):
    b = len(verts)
    verts.extend([
        (cx - hx, cy - hy, z0), (cx + hx, cy - hy, z0), (cx + hx, cy + hy, z0), (cx - hx, cy + hy, z0),
        (cx - hx, cy - hy, z1), (cx + hx, cy - hy, z1), (cx + hx, cy + hy, z1), (cx - hx, cy + hy, z1),
    ])
    faces.extend([
        (b, b + 1, b + 5, b + 4),
        (b + 1, b + 2, b + 6, b + 5),
        (b + 2, b + 3, b + 7, b + 6),
        (b + 3, b, b + 4, b + 7),
        (b + 4, b + 5, b + 6, b + 7),
    ])


def make_emissive_fixture_material(name, mapper, rgb, em_sunset, em_night, zone="GLOBAL"):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat[AG_TAG] = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    set_socket(bsdf, "Base Color", (*rgb, 1.0))
    set_socket(bsdf, "Roughness", 0.25)
    set_socket(bsdf, ("Emission Color", "Emission"), (*rgb, 1.0))
    mapper.key_socket_float(get_socket(bsdf, "Emission Strength"), 0.04, em_sunset, em_night, zone=zone, nodetree=nt)
    mapper.key_rgba(
        mat, "diffuse_color",
        (0.32, 0.35, 0.38, 1.0),
        (rgb[0] * 0.85, rgb[1] * 0.85, rgb[2] * 0.85, 1.0),
        (*rgb, 1.0),
        zone=zone,
        id_owner=mat,
    )
    return mat


def make_metal_pole_material(name, rgb=(0.14, 0.16, 0.19)):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat[AG_TAG] = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    set_socket(bsdf, "Base Color", (*rgb, 1.0))
    set_socket(bsdf, "Metallic", 0.78)
    set_socket(bsdf, "Roughness", 0.36)
    mat.diffuse_color = (*rgb, 1.0)
    return mat


def build_playground_lights(scene, col_stadium, mapper, guard):
    """
    强化夜间操场(跑道、足球场草坪、北看台座席及栏杆投影)与生活区八片蓝色球场照明。
    注意: 北看台正面挑篷灯具直接安装于挑篷前沿桁架高度(Z=21.6m)，不在看台中轴立杆，
    确保站点36『田径场看台』正面校名标识毫无遮挡。
    """
    mat_pole = make_metal_pole_material("AG · 灯具材质 · 深灰金属灯杆")
    mat_led_cool = make_emissive_fixture_material(
        "AG · 灯具材质 · 体育场冷白投光板", mapper, (0.86, 0.93, 1.00), 2.8, 11.5, zone="ZONE_STADIUM"
    )
    mat_led_warm = make_emissive_fixture_material(
        "AG · 灯具材质 · 跑道暖白引导灯片", mapper, (1.00, 0.82, 0.54), 1.8, 6.2, zone="ZONE_STADIUM"
    )
    beam_alpha = float(CONFIG["STADIUM_BEAM_ALPHA_NIGHT"])
    mat_beam = make_volumetric_beam_material(
        "AG · 运动场材质 · 高杆体积光束", mapper, (0.84, 0.92, 1.00), beam_alpha * 0.25, beam_alpha, zone="ZONE_STADIUM"
    )

    mast_e = float(CONFIG["STADIUM_MAST_SPOT_ENERGY"])
    canopy_e = float(CONFIG["STADIUM_CANOPY_SPOT_ENERGY"])

    # 1. 四角既有高杆塔(X=-105 / +49, Y=190.5 / 283.5, Z=19.9) 定向聚光灯组 + 弯道/直道交叉覆盖
    mast_beams = (
        ("西南高杆主投光 · 西弯道", (-105.0, 190.5, 19.9), (-74.0, 224.0, 0.0), mast_e, 1.02, 0.55, True),
        ("西南高杆副投光 · 南直道", (-105.0, 190.5, 19.6), (-42.0, 206.0, 0.0), mast_e * 0.82, 1.08, 0.62, False),
        ("西北高杆主投光 · 西北弯道", (-105.0, 283.5, 19.9), (-72.0, 252.0, 0.0), mast_e, 1.02, 0.55, True),
        ("西北高杆副投光 · 看台西侧", (-105.0, 283.5, 19.6), (-48.0, 274.0, 1.5), mast_e * 0.78, 1.05, 0.60, False),
        ("东南高杆主投光 · 东弯道", (49.0, 190.5, 19.9), (18.0, 224.0, 0.0), mast_e, 1.02, 0.55, True),
        ("东南高杆副投光 · 南直道东", (49.0, 190.5, 19.6), (-14.0, 206.0, 0.0), mast_e * 0.82, 1.08, 0.62, False),
        ("东北高杆主投光 · 东北弯道", (49.0, 283.5, 19.9), (16.0, 252.0, 0.0), mast_e, 1.02, 0.55, True),
        ("东北高杆副投光 · 看台东侧", (49.0, 283.5, 19.6), (-8.0, 274.0, 1.5), mast_e * 0.78, 1.05, 0.60, False),
        # 北看台挑篷前沿三组屋面灯排 (Z=21.6m, 覆盖中场绿茵草坪与北跑道，投射清晰栏杆和挑篷桁架阴影)
        ("看台挑篷投光 · 西区草坪", (-56.0, 283.8, 21.6), (-50.0, 238.0, 0.0), canopy_e, 1.08, 0.52, True),
        ("看台挑篷投光 · 中场绿茵", (-28.0, 283.8, 21.6), (-28.0, 236.0, 0.0), canopy_e * 1.15, 1.12, 0.52, True),
        ("看台挑篷投光 · 东区草坪", (0.0, 283.8, 21.6), (-6.0, 238.0, 0.0), canopy_e, 1.08, 0.52, True),
        # 南侧外围中段两座补充灯杆 (避开站点51机位 (-95,185,28))
        ("南侧中段灯杆 · 西半场", (-58.0, 189.2, 18.2), (-46.0, 232.0, 0.0), canopy_e * 0.92, 1.06, 0.56, True),
        ("南侧中段灯杆 · 东半场", (2.0, 189.2, 18.2), (-10.0, 232.0, 0.0), canopy_e * 0.92, 1.06, 0.56, True),
    )

    cone_mesh = create_truncated_cone_mesh("AG · 体育场光束圆台共享网格", r_top=0.85, r_bot=16.5, length=46.0, segs=18)
    cone_mesh.materials.append(mat_beam)

    for b_idx, (b_name, src, dst, e_night, sp_size, sp_blend, add_cone) in enumerate(mast_beams):
        sp = bpy.data.lights.new(f"AG · {b_name}", type="SPOT")
        sp[AG_TAG] = True
        sp.color = (0.87, 0.94, 1.00)
        sp.spot_size = sp_size
        sp.spot_blend = sp_blend
        sp.shadow_soft_size = 0.45  # 适度柔和半影，同时保留清晰栏杆与看台桁架投影
        if hasattr(sp, "use_shadow"):
            sp.use_shadow = True
        mapper.key_float(sp, "energy", 0.0, e_night * 0.14, e_night, zone="ZONE_STADIUM", id_owner=sp)

        ob_sp = bpy.data.objects.new(f"AG · {b_name}", sp)
        ob_sp[AG_TAG] = True
        ob_sp.location = src
        rot = aim_neg_z_euler(src, dst)
        ob_sp.rotation_euler = rot
        col_stadium.objects.link(ob_sp)

        if add_cone:
            ob_cone = bpy.data.objects.new(f"AG · 场灯体积光束 {b_idx + 1:02d}", cone_mesh)
            ob_cone[AG_TAG] = True
            ob_cone.location = src
            ob_cone.rotation_euler = rot
            set_ray_visibility(ob_cone, diffuse=False, glossy=False, transmission=False, volume=False, shadow=False)
            mapper.key_night_only_visibility(ob_cone, turn_on_at_sunset=True)
            col_stadium.objects.link(ob_cone)

    # 2. 补充南侧两座中段灯杆实体、北看台挑篷灯头排架与跑道外围低位引导草坪灯墩
    pv, pf = [], []
    lv_cool, lf_cool = [], []
    lv_warm, lf_warm = [], []

    for mx in (-58.0, 2.0):
        append_box(pv, pf, mx, 189.2, 0.0, 18.4, 0.18, 0.18)
        append_box(pv, pf, mx, 189.2, 18.1, 18.5, 1.35, 0.25)
        append_box(lv_cool, lf_cool, mx, 189.5, 18.0, 18.55, 1.25, 0.08)

    for cx in (-56.0, -28.0, 0.0):
        append_box(pv, pf, cx, 283.9, 21.3, 21.85, 1.6, 0.22)
        append_box(lv_cool, lf_cool, cx, 283.65, 21.32, 21.80, 1.48, 0.06)

    # 3. 北看台座席踏步与护栏暖色洗墙面光 (冷白赛场与暖金看台冷暖对比，层次分明)
    step_e = float(CONFIG["STADIUM_STEP_AREA_ENERGY"])
    for idx, sx in enumerate((-62.0, -28.0, 6.0)):
        lt = bpy.data.lights.new(f"AG · 看台座席栏杆暖光 {idx + 1:02d}", type="AREA")
        lt[AG_TAG] = True
        lt.color = (1.00, 0.80, 0.54)
        lt.shape = "RECTANGLE"
        lt.size = 24.0
        lt.size_y = 2.4
        if hasattr(lt, "use_shadow"):
            lt.use_shadow = True
        mapper.key_float(lt, "energy", 0.0, step_e * 0.32, step_e, zone="ZONE_STADIUM", id_owner=lt)

        ob = bpy.data.objects.new(f"AG · 看台座席栏杆暖光 {idx + 1:02d}", lt)
        ob[AG_TAG] = True
        ob.location = (sx, 286.5, 16.2)
        ob.rotation_euler = aim_neg_z_euler((sx, 286.5, 16.2), (sx, 293.0, 4.0))
        col_stadium.objects.link(ob)

    # 4. 跑道外围环形低位引导灯墩 (低位掠过跑道时提供丰富前景速度参照与地面反光细节)
    bollard_e = float(CONFIG["TRACK_BOLLARD_ENERGY"])
    bollard_coords = []
    for bx in range(-92, 42, 22):
        bollard_coords.append((float(bx), 191.6))
        bollard_coords.append((float(bx), 281.4))
    for by in (208.0, 228.0, 248.0, 266.0):
        bollard_coords.append((-108.5, by))
        bollard_coords.append((52.5, by))

    for idx, (bx, by) in enumerate(bollard_coords):
        if not guard.is_ground_pole_safe(bx, by, pole_height=1.0, min_clearance=3.5):
            continue
        append_box(pv, pf, bx, by, 0.0, 0.78, 0.09, 0.09)
        append_box(lv_warm, lf_warm, bx, by, 0.78, 0.94, 0.11, 0.11)
        if idx % 2 == 0:
            pt = bpy.data.lights.new(f"AG · 跑道低位引导光 {idx // 2 + 1:02d}", type="POINT")
            pt[AG_TAG] = True
            pt.color = (1.00, 0.82, 0.54)
            pt.shadow_soft_size = 0.25
            if hasattr(pt, "use_shadow"):
                pt.use_shadow = False
            mapper.key_float(pt, "energy", 0.0, bollard_e * 0.45, bollard_e, zone="ZONE_STADIUM", id_owner=pt)
            ob_pt = bpy.data.objects.new(f"AG · 跑道低位引导光 {idx // 2 + 1:02d}", pt)
            ob_pt[AG_TAG] = True
            ob_pt.location = (bx, by, 1.05)
            col_stadium.objects.link(ob_pt)

    # 5. 生活区八片蓝色球场 (X[-36.5..36.5], Y[91.9..160.1]) 六座球场围网灯杆与投光
    court_e = float(CONFIG["BLUE_COURT_SPOT_ENERGY"])
    court_poles = (
        (-38.2, 104.0, (-12.0, 106.0, 0.0)),
        (-38.2, 126.0, (-12.0, 126.0, 0.0)),
        (-38.2, 148.0, (-12.0, 146.0, 0.0)),
        (38.2, 104.0, (12.0, 106.0, 0.0)),
        (38.2, 126.0, (12.0, 126.0, 0.0)),
        (38.2, 148.0, (12.0, 146.0, 0.0)),
    )
    for c_idx, (px, py, ctgt) in enumerate(court_poles):
        if not guard.is_ground_pole_safe(px, py, pole_height=10.5, min_clearance=5.0):
            continue
        append_box(pv, pf, px, py, 0.0, 10.2, 0.11, 0.11)
        append_box(lv_cool, lf_cool, px, py, 10.0, 10.38, 0.35, 0.55)

        sp = bpy.data.lights.new(f"AG · 蓝色球场投光灯 {c_idx + 1:02d}", type="SPOT")
        sp[AG_TAG] = True
        sp.color = (0.90, 0.95, 1.00)
        sp.spot_size = 1.18
        sp.spot_blend = 0.58
        sp.shadow_soft_size = 0.35
        if hasattr(sp, "use_shadow"):
            sp.use_shadow = True
        mapper.key_float(sp, "energy", 0.0, court_e * 0.25, court_e, zone="ZONE_DORM", id_owner=sp)

        ob_sp = bpy.data.objects.new(f"AG · 蓝色球场投光灯 {c_idx + 1:02d}", sp)
        ob_sp[AG_TAG] = True
        src = (px, py, 10.1)
        ob_sp.location = src
        ob_sp.rotation_euler = aim_neg_z_euler(src, ctgt)
        col_stadium.objects.link(ob_sp)

    for ob_nm, vv, ff, m_use in (
        ("AG · 运动场与球场新增灯杆构件", pv, pf, mat_pole),
        ("AG · 运动场与球场冷白投光灯板", lv_cool, lf_cool, mat_led_cool),
        ("AG · 跑道低位引导灯头构件", lv_warm, lf_warm, mat_led_warm),
    ):
        if not vv:
            continue
        me = bpy.data.meshes.new(ob_nm + "网格")
        me[AG_TAG] = True
        me.from_pydata(vv, [], ff)
        me.update()
        me.materials.append(m_use)
        ob = bpy.data.objects.new(ob_nm, me)
        ob[AG_TAG] = True
        col_stadium.objects.link(ob)


# ==============================================================================
# 模块五: 校园路灯、入口雨棚、小吃街招牌、南湖湖岸倒影与纸飞机伴飞微光
# ==============================================================================
def build_campus_nanhu_and_flight_fx(scene, col_campus, mapper, guard):
    mat_pole = make_metal_pole_material("AG · 路灯材质 · 暖灰灯柱", rgb=(0.18, 0.20, 0.23))
    mat_lamp_head = make_emissive_fixture_material(
        "AG · 路灯材质 · 暖白LED灯头", mapper, (1.00, 0.85, 0.62), 2.4, 7.5, zone="ZONE_CORRIDOR"
    )
    mat_sign_amber = make_emissive_fixture_material(
        "AG · 小吃街材质 · 暖琥珀招牌灯箱",
        mapper,
        (1.00, 0.74, 0.40),
        CONFIG["SNACK_SIGN_EMISSION"] * 0.65,
        CONFIG["SNACK_SIGN_EMISSION"],
        zone="SNACK_STREET",
    )
    mat_lake_strip = make_emissive_fixture_material(
        "AG · 南湖材质 · 滨湖木栈道暖光灯带",
        mapper,
        (1.00, 0.78, 0.46),
        2.0,
        5.4,
        zone="LAKE_SHORE",
    )

    pv, pf = [], []
    hv, hf = [], []

    # 1. 庆职双拱校门与南湖公共实训主门雨棚控光照明 (严格控制能量避免校名立体字过曝泛白)
    gate_e = float(CONFIG["GATE_CANOPY_ENERGY"])
    gate_lights = (
        ("庆职双拱校门 · 拱廊暖白洗墙左", (-10.5, -143.5, 1.4), (-4.0, -138.0, 7.2), (1.00, 0.88, 0.70), gate_e, 5.5, 1.6, "ZONE_CORRIDOR"),
        ("庆职双拱校门 · 拱廊暖白洗墙右", (10.5, -143.5, 1.4), (4.0, -138.0, 7.2), (1.00, 0.88, 0.70), gate_e, 5.5, 1.6, "ZONE_CORRIDOR"),
        ("庆职校训石 · 低位柔光控光", (0.0, -124.5, 1.6), (0.0, -119.8, 2.0), (1.00, 0.91, 0.76), gate_e * 0.55, 6.0, 1.0, "ZONE_CORRIDOR"),
        ("南湖入口玻璃雨棚 · 顶面柔光下照", (263.2, 57.1, 4.35), (263.2, 57.1, 0.0), (0.98, 0.93, 0.84), gate_e * 0.75, 8.8, 1.8, "ZONE_NANHU"),
        ("南湖入口塔楼 · 立面标识柔和侧洗", (263.0, 50.5, 3.2), (263.0, 58.0, 4.5), (0.96, 0.94, 0.90), gate_e * 0.62, 7.5, 1.8, "ZONE_NANHU"),
        ("南湖室外高处作业实训院 · 构架洗亮", (276.8, 53.5, 5.2), (276.8, 65.5, 3.2), (0.94, 0.96, 1.00), gate_e * 0.78, 8.0, 2.2, "ZONE_NANHU"),
    )
    for g_nm, loc, tgt, rgb, eng, sx, sy, z_tag in gate_lights:
        lt = bpy.data.lights.new(f"AG · {g_nm}", type="AREA")
        lt[AG_TAG] = True
        lt.color = rgb
        lt.shape = "RECTANGLE"
        lt.size = sx
        lt.size_y = sy
        if hasattr(lt, "use_shadow"):
            lt.use_shadow = True
        mapper.key_float(lt, "energy", 0.0, eng * 0.34, eng, zone=z_tag, id_owner=lt)

        ob = bpy.data.objects.new(f"AG · {g_nm}", lt)
        ob[AG_TAG] = True
        ob.location = loc
        ob.rotation_euler = aim_neg_z_euler(loc, tgt)
        col_campus.objects.link(ob)

    # 2. 两区主干道与广场路灯序列 (全部经 SafetyGuard 航线净空核验)
    street_e = float(CONFIG["STREETLAMP_ENERGY"])
    lamp_candidates = [
        # 主校中轴大道两侧 (Y=-126 .. -26)
        (-17.5, -124.0, 1.0), (17.5, -124.0, -1.0),
        (-17.5, -96.0, 1.0), (17.5, -96.0, -1.0),
        (-17.5, -68.0, 1.0), (17.5, -68.0, -1.0),
        (-17.5, -40.0, 1.0), (17.5, -40.0, -1.0),
        # 主校生活区至餐厅田径场连接干道
        (-46.5, 42.0, 1.0), (46.5, 42.0, -1.0),
        (-46.5, 82.0, 1.0), (46.5, 82.0, -1.0),
        (-48.0, 178.0, 1.0), (46.0, 178.0, -1.0),
        # 南湖基地前场林荫道与西侧连接路
        (165.0, 42.0, 1.0), (190.0, 42.0, 1.0), (218.0, 42.0, 1.0),
        (244.0, 42.0, 1.0), (282.0, 42.0, -1.0), (306.0, 42.0, -1.0),
        (156.0, 8.0, 1.0), (156.0, -28.0, 1.0), (232.0, -28.0, -1.0),
    ]
    placed_idx = 0
    for lx, ly, arm_dir in lamp_candidates:
        if not guard.is_ground_pole_safe(lx, ly, pole_height=6.2, min_clearance=5.8):
            continue
        placed_idx += 1
        arm_x = lx + arm_dir * 0.85
        append_box(pv, pf, lx, ly, 0.0, 5.8, 0.075, 0.075)
        append_box(pv, pf, 0.5 * (lx + arm_x), ly, 5.68, 5.82, 0.48, 0.06)
        append_box(hv, hf, arm_x, ly, 5.58, 5.70, 0.24, 0.14)

        sp = bpy.data.lights.new(f"AG · 校园道路路灯 {placed_idx:02d}", type="SPOT")
        sp[AG_TAG] = True
        sp.color = (1.00, 0.84, 0.58)
        sp.spot_size = 1.38
        sp.spot_blend = 0.65
        sp.shadow_soft_size = 0.25
        if hasattr(sp, "use_shadow"):
            sp.use_shadow = False  # 路灯辅光关闭昂贵阴影，保持119+新增主光实时流畅
        z_zone = "ZONE_NANHU" if lx > 132.0 else "ZONE_CORRIDOR"
        mapper.key_float(sp, "energy", 0.0, street_e * 0.36, street_e, zone=z_zone, id_owner=sp)

        ob_sp = bpy.data.objects.new(f"AG · 校园道路路灯 {placed_idx:02d}", sp)
        ob_sp[AG_TAG] = True
        ob_sp.location = (arm_x, ly, 5.52)
        ob_sp.rotation_euler = (0.0, 0.0, 0.0)
        col_campus.objects.link(ob_sp)

    # 3. 第二餐厅 · 小吃街双排档口招牌暖光背衬灯箱 (位于立体店招文字后方2cm，凸显文字轮廓且不过曝)
    sv, sf = [], []
    stall_x_centers = (-29.3, -20.3, -15.8, -11.3, -6.8, 2.3, 11.3, 20.3, 24.8, 29.3)
    for sx in stall_x_centers:
        # 球场侧档口 (Y=164.4, 朝南 -Y)
        append_panel_quad(sv, sf, (sx, 164.52, 2.92), (1.0, 0.0, 0.0), (0.0, -1.0, 0.0), 0.0, -1.45, 1.45, -0.34, 0.34)
        # 田径场侧档口 (Y=172.5, 朝北 +Y)
        append_panel_quad(sv, sf, (sx, 172.38, 2.92), (-1.0, 0.0, 0.0), (0.0, 1.0, 0.0), 0.0, -1.45, 1.45, -0.34, 0.34)
    # 食堂侧馨和超市门头暖光背板 (X=95.3, Y=175.1, Z=3.0)
    append_panel_quad(sv, sf, (95.15, 175.1, 3.02), (0.0, 1.0, 0.0), (1.0, 0.0, 0.0), 0.0, -2.1, 2.1, -0.42, 0.42)

    me_sign = bpy.data.meshes.new("AG · 小吃街档口招牌背光灯箱网格")
    me_sign[AG_TAG] = True
    me_sign.from_pydata(sv, [], sf)
    me_sign.update()
    me_sign.materials.append(mat_sign_amber)
    ob_sign = bpy.data.objects.new("AG · 小吃街档口招牌暖光灯箱", me_sign)
    ob_sign[AG_TAG] = True
    set_ray_visibility(ob_sign, shadow=False)
    mapper.key_night_only_visibility(ob_sign, turn_on_at_sunset=True)
    col_campus.objects.link(ob_sign)

    arcade_e = float(CONFIG["SNACK_ARCADE_ENERGY"])
    for idx, ax in enumerate((-22.0, 0.0, 22.0)):
        lt = bpy.data.lights.new(f"AG · 小吃街长廊烟火暖光 {idx + 1:02d}", type="AREA")
        lt[AG_TAG] = True
        lt.color = (1.00, 0.79, 0.48)
        lt.shape = "RECTANGLE"
        lt.size = 14.0
        lt.size_y = 2.6
        if hasattr(lt, "use_shadow"):
            lt.use_shadow = False
        mapper.key_float(lt, "energy", 0.0, arcade_e * 0.65, arcade_e, zone="SNACK_STREET", id_owner=lt)

        ob = bpy.data.objects.new(f"AG · 小吃街长廊烟火暖光 {idx + 1:02d}", lt)
        ob[AG_TAG] = True
        ob.location = (ax, 159.2, 3.15)
        ob.rotation_euler = aim_neg_z_euler((ax, 159.2, 3.15), (ax, 154.0, 0.5))
        col_campus.objects.link(ob)

    # 4. 南湖滨湖步道(Y≈108.5..112, X=142..324)与主校湖边木亭(29,-90)湖岸灯带及水面波光倒影灯
    bv, bf = [], []
    lake_bollard_e = float(CONFIG["LAKE_BOLLARD_ENERGY"])
    lake_refl_e = float(CONFIG["LAKE_REFLECTION_ENERGY"])

    shore_xs = [146.0 + i * 16.0 for i in range(12)]
    for idx, sx in enumerate(shore_xs):
        sy = 108.6
        if not guard.is_ground_pole_safe(sx, sy, pole_height=1.2, min_clearance=4.0):
            continue
        append_box(pv, pf, sx, sy, 0.1, 0.82, 0.08, 0.08)
        append_box(bv, bf, sx, sy + 0.02, 0.82, 0.98, 0.12, 0.10)
        # 滨湖木栈道贴地线型灯条，直接在水面边缘拉出连续金色涟漪倒影
        append_box(bv, bf, sx, 110.2, 0.18, 0.26, 4.8, 0.06)

        if idx % 2 == 0:
            pt = bpy.data.lights.new(f"AG · 南湖驳岸栈道灯 {idx // 2 + 1:02d}", type="POINT")
            pt[AG_TAG] = True
            pt.color = (1.00, 0.78, 0.45)
            pt.shadow_soft_size = 0.35
            if hasattr(pt, "use_shadow"):
                pt.use_shadow = False
            mapper.key_float(pt, "energy", 0.0, lake_bollard_e * 0.55, lake_bollard_e, zone="LAKE_SHORE", id_owner=pt)
            ob_pt = bpy.data.objects.new(f"AG · 南湖驳岸栈道灯 {idx // 2 + 1:02d}", pt)
            ob_pt[AG_TAG] = True
            ob_pt.location = (sx, 110.8, 1.15)
            col_campus.objects.link(ob_pt)

    # 掠过南湖湖面与主校木亭水面的低角度宽幅波光倒影面光
    water_skimmers = (
        ("南湖湖面波光倒影 · 西岸", (174.0, 106.5, 2.4), (174.0, 134.0, -0.5), (1.00, 0.76, 0.44), 26.0, 1.4),
        ("南湖湖面波光倒影 · 中段实训楼前", (214.0, 106.5, 2.6), (214.0, 136.0, -0.5), (1.00, 0.80, 0.50), 30.0, 1.5),
        ("南湖湖面波光倒影 · 东岸冷暖交融", (268.0, 106.5, 2.6), (268.0, 136.0, -0.5), (0.82, 0.90, 1.00), 28.0, 1.5),
        ("主校湖边木亭 · 飞檐暖金水影", (29.0, -89.8, 3.4), (20.0, -85.0, 0.2), (1.00, 0.78, 0.46), 5.2, 1.2),
    )
    for w_nm, loc, tgt, rgb, sx, sy in water_skimmers:
        lt = bpy.data.lights.new(f"AG · {w_nm}", type="AREA")
        lt[AG_TAG] = True
        lt.color = rgb
        lt.shape = "RECTANGLE"
        lt.size = sx
        lt.size_y = sy
        if hasattr(lt, "use_shadow"):
            lt.use_shadow = False
        mapper.key_float(lt, "energy", 0.0, lake_refl_e * 0.52, lake_refl_e, zone="LAKE_SHORE", id_owner=lt)

        ob = bpy.data.objects.new(f"AG · {w_nm}", lt)
        ob[AG_TAG] = True
        ob.location = loc
        ob.rotation_euler = aim_neg_z_euler(loc, tgt)
        col_campus.objects.link(ob)

    for ob_nm, vv, ff, m_use in (
        ("AG · 校园与南湖新增路灯杆体", pv, pf, mat_pole),
        ("AG · 校园与南湖新增路灯发光头", hv, hf, mat_lamp_head),
        ("AG · 南湖滨湖栈道线性灯带", bv, bf, mat_lake_strip),
    ):
        if not vv:
            continue
        me = bpy.data.meshes.new(ob_nm + "网格")
        me[AG_TAG] = True
        me.from_pydata(vv, [], ff)
        me.update()
        me.materials.append(m_use)
        ob = bpy.data.objects.new(ob_nm, me)
        ob[AG_TAG] = True
        col_campus.objects.link(ob)

    # 5. 纸飞机夜间巡游微柔伴飞轮廓补光 (挂载为『飞行控制 | 曲线编辑器调整速度』子级，零改动原控制器与飞机关键帧)
    if CONFIG["ENABLE_PLANE_RIM_LIGHT"]:
        rig_ctrl = (
            scene.objects.get("飞行控制 | 曲线编辑器调整速度")
            or bpy.data.objects.get("飞行控制 | 曲线编辑器调整速度")
        )
        plane_obj = (
            scene.objects.get("纸飞机 | 双翼、折脊与翼尖")
            or bpy.data.objects.get("纸飞机 | 双翼、折脊与翼尖")
        )
        parent_target = rig_ctrl if rig_ctrl is not None else plane_obj
        if parent_target is not None:
            rim_lt = bpy.data.lights.new("AG · 纸飞机夜间伴飞柔光", type="POINT")
            rim_lt[AG_TAG] = True
            rim_lt.color = (0.94, 0.96, 1.00)
            rim_lt.shadow_soft_size = 0.35
            if hasattr(rim_lt, "use_shadow"):
                rim_lt.use_shadow = False
            if hasattr(rim_lt, "use_custom_distance"):
                rim_lt.use_custom_distance = True
            if hasattr(rim_lt, "cutoff_distance"):
                rim_lt.cutoff_distance = 3.2

            rim_e = float(CONFIG["PLANE_RIM_LIGHT_ENERGY"])
            mapper.key_float(rim_lt, "energy", 0.0, rim_e * 0.35, rim_e, zone="GLOBAL", id_owner=rim_lt)

            ob_rim = bpy.data.objects.new("AG · 纸飞机夜间伴飞柔光", rim_lt)
            ob_rim[AG_TAG] = True
            ob_rim.parent = parent_target
            # 位于飞机左后上方 1.1m 处，勾勒折纸中脊、折痕与双翼边缘受光，且绝不照亮远处地面
            ob_rim.location = (-0.55, -0.85, 0.72)
            col_campus.objects.link(ob_rim)


# ==============================================================================
# 主入口 (直接作用于 bpy.context.scene，保持原当前帧、原相机、原时间轴与原标记不变)
# ==============================================================================
def apply_campus_day_night_enhancements(scene=None):
    if scene is None:
        scene = bpy.context.scene
    if scene is None:
        raise RuntimeError("未获取到活动场景 bpy.context.scene")

    # 记录原始帧指针、起止帧、活动相机与标记数量，确保运行后毫发无损
    orig_frame = scene.frame_current
    orig_start = scene.frame_start
    orig_end = scene.frame_end
    orig_cam = scene.camera

    rng = random.Random(int(CONFIG["RANDOM_SEED"]))

    # 幂等清理旧版 AG 增量内容
    cleanup_previous_ag_enhancements(scene)

    # 初始化双模式时间轴映射器与航线安全卫士
    mapper = TimelineMapper(scene)
    guard = SafetyGuard(scene)

    # 建立清晰的中文分级集合结构
    root_col = ensure_collection(AG_ROOT_COLLECTION, scene.collection)
    col_sky = ensure_collection("AG · 01 自然天空与立体云层", root_col)
    col_horizon = ensure_collection("AG · 02 远景塬坡林带与天际细节", root_col)
    col_classroom = ensure_collection("AG · 03 夜间教室内景与走廊灯光", root_col)
    col_stadium = ensure_collection("AG · 04 运动场与球场照明增强", root_col)
    col_campus = ensure_collection("AG · 05 校园南湖夜景与巡游氛围", root_col)

    # 依次构建五大场景增强模块
    build_clouds(scene, col_sky, mapper, guard, rng)
    build_distant_horizon(scene, col_horizon, mapper, guard, rng)
    build_night_classrooms(scene, col_classroom, mapper)
    build_playground_lights(scene, col_stadium, mapper, guard)
    build_campus_nanhu_and_flight_fx(scene, col_campus, mapper, guard)

    # 严格恢复原有时间轴区间、当前帧与活动相机（不触发保存、渲染或导出）
    scene.frame_start = orig_start
    scene.frame_end = orig_end
    scene.camera = orig_cam
    scene.frame_set(orig_frame)

    ag_obj_count = sum(1 for o in scene.objects if o.get(AG_TAG))
    print(
        f"[AG sky.py] 场景增强完成 | 场景='{scene.name}' | 模式={mapper.mode} "
        f"({scene.frame_start}..{scene.frame_end}) | 新增物体与灯光={ag_obj_count} "
        f"| 保留时间轴标记={len(scene.timeline_markers)}"
    )
    return {
        "scene": scene.name,
        "mode": mapper.mode,
        "frame_range": (scene.frame_start, scene.frame_end),
        "added_objects": ag_obj_count,
        "markers_preserved": len(scene.timeline_markers),
    }


if __name__ == "__main__":
    apply_campus_day_night_enhancements(bpy.context.scene)