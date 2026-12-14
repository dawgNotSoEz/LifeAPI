package com.lifeapi

import android.app.AppOpsManager
import android.app.usage.UsageEvents.Event
import android.app.usage.UsageStatsManager
import android.content.Context
import android.os.Process
import androidx.room.*
import java.time.ZoneId
import java.util.UUID

@Entity
data class Cursor(
    @PrimaryKey val id: Int = 1,
    val since: Long, val active: String? = null, val started: Long = 0,
    val enabled: Boolean = false, val device: String = UUID.randomUUID().toString(),
    val exclusions: String = ""
)

@Entity(indices = [Index(value = ["eventId"], unique = true)])
data class Observation(
    @PrimaryKey(autoGenerate = true) val seq: Long = 0,
    val eventId: String = UUID.randomUUID().toString(),
    val app: String?, val end: Long, val duration: Long, val kind: String,
    val zone: String = ZoneId.systemDefault().id, val sent: Boolean = false,
    val scrollCount: Int? = null
)

@Dao
interface History {
    @Query("SELECT * FROM Cursor WHERE id=1") suspend fun state(): Cursor?
    @Upsert suspend fun save(cursor: Cursor)
    @Insert suspend fun insert(rows: List<Observation>)
    @Query("SELECT * FROM Observation WHERE sent=0 ORDER BY seq LIMIT 100") suspend fun pending(): List<Observation>
    @Query("SELECT COUNT(*) FROM Observation WHERE sent=0") suspend fun count(): Int
    @Query("UPDATE Observation SET sent=1 WHERE eventId IN (:ids)") suspend fun acknowledge(ids: List<String>)
    @Query("SELECT COALESCE(SUM(min(end,:now)-max(end-duration,:midnight)),0) FROM Observation WHERE kind='app.session.completed' AND end>:midnight AND end-duration<:now")
    suspend fun today(midnight: Long, now: Long): Long
    @Query("SELECT COUNT(*) FROM Observation WHERE kind='collector.gap.detected'") suspend fun gaps(): Int
}

@Database(entities = [Cursor::class, Observation::class], version = 2, exportSchema = true,
    autoMigrations = [AutoMigration(from = 1, to = 2)])
abstract class LocalDb : RoomDatabase() {
    abstract fun history(): History
    companion object {
        @Volatile private var current: LocalDb? = null
        fun get(context: Context): LocalDb = current ?: synchronized(this) {
            current ?: Room.databaseBuilder(context.applicationContext, LocalDb::class.java, "lifeapi.db")
                .build().also { current = it }
        }
    }
}

fun allowed(context: Context): Boolean =
    context.getSystemService(AppOpsManager::class.java)
        .unsafeCheckOpNoThrow(AppOpsManager.OPSTR_GET_USAGE_STATS, Process.myUid(), context.packageName) == AppOpsManager.MODE_ALLOWED

private const val MAX_WINDOW = 86_400_000L

suspend fun collect(context: Context) {
    val db = LocalDb.get(context)
    val history = db.history()
    val state = history.state() ?: return
    if (!state.enabled) return
    val now = System.currentTimeMillis()
    val since = maxOf(state.since, now - MAX_WINDOW)
    val permitted = allowed(context)
    val source = if (permitted && now > since)
        context.getSystemService(UsageStatsManager::class.java).queryEvents(since, now) else null
    val records = mutableListOf<Observation>()
    val signals = mutableListOf<Signal>()
    val gap = since != state.since || source == null
    if (gap) records.add(Observation(app=null, end=now, duration=0, kind="collector.gap.detected"))
    val item = Event()
    val excluded = state.exclusions.split(',').map { it.trim() }.toSet()
    while (source?.hasNextEvent() == true) {
        source.getNextEvent(item)
        if (item.timeStamp !in since until now) continue
        val kind = when(item.eventType) {
            Event.ACTIVITY_RESUMED -> "start"
            Event.ACTIVITY_PAUSED, Event.ACTIVITY_STOPPED -> "stop"
            Event.SCREEN_INTERACTIVE -> "screen.on"
            Event.SCREEN_NON_INTERACTIVE -> "screen.off"
            Event.KEYGUARD_SHOWN -> "device.locked"
            Event.KEYGUARD_HIDDEN -> "device.unlocked"
            Event.DEVICE_SHUTDOWN -> "device.shutdown"
            else -> continue
        }
        signals.add(Signal(item.timeStamp, kind, item.packageName?.takeUnless { it in excluded }))
    }
    val initial = if (gap) null else state.active?.let { OpenApp(it, state.started) }
    val active = reconcile(initial, signals) {
        records.add(Observation(app=it.app, end=it.end, duration=it.duration, kind=it.kind))
    }
    db.withTransaction {
        if (history.state() == state) {
            history.insert(records)
            history.save(state.copy(since=now, active=active?.name, started=active?.since ?: 0, enabled=permitted))
        }
    }
}
