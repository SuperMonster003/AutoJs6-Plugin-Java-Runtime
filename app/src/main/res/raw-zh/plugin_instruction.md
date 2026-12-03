Java Runtime 让 AutoJs6 直接运行 Java 源码: 在 AutoJs6 中运行 `.java` 文件时, 本插件用内置的 ECJ 3.26.0 编译器 (Java 8) 与 D8 8.13.23 编译源码, 然后在本插件的独立进程中执行. 脚本通过入口方法收到的 `context` 使用控制台, toast, 启动应用与剪贴板等 AutoJs6 功能.

### 开始使用

1. 确认 AutoJs6 插件中心里本插件已启用.
2. 在 AutoJs6 中新建 `.java` 文件 (文件名可以任意), 写一个实现 `AutoJsJvmEntry` 的入口类 `Main`, 示例见下文.
3. 照常运行该文件: AutoJs6 自动选用本插件编译并执行, 输出显示在 AutoJs6 的控制台中.

### 主要功能

- **无需电脑**: 编译器在手机上运行, 不需要 JDK 或 Android Studio 等工具.
- **独立进程**: 编译与执行都在本插件的进程中进行, 每次运行结束后进程即退出; 出错不影响 AutoJs6 与其他脚本.
- **AutoJs6 功能**: `context` 提供控制台输出, toast, 可被停止操作中断的休眠, 启动应用, 读写剪贴板与读取脚本参数.
- **编译缓存**: 源码没有变化时, 再次运行直接使用上次的编译结果.
- **错误定位**: 编译错误逐条显示在控制台中, 带有文件名与行列位置.
- **较新的类库方法**: 在 Android 7.0 上也能使用 `java.time` 与部分较新的 Stream 方法; 设备不支持的方法在编译时即报错, 不会等到运行时才出错.

### 在脚本中使用

入口类须为 public 类, 实现 `AutoJsJvmEntry` 并带有 public 无参构造器, 类名默认为 `Main`:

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

本插件按 Java 8 编译, 不支持 lambda 与方法引用, 请改用匿名类. 下面的片段写在 `run` 方法中, 文件开头需要 `import java.util.*;`:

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

- `run` 的返回值可以是 `null`, 布尔值, 数字, 字符串, 以字符串为键的 `Map`, 列表或数组, 其他对象不能作为返回值.
- 每次运行 (包括编译) 默认最长 30 秒. 停止脚本时 `sleep` 会立即中断; 耗时的循环中可以调用 `context.throwIfCancellationRequested()`, 让脚本及时结束.
- 可用的类只有 Java 8 标准类库, Android 7.0 (API 24) 的系统接口与 `context`; 不能引用 Maven 依赖或其他 JAR.

### 运行要求

- Android 7.0 或更高版本, AutoJs6 6.8.0 或更高版本.
- AutoJs6 与本插件须使用相同的签名.
- 本插件不需要额外的权限.

### 常见问题

**编译时出现与 lambda 或方法引用有关的错误**

运行环境不支持 lambda (`x -> ...`) 与方法引用 (`Foo::bar`), 请把它们改写为匿名类, 写法见上文示例.

**运行时提示 `JVM_SOURCE_PROVIDER_BUSY`**

本插件同一时间只运行一个 Java 脚本. 请等前一个脚本结束, 或先在 AutoJs6 中停止它, 然后再次运行.

**运行时提示 `JVM_SOURCE_TIMEOUT`**

本次运行超过了时限 (默认 30 秒, 包括编译). 请缩短单次运行的耗时, 例如把大任务分成多次运行.

**运行时提示 `JVM_SOURCE_PROVIDER_DISABLED` 或 `JVM_SOURCE_PROVIDER_UNTRUSTED`**

前者表示本插件在插件中心被关闭, 请重新启用; 后者表示本插件与 AutoJs6 的签名不同, 请确认两者来自同一发布来源.

`context` 的全部方法见 [AutoJs6 文档 > Java 运行时 (Java Runtime)](https://supermonster003.github.io/AutoJs6-Documentation/#/javaRuntime), 其他信息见 [项目主页](https://github.com/SuperMonster003/AutoJs6-Plugin-Java-Runtime).
