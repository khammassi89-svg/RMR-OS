# Hologram host

An AI host for the holo tube (Zhuxin ZXYTJ2021 series: Android 13, 4K LCD, camera, 8 microphones).
A life-size avatar notices a guest, greets them, answers questions about your companies by voice in
the guest's language, and plays your videos.

| Part | Where it runs |
| --- | --- |
| Display page (`public/display`) | On the tube, inside the Android app |
| Android app (`android`) | On the tube: full screen, starts at power-on, recovers from errors |
| Server (`server.js`) | On a hosting service with HTTPS. Holds the Gemini key and your content |
| Admin page (`/admin/`) | Any computer or phone |

## 1. Try it on a computer

Needs Node.js 20.12 or newer, a camera and a microphone.

    cp .env.example .env      # fill in the three empty values
    npm install
    npm start

Open http://localhost:8080/admin/ (any user name, your ADMIN_PASSWORD), fill in what the host knows,
save, then choose **Open the display**. Space starts or stops a conversation; D shows camera, distance and errors.

## 2. Put the server online

The tube only allows camera and microphone on an **https** address. `render.yaml` in the top folder sets everything up
on [Render](https://render.com):

1. Make a Render account and sign in with GitHub.
2. Open https://render.com/deploy?repo=https://github.com/khammassi89-svg/RMR-OS/tree/claude/blissful-heisenberg-whjvb5 (or **New > Blueprint** and pick the repository and that branch).
3. Paste your Google key ([AI Studio](https://aistudio.google.com/apikey)) in `GEMINI_API_KEY` and invent an `ADMIN_PASSWORD`.
4. Choose **Apply**. After a few minutes the service has an address such as `https://hologram-host.onrender.com`.
   The admin page is at `/admin/`; Render shows the `DISPLAY_KEY` it made under **Environment**.

This is the **free** plan. It has no permanent storage, so changes made in the admin page last until the next restart: download a copy there
and put it in `content/` (see `content/README.md`). `render.yaml` says what to change for permanent storage. The free server sleeps
after 15 minutes without a visitor and needs about a minute to wake; the tube keeps it awake while it is on.

Google key: a key from an AI Studio project **without billing** is free, with limits that suit one tube. A project with prepaid billing
stops working when its credit is used up. On the free tier Google may use the conversations to improve its products; on the paid tier it does not.

Any other service that runs a Docker container with
a permanent disk at `/data` works too: build `Dockerfile` and set the same values.

## 3. Install on the tube

    cd android
    gradle assembleTubeDebug -PdisplayUrl="https://YOUR-SERVER/display/?key=YOUR-DISPLAY-KEY"

For a customer or any other Android device, build an app that holds no secret and asks for an activation key instead:

    gradle assemblePhoneRelease -PdisplayUrl="https://YOUR-SERVER/display/" -PkeyFile=/path/holotube.jks -PkeyPass=PASSWORD

Keep `holotube.jks` and its password safe: Android accepts an update only when it is signed with the same key.

Copy `app/build/outputs/apk/tube/debug/app-tube-debug.apk` to a USB stick, plug it into the tube and open it.
Allow camera and microphone, then choose **Hologram host** as the Home app so it starts at power-on.
Pressing Back five times quickly opens the staff settings.

## 4. Set up on site

1. Add `&debug` to the display link (or press D on a USB keyboard) to see what the camera sees.
2. Picture sideways? Change **Turn the picture**. Camera view sideways? Change **Turn the camera**.
3. Stand where guests will stand and set **Start talking when a guest is within**.
4. Keep **Let guests interrupt** off in a noisy hall. The microphone then closes while the host speaks.
5. Bring your own internet, wired or 5G. Without internet the host cannot talk.
6. The LCD is see-through: white shows as clear glass. The thobe is graded a little darker than white so it stays solid. Check it
   on the tube itself.

## Devices and keys

**Devices and keys** in the admin page makes activation keys (one key for one device, with a number of days), shares them by WhatsApp or as a message, and lists every device that runs the app: start, stop,
add 30 days, rename, delete. A device follows within half a minute, or at its next connection. The owner's display link has no end date, but its devices are in the list too.
Keys are signed with `LICENCE_SECRET` (or `CONTENT_KEY` when that is not set): changing it ends every key. Free hosting forgets its files at each restart, so the
list is also kept in a free Render Key Value instance (`LEDGER_URL`, its internal address). That one is rarely restarted, but when it is, and the server
is asleep at that moment, the list is lost: a stopped key is then valid again. Selling keys needs hosting with a disk.

## Security

The admin signs in with `ADMIN_PASSWORD`: five wrong attempts close the sign-in for 15 minutes, and a session ends after 12 hours. `ADMIN_2FA=1` also asks
for a code from the phone; set that up on the devices page first. Lost the phone? Remove `ADMIN_2FA` in the settings of the hosting service.
Voices, films and pictures open only for the admin and for devices that may run. `AI_CALLS_PER_DAY` (100) limits what the admin page may ask Google;
set a budget in Google Cloud as well.

## Recorded answers

With `answers.on` in `config.json` (or the switch in the admin page) the host answers only from recordings, and nothing is sent to Google.
Each entry in `answers.items` has the recording (`file`, in `media/`), its text (`say`), a picture or video to show (`media`) and ways to ask for it (`q`).
The tube finds the speech (Silero VAD), writes it down (Nawah-ASR-60M-Max-Arabic) and picks the nearest question, all on the device.
Add `&debug=1` to the display link to see what he heard. The speech model comes from its author's page on Hugging Face at the first start and then stays on the tube, as do voices, videos and pictures.
**That model states no licence: get the author's permission before using it in public.** It understands Arabic only.

English is written down by a second recognizer, Moonshine Base (MIT), which also compares the sound with every prepared English question.
What sounds like Arabic never waits for it. `ears/language.js` decides which language it was, and the answer comes in that language: an answer
needs `english: { file, say, q }` for this. Its files (about 65 MB) are downloaded after the Arabic ones, so on the first day English starts a little later;
the `D` key shows whether it is ready.

## The host

A life-like Qatari man in thobe and ghutra. He is not a real person: picture and movements were made with Google's image and video models.
Short clips (waiting, greeting, three ways of talking) begin and end in the same pose, so they join without a visible cut. While he
speaks, the page draws the matching mouth from a sheet of his own mouth shapes.

A host is a folder in `public/avatars` with `host.json`, `mouths.webp`, `picture.webp` and the clips, plus one entry in `AVATARS`
(`lib/config.js`). `tools/host` holds the scripts that made this one.

## The tube's computer

Huidu HD-3588V board, from the supplier's specification: Rockchip RK3588, Mali-G610 graphics, Android 13,
4 GB + 64 GB or 8 GB + 128 GB, Gigabit network socket, Wi-Fi 6, USB, optional 4G card. Use the network socket at an
exhibition where you can. The specification warns against plugging parts into the board while it has power.

## Privacy

Camera pictures are checked on the tube and never leave it. During a conversation the guest's voice goes
through your server to Google Gemini. This app stores no audio, pictures or transcripts. Put a small notice on the stand
saying that guests talk to an AI, and with a free Google key also that Google may use what they say to improve its products.

## Settings

`LIVE_MODEL` (default `gemini-4-live`) is the voice model, `TEXT_MODEL` the one for rehearsing and brochures,
`MAX_TUBES` (default 3) how many conversations may run at once.

## Tests

    npm test

## Credits

Speech detection: Silero VAD (MIT). Speech recognition: Nawah-ASR-60M-Max-Arabic by oddadmix; Moonshine Base by Useful Sensors (MIT). ONNX Runtime Web (MIT).

HeadAudio (MIT) hears the mouth shapes, MediaPipe (Apache-2.0) detects guests. The host's footage was generated with Google Gemini models
and cut out with RobustVideoMatting (GPL-3.0, used only while making the clips, not part of the app).

The tube shows the filmed host or a living circle of light (`display.look`, drawn in `display/orb.js`), and an invitation to ask while he waits (`display.invite`). Fonts: Alexandria and IBM Plex Sans Arabic (OFL).

The tube reports every half minute whether English is loaded, how long the last answer took and any fault (`/api/display/status`, shown at the top of the admin page). It never sends what guests say.

The avatar clips play at 60 frames a second. The in-between frames were computed from the 24 fps originals (optical flow, and RIFE for fast hands).
