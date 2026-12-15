package app.teum.teum

import android.content.Intent
import android.media.AudioAttributes
import android.media.AudioFocusRequest
import android.media.AudioManager
import android.media.MediaPlayer
import android.media.PlaybackParams
import android.net.Uri
import android.os.Bundle
import io.flutter.embedding.android.FlutterActivity
import io.flutter.embedding.engine.FlutterEngine
import io.flutter.FlutterInjector
import io.flutter.plugin.common.MethodChannel
import java.io.File
import org.json.JSONObject
import java.util.concurrent.Executors
import java.security.MessageDigest

/** Flutter synthesizes locally; Android plays the resulting private audio files. */
class MainActivity : FlutterActivity() {
    private val fileWorker = Executors.newSingleThreadExecutor()
    private var shared: String? = null
    private var preview: MediaPlayer? = null
    private var previewResult: MethodChannel.Result? = null
    private var previewFocus: AudioFocusRequest? = null
    private val attributes = AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_MEDIA).setContentType(AudioAttributes.CONTENT_TYPE_SPEECH).build()
    private fun finishPreview(success: Boolean = false) {
        preview?.release(); preview = null
        previewFocus?.let { (getSystemService(AUDIO_SERVICE) as AudioManager).abandonAudioFocusRequest(it) }; previewFocus = null
        val pending = previewResult; previewResult = null
        if (success) pending?.success(null) else pending?.error("CANCELLED", "Playback cancelled.", null)
    }
    private fun privateAudio(path: String?): File {
        val file = File(path ?: "").canonicalFile
        require((file.path.startsWith(filesDir.canonicalPath + "/") || file.path.startsWith(cacheDir.canonicalPath + "/")) && file.exists())
        return file
    }
    private fun privateOutput(path: String): File {
        val file = File(path).canonicalFile
        require(file.path.startsWith(filesDir.canonicalPath + "/") || file.path.startsWith(cacheDir.canonicalPath + "/"))
        return file
    }
    override fun onCreate(savedInstanceState: Bundle?) { super.onCreate(savedInstanceState); captureShare(intent) }
    override fun onNewIntent(intent: Intent) { super.onNewIntent(intent); setIntent(intent); captureShare(intent) }
    private fun captureShare(intent: Intent?) {
        if (intent?.action == Intent.ACTION_SEND && intent.type == "text/plain") shared = intent.getStringExtra(Intent.EXTRA_TEXT)?.take(12000)
        if (intent?.action == Intent.ACTION_PROCESS_TEXT) shared = intent.getCharSequenceExtra(Intent.EXTRA_PROCESS_TEXT)?.toString()?.take(12000)
    }
    override fun configureFlutterEngine(flutterEngine: FlutterEngine) {
        super.configureFlutterEngine(flutterEngine)
        MethodChannel(flutterEngine.dartExecutor.binaryMessenger, "app.teum/device").setMethodCallHandler { call, result ->
            try {
                when (call.method) {
                    "openWebsite" -> {
                        startActivity(Intent(Intent.ACTION_VIEW, Uri.parse("https://www.gapp.in")))
                        result.success(null)
                    }
                    "unpack" -> {
                        val archive = privateAudio(call.argument<String>("archive"))
                        val destination = privateOutput(call.argument<String>("destination")!!)
                        val files = call.argument<Map<String, Number>>("files")!!
                        fileWorker.execute {
                            try { AssetFiles.unpack(archive, destination, files); runOnUiThread { result.success(null) } }
                            catch (e: Exception) { runOnUiThread { result.error("UNPACK", "Could not unpack this download.", e.message) } }
                        }
                    }
                    "decodeAudio" -> {
                        val input = privateAudio(call.argument<String>("input"))
                        val output = privateOutput(call.argument<String>("output")!!)
                        fileWorker.execute {
                            try { AssetFiles.decode(input, output); runOnUiThread { result.success(output.path) } }
                            catch (e: Exception) { runOnUiThread { result.error("DECODE", "Could not open this recording.", null) } }
                        }
                    }
                    "courseProgress" -> {
                        val values = getSharedPreferences("life-progress", MODE_PRIVATE).all.mapNotNull { (key, raw) ->
                            try {
                                val json = JSONObject(raw as String)
                                key to json.keys().asSequence().associateWith { json.get(it) }
                            } catch (_: Exception) { null }
                        }.toMap()
                        result.success(values)
                    }
                    "status" -> result.success(WalkService.status())
                    "lessonDetails" -> result.success(WalkService.details())
                    "sharedText" -> { result.success(shared); shared = null }
                    "bundledReference" -> {
                        val asset = call.argument<String>("asset") ?: ""
                        require(Regex("^assets/scenes/audio/[a-z0-9][a-z0-9_-]*\\.m4a$").matches(asset))
                        val assetKey = FlutterInjector.instance().flutterLoader().getLookupKeyForAsset(asset)
                        fileWorker.execute {
                            try {
                                val bytes = assets.open(assetKey).use { stream ->
                                    val resultBytes = stream.readBytes()
                                    require(resultBytes.size in 1..2_000_000)
                                    resultBytes
                                }
                                val hash = MessageDigest.getInstance("SHA-256").digest(bytes).joinToString("") { "%02x".format(it) }
                                val directory = File(cacheDir, "scene-clips").apply { mkdirs() }
                                val target = File(directory, "$hash.m4a")
                                if (!target.exists()) {
                                    val pending = File(directory, "$hash.pending")
                                    pending.writeBytes(bytes)
                                    check(pending.renameTo(target))
                                }
                                target.setLastModified(System.currentTimeMillis())
                                directory.listFiles()?.filter { it.extension == "m4a" && it != target }
                                    ?.sortedByDescending { it.lastModified() }?.drop(63)?.forEach { it.delete() }
                                runOnUiThread { result.success(target.path) }
                            } catch (_: Exception) {
                                runOnUiThread { result.error("SCENE_AUDIO", "Could not open this scene recording.", null) }
                            }
                        }
                    }
                    "speak" -> {
                        val file = privateAudio(call.argument<String>("path"))
                        WalkService.instance?.pause(); finishPreview(); previewResult = result
                        val manager = getSystemService(AUDIO_SERVICE) as AudioManager
                        val focus = AudioFocusRequest.Builder(AudioManager.AUDIOFOCUS_GAIN_TRANSIENT).setAudioAttributes(attributes).setOnAudioFocusChangeListener { change -> if (change < 0) runOnUiThread { finishPreview() } }.build()
                        previewFocus = focus
                        if (manager.requestAudioFocus(focus) != AudioManager.AUDIOFOCUS_REQUEST_GRANTED) {
                            previewResult = null; finishPreview(); result.error("BUSY", "Audio is in use. Try again in a moment.", null)
                        } else {
                            preview = MediaPlayer().apply {
                                setAudioAttributes(attributes); setDataSource(file.path)
                                setOnPreparedListener {
                                    if (it !== preview) return@setOnPreparedListener
                                    val speed = (call.argument<Double>("speed") ?: 1.0).toFloat().coerceIn(0.5f, 1.5f)
                                    it.playbackParams = PlaybackParams().setSpeed(speed).setPitch(1f)
                                    it.start()
                                }
                                setOnCompletionListener { if (it === preview) finishPreview(true) }
                                setOnErrorListener { source, _, _ ->
                                    if (source === preview) {
                                        val pending = previewResult; previewResult = null; finishPreview()
                                        pending?.error("PLAYBACK", "Could not play this clip.", null)
                                    }
                                    true
                                }
                                prepareAsync()
                            }
                        }
                    }
                    "start" -> {
                        val file = privateAudio(call.argument<String>("path"))
                        val steps = call.argument<List<Map<String, Any?>>>("steps") ?: emptyList()
                        require(steps.isNotEmpty())
                        finishPreview()
                        val config = File(filesDir, "lesson-playback.json")
                        val pendingConfig = File(filesDir, "lesson-playback.pending")
                        pendingConfig.writeText(JSONObject(mapOf(
                            "path" to file.path, "steps" to steps, "title" to call.argument<String>("title"),
                            "courseId" to (call.argument<String>("courseId") ?: ""),
                            "courseMode" to (call.argument<String>("courseMode") ?: "guided"),
                            "progressKey" to (call.argument<String>("progressKey") ?: call.argument<String>("courseId") ?: ""),
                            "revision" to (call.argument<Int>("revision") ?: 1),
                            "sourceStartMs" to (call.argument<Int>("sourceStartMs") ?: 0),
                            "sourceEndMs" to (call.argument<Int>("sourceEndMs") ?: -1),
                            "positionMs" to (call.argument<Int>("positionMs") ?: 0)
                        )).toString())
                        check(pendingConfig.renameTo(config))
                        // Media-session notifications are exempt from POST_NOTIFICATIONS.
                        // Start without a permission dialog interrupting the first sentence.
                        startForegroundService(Intent(this, WalkService::class.java).setAction("start"))
                        result.success(null)
                    }
                    "pause" -> { finishPreview(); WalkService.instance?.pause(); result.success(null) }
                    "resume" -> { finishPreview(); WalkService.instance?.resume(); result.success(null) }
                    "back5" -> { WalkService.instance?.jump(-5000); result.success(null) }
                    "forward5" -> { WalkService.instance?.jump(5000); result.success(null) }
                    "repeatPart" -> { WalkService.instance?.repeatPart(); result.success(null) }
                    "seekTo" -> { WalkService.instance?.seek(call.argument<Int>("positionMs") ?: 0); result.success(null) }
                    "seekStep" -> { WalkService.instance?.seekStep(call.argument<Int>("index") ?: 0); result.success(null) }
                    "stop" -> { finishPreview(); WalkService.instance?.finish(); WalkService.completed = false; result.success(null) }
                    else -> result.notImplemented()
                }
            } catch (e: Exception) { if (previewResult === result) previewResult = null; finishPreview(); result.error("DEVICE", "Could not complete the audio action: ${e.message}", null) }
        }
    }
    override fun onDestroy() { finishPreview(); fileWorker.shutdown(); super.onDestroy() }
}
