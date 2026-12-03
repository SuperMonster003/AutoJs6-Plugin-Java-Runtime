Java Runtime은 AutoJs6가 Java 소스 코드를 바로 실행하게 합니다. AutoJs6에서 `.java` 파일을 실행하면 이 플러그인이 내장된 ECJ 3.26.0 컴파일러 (Java 8) 와 D8 8.13.23을 사용해 소스 코드를 컴파일한 다음 이 플러그인의 별도 프로세스에서 실행합니다. 스크립트는 진입 메서드가 받는 `context`를 통해 콘솔, toast, 앱 실행, 클립보드 등 AutoJs6 기능을 사용합니다.

### 시작하기

1. AutoJs6 플러그인 센터에서 이 플러그인이 활성화되어 있는지 확인합니다.
2. AutoJs6에서 `.java` 파일을 새로 만들고 (파일 이름은 자유입니다) `AutoJsJvmEntry`를 구현하는 진입 클래스 `Main`을 작성합니다. 예시는 아래를 참고하세요.
3. 평소처럼 파일을 실행합니다. AutoJs6가 이 플러그인을 자동으로 선택해 컴파일하고 실행하며, 출력은 AutoJs6 콘솔에 표시됩니다.

### 주요 기능

- **컴퓨터 불필요**: 컴파일러가 휴대폰에서 실행되므로 JDK나 Android Studio 같은 도구가 필요 없습니다.
- **별도 프로세스**: 컴파일과 실행은 이 플러그인의 프로세스에서 이루어지며, 프로세스는 실행이 끝날 때마다 종료됩니다. 오류가 나도 AutoJs6와 다른 스크립트에 영향을 주지 않습니다.
- **AutoJs6 기능**: `context`는 콘솔 출력, toast, 중지 동작으로 중단할 수 있는 대기, 앱 실행, 클립보드 읽기와 쓰기, 스크립트 인수를 제공합니다.
- **컴파일 캐시**: 소스 코드가 바뀌지 않았으면 다시 실행할 때 이전 컴파일 결과를 그대로 사용합니다.
- **오류 위치 표시**: 컴파일 오류는 파일 이름과 줄, 열 위치와 함께 콘솔에 하나씩 표시됩니다.
- **최신 라이브러리 메서드**: Android 7.0에서도 `java.time`과 일부 최신 Stream 메서드를 쓸 수 있습니다. 기기가 지원하지 않는 메서드는 실행 중에 실패하지 않고 컴파일할 때 오류로 알려 줍니다.

### 스크립트에서 사용하기

진입 클래스는 `AutoJsJvmEntry`를 구현하고 public 인수 없는 생성자를 가진 public 클래스여야 하며, 이름은 기본적으로 `Main`입니다:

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

이 플러그인은 Java 8로 컴파일하며 람다와 메서드 참조를 지원하지 않으므로 대신 익명 클래스를 사용하세요. 아래 코드 조각은 `run` 메서드 안에 쓰며, 파일 맨 앞에 `import java.util.*;`가 필요합니다:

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

- `run`은 `null`, 불리언, 숫자, 문자열, 문자열 키를 쓰는 `Map`, 리스트, 배열을 반환할 수 있으며 그 밖의 객체는 반환할 수 없습니다.
- 한 번의 실행 (컴파일 포함) 은 기본적으로 최대 30초입니다. 스크립트를 중지하면 `sleep`은 즉시 중단됩니다. 오래 걸리는 반복문에서는 `context.throwIfCancellationRequested()`를 호출해 스크립트가 제때 끝나게 할 수 있습니다.
- 사용할 수 있는 것은 Java 8 표준 라이브러리, Android 7.0 (API 24) 시스템 API, `context`뿐이며 Maven 의존성이나 다른 JAR는 사용할 수 없습니다.

### 요구 사항

- Android 7.0 이상, AutoJs6 6.8.0 이상.
- AutoJs6와 이 플러그인은 같은 서명을 사용해야 합니다.
- 이 플러그인은 추가 권한이 필요하지 않습니다.

### 자주 묻는 질문

**람다나 메서드 참조와 관련된 컴파일 오류가 나는 경우**

람다 (`x -> ...`) 와 메서드 참조 (`Foo::bar`) 는 실행 환경에서 지원하지 않습니다. 위 예시처럼 익명 클래스로 바꿔 쓰세요.

**실행 시 `JVM_SOURCE_PROVIDER_BUSY`가 표시되는 경우**

이 플러그인은 한 번에 하나의 Java 스크립트만 실행합니다. 이전 스크립트가 끝날 때까지 기다리거나 먼저 AutoJs6에서 중지한 뒤 다시 실행하세요.

**실행 시 `JVM_SOURCE_TIMEOUT`이 표시되는 경우**

실행이 제한 시간 (기본 30초, 컴파일 포함) 을 넘었습니다. 큰 작업을 여러 번의 실행으로 나누는 등 한 번의 실행 시간을 줄이세요.

**실행 시 `JVM_SOURCE_PROVIDER_DISABLED` 또는 `JVM_SOURCE_PROVIDER_UNTRUSTED`가 표시되는 경우**

앞의 것은 이 플러그인이 플러그인 센터에서 꺼져 있다는 뜻이므로 다시 활성화하세요. 뒤의 것은 이 플러그인과 AutoJs6의 서명이 다르다는 뜻이므로 둘이 같은 배포처에서 받은 것인지 확인하세요.

`context`의 모든 메서드는 [AutoJs6 문서 > Java Runtime](https://supermonster003.github.io/AutoJs6-Documentation/#/javaRuntime)에서, 그 밖의 정보는 [프로젝트 페이지](https://github.com/SuperMonster003/AutoJs6-Plugin-Java-Runtime)에서 확인하세요.
