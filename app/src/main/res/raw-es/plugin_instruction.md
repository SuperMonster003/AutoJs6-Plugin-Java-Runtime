Java Runtime permite que AutoJs6 ejecute directamente código fuente Java: cuando ejecuta un archivo `.java` en AutoJs6, este plugin lo compila con el compilador ECJ 3.26.0 integrado (Java 8) y D8 8.13.23, y luego lo ejecuta en el proceso independiente de este plugin. Mediante el `context` que recibe el método de entrada, el script usa funciones de AutoJs6 como la consola, los toasts, el inicio de aplicaciones y el portapapeles.

### Primeros pasos

1. Compruebe que este plugin está activado en el Centro de plugins de AutoJs6.
2. Cree un archivo `.java` en AutoJs6 (el nombre del archivo es libre) y escriba una clase de entrada `Main` que implemente `AutoJsJvmEntry`; vea el ejemplo más abajo.
3. Ejecute el archivo como de costumbre: AutoJs6 elige automáticamente este plugin para compilarlo y ejecutarlo, y la salida aparece en la consola de AutoJs6.

### Funciones principales

- **Sin ordenador**: el compilador se ejecuta en el teléfono, así que no hacen falta JDK, Android Studio ni otras herramientas.
- **Proceso independiente**: la compilación y la ejecución ocurren en el proceso de este plugin, que termina después de cada ejecución; los errores no afectan a AutoJs6 ni a otros scripts.
- **Funciones de AutoJs6**: `context` ofrece salida de consola, toasts, una espera que la acción de detener puede interrumpir, inicio de aplicaciones, lectura y escritura del portapapeles y los argumentos del script.
- **Caché de compilación**: si el código fuente no ha cambiado, una nueva ejecución reutiliza el resultado de la compilación anterior.
- **Errores localizados**: los errores de compilación aparecen uno por uno en la consola, con el nombre del archivo, la línea y la columna.
- **Métodos de biblioteca recientes**: `java.time` y algunos métodos Stream recientes también funcionan en Android 7.0; los métodos que el dispositivo no admite se indican al compilar en lugar de fallar al ejecutar.

### Uso en scripts

La clase de entrada debe ser una clase public que implemente `AutoJsJvmEntry` y tenga un constructor public sin argumentos; se llama `Main` de forma predeterminada:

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

Este plugin compila Java 8 y no admite lambdas ni referencias a métodos, así que use clases anónimas en su lugar. El fragmento siguiente va dentro del método `run`, y el archivo necesita `import java.util.*;` al principio:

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

- `run` puede devolver `null`, un booleano, un número, una cadena, un `Map` con claves de cadena, una lista o un array; no se pueden devolver otros objetos.
- Cada ejecución (incluida la compilación) dura como máximo 30 segundos de forma predeterminada. Al detener el script, `sleep` se interrumpe de inmediato; los bucles largos pueden llamar a `context.throwIfCancellationRequested()` para que el script termine a tiempo.
- Solo están disponibles la biblioteca estándar de Java 8, las API del sistema de Android 7.0 (API 24) y `context`; no se pueden usar dependencias de Maven ni otros JAR.

### Requisitos

- Android 7.0 o posterior y AutoJs6 6.8.0 o posterior.
- AutoJs6 y este plugin deben estar firmados con la misma firma.
- Este plugin no necesita permisos adicionales.

### Preguntas frecuentes

**Errores de compilación relacionados con lambdas o referencias a métodos**

Las lambdas (`x -> ...`) y las referencias a métodos (`Foo::bar`) no se admiten en tiempo de ejecución. Reescríbalas como clases anónimas, como en el ejemplo anterior.

**La ejecución indica `JVM_SOURCE_PROVIDER_BUSY`**

Este plugin ejecuta un solo script Java a la vez. Espere a que termine el script anterior o deténgalo primero en AutoJs6, y vuelva a ejecutar.

**La ejecución indica `JVM_SOURCE_TIMEOUT`**

La ejecución superó su límite de tiempo (30 segundos de forma predeterminada, incluida la compilación). Acorte cada ejecución, por ejemplo dividiendo una tarea grande en varias ejecuciones.

**La ejecución indica `JVM_SOURCE_PROVIDER_DISABLED` o `JVM_SOURCE_PROVIDER_UNTRUSTED`**

El primero significa que este plugin está desactivado en el Centro de plugins: actívelo de nuevo. El segundo significa que este plugin y AutoJs6 tienen firmas distintas: asegúrese de que ambos procedan de la misma fuente de publicación.

Todos los métodos de `context` están en [Documentación de AutoJs6 > Java Runtime](https://supermonster003.github.io/AutoJs6-Documentation/#/javaRuntime); más información en la [página del proyecto](https://github.com/SuperMonster003/AutoJs6-Plugin-Java-Runtime).
