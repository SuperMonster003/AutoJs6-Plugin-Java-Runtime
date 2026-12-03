Java Runtime permet à AutoJs6 d'exécuter directement du code source Java: quand vous exécutez un fichier `.java` dans AutoJs6, ce plugin le compile avec le compilateur ECJ 3.26.0 intégré (Java 8) et D8 8.13.23, puis l'exécute dans le processus séparé de ce plugin. Grâce au `context` reçu par la méthode d'entrée, le script utilise des fonctions d'AutoJs6 comme la console, les toasts, le lancement d'applications et le presse-papiers.

### Prise en main

1. Vérifiez que ce plugin est activé dans le Centre des plugins d'AutoJs6.
2. Créez un fichier `.java` dans AutoJs6 (le nom du fichier est libre) et écrivez une classe d'entrée `Main` qui implémente `AutoJsJvmEntry`; voir l'exemple ci-dessous.
3. Exécutez le fichier comme d'habitude: AutoJs6 choisit automatiquement ce plugin pour le compiler et l'exécuter, et la sortie apparaît dans la console d'AutoJs6.

### Fonctionnalités principales

- **Sans ordinateur**: le compilateur s'exécute sur le téléphone; aucun JDK, Android Studio ou autre outil n'est nécessaire.
- **Processus séparé**: la compilation et l'exécution ont lieu dans le processus de ce plugin, qui se termine après chaque exécution; les erreurs n'affectent ni AutoJs6 ni les autres scripts.
- **Fonctions d'AutoJs6**: `context` fournit la sortie console, les toasts, une mise en veille que l'arrêt du script peut interrompre, le lancement d'applications, la lecture et l'écriture du presse-papiers et les arguments du script.
- **Cache de compilation**: si le code source n'a pas changé, une nouvelle exécution réutilise le résultat de la compilation précédente.
- **Erreurs localisées**: les erreurs de compilation s'affichent une par une dans la console, avec le nom du fichier, la ligne et la colonne.
- **Méthodes de bibliothèque récentes**: `java.time` et certaines méthodes Stream récentes fonctionnent aussi sous Android 7.0; les méthodes que l'appareil ne prend pas en charge sont signalées à la compilation au lieu d'échouer à l'exécution.

### Utilisation dans les scripts

La classe d'entrée doit être une classe public qui implémente `AutoJsJvmEntry` et possède un constructeur public sans argument; elle s'appelle `Main` par défaut:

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

Ce plugin compile en Java 8 et ne prend pas en charge les lambdas ni les références de méthode; utilisez plutôt des classes anonymes. L'extrait ci-dessous se place dans la méthode `run`, et le fichier doit commencer par `import java.util.*;`:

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

- `run` peut renvoyer `null`, un booléen, un nombre, une chaîne, une `Map` à clés de type chaîne, une liste ou un tableau; les autres objets ne peuvent pas être renvoyés.
- Chaque exécution (compilation comprise) dure au plus 30 secondes par défaut. Quand le script est arrêté, `sleep` est interrompu immédiatement; les boucles longues peuvent appeler `context.throwIfCancellationRequested()` pour que le script se termine rapidement.
- Seuls la bibliothèque standard de Java 8, les API système d'Android 7.0 (API 24) et `context` sont disponibles; les dépendances Maven et les autres JAR ne peuvent pas être utilisés.

### Prérequis

- Android 7.0 ou version ultérieure et AutoJs6 6.8.0 ou version ultérieure.
- AutoJs6 et ce plugin doivent être signés avec la même signature.
- Ce plugin ne demande aucune autorisation supplémentaire.

### Questions fréquentes

**Erreurs de compilation liées aux lambdas ou aux références de méthode**

Les lambdas (`x -> ...`) et les références de méthode (`Foo::bar`) ne sont pas prises en charge à l'exécution. Réécrivez-les en classes anonymes, comme dans l'exemple ci-dessus.

**L'exécution signale `JVM_SOURCE_PROVIDER_BUSY`**

Ce plugin n'exécute qu'un seul script Java à la fois. Attendez la fin du script précédent ou arrêtez-le d'abord dans AutoJs6, puis relancez.

**L'exécution signale `JVM_SOURCE_TIMEOUT`**

L'exécution a dépassé son délai (30 secondes par défaut, compilation comprise). Raccourcissez chaque exécution, par exemple en divisant une grosse tâche en plusieurs exécutions.

**L'exécution signale `JVM_SOURCE_PROVIDER_DISABLED` ou `JVM_SOURCE_PROVIDER_UNTRUSTED`**

Le premier code indique que ce plugin est désactivé dans le Centre des plugins: réactivez-le. Le second indique que ce plugin et AutoJs6 n'ont pas la même signature: vérifiez qu'ils proviennent de la même source de publication.

Toutes les méthodes de `context` sont décrites dans [Documentation d'AutoJs6 > Java Runtime](https://supermonster003.github.io/AutoJs6-Documentation/#/javaRuntime); pour plus d'informations, voir la [page du projet](https://github.com/SuperMonster003/AutoJs6-Plugin-Java-Runtime).
