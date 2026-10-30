package app.teum.teum

import android.media.AudioFormat
import android.media.MediaCodec
import android.media.MediaExtractor
import android.media.MediaFormat
import android.os.SystemClock
import java.io.File
import java.io.RandomAccessFile
import java.nio.ByteBuffer
import java.nio.ByteOrder
import java.util.zip.ZipInputStream

/** Disk/codec work runs on MainActivity's worker, never the UI thread. */
object AssetFiles {
    fun unpack(archive: File, destination: File, expected: Map<String, Number>) {
        require(expected.isNotEmpty() && expected.size <= 5000)
        destination.mkdirs()
        val root = destination.canonicalPath + "/"
        val seen = mutableSetOf<String>()
        ZipInputStream(archive.inputStream().buffered()).use { zip ->
            val buffer = ByteArray(65536)
            while (true) {
                val entry = zip.nextEntry ?: break
                val size = expected[entry.name]?.toLong() ?: error("Unexpected archive entry")
                require(!entry.isDirectory && seen.add(entry.name) && size in 1..300000000)
                val file = File(destination, entry.name).canonicalFile
                require(file.path.startsWith(root))
                file.parentFile!!.mkdirs()
                var written = 0L
                file.outputStream().buffered().use { out ->
                    while (true) {
                        val count = zip.read(buffer)
                        if (count == -1) break
                        written += count
                        require(written <= size)
                        out.write(buffer, 0, count)
                    }
                }
                require(written == size)
                zip.closeEntry()
            }
        }
        require(seen == expected.keys)
    }

    fun decode(input: File, output: File) {
        val extractor = MediaExtractor()
        var codec: MediaCodec? = null
        val pending = File(output.path + ".pending")
        try {
            extractor.setDataSource(input.path)
            val track = (0 until extractor.trackCount).first { extractor.getTrackFormat(it).getString(MediaFormat.KEY_MIME)?.startsWith("audio/") == true }
            extractor.selectTrack(track)
            val format = extractor.getTrackFormat(track)
            require(format.getInteger(MediaFormat.KEY_SAMPLE_RATE) == 44100 && format.getInteger(MediaFormat.KEY_CHANNEL_COUNT) == 1)
            val decoder = MediaCodec.createDecoderByType(format.getString(MediaFormat.KEY_MIME)!!)
            codec = decoder
            decoder.configure(format, null, null, 0)
            decoder.start()
            RandomAccessFile(pending, "rw").use { file ->
                file.setLength(0)
                file.write(ByteArray(44))
                val info = MediaCodec.BufferInfo()
                var inputDone = false
                var outputDone = false
                val deadline = SystemClock.elapsedRealtime() + 60000
                while (!outputDone) {
                    check(SystemClock.elapsedRealtime() < deadline) { "Audio decode timed out" }
                    if (!inputDone) {
                        val index = decoder.dequeueInputBuffer(10000)
                        if (index >= 0) {
                            val buffer = decoder.getInputBuffer(index)!!
                            val count = extractor.readSampleData(buffer, 0)
                            if (count < 0) {
                                decoder.queueInputBuffer(index, 0, 0, 0, MediaCodec.BUFFER_FLAG_END_OF_STREAM)
                                inputDone = true
                            } else {
                                decoder.queueInputBuffer(index, 0, count, extractor.sampleTime, 0)
                                extractor.advance()
                            }
                        }
                    }
                    val index = decoder.dequeueOutputBuffer(info, 10000)
                    if (index == MediaCodec.INFO_OUTPUT_FORMAT_CHANGED) {
                        val pcm = decoder.outputFormat
                        require(pcm.getInteger(MediaFormat.KEY_SAMPLE_RATE) == 44100 && pcm.getInteger(MediaFormat.KEY_CHANNEL_COUNT) == 1)
                        require(!pcm.containsKey(MediaFormat.KEY_PCM_ENCODING) || pcm.getInteger(MediaFormat.KEY_PCM_ENCODING) == AudioFormat.ENCODING_PCM_16BIT)
                    } else if (index >= 0) {
                        if (info.size > 0 && info.flags and MediaCodec.BUFFER_FLAG_CODEC_CONFIG == 0) {
                            val buffer = decoder.getOutputBuffer(index)!!
                            buffer.position(info.offset)
                            buffer.limit(info.offset + info.size)
                            val bytes = ByteArray(info.size)
                            buffer.get(bytes)
                            file.write(bytes)
                            require(file.length() <= 60000000)
                        }
                        outputDone = info.flags and MediaCodec.BUFFER_FLAG_END_OF_STREAM != 0
                        decoder.releaseOutputBuffer(index, false)
                    }
                }
                val bytes = (file.length() - 44).toInt()
                require(bytes > 0 && bytes % 2 == 0)
                val header = ByteBuffer.allocate(44).order(ByteOrder.LITTLE_ENDIAN)
                header.put("RIFF".toByteArray()).putInt(bytes + 36).put("WAVEfmt ".toByteArray())
                header.putInt(16).putShort(1).putShort(1).putInt(44100).putInt(88200)
                header.putShort(2).putShort(16).put("data".toByteArray()).putInt(bytes)
                file.seek(0); file.write(header.array()); file.fd.sync()
            }
            check(pending.renameTo(output))
        } finally {
            codec?.release()
            extractor.release()
            pending.delete()
        }
    }
}
