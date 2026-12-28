# Isaac Clear ZH（以撒的结合 清晰中文高清字体与界面 Mod）

面向《以撒的结合：忏悔》与 REPENTOGON（忏悔龙）的混合高清中文字体与静态菜单文字层美化 Mod。

## 特性

| 部分 | 方案 |
|---|---|
| 小字、正文、EID 图鉴 | MiSans |
| 标题、拾取提示 | 霞鹜文楷 + MiSans 混合 |
| 静态菜单（主菜单、普通/里角色、难度、种子、统计、选项、暂停、挑战） | 9 组高清文字图层 |
| 模组新增角色 | 动态补充已解锁角色名称与初始道具说明 |
| 忏悔龙内置设置 | 新增「清晰中文」菜单，可独立开关 EID、拾取提示、模组角色说明，并调整 EID 字号（0.8 - 1.1） |

## 预览

![混合字体对比](previews/mixed-E.png)
![高清主菜单](previews/menu-type.png)
![拾取提示](previews/pickup-HD.png)

## 安装方法

1. 确保已安装 REPENTOGON（忏悔龙）与官方/忏悔龙简体中文包，且游戏语言设为简体中文。
2. 将本仓库中的 `clear_zh` 文件夹完整复制到游戏 `mods` 目录下（保持文件夹名为 `clear_zh`）：

   ```text
   <SteamLibrary>\steamapps\common\The Binding of Isaac Rebirth\mods\clear_zh
   ```

3. 启动游戏，在模组管理器中启用 **Clear Chinese** 并重启游戏。
4. 如使用 EID（External Item Descriptions），请在 EID 设置中选择中文字体。

## 冲突检查与菜单回退

使用 `manage.ps1` 检查与其他 Mod 的同路径资源冲突，或在与其他界面 Mod 冲突时单独关闭静态菜单（保留 EID 和拾取等动态高清文字）：

```powershell
# 检查同路径资源冲突
pwsh -NoProfile -File .\manage.ps1 Check -ModsPath "D:\SteamLibrary\steamapps\common\The Binding of Isaac Rebirth\mods"

# 关闭静态高清菜单（需先退出游戏）
pwsh -NoProfile -File .\manage.ps1 MenusOff -ModsPath "D:\SteamLibrary\steamapps\common\The Binding of Isaac Rebirth\mods"

# 恢复静态高清菜单（需先退出游戏）
pwsh -NoProfile -File .\manage.ps1 MenusOn -ModsPath "D:\SteamLibrary\steamapps\common\The Binding of Isaac Rebirth\mods"
```

## 说明

- `scripts/` 目录包含字库与界面图层生成脚本，供参考与二次构建（重新生成需自备 MiSans、霞鹜文楷 TTF 字体及解包后的原始游戏资源）。
- 部分里角色说明与第 45 号挑战保留原图；第三方 Mod 自绘贴图、独立字体和自定义菜单无法自动高清化。
