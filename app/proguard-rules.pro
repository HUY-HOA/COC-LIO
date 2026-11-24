-keepattributes Signature,InnerClasses,EnclosingMethod,*Annotation*
-keepattributes SourceFile,LineNumberTable
-renamesourcefileattribute SourceFile

-keepnames class com.coc.lio.MainActivity
-keepnames class com.coc.lio.UpgradeWidgetConfigActivity
-keepnames class com.coc.lio.UpgradeWidgetListService
-keepnames class com.coc.lio.UpgradeWidgetProvider

-keep class com.coc.lio.** extends androidx.work.ListenableWorker {
    public <init>(android.content.Context, androidx.work.WorkerParameters);
}
