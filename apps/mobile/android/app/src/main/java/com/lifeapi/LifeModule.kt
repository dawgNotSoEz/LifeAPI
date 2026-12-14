package com.lifeapi

import android.content.Intent
import android.provider.Settings
import androidx.room.withTransaction
import androidx.work.*
import com.facebook.react.BaseReactPackage
import com.facebook.react.bridge.*
import com.facebook.react.module.model.ReactModuleInfo
import com.facebook.react.module.model.ReactModuleInfoProvider
import java.time.LocalDate
import java.time.ZoneId
import java.util.concurrent.TimeUnit
import kotlinx.coroutines.*

class LifePackage : BaseReactPackage() {
    override fun getModule(name: String, reactContext: ReactApplicationContext): NativeModule? =
        if (name == "LifeTelemetry") LifeModule(reactContext) else null
    override fun getReactModuleInfoProvider() = ReactModuleInfoProvider {
        mapOf("LifeTelemetry" to ReactModuleInfo("LifeTelemetry", LifeModule::class.java.name, false, false, false, false))
    }
}

class LifeModule(private val context: ReactApplicationContext) : ReactContextBaseJavaModule(context) {
    private val scope=CoroutineScope(SupervisorJob()+Dispatchers.IO)
    private val db=LocalDb.get(context)
    private val history=db.history()
    private val work=WorkManager.getInstance(context)

    override fun getName()="LifeTelemetry"
    override fun invalidate() { scope.cancel(); super.invalidate() }

    private fun run(promise: Promise, action: suspend ()->Unit) {
        scope.launch {
            try {
                action()
                val state=history.state()
                val midnight=LocalDate.now().atStartOfDay(ZoneId.systemDefault()).toInstant().toEpochMilli()
                val info=Arguments.createMap()
                info.putBoolean("access",allowed(context))
                info.putBoolean("enabled",state?.enabled==true)
                info.putString("exclusions",state?.exclusions.orEmpty())
                info.putBoolean("paired",paired(context))
                info.putInt("pending",history.count())
                info.putInt("gaps",history.gaps())
                info.putDouble("duration",history.today(midnight,System.currentTimeMillis()).toDouble())
                promise.resolve(info)
            } catch (e: CancellationException) { throw e }
            catch (e: Exception) { promise.reject("LIFEAPI", "Action failed (${e.javaClass.simpleName})") }
        }
    }

    @ReactMethod fun access() {
        context.startActivity(Intent(Settings.ACTION_USAGE_ACCESS_SETTINGS).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
    }
    @ReactMethod fun scrollAccess() {
        context.startActivity(Intent(Settings.ACTION_ACCESSIBILITY_SETTINGS).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
    }
    @ReactMethod fun refresh(promise: Promise) = run(promise) { collect(context) }
    @ReactMethod fun enable(enabled: Boolean, exclusions: String, promise: Promise) = run(promise) {
        if(enabled) require(allowed(context))
        policy(context).edit().putBoolean("enabled",false).putLong("generation",System.nanoTime()).apply()
        db.withTransaction {
            val now=System.currentTimeMillis()
            val state=history.state() ?: Cursor(since=now)
            history.save(state.copy(enabled=enabled,since=now,active=null,started=0,exclusions=exclusions))
        }
        if(enabled) {
            policy(context).edit().putStringSet("excluded",exclusions.split(',').map { it.trim() }.toSet())
                .putBoolean("enabled",true).apply()
            work.enqueueUniquePeriodicWork("history",ExistingPeriodicWorkPolicy.UPDATE,
                PeriodicWorkRequestBuilder<HistoryWorker>(15,TimeUnit.MINUTES).build())
        } else {
            work.cancelUniqueWork("history")
            work.cancelUniqueWork("sync")
        }
    }

    private fun schedule() {
        work.enqueueUniqueWork("sync",ExistingWorkPolicy.KEEP,OneTimeWorkRequestBuilder<HistoryWorker>().build())
    }
    @ReactMethod fun sync(promise: Promise) = run(promise) { schedule() }
    @ReactMethod fun connect(url:String, password:String, rotate:Boolean,promise: Promise) = run(promise) {
        val state=history.state() ?: error("Enable tracking first")
        pair(context,state.device,url,password,rotate)
        schedule()
    }
}
