Java Runtime は AutoJs6 で Java のソースコードを直接実行できるようにします. AutoJs6 で `.java` ファイルを実行すると, 本プラグインは内蔵の ECJ 3.26.0 コンパイラ (Java 8) と D8 8.13.23 でソースコードをコンパイルし, 本プラグインの独立したプロセスで実行します. スクリプトはエントリーメソッドが受け取る `context` を通じて, コンソール, toast, アプリの起動, クリップボードなどの AutoJs6 の機能を使えます.

### はじめに

1. AutoJs6 のプラグインセンターで本プラグインが有効になっていることを確認します.
2. AutoJs6 で `.java` ファイルを新規作成し (ファイル名は自由です), `AutoJsJvmEntry` を実装したエントリークラス `Main` を書きます. 例は下記を参照してください.
3. いつも通りファイルを実行します. AutoJs6 が自動的に本プラグインを選んでコンパイルと実行を行い, 出力は AutoJs6 のコンソールに表示されます.

### 主な機能

- **パソコン不要**: コンパイラはスマートフォン上で動くため, JDK や Android Studio などのツールは要りません.
- **独立したプロセス**: コンパイルと実行は本プラグインのプロセスで行われ, プロセスは実行のたびに終了します. エラーが起きても AutoJs6 や他のスクリプトに影響しません.
- **AutoJs6 の機能**: `context` はコンソール出力, toast, 停止操作で中断できるスリープ, アプリの起動, クリップボードの読み書き, スクリプト引数の取得を提供します.
- **コンパイルキャッシュ**: ソースコードが変わっていなければ, 再実行時は前回のコンパイル結果をそのまま使います.
- **エラー位置の表示**: コンパイルエラーはファイル名と行, 列の位置付きで 1 件ずつコンソールに表示されます.
- **新しいライブラリメソッド**: Android 7.0 でも `java.time` と一部の新しい Stream メソッドが使えます. デバイスが対応していないメソッドは, 実行時に失敗するのではなくコンパイル時にエラーになります.

### スクリプトでの使い方

エントリークラスは `AutoJsJvmEntry` を実装し, public な引数なしコンストラクタを持つ public クラスでなければなりません. クラス名の既定値は `Main` です:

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

本プラグインは Java 8 としてコンパイルし, ラムダ式とメソッド参照には対応していないため, 代わりに匿名クラスを使ってください. 次の断片は `run` メソッドの中に書き, ファイルの先頭には `import java.util.*;` が必要です:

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

- `run` が返せるのは `null`, 真偽値, 数値, 文字列, 文字列をキーとする `Map`, リスト, 配列で, それ以外のオブジェクトは返せません.
- 1 回の実行 (コンパイルを含む) は既定で最長 30 秒です. スクリプトを停止すると `sleep` はすぐに中断されます. 時間のかかるループでは `context.throwIfCancellationRequested()` を呼ぶと, スクリプトを速やかに終了できます.
- 使えるのは Java 8 の標準ライブラリ, Android 7.0 (API 24) のシステム API と `context` だけで, Maven の依存関係や他の JAR は使えません.

### 動作要件

- Android 7.0 以降, AutoJs6 6.8.0 以降.
- AutoJs6 と本プラグインは同じ署名である必要があります.
- 本プラグインは追加の権限を必要としません.

### よくある質問

**ラムダ式やメソッド参照に関するコンパイルエラーが出る**

ラムダ式 (`x -> ...`) とメソッド参照 (`Foo::bar`) は実行環境で対応していません. 上の例のように匿名クラスに書き換えてください.

**実行時に `JVM_SOURCE_PROVIDER_BUSY` と表示される**

本プラグインが同時に実行する Java スクリプトは 1 つだけです. 前のスクリプトが終わるのを待つか, 先に AutoJs6 で停止してから, もう一度実行してください.

**実行時に `JVM_SOURCE_TIMEOUT` と表示される**

実行が制限時間 (既定 30 秒, コンパイルを含む) を超えました. 大きな処理を複数回の実行に分けるなどして, 1 回あたりの実行時間を短くしてください.

**実行時に `JVM_SOURCE_PROVIDER_DISABLED` または `JVM_SOURCE_PROVIDER_UNTRUSTED` と表示される**

前者は本プラグインがプラグインセンターでオフになっていることを示すので, 再び有効にしてください. 後者は本プラグインと AutoJs6 の署名が異なることを示すので, 両者が同じ配布元から入手したものか確認してください.

`context` のすべてのメソッドは [AutoJs6 ドキュメント > Java Runtime](https://supermonster003.github.io/AutoJs6-Documentation/#/javaRuntime) を, その他の情報は [プロジェクトページ](https://github.com/SuperMonster003/AutoJs6-Plugin-Java-Runtime) を参照してください.
