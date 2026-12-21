-keepclassmembers class com.tomeygeneral.aeneas.MainActivity$AeneasJsBridge {
    @android.webkit.JavascriptInterface <methods>;
}
# Tink compile-time annotations (referenced by Tink, not required at runtime)
-dontwarn com.google.errorprone.annotations.**
-dontwarn javax.annotation.**
