package app.teum.teum

import android.app.*
import android.content.*
import android.content.pm.ServiceInfo
import android.media.*
import android.media.session.MediaSession
import android.media.session.PlaybackState
import android.os.*
import org.json.JSONArray
import org.json.JSONObject
import java.io.File

/** A continuous local recording, optionally played through one chapter window.
 * Short course modes use a virtual zero-based clock without decoding or stitching. */
class WalkService : Service() {
    companion object {
        var instance: WalkService? = null
        var active = false
        var playing = false
        var completed = false
        var index = 0
        private var position = 0
        private var duration = 0
        private var title = ""
        private var courseId = ""
        private var courseMode = "guided"
        private var progressKey = ""
        private var revision = 1
        private var error = ""
        private var steps = JSONArray()
        private const val CHANNEL = "teum_walk"
        private const val NOTIFICATION = 71
        fun details(): Map<String,Any> = mapOf("steps" to (0 until steps.length()).map { i ->
            val step = steps.getJSONObject(i)
            step.keys().asSequence().associateWith { key -> step.get(key) }
        })
        fun status(): Map<String, Any> {
            instance?.updatePosition()
            val step = steps.optJSONObject(index) ?: JSONObject()
            val yourTurn = position >= step.optInt("speechEndMs", Int.MAX_VALUE) && (step.optBoolean("repeat") || step.optBoolean("recall")) && active
            return mapOf("courseId" to courseId, "courseMode" to courseMode, "active" to active, "playing" to playing, "completed" to completed, "index" to index, "count" to steps.length(), "positionMs" to position, "durationMs" to duration, "title" to title, "error" to error,
                "sourceStartMs" to (instance?.sourceStart ?: 0), "sourceEndMs" to (instance?.sourceEnd ?: 0),
                "sourcePositionMs" to (instance?.let { if (it.prepared && !it.initialSeek) it.player?.currentPosition else null } ?: 0),
                "phase" to if (yourTurn) "Your turn" else step.optString("label"), "korean" to step.optString("korean"), "english" to step.optString("english"), "yourTurn" to yourTurn, "recall" to step.optBoolean("recall"), "remainingMs" to (step.optInt("endMs") - position).coerceAtLeast(0))
        }
    }
    private var player: MediaPlayer? = null
    private var prepared = false
    private var wantPlay = true
    private var initialSeek = false
    private var sourceStart = 0
    private var sourceEnd = 0
    private var sourceDuration = 0
    private var pendingSeek: Int? = null
    // Only excerpt playback needs an endpoint timer. Use long sleeps while far
    // from the boundary and a short final check; no per-frame audio processing.
    private val windowEnd = object : Runnable {
        override fun run() {
            if (!active || !playing || !prepared || initialSeek || sourceEnd >= sourceDuration) return
            val remaining = sourceEnd - (player?.currentPosition ?: sourceStart)
            if (remaining <= 0) {
                player?.pause()
                position = duration
                finish(true)
            } else {
                handler.postDelayed(this, remaining.toLong().coerceIn(5, 250))
            }
        }
    }
    private val checkpoint = object : Runnable {
        override fun run() {
            if (active) saveProgress()
            handler.postDelayed(this, 5000)
        }
    }
    private lateinit var session: MediaSession
    private lateinit var audio: AudioManager
    private lateinit var focus: AudioFocusRequest
    private val attributes = AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_MEDIA).setContentType(AudioAttributes.CONTENT_TYPE_SPEECH).build()
    private val handler = Handler(Looper.getMainLooper())
    private val focusListener = AudioManager.OnAudioFocusChangeListener { change -> if (change < 0) handler.post { pause() } }
    private val noisyReceiver = object : BroadcastReceiver() { override fun onReceive(context: Context?, intent: Intent?) { pause() } }
    override fun onCreate() {
        super.onCreate(); instance = this
        handler.postDelayed(checkpoint, 5000)
        audio = getSystemService(AUDIO_SERVICE) as AudioManager
        focus = AudioFocusRequest.Builder(AudioManager.AUDIOFOCUS_GAIN).setAudioAttributes(attributes).setOnAudioFocusChangeListener(focusListener).setWillPauseWhenDucked(true).build()
        (getSystemService(NOTIFICATION_SERVICE) as NotificationManager).createNotificationChannel(NotificationChannel(CHANNEL,"Korean lessons",NotificationManager.IMPORTANCE_LOW).apply { setSound(null,null) })
        session = MediaSession(this,"Teum lesson").apply {
            setCallback(object : MediaSession.Callback() {
                override fun onPlay() { resume() }
                override fun onPause() { pause() }
                override fun onStop() { finish() }
                override fun onSkipToNext() { jump(5000) }
                override fun onSkipToPrevious() { jump(-5000) }
                override fun onFastForward() { jump(5000) }
                override fun onRewind() { jump(-5000) }
                override fun onSeekTo(pos: Long) { seek(pos.coerceIn(0, Int.MAX_VALUE.toLong()).toInt()) }
            }); isActive = true
        }
        val filter = IntentFilter(AudioManager.ACTION_AUDIO_BECOMING_NOISY)
        if (Build.VERSION.SDK_INT >= 33) registerReceiver(noisyReceiver,filter,RECEIVER_NOT_EXPORTED) else registerReceiver(noisyReceiver,filter)
    }
    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        when(intent?.action) {
            "start" -> {
                saveProgress()
                handler.removeCallbacks(windowEnd)
                player?.release(); player = null; prepared = false; wantPlay = true; initialSeek = false
                pendingSeek = null; sourceStart = 0; sourceEnd = 0; sourceDuration = 0
                active = true; playing = false; completed = false; error = ""; position = 0; index = 0; duration = 0
                val note = notification()
                if (Build.VERSION.SDK_INT >= 29) startForeground(NOTIFICATION,note,ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PLAYBACK) else startForeground(NOTIFICATION,note)
                try {
                    val config = JSONObject(File(filesDir,"lesson-playback.json").readText())
                    steps = config.getJSONArray("steps"); title = config.getString("title")
                    courseId = config.optString("courseId"); revision = config.optInt("revision", 1)
                    courseMode = config.optString("courseMode", "guided")
                    require(courseMode in listOf("guided", "rehearsal", "review"))
                    progressKey = config.optString("progressKey", courseId)
                    require(progressKey == if (courseId.isEmpty() || courseMode == "guided") courseId else "$courseId::$courseMode")
                    sourceStart = config.optInt("sourceStartMs", 0)
                    require(sourceStart >= 0)
                    val requestedEnd = config.optInt("sourceEndMs", -1)
                    val resumePosition = config.optInt("positionMs", 0)
                    player = MediaPlayer().apply {
                        setAudioAttributes(attributes); setWakeMode(applicationContext,PowerManager.PARTIAL_WAKE_LOCK)
                        setDataSource(config.getString("path"))
                        setOnPreparedListener {
                            if (it !== player || !active) return@setOnPreparedListener
                            sourceDuration = it.duration
                            sourceEnd = if (requestedEnd < 0) sourceDuration else requestedEnd.coerceAtMost(sourceDuration)
                            if (sourceStart >= sourceEnd) {
                                fail("This lesson's playback range is unavailable. Download its latest audio.")
                                return@setOnPreparedListener
                            }
                            prepared = true; WalkService.duration = sourceEnd - sourceStart
                            if (resumePosition > 0 || sourceStart > 0) {
                                seek(resumePosition)
                            } else if (wantPlay) resume() else updateNotification()
                        }
                        setOnSeekCompleteListener {
                            if (it !== player || !active) return@setOnSeekCompleteListener
                            val nextSeek = pendingSeek
                            if (nextSeek != null) {
                                pendingSeek = null
                                position = nextSeek
                                it.seekTo((sourceStart + nextSeek).toLong(), MediaPlayer.SEEK_CLOSEST)
                                return@setOnSeekCompleteListener
                            }
                            initialSeek = false
                            updatePosition(); saveProgress(); updateNotification()
                            if (wantPlay) resume()
                        }
                        setOnCompletionListener {
                            if (it === player && active) { position = WalkService.duration; completed = true; finish(true) }
                        }
                        setOnErrorListener { source, _, _ ->
                            if (source === player) fail("The lesson could not play. Try preparing it again.")
                            true
                        }
                        prepareAsync()
                    }
                } catch (e: Exception) { fail("Could not open the prepared lesson.") }
            }
            "pause" -> pause()
            "resume" -> resume()
            "back5" -> jump(-5000)
            "forward5" -> jump(5000)
            "stop" -> finish()
        }
        return START_NOT_STICKY
    }
    private fun updatePosition() {
        if (prepared && active && !initialSeek) {
            position = ((player?.currentPosition ?: sourceStart) - sourceStart).coerceIn(0, duration)
        }
        if (steps.length() == 0) return
        index = (0 until steps.length()).lastOrNull { position >= steps.getJSONObject(it).optInt("startMs") } ?: 0
    }
    fun resume() {
        if (!active || playing) return
        wantPlay = true
        if (!prepared || initialSeek) return
        if (audio.requestAudioFocus(focus) != AudioManager.AUDIOFOCUS_REQUEST_GRANTED) { error = "Audio is in use. Tap play when you’re ready."; updateNotification(); return }
        error = ""; player?.start(); playing = true; updateNotification()
        handler.removeCallbacks(windowEnd)
        if (sourceEnd < sourceDuration) handler.post(windowEnd)
    }
    fun pause() {
        wantPlay = false
        handler.removeCallbacks(windowEnd)
        if (!active) return
        if (prepared) { player?.pause(); updatePosition() }
        playing = false; saveProgress(); audio.abandonAudioFocusRequest(focus); updateNotification()
    }
    fun repeatPart() { updatePosition(); seekStep(index) }
    fun jump(delta: Int) { updatePosition(); seek(position + delta) }
    fun seekStep(step: Int) { if (steps.length() > 0) seek(steps.getJSONObject(step.coerceIn(0,steps.length()-1)).optInt("startMs")) }
    fun seek(ms: Int) {
        if (!active || !prepared) return
        val target = ms.coerceIn(0,(duration-1).coerceAtLeast(0))
        handler.removeCallbacks(windowEnd)
        if (playing) player?.pause()
        playing = false
        position = target
        if (initialSeek) {
            pendingSeek = target
        } else {
            initialSeek = true
            player?.seekTo((sourceStart + target).toLong(),MediaPlayer.SEEK_CLOSEST)
        }
        updateNotification()
    }
    private fun saveProgress(done: Boolean = false) {
        if (progressKey.isEmpty() || !prepared || duration <= 0) return
        if (!done) updatePosition()
        val value = JSONObject(mapOf(
            "positionMs" to if (done) duration else position,
            "durationMs" to duration, "revision" to revision,
            "completed" to done, "lastPlayed" to System.currentTimeMillis()
        ))
        getSharedPreferences("life-progress", MODE_PRIVATE).edit()
            .putString(progressKey, value.toString()).apply()
    }
    private fun pending(action: String) = PendingIntent.getService(this,action.hashCode(),Intent(this,WalkService::class.java).setAction(action),PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE)
    private fun notification(): Notification {
        val open = PendingIntent.getActivity(this,0,Intent(this,MainActivity::class.java),PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE)
        return Notification.Builder(this,CHANNEL).setContentTitle("Your Korean lesson").setContentText(if (playing) "Listen · repeat · take your time" else "Ready when you are")
            .setSmallIcon(R.drawable.ic_teum_notification).setContentIntent(open).setOnlyAlertOnce(true).setVisibility(Notification.VISIBILITY_PUBLIC).setOngoing(playing)
            .addAction(Notification.Action.Builder(android.R.drawable.ic_media_rew,"Back 5 seconds",pending("back5")).build())
            .addAction(Notification.Action.Builder(if(playing) android.R.drawable.ic_media_pause else android.R.drawable.ic_media_play,if(playing) "Pause" else "Play",pending(if(playing) "pause" else "resume")).build())
            .addAction(Notification.Action.Builder(android.R.drawable.ic_media_ff,"Forward 5 seconds",pending("forward5")).build())
            .addAction(Notification.Action.Builder(android.R.drawable.ic_menu_close_clear_cancel,"Finish",pending("stop")).build())
            .setStyle(Notification.MediaStyle().setMediaSession(session.sessionToken).setShowActionsInCompactView(0,1,2)).build()
    }
    private fun updateNotification() {
        if (!active) return
        session.setMetadata(MediaMetadata.Builder().putString(MediaMetadata.METADATA_KEY_TITLE,"Your Korean lesson").putString(MediaMetadata.METADATA_KEY_ARTIST,"Teum · offline listening").putLong(MediaMetadata.METADATA_KEY_DURATION,duration.toLong()).build())
        session.setPlaybackState(PlaybackState.Builder().setActions(PlaybackState.ACTION_PLAY or PlaybackState.ACTION_PAUSE or PlaybackState.ACTION_STOP or PlaybackState.ACTION_REWIND or PlaybackState.ACTION_FAST_FORWARD or PlaybackState.ACTION_SKIP_TO_NEXT or PlaybackState.ACTION_SKIP_TO_PREVIOUS or PlaybackState.ACTION_SEEK_TO)
            .setState(if(playing) PlaybackState.STATE_PLAYING else PlaybackState.STATE_PAUSED,position.toLong(),if(playing) 1f else 0f).build())
        (getSystemService(NOTIFICATION_SERVICE) as NotificationManager).notify(NOTIFICATION,notification())
    }
    private fun fail(message: String) { error = message; finish() }
    fun finish(done: Boolean = false) {
        handler.removeCallbacks(windowEnd)
        saveProgress(done)
        active = false; playing = false; completed = done; prepared = false; wantPlay = false
        pendingSeek = null; initialSeek = false
        player?.release(); player = null; audio.abandonAudioFocusRequest(focus)
        stopForeground(STOP_FOREGROUND_REMOVE); stopSelf()
    }
    override fun onBind(intent: Intent?) = null
    override fun onDestroy() {
        handler.removeCallbacks(checkpoint)
        handler.removeCallbacks(windowEnd)
        if (active) saveProgress(completed)
        player?.release(); player = null; active = false; playing = false; prepared = false
        if (instance === this) instance = null
        audio.abandonAudioFocusRequest(focus); session.release(); unregisterReceiver(noisyReceiver); super.onDestroy()
    }
}
