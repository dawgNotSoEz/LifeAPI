package com.lifeapi

import android.accessibilityservice.AccessibilityService
import android.content.Context
import android.view.accessibility.AccessibilityEvent
import kotlinx.coroutines.*
import androidx.room.withTransaction

fun policy(context: Context) = context.getSharedPreferences("tracking", Context.MODE_PRIVATE)

// This service only sees scroll notifications. It never requests the view hierarchy.
class ScrollCounter : AccessibilityService() {
    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.Main.immediate)
    private val counts = mutableMapOf<String,Int>()
    private var generation = 0L

    override fun onServiceConnected() {
        scope.launch {
            while (isActive) {
                delay(60_000)
                val at = System.currentTimeMillis()
                val batch = counts.toMap()
                counts.clear()
                val current = generation
                if (batch.isEmpty() || !allowed(this@ScrollCounter)) continue
                val db = LocalDb.get(this@ScrollCounter)
                db.withTransaction {
                    val state = db.history().state() ?: return@withTransaction
                    if (!state.enabled || policy(this@ScrollCounter).getLong("generation",0L) != current) return@withTransaction
                    val excluded = state.exclusions.split(',').map { it.trim() }.toSet()
                    db.history().insert(batch.filterKeys { it !in excluded }.map { (app,count) ->
                        Observation(app=app,end=at,duration=60000,kind="scroll.batch",scrollCount=count)
                    })
                }
            }
        }
    }

    override fun onAccessibilityEvent(event: AccessibilityEvent?) {
        if (event?.eventType != AccessibilityEvent.TYPE_VIEW_SCROLLED || event.isPassword) return
        val settings = policy(this)
        val epoch = settings.getLong("generation",0L)
        if (epoch != generation) { counts.clear(); generation = epoch }
        if (!settings.getBoolean("enabled",false) || !allowed(this)) return
        val app = event.packageName?.toString() ?: return
        if (settings.getStringSet("excluded",emptySet())?.contains(app)==true) return
        counts[app] = (counts[app] ?: 0) + 1
    }

    override fun onInterrupt() { counts.clear() }
    override fun onDestroy() { scope.cancel(); counts.clear(); super.onDestroy() }
}
