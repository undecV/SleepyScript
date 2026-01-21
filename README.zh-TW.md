# SleepyScript

[English](./README.md) | [正體中文](./README.zh-TW.md)

我有一個怪癖就是睡覺的時候不喜歡關掉電腦。因為兩片烏漆墨黑還那麼大的黑幕，感覺非常的有壓迫感。

SleepyScript 是一組為 Windows 設計的「睡眠模式」自動化腳本，目標是在不關機的前提下，
讓電腦進入一個：🌙低亮度、🔇低噪聲、🧘低干擾螢幕內容 的狀態，適合作為床邊顯示或過夜待機用途。

> :warning: 注意：這個腳本提供了一個「應用範例／概念驗證／探究記錄」：
> 由於高度依賴硬體、第三方工具、安裝路徑與個人設定，無法直接在您的電腦上執行是預期之內的行為。

## TL;DR

由於 Windows 本身缺乏完整的系統層級控制介面，例如多螢幕亮度控制、原生風扇／效能模式的腳本化操作，
因此，大多數需求必須透過 第三方工具 + workaround 的方式實現，而這些工具又往往高度依賴硬體製造商與實作細節。

本 repository 的腳本示範了如何：整合多個第三方工具；以 PowerShell / AutoHotkey 串接；最終實現對 PC 軟硬體行為的自動化控制。

如果您對整體設計思路有興趣，請參閱 [我的部落格文章（正體中文）][windows-bedside-display]。

[windows-bedside-display]: https://undecv.github.io/blog/posts/windows-bedside-display/

## 使用說明

> :warning: 注意：在執行任何指令或腳本之前，請務必完整閱讀並修改腳本內容以符合您的環境。

### 1. 安裝所有依賴

- **Twinkle Tray** 是控制多螢幕亮度的實用程式。
- **G-Helper** 是第三方的，控制 ASUS 電腦效能／風扇設定的程式。
- **AutoHotkey** 用於觸發沒有 CLI 介面的程式（例如觸發 G-Helper 快速鍵）。
- 不常用的瀏覽器，例如 **Chrome Beta / Dev**，用來顯示床邊螢幕內容。
- 〔可選〕如果需要執行捷徑生成助手的話，會需要 Python 和相關的 package。

所有的軟體都可以通過 `winget` 安裝：

```powershell
winget install -e --id xanderfrangos.twinkletray
winget install -e --id seerge.g-helper
winget install -e --id Lexikos.AutoHotkey
winget install -e --id Google.Chrome.Dev
winget install -e --id Google.Chrome.Beta
```

### 2. 修改腳本

進入「睡眠模式」的 [./portal/batches/sleep.ps1][sleep.ps1] 的自動化控制腳本：

- 通過 Twinkle Tray 降低所有螢幕的亮度（設定為 `0`）。
- 觸發 G-Helper 快速鍵，降低風扇速度（設定為 `Silent` 模式）。
- 指定瀏覽器在不同螢幕上顯示網頁，並記錄其 PID 到暫存檔（供恢復腳本使用）。

退出「睡眠模式」的 [resume.ps1][resume.ps1] 自動化控制腳本：

- 通過 Twinkle Tray 提高所有螢幕的亮度（設定為 `100`）。
- 通過 AHK 觸發 G-Helper 快速鍵，提高風扇速度（設定為 `Balanced` 模式）。
- 根據暫存檔記錄的 PID 關閉指定的瀏覽器。

[sleep.ps1]: ./portal/batches/sleep.ps1
[resume.ps1]: ./portal/batches/resume.ps1

對應的 `*.bat` 用於繞過執行策略執行 `*.ps1` 腳本。

#### 已知困難和限制

1. Twinkle Tray 不一定支援所有螢幕，尤其是老掉牙的 VGA 界面的螢幕（？）。
    - 但如果您真的遇到這個問題，您大概也真的該換螢幕了。
1. 可能是由於安全性等原因，風扇／效能控制高度依賴製造商，多數原廠工具無法被腳本化。
    - G-Helper 是「第三方」替代，僅適用於 ASUS 電腦。
    - 其他品牌需自行尋找替代方案，通常非常的困難。
1. G-Helper 會用到 `F17` 按鍵，無法通過系統原生的 `SendKeys()` 觸發，需要改用 AHK 觸發。
    - `resume.ps1` 中，會在暫存資料夾中建立暫存 AHK 腳本，執行後刪除。
1. Chrome 可以指定在哪個螢幕上顯示（即視窗位置）：
    - 以畫素為單位，「主螢幕的左上角」是「原點`(0,0)`」。
    - 例如：我的兩個 FHD (1920×1080) 螢幕，副螢幕在左手邊，主螢幕在右手邊，
      則副螢幕原點是 `(-1920,0)`，主螢幕原點是 `(0,0)`。

### 3. 執行捷徑生成助手

[`./scripts/portal.py`](./scripts/portal.py) 提供了一個用於生成對應的 Windows 捷徑的 Python 腳本。
建立 Python 環境後，依照腳本內說明修改設定即可。

觸發過程：〔捷徑〕→〔BAT 腳本〕→〔PS1 腳本〕

### 4. 執行腳本

由於 Windows 的設計，捷徑的快速鍵有作用範圍的限制且常常莫名其妙地失效：
具體來說，將有指定快速鍵的捷徑放在桌布上的話，快速鍵僅在「桌面有焦點」時生效，
例如，以範例中的設定：
最便捷的觸發方式就是 `Win + D` 返回桌面後再 `Ctrl + Shift + Alt + R` 觸發捷徑。
