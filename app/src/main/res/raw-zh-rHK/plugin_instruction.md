Java Runtime 讓 AutoJs6 直接運行 Java 源碼: 在 AutoJs6 中運行 `.java` 文件時, 本插件用內置的 ECJ 3.26.0 編譯器 (Java 8) 與 D8 8.13.23 編譯源碼, 然後在本插件的獨立進程中執行. 腳本透過入口方法收到的 `context` 使用控制台, toast, 啟動應用與剪貼板等 AutoJs6 功能.

### 開始使用

1. 確認 AutoJs6 插件中心裏本插件已啟用.
2. 在 AutoJs6 中新建 `.java` 文件 (文件名可以任意), 寫一個實現 `AutoJsJvmEntry` 的入口類 `Main`, 示例見下文.
3. 照常運行該文件: AutoJs6 自動選用本插件編譯並執行, 輸出顯示在 AutoJs6 的控制台中.

### 主要功能

- **無需電腦**: 編譯器在手機上運行, 不需要 JDK 或 Android Studio 等工具.
- **獨立進程**: 編譯與執行都在本插件的進程中進行, 每次運行結束後進程即退出; 出錯不影響 AutoJs6 與其他腳本.
- **AutoJs6 功能**: `context` 提供控制台輸出, toast, 可被停止操作中斷的休眠, 啟動應用, 讀寫剪貼板與讀取腳本參數.
- **編譯緩存**: 源碼沒有變化時, 再次運行直接使用上次的編譯結果.
- **錯誤定位**: 編譯錯誤逐條顯示在控制台中, 帶有文件名與行列位置.
- **較新的類庫方法**: 在 Android 7.0 上也能使用 `java.time` 與部分較新的 Stream 方法; 設備不支援的方法在編譯時即報錯, 不會等到運行時才出錯.

### 在腳本中使用

入口類須為 public 類, 實現 `AutoJsJvmEntry` 並帶有 public 無參構造器, 類名預設為 `Main`:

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

本插件按 Java 8 編譯, 不支援 lambda 與方法引用, 請改用匿名類. 下面的片段寫在 `run` 方法中, 文件開頭需要 `import java.util.*;`:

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

- `run` 的返回值可以是 `null`, 布爾值, 數字, 字串, 以字串為鍵的 `Map`, 列表或數組, 其他對象不能作為返回值.
- 每次運行 (包括編譯) 預設最長 30 秒. 停止腳本時 `sleep` 會立即中斷; 耗時的循環中可以調用 `context.throwIfCancellationRequested()`, 讓腳本及時結束.
- 可用的類只有 Java 8 標準類庫, Android 7.0 (API 24) 的系統接口與 `context`; 不能引用 Maven 依賴或其他 JAR.

### 運行要求

- Android 7.0 或更高版本, AutoJs6 6.8.0 或更高版本.
- AutoJs6 與本插件須使用相同的簽名.
- 本插件不需要額外的權限.

### 常見問題

**編譯時出現與 lambda 或方法引用有關的錯誤**

運行環境不支援 lambda (`x -> ...`) 與方法引用 (`Foo::bar`), 請把它們改寫為匿名類, 寫法見上文示例.

**運行時提示 `JVM_SOURCE_PROVIDER_BUSY`**

本插件同一時間只運行一個 Java 腳本. 請等前一個腳本結束, 或先在 AutoJs6 中停止它, 然後再次運行.

**運行時提示 `JVM_SOURCE_TIMEOUT`**

本次運行超過了時限 (預設 30 秒, 包括編譯). 請縮短單次運行的耗時, 例如把大任務分成多次運行.

**運行時提示 `JVM_SOURCE_PROVIDER_DISABLED` 或 `JVM_SOURCE_PROVIDER_UNTRUSTED`**

前者表示本插件在插件中心被關閉, 請重新啟用; 後者表示本插件與 AutoJs6 的簽名不同, 請確認兩者來自同一發佈來源.

`context` 的全部方法見 [AutoJs6 文檔 > Java 運行時 (Java Runtime)](https://supermonster003.github.io/AutoJs6-Documentation/#/javaRuntime), 其他信息見 [項目主頁](https://github.com/SuperMonster003/AutoJs6-Plugin-Java-Runtime).
