package com.lifeapi

import android.content.Context
import android.security.keystore.KeyGenParameterSpec
import android.security.keystore.KeyProperties
import android.util.Base64
import androidx.work.CoroutineWorker
import androidx.work.WorkerParameters
import java.io.IOException
import java.net.URI
import java.security.KeyStore
import java.time.Instant
import javax.crypto.Cipher
import javax.crypto.KeyGenerator
import javax.crypto.SecretKey
import javax.crypto.spec.GCMParameterSpec
import javax.net.ssl.HttpsURLConnection
import org.json.JSONArray
import org.json.JSONObject

private const val KEY = "lifeapi-device"
private fun key(): SecretKey {
    val store = KeyStore.getInstance("AndroidKeyStore").apply { load(null) }
    (store.getKey(KEY, null) as? SecretKey)?.let { return it }
    val generator = KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_AES, "AndroidKeyStore")
    generator.init(KeyGenParameterSpec.Builder(KEY, KeyProperties.PURPOSE_ENCRYPT or KeyProperties.PURPOSE_DECRYPT)
        .setBlockModes(KeyProperties.BLOCK_MODE_GCM).setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE).build())
    return generator.generateKey()
}

private fun prefs(context: Context) = context.getSharedPreferences("connection", Context.MODE_PRIVATE)
fun paired(context: Context) = prefs(context).contains("protected")
private class Unauthorized : IOException()

private fun post(base: String, path: String, body: JSONObject, token: String? = null): JSONObject {
    val uri = URI(base)
    require(uri.scheme == "https" && uri.host != null && uri.userInfo == null && uri.query == null && uri.fragment == null)
    val connection = URI("$base/$path").toURL().openConnection() as HttpsURLConnection
    try {
        connection.instanceFollowRedirects = false
        connection.connectTimeout = 15000
        connection.readTimeout = 15000
        connection.requestMethod = "POST"
        connection.doOutput = true
        connection.setRequestProperty("Content-Type","application/json")
        token?.let { connection.setRequestProperty("Authorization", "Bearer $it") }
        val bytes = body.toString().toByteArray()
        connection.setFixedLengthStreamingMode(bytes.size)
        connection.outputStream.use { it.write(bytes) }
        if (connection.responseCode in listOf(401,403)) throw Unauthorized()
        if (connection.responseCode !in 200..299) throw IOException("Upload rejected")
        return JSONObject(connection.inputStream.bufferedReader().use { it.readText() })
    } finally { connection.disconnect() }
}

fun pair(context: Context, device: String, url: String, password: String, rotate: Boolean) {
    val base = url.trim().trimEnd('/')
    val owner = post(base,"auth/login",JSONObject().put("password",password)).getString("token")
    try {
        val data = if (rotate) post(base,"devices/$device/rotate-token",JSONObject(),owner)
        else post(base,"devices/pair",JSONObject().put("device_id",device).put("platform","android").put("name","Android"),owner)
        require(data.getString("device_id")==device)
        data.put("base",base)
        val cipher = Cipher.getInstance("AES/GCM/NoPadding")
        cipher.init(Cipher.ENCRYPT_MODE,key())
        val encrypted = cipher.iv + cipher.doFinal(data.toString().toByteArray())
        check(prefs(context).edit().putString("protected",Base64.encodeToString(encrypted,Base64.NO_WRAP)).commit())
    } finally { post(base,"auth/logout",JSONObject(),owner) }
}

private fun event(row: Observation, keys: JSONObject): JSONObject {
    val json = JSONObject().put("event_id",row.eventId).put("schema_version",1)
        .put("user_id",keys.getString("user_id")).put("device_id",keys.getString("device_id"))
        .put("collector_id","android").put("platform","android").put("event_type",row.kind)
        .put("occurred_at",Instant.ofEpochMilli(row.end).toString()).put("timezone",row.zone)
        .put("sequence_number",row.seq).put("source_version","0.1.0")
    if(row.app!=null) json.put("application_id",row.app).put("duration_ms",row.duration)
    if(row.kind=="app.session.completed") json.put("session_id",row.eventId)
    row.scrollCount?.let { json.put("metadata",JSONObject().put("count",it)) }
    return json
}

class HistoryWorker(private val context: Context, params: WorkerParameters): CoroutineWorker(context,params) {
    override suspend fun doWork(): Result = kotlinx.coroutines.withContext(kotlinx.coroutines.Dispatchers.IO) {
        try {
            collect(context)
            val history=LocalDb.get(context).history()
            val state=history.state()
            if(state?.enabled!=true || !paired(context)) return@withContext Result.success()
            val bytes=Base64.decode(prefs(context).getString("protected",null),Base64.NO_WRAP)
            val cipher=Cipher.getInstance("AES/GCM/NoPadding")
            cipher.init(Cipher.DECRYPT_MODE,key(),GCMParameterSpec(128,bytes,0,12))
            val keys=JSONObject(String(cipher.doFinal(bytes,12,bytes.size-12)))
            require(keys.getString("device_id")==state.device)
            val base=keys.getString("base")
            val token=keys.getString("token")
            repeat(10) { index ->
                if(history.state()?.enabled!=true || isStopped) return@withContext Result.success()
                val rows=history.pending()
                if(rows.isEmpty()) {
                    if(index==0) post(base,"collectors/heartbeat",JSONObject(),token)
                    return@withContext Result.success()
                }
                val batch=JSONArray()
                rows.forEach { batch.put(event(it,keys)) }
                val ack=post(base,"events/batch",JSONObject().put("events",batch),token).getJSONArray("acknowledged")
                if(ack.length()!=rows.size || rows.indices.any { ack.getString(it)!=rows[it].eventId }) throw IOException("Partial acknowledgment")
                history.acknowledge(rows.map { it.eventId })
            }
            Result.success()
        } catch (e: Unauthorized) {
            prefs(context).edit().remove("protected").apply()
            Result.failure()
        } catch (e: IOException) { Result.retry() }
    }
}
