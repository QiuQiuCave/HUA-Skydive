<!-- Modified from HUA for the standalone HUA Skydive console. See NOTICE.md. -->
# HUA Skydive 控制台

[English](skydive.md)

用键盘或鼠标控制 MuJoCo 厨房里的 G1。控制台在本机运行，不含智能体或模型客户端。

## 启动控制台

按[安装说明](../README_zh.md#安装)创建并激活虚拟环境。macOS 上用 `unset MUJOCO_GL PYOPENGL_PLATFORM` 清除 Linux 图形设置。无显示器的 Linux 默认用 EGL。在仓库根目录安装 Skydive，检查 [G1 仿真资源](g1-assets.md) 并打开控制台。

```sh
python -m pip install .
python -m hua.g1 check
hua-skydive
```

以后直接运行 `hua-skydive` 或等效的 `python -m hua.g1 skydive` 即可。控制台默认使用 HUA-Motion，目标为 S1-A-T5。保持终端开启。如果浏览器没有自动打开，复制终端打印的完整 **Console** 链接。服务监听 `127.0.0.1`，自动选择空闲端口。可用 `--viewer-port` 指定端口，或用 `--no-browser` 自行打开链接。

- 加上 `--task "Raise your left hand."` 可显示并记录自定义目标。每一步动作由操作员决定。
- macOS 上，如果仓库根目录已有 `.venv`，双击 [HUA-Console.command](../tools/HUA-Console.command) 即可打开默认控制台。

若要控制左右手腕，可选用[五点式全身控制](../README_zh.md#五点式控制)（Five-Point Whole-Body Control，界面显示为 **5-Point**）。安装前请阅读[模型使用条款](../NOTICE.md)。首次配置会下载外部模型，并在用户缓存目录编译 CPU 跟踪器。两种启动命令都可加上 `--spectator` 打开跟随画面。

```sh
python -m pip install '.[five-point]'
python -m hua.g1 setup-five-point
python -m hua.g1 check --controller five-point
hua-skydive --controller five-point
```

## 单屏和双屏

控制台显示头部、左腕和侧面三路画面。点击缩略图可放大。**Details** 显示实测数据，**History** 显示最近的指令和结果。

若要增加一路从左前方跟随 G1 的 1280×720 只读画面，在 macOS 上双击 [HUA-Dual.command](../tools/HUA-Dual.command)，或运行以下命令。

```sh
hua-skydive --spectator
```

macOS 默认尝试在第 2 块屏幕打开跟随窗口。用 `--spectator 1` 可改到主屏。Linux 使用浏览器窗口。macOS 找不到指定显示器或无法打开原生窗口时，也会尝试用浏览器打开。可用终端里的 **Spectator** 链接重新打开跟随画面。在该窗口双击或按 **F** 切换全屏，按 **H** 隐藏或显示信息。操作 G1 时请切回 **Console**。

## 控制 G1

等到 **READY**，在 **Command** 模式输入 `L 0.5 0 0` 并按回车，让左手工具末端向前移动 0.5 厘米。按 **↑** 调出上一条指令供修改。等待输入时仿真暂停。动作执行期间预览画面先于实测数据更新，请看完下一份快照再操作。

距离用**厘米**，角度用**度**，夹爪开度用**毫米**。X 正向朝前，Y 正向朝左，Z 正向朝上。手部位移从实测工具中心点算起。HUA-Motion 使用当前骨盆坐标系。5-Point 以上一次参考骨盆正下方的地面点为原点，X 轴与参考骨盆朝向一致。

| 指令 | 效果 |
| --- | --- |
| `F10` | 前进 10 厘米。 |
| `A -5 3` | 后退 5 厘米并左移 3 厘米。 |
| `T-15` | 右转 15°。正值表示左转。 |
| `S5`、`S0` | 将下蹲深度设为 5 厘米，或恢复站立。HUA-Motion 下蹲后需先用 `S0` 站起，才能迈步或转身。 |
| `L x y z [roll pitch yaw]` | 移动左手工具末端。可选填绕固定轴的滚转角、俯仰角和偏航角。 |
| `R x y z [roll pitch yaw]` | 在 5-Point 中移动右手工具末端。例如 `R 0 0 2` 表示向上移动 2 厘米。 |
| `LC`、`LO` | 闭合或张开左夹爪。若要在同一条指令中请求移动和开合夹爪，在 `L` 指令末尾加 `C` 或 `O`。 |
| `END`、`ABORT reason` | 声明完成或记录放弃原因。两者都会结束本轮。 |

**Guide** 显示当前控制器的动作限制。下表列出单次指令的范围。控制器还会检查手臂能否到达目标以及落脚位置是否合适。

| 控制器 | 前进 `F` | 合成位移 `A` | 转向 `T` | 下蹲深度 `S` |
| --- | --- | --- | --- | --- |
| HUA-Motion | 50 厘米 | 15 厘米 | ±90° | 0–20.6 厘米 |
| 5-Point | 250 厘米 | 250 厘米 | ±95° | 从 0 到站立时骨盆高度减去 66 厘米，上限通常为 9.7 厘米 |

切换到 **Jog** 后，每次按键或点击按钮只微调一步。使用 5-Point 时，选择 **Left** 或 **Right** 即可查看并移动对应手腕。两种控制器都只支持开合左夹爪。

| 按键 | 动作 |
| --- | --- |
| W/S、A/D、Q/E | 前进／后退、左移／右移、左转／右转 |
| I/K、J/L、U/O | 所选手向前／后、左／右、上／下移动 |
| C/V | 闭合／张开左夹爪。在 5-Point 中先选中 **Left**。 |
| 1、2、3 | 选择 0.5 厘米／1°、2 厘米／5°（默认）或 8 厘米／15° |

## 确认动作是否到位

### HUA-Motion

- **短步和转向**　平移距离在 15 厘米以内时，控制台根据骨盆位移、估算速度和朝向减速纠偏。建议先试 2 厘米档，0.5 厘米档可能只让 G1 移动重心。转向时，控制台按方向和角度补偿偏差，仍以原始指令为目标计算误差。
- **手腕**　控制台根据运动峰值速度和关节速度限制安排动作时长，每段 0.2–5 秒，按 20 毫秒向上取整。预检使用关节读数和机器人自身模型。如果左肩会进一步压入躯干，控制台会拒绝这条指令。此时可尝试收回手臂或向外移动。与家具和物体之间的间距需通过相机画面确认。
- **夹爪**　发送 `L 2 0 1 C` 时，手腕先移动。如果移动触发下表的腕部偏差提醒，控制台会取消尚未开始的 1.7 秒夹爪动作。若想在闭爪前确认位置，可先发 `L 2 0 1`，看清画面后再发 `LC`。抓取后检查夹爪实测开度，以及物体是否随手一起移动。

### 5-Point

- 打开 **Details** 可逐项对比骨盆、左右手腕和左右脚踝的参考位姿（**Reference**）与实测位姿（**Measured**）。每行先列位置，单位为厘米，再列滚转角、俯仰角和偏航角，单位为度。各点的位置误差以毫米显示。腕部指令回执则按工具末端计算误差。
- 迈步与转向时双脚交替支撑。移动手腕或下蹲时，双脚踝的目标位姿保持不变。再次微调前先查看实测位置。
- 移动指令附带的夹爪开合属于同一动作，控制台在整条动作执行完后报告偏差。若要先检查是否对准，请将移动指令与 `LC` 分开发送。空夹后实测开度可能为负值。抬手前先核对画面和夹爪开度。

### 两种控制器的动作反馈

**READY** 表示可以输入指令。看到 **REJECTED** 后可修正指令。**PARTIAL** 可能表示动作受限、夹爪异常或触发了下表中的偏差提醒。请先查看实测结果，再决定如何修正。控制台不会自动重试。这些提醒不改变独立物理验收标准。

| 测量项 | 触发偏差提醒的条件 |
| --- | --- |
| 底盘平移 | 沿指令方向没有进展，或平面误差超过指令距离的 35%（阈值下限 3 毫米、上限 30 毫米）。 |
| 转向 | 未转动、转向相反，或角度误差超过指令角度的 30%（阈值下限 0.5°、上限 3°）。 |
| 手腕 | 沿指令平移方向没有进展，位置误差超过指令距离的 25%（阈值下限 3 毫米、上限 10 毫米），或姿态误差超过 3°。 |

## 停止或修正指令序列

勾选序列选项后，可用 `|` 连接最多 8 条指令。如果序列包含 `END` 或 `ABORT`，请将其放在最后。控制台先检查整行语法，再根据每一步的新观测执行动作。拒绝、部分执行或提交指令的控制页断连都会取消剩余步骤。跟随窗口无法维持指令序列。

点击 **Stop** 或按 **Esc** 会在当前动作结束后暂停并取消剩余步骤。HUA-Motion 还会取消尚未开始的独立夹爪动作。5-Point 会先完成当前动作附带的夹爪开合，再暂停。点击 **Resume** 后等待新输入。

## 给键盘操作员的说明

`--operator skydive` 仅在本轮记录中标注操作员类型，不会启动或连接智能体。加上 `--no-sequences` 可以限制为每次只提交一条指令。

```sh
hua-skydive --operator skydive --no-sequences
```

先说明是否允许查看跟随画面，再把下面的操作说明交给操作员。

> 通过可见的 HUA 控制台完成页面显示的目标。先阅读 Guide。在控制台的 Command 模式输入一条指令，按回车提交。查看反馈和相机画面，再决定下一步。如果指令被拒绝或只执行了一部分，依据实测结果修正。只查看允许使用的窗口。确认画面中目标已达成后输入 END。如果无法继续，输入 ABORT 并附上原因。

## 保存与复核

**Reset** 保存本轮并创建新场景。**End session** 保存并关闭服务。直接关闭标签页只会断开连接。请等终端完成独立物理复核和视频导出。

请妥善保管链接和本地日志。每轮目录 `runs/<session-directory>/<id>/` 可能包含目标、输入原文、微调按键、图像和反馈。分享前请检查 `events.jsonl`、`public/` 和 `replay.mp4`。可用 `--output` 指定新的会话目录。

只有 S1-A-T5 的 `verification.json` 包含 `passed` 判定。自定义目标只提供诊断。若要只读复核，将 `WORLD` 设为包含 `scene.json` 的目录，再运行以下命令。

```sh
hua-skydive-review "$WORLD" --check
```

也可使用等效的 Python 命令 `python -m hua.g1.skydive_review "$WORLD" --check`。

## 可选测试

激活虚拟环境后，在仓库根目录运行控制台测试，其中包括 MuJoCo 短步测试。完成五点式配置后，还可加上 `HUA_TEST_FIVE_POINT=1` 运行对应的原生录制复核测试。

```sh
HUA_TEST_G1=1 python -m unittest discover -s tests -p 'test_skydive*.py'
```

[浏览器测试](../tools/check_skydive_browser.cjs) 会重置并结束会话。用 `hua-skydive --operator automation --no-browser` 单独启动测试控制台。如需测试 5-Point，在启动命令中加上 `--controller five-point`。确保已安装 Chrome、Node.js 和 `playwright-core`。在另一个终端将 `URL` 设为完整的 Console 链接，在仓库根目录运行测试。

```sh
node tools/check_skydive_browser.cjs "$URL" runs/browser-test/screens
```

如需同时检查跟随画面，用 `hua-skydive --operator automation --no-browser --spectator` 启动专用测试会话。**Console** 和 **Spectator** 使用不同端口。分别将两个完整链接赋给 `URL` 和 `SPECTATOR_URL`，再运行以下命令。

```sh
node tools/check_skydive_browser.cjs "$URL" runs/browser-test/screens "$SPECTATOR_URL"
```
