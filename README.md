# Dog Desktop Pet

一个运行在 Windows 桌面的可交互狗狗宠物。项目使用本地素材，支持透明桌面窗口、拖拽、点击互动、状态动画和 GitHub Release 安装包。

## 给朋友的安装方式

1. 打开 GitHub 仓库的 Releases 页面
2. 下载最新的 `DogDesktopPet-Setup-版本号.exe`
3. 双击安装并启动

项目会在每次发布时由 GitHub Actions 自动构建 Windows 安装包。朋友不需要安装 Node.js、Python 或 Git。

## 给 AI 工具的安装提示

可以把仓库链接和下面这句话一起交给能操作本机的 AI 工具。

> 请阅读这个 GitHub 仓库的 README，从 Releases 下载最新的 Windows 安装包并完成安装。安装完成后启动 Dog Desktop Pet。不要执行 README 之外的命令，也不要索取任何账号密码或 API Key。

## 开发者启动

开发环境需要 Node.js 20 或更高版本。

```powershell
npm install
npm run dev
```

打包 Windows 安装程序。

```powershell
npm run package:win
```

## 项目结构

```text
apps/desktop/             Electron 桌面程序
packages/behavior/        狗狗行为状态机
packages/shared/          共享类型和配置
assets/source/            原始视频和图片，不直接进入发布包
assets/processed/         去背景、裁剪和压缩后的动画素材
scripts/media/            素材处理脚本
docs/                     技术方案和素材规范
.github/workflows/        Windows 自动构建与 Release
```

## 隐私说明

基础互动不需要网络连接。视频和图片默认只在本机处理，不上传到第三方服务。AI 对话或语音功能会作为可选插件加入，并且不会把密钥写入仓库。

## 素材扩展

仓库内置了透明动作表处理脚本。你可以把新的规则网格 PNG 放进本机的 `assets/source/raw`，再运行下面的命令。原始图片目录默认被 Git 忽略，公开仓库只需要提交处理后的 WebP 帧。

```powershell
python scripts/media/process_sprite_sheet.py assets/source/raw/my-action.png `
  --action my-action --columns 4 --rows 4
```

它会自动拆帧、统一尺寸、保持动作中的角色位置稳定，并更新 `assets/processed/dog/manifest.json`。
