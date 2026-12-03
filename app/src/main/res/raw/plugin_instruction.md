Java Runtime lets AutoJs6 run Java source code directly: when you run a `.java` file in AutoJs6, this plugin compiles it with the built-in ECJ 3.26.0 compiler (Java 8) and D8 8.13.23, then runs it in this plugin's separate process. Through the `context` that the entry method receives, the script uses AutoJs6 features such as the console, toasts, app launching and the clipboard.

### Getting started

1. Make sure this plugin is enabled in the AutoJs6 Plugin Center.
2. Create a `.java` file in AutoJs6 (any file name works) and write an entry class `Main` that implements `AutoJsJvmEntry`; see the example below.
3. Run the file as usual: AutoJs6 picks this plugin automatically to compile and run it, and the output appears in the AutoJs6 console.

### Main features

- **No computer needed**: the compiler runs on the phone, so no JDK, Android Studio or other tools are required.
- **Separate process**: compilation and execution happen in this plugin's process, which exits after each run; errors do not affect AutoJs6 or other scripts.
- **AutoJs6 features**: `context` provides console output, toasts, sleeping that the stop action can interrupt, app launching, clipboard reading and writing, and script arguments.
- **Compile cache**: when the source has not changed, running it again reuses the previous compile result.
- **Error locations**: compile errors are listed one by one in the console with the file name, line and column.
- **Newer library methods**: `java.time` and some newer Stream methods also work on Android 7.0; methods the device does not support are reported at compile time instead of failing at run time.

### Using it in scripts

The entry class must be a public class that implements `AutoJsJvmEntry` and has a public no-argument constructor; its name is `Main` by default:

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

This plugin compiles Java 8 and does not support lambdas or method references, so use anonymous classes instead. The snippet below goes inside the `run` method, and the file needs `import java.util.*;` at the top:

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

- `run` can return `null`, a boolean, a number, a string, a `Map` with string keys, a list or an array; other objects cannot be returned.
- Each run (compilation included) lasts at most 30 seconds by default. When the script is stopped, `sleep` is interrupted at once; long loops can call `context.throwIfCancellationRequested()` so that the script ends promptly.
- Only the Java 8 standard library, the Android 7.0 (API 24) system APIs and `context` are available; Maven dependencies and other JARs cannot be used.

### Requirements

- Android 7.0 or later and AutoJs6 6.8.0 or later.
- AutoJs6 and this plugin must be signed with the same signature.
- This plugin needs no extra permission.

### FAQ

**Compile errors about lambdas or method references**

Lambdas (`x -> ...`) and method references (`Foo::bar`) are not supported at run time. Rewrite them as anonymous classes, as in the example above.

**The run reports `JVM_SOURCE_PROVIDER_BUSY`**

This plugin runs only one Java script at a time. Wait for the previous script to finish, or stop it in AutoJs6 first, then run again.

**The run reports `JVM_SOURCE_TIMEOUT`**

The run went over its time limit (30 seconds by default, compilation included). Shorten each run, for example by splitting a large task into several runs.

**The run reports `JVM_SOURCE_PROVIDER_DISABLED` or `JVM_SOURCE_PROVIDER_UNTRUSTED`**

The first means this plugin is turned off in the Plugin Center; enable it again. The second means this plugin and AutoJs6 have different signatures; make sure both come from the same release source.

See [AutoJs6 documentation > Java Runtime](https://supermonster003.github.io/AutoJs6-Documentation/#/javaRuntime) for every method of `context`, and the [project homepage](https://github.com/SuperMonster003/AutoJs6-Plugin-Java-Runtime) for more information.
