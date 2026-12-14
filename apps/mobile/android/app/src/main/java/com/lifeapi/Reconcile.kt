package com.lifeapi

data class Signal(val at: Long, val kind: String, val app: String? = null)
data class Span(val app: String?, val end: Long, val duration: Long, val kind: String)
data class OpenApp(val name: String, val since: Long)

fun reconcile(initial: OpenApp?, signals: List<Signal>, emit: (Span) -> Unit): OpenApp? {
    var active = initial
    fun close(at: Long) {
        active?.let {
            if (at > it.since) emit(Span(it.name, at, at - it.since, "app.session.completed"))
        }
        active = null
    }
    for (signal in signals.sortedBy { it.at }) {
        when (signal.kind) {
            "start" -> if (signal.app != active?.name) {
                close(signal.at)
                active = signal.app?.let { OpenApp(it, signal.at) }
            }
            "stop" -> if (signal.app == active?.name) close(signal.at)
            "screen.off", "device.locked", "device.shutdown" -> {
                close(signal.at)
                emit(Span(null, signal.at, 0, signal.kind))
            }
            "screen.on", "device.unlocked" -> emit(Span(null, signal.at, 0, signal.kind))
        }
    }
    return active
}
