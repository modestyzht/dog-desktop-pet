# 素材处理规范

## 需要的输入

原始素材已放入本机的 `assets/source/raw`，包括正面、侧面、背面、坐下、趴卧照片和两段视频。后续可以继续补充一段侧身连续行走视频，用来制作更自然的 `walk` 动画。

目前新增了一张 4×3 的 AI 行走精灵图。它已经被拆成 12 帧，完成去网格、去背景和统一画布，并接入 `walk` 动作。第一张 AI 正面图适合作为角色参考，第三张带衣服的九宫格可以作为独立服装版本保存，暂时没有和原始服装动作混用。

现在还加入了两张透明动作表。`斗牛犬眨眼舔鼻动作表.png` 被处理为 16 帧 `blink` 动作，`打盹哈欠循环.png` 被处理为 16 帧 `sleep` 循环。`blink` 会在空闲时偶尔自动播放，`sleep` 会在托盘或右键菜单选择休息后循环播放。

原始素材放在本目录后，不直接提交到公共仓库，除非已经确认可以公开分享。

## 处理流程

1. 用 FFmpeg 抽取视频帧
2. 使用本地抠像模型去除背景
3. 统一裁剪到相同画布和基线
4. 删除抖动、遮挡和重复帧
5. 按动作分组并压缩为 WebP 或 PNG
6. 生成动画清单和预览图
7. 在桌宠里通过动画名称加载

## 批量加入新的动作表

后续只要保持透明背景和规则网格，就可以复用通用脚本。原图放在本机的 `assets/source/raw`，例如 4×4 动作表可以这样处理。

```powershell
python scripts/media/process_sprite_sheet.py assets/source/raw/my-action.png `
  --action my-action --columns 4 --rows 4
```

脚本会按行从左到右拆帧，使用整组帧的共同边界保持角色位置稳定，输出到 `assets/processed/dog/my-action/`，并自动更新 `manifest.json`。如果动作需要在程序里触发，再把动作名加入 `DogState` 和对应的帧间隔即可。

## 素材命名

```text
assets/processed/dog/idle/idle-0001.webp
assets/processed/dog/walk-left/walk-left-0001.webp
assets/processed/dog/walk-right/walk-right-0001.webp
assets/processed/dog/happy/happy-0001.webp
assets/processed/dog/pet/pet-0001.webp
```

## 质量要求

- 每帧保留透明背景
- 狗狗脚底在同一条基线上
- 角色主体高度统一
- 动画帧率优先使用 12 到 18 FPS
- 单帧尽量控制在 200 KB 以内
- 发布包内不包含原始视频

## 关于 Live2D

真实狗视频更适合使用去背景序列帧。Live2D 需要重新绘制和绑定可变形部件，适合后续制作卡通化角色版本。
