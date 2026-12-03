Java Runtime 讓 AutoJs6 直接執行 Java 原始碼: 在 AutoJs6 中執行 `.java` 檔案時, 本外掛用內建的 ECJ 3.26.0 編譯器 (Java 8) 與 D8 8.13.23 編譯原始碼, 然後在本外掛的獨立行程中執行. 指令碼透過進入點方法收到的 `context` 使用主控台, toast, 啟動應用程式與剪貼簿等 AutoJs6 功能.

### 開始使用

1. 確認 AutoJs6 外掛中心裡本外掛已啟用.
2. 在 AutoJs6 中新增 `.java` 檔案 (檔名可以任意), 寫一個實作 `AutoJsJvmEntry` 的進入點類別 `Main`, 範例見下文.
3. 照常執行該檔案: AutoJs6 自動選用本外掛編譯並執行, 輸出顯示在 AutoJs6 的主控台中.

### 主要功能

- **不需電腦**: 編譯器在手機上執行, 不需要 JDK 或 Android Studio 等工具.
- **獨立行程**: 編譯與執行都在本外掛的行程中進行, 每次執行結束後行程即結束; 出錯不影響 AutoJs6 與其他指令碼.
- **AutoJs6 功能**: `context` 提供主控台輸出, toast, 可被停止操作中斷的休眠, 啟動應用程式, 讀寫剪貼簿與讀取指令碼參數.
- **編譯快取**: 原始碼沒有變化時, 再次執行直接使用上次的編譯結果.
- **錯誤定位**: 編譯錯誤逐條顯示在主控台中, 附有檔名與行列位置.
- **較新的類別庫方法**: 在 Android 7.0 上也能使用 `java.time` 與部分較新的 Stream 方法; 裝置不支援的方法在編譯時即報錯, 不會等到執行時才出錯.

### 在指令碼中使用

進入點類別須為 public 類別, 實作 `AutoJsJvmEntry` 並具有 public 無參數建構子, 類別名稱預設為 `Main`:

```java
import org.autojs.plugin.jvmsource.api.AutoJsJvmEntry;
import org.autojs.plugin.jvmsource.api.JvmScriptContext;

public final class Main implements AutoJsJvmEntry {
    @Override
    public Object run(JvmScriptContext context) throws Exception {
        context.console().log("Hello from Java");
        context.toast("AutoJs6 Java Runtime");
        context.sleep(500L);
        return 42;
    }
}
```

本外掛按 Java 8 編譯, 不支援 lambda 與方法參考, 請改用匿名類別. 下面的片段寫在 `run` 方法中, 檔案開頭需要 `import java.util.*;`:

```java
List<String> names = new ArrayList<String>(Arrays.asList("b", "a"));
Collections.sort(names, new Comparator<String>() {
    @Override
    public int compare(String left, String right) {
        return left.compareTo(right);
    }
});
context.console().log(names.toString());
```

- `run` 的傳回值可以是 `null`, 布林值, 數字, 字串, 以字串為鍵的 `Map`, 清單或陣列, 其他物件不能作為傳回值.
- 每次執行 (包括編譯) 預設最長 30 秒. 停止指令碼時 `sleep` 會立即中斷; 耗時的迴圈中可以呼叫 `context.throwIfCancellationRequested()`, 讓指令碼及時結束.
- 可用的類別只有 Java 8 標準類別庫, Android 7.0 (API 24) 的系統介面與 `context`; 不能引用 Maven 相依項目或其他 JAR.

### 執行需求

- Android 7.0 或更高版本, AutoJs6 6.8.0 或更高版本.
- AutoJs6 與本外掛須使用相同的簽章.
- 本外掛不需要額外的權限.

### 常見問題

**編譯時出現與 lambda 或方法參考有關的錯誤**

執行環境不支援 lambda (`x -> ...`) 與方法參考 (`Foo::bar`), 請把它們改寫為匿名類別, 寫法見上文範例.

**執行時提示 `JVM_SOURCE_PROVIDER_BUSY`**

本外掛同一時間只執行一個 Java 指令碼. 請等前一個指令碼結束, 或先在 AutoJs6 中停止它, 然後再次執行.

**執行時提示 `JVM_SOURCE_TIMEOUT`**

本次執行超過了時限 (預設 30 秒, 包括編譯). 請縮短單次執行的耗時, 例如把大任務分成多次執行.

**執行時提示 `JVM_SOURCE_PROVIDER_DISABLED` 或 `JVM_SOURCE_PROVIDER_UNTRUSTED`**

前者表示本外掛在外掛中心被關閉, 請重新啟用; 後者表示本外掛與 AutoJs6 的簽章不同, 請確認兩者來自同一發布來源.

`context` 的全部方法見 [AutoJs6 文件 > Java 執行階段 (Java Runtime)](https://supermonster003.github.io/AutoJs6-Documentation/#/javaRuntime), 其他資訊見 [專案首頁](https://github.com/SuperMonster003/AutoJs6-Plugin-Java-Runtime).
