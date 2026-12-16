# HUA Skydive

<p align="center">
  <a href="docs/media/highlight.mp4"><img src="docs/media/highlight.webp" width="896" alt="HUA Skydive 双屏实录，G1 拿着红罐走向置物架"></a><br>
  <a href="docs/media/highlight.mp4"><strong>▶ 观看有声精彩集锦</strong></a> · 1:41 · 1080p60 HDR · <a href="docs/media/highlight.mp4?raw=true">下载 MP4</a>
</p>

[English](README.md) · [控制台手册](docs/skydive_zh.md) · [G1 仿真资源](docs/g1-assets.md) · [授权与署名](NOTICE.md)

在浏览器里用键盘和鼠标操控 MuJoCo 厨房中的 Unitree G1，也可以让 Skydive 操作同一个页面。仿真在 Apple Silicon Mac 或 Linux x86-64 电脑上本地运行。

| 操作控制台 | 实时跟随视角 |
| --- | --- |
| [![头部、腕部和侧面相机以及手腕动作实测值](docs/media/console.png)](docs/media/console.png) | [![从左前方观察厨房中的 G1](docs/media/spectator.png)](docs/media/spectator.png) |
| 选择手腕，发出指令，核对实际位移和误差。 | 在第二块屏幕从左前方观察同一场仿真，画面只读。 |

默认挑战 **S1-A-T5** 要求机器人从餐桌拿起红罐，走到置物架前，放到上层。两条指令之间物理时钟暂停。场次结束后，独立验收程序重放关节力矩，检查抓取、搬运和放置结果。

## 安装

使用原生 CPython 3.12，系统为 Apple Silicon 上的 macOS 14 或更高版本，或 Linux x86-64。请从仓库根目录执行以下命令。项目自带 `hua` 包，建议单独建立虚拟环境，避免与原 HUA 项目互相覆盖。

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install .
python -m hua.g1 check
hua-skydive
```

如果 Mac 上设置过 Linux 图形环境变量，先执行 `unset MUJOCO_GL PYOPENGL_PLATFORM`。无显示器的 Linux 主机需要 EGL。远程访问及 Mac 双击启动的方法见[控制台手册](docs/skydive_zh.md)。

## 第一个动作

等状态变成 **READY**，在 **Command** 中输入 `L 0.5 0 0` 并按回车，让左手工具端向前移动 0.5 厘米。查看 **Last action** 的实测位移和误差。打开 **Jog** 可用键盘微调。

双屏演示时用 `hua-skydive --spectator` 启动。Mac 默认在第二块屏幕上打开斜前方跟随视角。点击 **End session** 结束本场并启动复核。

### 让 Skydive 操作

用 `hua-skydive --operator skydive --spectator` 启动并记录操作者类型。另行打开 Skydive，让它看到控制台窗口。控制台本身不调用在线模型，也无需 API 密钥。可以把下面这段话发给 Skydive。

> 用 HUA Skydive 控制台把餐桌上的红罐拿起来，放到置物架上层。先打开 Guide 阅读操作说明。一次发一条指令，等 READY 后，结合相机画面和实测位移决定下一步。若动作只完成了一部分，先核对读数再决定是否重试。完成后保留现场让我检查。

## 五点式控制

默认使用 **HUA-Motion**。可选的 **Five-Point Whole-Body Control**（界面简称 `5-Point`）以 50 Hz 跟踪骨盆、双腕和双踝。左右手腕可以分别操控，开合指令仅支持左夹爪。

安装前请查看[第三方模型条款](NOTICE.md)。可选权重适用 [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/)，限非商业使用。Mac 需要 Xcode Command Line Tools，Linux 需要支持 C++20 的编译器。首次配置会下载指定版本的文件，校验哈希并在用户缓存中编译 CPU 控制器。配置完成后可离线运行。

```sh
python -m pip install '.[five-point]'
python -m hua.g1 setup-five-point
python -m hua.g1 check --controller five-point
hua-skydive --controller five-point --spectator
```

左夹爪空夹后可能出现负开度。看到 **PARTIAL** 和 **Check jaw** 时，请先查看相机画面并核对读数。

## 录像与复核

点击 **End session** 后，在终端打印的场次目录中打开对应场景文件夹。这里保存了 `replay.mp4`、`verification.json` 和校验清单。用 `hua-skydive-review 场景文件夹路径 --check` 重新核对留存记录，原文件不会被覆盖。自定义任务只提供诊断结果。

以下命令使用归档决策离线复现厨房基准。请在仓库根目录运行所选控制器对应的一条命令。

```sh
bash tools/check_g1_offline.sh motion
bash tools/check_g1_offline.sh five-point
```

两种模式分别运行 82,500 和 55,800 个物理步。跨 CPU 的数值哈希可能不同，物理验收以 `verified.json` 各项检查为准。更多测试方法见[操作手册](docs/skydive_zh.md)。

## 授权与署名

独立控制台基于 [HUA](https://github.com/QiuQiuCave/Humanoid-Use-Agent) 的 G1 仿真。请参阅 [LICENSE](LICENSE)、[NOTICE.md](NOTICE.md) 和 [Unitree 许可](g1_description/LICENSE.unitree_ros)。可选的第三方模型和编译产物单独安装。
