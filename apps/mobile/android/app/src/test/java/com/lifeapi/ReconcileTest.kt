package com.lifeapi

import org.junit.Assert.*
import org.junit.Test

class ReconcileTest {
    @Test fun privateBoundaryStopsRecording() {
        val spans = mutableListOf<Span>()
        val open = reconcile(OpenApp("visible", 100),
            listOf(Signal(120, "start", null), Signal(140, "stop", null)), spans::add)
        assertNull(open)
        assertEquals(listOf(Span("visible",120,20,"app.session.completed")), spans)
    }

    @Test fun switchesAndStops() {
        val rows=mutableListOf<Span>()
        val active=reconcile(null,listOf(Signal(1,"start","a"),Signal(2,"start","a"),Signal(8,"stop","a"),Signal(6,"start","b"),Signal(9,"screen.off")),rows::add)
        assertNull(active)
        assertEquals(listOf(5L,3L,0L),rows.map { it.duration })
        assertEquals("screen.off",rows.last().kind)
    }

    @Test fun retainsUnfinished() {
        val initial=OpenApp("reader",100)
        val rows=mutableListOf<Span>()
        assertEquals(initial,reconcile(initial,emptyList(),rows::add))
        reconcile(initial,listOf(Signal(300,"device.locked"),Signal(330,"stop","reader")),rows::add)
        assertEquals(200L,rows.first().duration)
        assertEquals(2,rows.size)
    }
}
