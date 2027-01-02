# Topaz Video 1.8.0 中文化脚本 (macOS)

适用于 macOS 版 **Topaz Video 1.8.0**（`/Applications/Topaz Video.app`）的汉化工具。
只替换**展示文案**，不动逻辑键；模型品牌名 / 编码格式 / 色彩标准（Starlight、Proteus、H.265、BT709…）保持原样。

## ⚠️ 使用前须知

- 仅支持 **Topaz Video 1.8.0**（脚本会先检查版本，不符会直接中止，不会改坏 App）。
- 首次汉化会**自动备份**原版（生成 `backup_topaz_180/`），之后可随时一键还原。
- 修改 App 后必须**重新签名** —— 脚本已自动处理。
- 改完要**重启 Topaz Video** 才生效。
- 运行前请**先退出 Topaz Video**（正在运行会拒绝修改）。
- 写入 `/Applications` 需要登录密码，脚本会提示输入。

## 一键使用（推荐）

小白只需要记住两个文件，**双击即可**：

| 我想… | 双击这个文件 |
|---|---|
| 一键汉化 | `一键汉化.command` |
| 一键还原（恢复英文原版） | `一键还原.command` |

操作流程：

1. 退出 Topaz Video（⌘Q）
2. 双击 `一键汉化.command` → 输入**开机密码**（输入时屏幕不显示任何字符，输完按回车）→ 等它跑完
3. 按任意键关闭窗口，重新打开 Topaz Video，界面即为中文
4. 想恢复英文原版：双击 `一键还原.command`（同样输入密码）

说明：

- 双击后终端里会提示「开机密码:」并等你输入——这是脚本自动调用 `sudo` 申请管理员权限（`/Applications` 里的 App 属主是 root，写入需要权限），**不需要你手动敲 sudo**。
  输入时屏幕**不会显示任何字符**（连 `*` 都没有）是正常的，输完直接按回车。
- 首次汉化会自动先做备份，**不需要**手动跑 `backup.sh`。
- 重复运行是安全的：已经汉化过再点一次，会提示「已经汉化过了，本次没有任何改动」。
- 如果双击提示「无法打开，因为来自身份不明的开发者」：右键该文件 → 打开；
  或终端在本目录执行 `xattr -dr com.apple.quarantine .` 后再双击。

喜欢终端的话，等价命令是：

```bash
bash run.sh        # 一键汉化（首次自动备份）
bash restore.sh    # 一键还原
```

（App 装在别处时可用 `TOPAZ_APP="/path/to/Topaz Video.app" bash run.sh` 指定。）

### 为什么是 `.command` 不是 `.sh`？

两者**内容上没有任何区别**，都是普通的 bash 脚本。区别只在 Finder 双击时的处理方式：

| 扩展名 | Finder 里双击 |
|---|---|
| `.command` | macOS 默认关联 Terminal —— 双击自动开终端窗口并执行 ✅ |
| `.sh` | 没有默认关联程序 —— 双击不会执行（用编辑器打开，或弹「没有应用可打开」）❌ |

所以 `.command` 是 macOS 上「双击就能跑脚本」的标准做法，是给小白用的入口；真正干活的逻辑在 `run.sh` / `restore.sh` 里。
终端里两者完全等价：`bash 一键汉化.command` 和 `bash run.sh` 都能跑。

## 常见问题 (FAQ)

- **为什么要求输密码？输入时怎么没反应？**
  修改 `/Applications/Topaz Video.app` 需要管理员权限，脚本内部自动调用了 `sudo`，所以终端会停住等密码。
  输入时屏幕不显示任何字符（连 `*` 都没有）是正常的，输完直接按回车。
  如果 App 属主是你自己的用户（不需要提权），脚本会自动跳过密码直接跑。
- **提示「Topaz Video 正在运行」？**
  先完全退出 Topaz Video（在 App 里按 ⌘Q），再重新双击脚本。
- **跑完了界面还是英文？**
  必须完全退出并重新打开 Topaz Video（⌘Q 后重开）；首次重开会重建 QML 缓存，稍等几秒。
- **怎么知道汉化成功了？**
  结束时显示「🎉 汉化完成！本次共替换 N 处文案」；再跑一次会显示「已经汉化过了，本次没有任何改动」。
- **想还原 / 改坏了怎么办？**
  双击 `一键还原.command`，从首次汉化时自动生成的 `backup_topaz_180/` 恢复原版。

## 各文件说明

| 文件 | 作用 |
|---|---|
| `一键汉化.command` / `一键还原.command` | 双击入口（`.command` 才有 Finder 双击关联，内容就是普通 bash 脚本），内部调用 `run.sh` / `restore.sh` |
| `run.sh` | 一键汉化：环境/版本检查 → 首次自动备份 → 结构预检 → 4 步汉化 → 重签 → 结果汇总，全程中文提示 |
| `restore.sh` | 一键还原：用 `backup_topaz_180/` 的备份恢复原版 JSON + 二进制，清缓存并重签 |
| `backup.sh` | 备份原版 JSON + 二进制并生成 `restore.sh`（`run.sh` 首次运行时自动调用，也可手动跑） |
| `topaz_localize.py` | 汉化 `Resources/presets/*.json` 与 `Resources/models/*.json` 的展示字段（preset 名/描述、模型 displayName/gui.name/gui.desc、参数名与描述…） |
| `topaz_ui_localize.py` | 汉化**二进制内 zlib 压缩的 QML 源码块**（UI 主体文案：标签页、面板、对话框…）——解压→中文替换→去掉缩进→重压缩→写回→更新长度字段；放不下的用贪心算法取最优子集 |
| `topaz_plain_localize.py` | 汉化**明文 QML 块**的文案（`[4字节长度][QML文本]`，等长替换，中文 ≤ 原文用空格填充，装不下用 `topaz_ui_short.json` 的短译） |
| `topaz_catalog_localize.py` | 给 `CloudModelCatalog.qml` 打补丁：云端模型目录（app.topazlabs.com）返回的英文描述在 `JSON.parse` 后经 `_zh()` 映射成中文（Astra/Starlight 模型描述等）；可重复运行（幂等） |
| `topaz_ui_tr.json` | UI 文案翻译表（~820 条） |
| `topaz_ui_short.json` | 等长空间不足时的紧凑短译表 |
| `topaz_zh_CN_map.json` | presets/models JSON 的翻译表 |

每个 python 脚本都支持单独运行、`--dry-run` 先预览：

```bash
python3 topaz_ui_localize.py --dry-run
python3 topaz_ui_localize.py --apply
```

## 回滚

- 小白：双击 `一键还原.command`
- 终端：`bash restore.sh`
- 也可以直接用备份目录里生成的原始脚本：`bash backup_topaz_180/restore.sh`（支持 `--no-codesign`）

## 原理速览

Topaz Video 1.8.0 的 UI 用 QML 写成，但**没有本地化文件**（无 .qm/.ts/.strings）。
界面文本以三种形式嵌在主二进制 `Contents/MacOS/Topaz Video`（universal，x86_64+arm64，双份）里：

1. **明文 QML 块** `[4B len][qml text]`（含 `labelTexts` 等）
2. **zlib 压缩 QML 块** `[4B]+[4B uncompressed len][zlib stream]`（运行时主要读取）
3. **云端模型目录** API 返回的 description/subtitle（内存中，无缓存）→ 通过 patch `CloudModelCatalog.qml` 的 `_zh()` 映射

改完必须删 `~/Library/Caches/Topaz Labs LLC/Topaz Video/qmlcache/`（Qt QML 编译缓存）才能让新文案生效（脚本自动删）。

## 注意

- `run.sh` 调 `codesign --force --deep --sign -` 用的是本地 ad-hoc 签名；
  该 App 原本也是 ad-hoc 签名（无 TeamIdentifier），重签不影响授权（授权在
  `~/Library/Preferences/com.topazlabs.Topaz Video.plist`，与签名无关）。
- 汉化后 `codesign --verify --deep` 会通过（以新签名为准）。
- 需要 Python 3（系统自带 `/usr/bin/python3` 即可）。
- App 升级到其它版本后，汉化会随 App 更新被覆盖；新版本结构可能不同，脚本会检测版本并拒绝运行。
