中文|[English](README.md)
# 概要

本项目基于 MIMO API，将教师输入的文本按段落合成为音频，支持设置合成限流和段落间隔，输出为 WAV 文件。

# 环境要求

1. 支持 Windows，其他系统尚未验证。

2. 运行前需要安装依赖：

```bash
pip install -r requirements.txt
```

3. 这个项目需要网络连接。

4. 运行 `main.py` 启动软件。

5. 软件界面同时使用 tkinter 和 PyQt5。Windows 自带 tkinter；Linux 可能需要安装 `python3-tk`。

# 使用示例

1. 在根目录下创建 `.env` 文件，写入 `MIMO_API_KEY=你的MIMO_API_KEY`。<font color=red>打包后的软件也需要此文件，并放在与 `.exe` 相同的目录下。</font>

> .env 作为外部文件放在 .exe /.py同目录

2. 启动软件，会看到菜单界面：

![菜单界面](docs/images/菜单.png)

## 生成音频

3. 点击“生成音频”，会看到合成界面：

![合成音频界面](docs/images/合成音频.png)

在文本框中输入要合成的文本，并用两个空格分隔不同段落；然后设置“单词间隔时间”与“合成限流”（每秒最多合成的文件数），最后点击 `OK` 开始生成。

4. 输出文件为根目录下的 `test_output.wav`。

## 跟读播放

1. 在菜单中点击“跟读朗诵”，会看到跟读播放界面：

![跟读播放界面](docs/images/跟读播放.png)

在文本框中输入内容，并用两个空格分隔要逐段朗读的文本；设置段落间隔后，点击“开始朗读”。

2. 朗读过程中可以点击“暂停”“继续”“上一个”或“下一个”来控制播放。

# 项目细则

1. 运行项目时会生成 `Audio` 文件夹，用于存放合成音频缓存。若文件夹占用过大，可以删除它；删除后再次生成可能会变慢。

> 1. 删除缓存后，重新生成 `test_output.wav` 时需要再次请求 TTS。
> 2. `Audio` 文件夹可以安全删除。
> 3. 该文件夹用于存储拼接 `test_output.wav` 所需的音频文件。

2. 输出文件是根目录下的 `test_output.wav`；打包后的输出文件位于 `main.exe` 的同目录下。<font color=red>重复生成时，原文件会被覆盖。</font>

# 常见问题 / 故障排查

## 提示 API Key 无效怎么办

重新申请API、检测格式是否正确、检查 .env 文件名、变量名大小写、路径、空格、余额、base_url、网络/代理

## 合成失败 / 限流怎么办

 重新运行软件试试

## 没有生成 `test_output.wav`

检测是否有文件读写权限、是否成功合成段落、`Audio` 是否为空、输出文件是否被占用，以及目录是否可写。

## 中文乱码 / 路径有空格

未测试

## 删除 `Audio` 后重新生成很慢

检测网络后重试。删除缓存会重新请求 TTS，可能再次消耗 token。

# 项目结构

```
.
├── main.py
├── synthesized_recording.py
├── Ui_synthesized_recording.py
├── Lead_reading.py
├── on.py
├── requirements.txt
├── .env
├── Audio/ #缓存目录
├── LICENSE
├── .gitignore
├── docs/images/
└── test_output.wav #输出文件
```

# 许可证 (License)

本项目采用 [GNU General Public License v3.0](LICENSE) 协议开源。
Copyright (C) 2026 李天月。

# 赞助

如果这个项目对你有帮助，欢迎自愿赞助支持维护。

> 赞助属于自愿捐赠，不代表购买服务，不影响本项目继续以 GNU GPL v3.0 开源，也不构成额外担保或优先支持承诺。

- 微信打赏：[![点击查看](docs/images/打赏.png)](https://cdn.luogu.com.cn/upload/image_hosting/58bf46x8.webp)
- 微信转账：[![点击查看](docs/images/收款.png)](https://cdn.luogu.com.cn/upload/image_hosting/j21fsygr.webp)

收款码图片仅用于自愿赞助，请注意个人信息公开风险。

## Star History

<a href="https://www.star-history.com/?repos=2416333938%2Ftts_audio&type=date&legend=top-left">
 <picture>
   <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/chart?repos=2416333938/tts_audio&type=date&theme=dark&legend=top-left" />
   <source media="(prefers-color-scheme: light)" srcset="https://api.star-history.com/chart?repos=2416333938/tts_audio&type=date&legend=top-left" />
   <img alt="Star History Chart" src="https://api.star-history.com/chart?repos=2416333938/tts_audio&type=date&legend=top-left" />
 </picture>
</a>