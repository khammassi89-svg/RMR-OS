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

The tube only allows camera and microphone on an **https** address. Use any service that runs a Docker
container with a permanent disk (Render, Railway, Fly.io, or your own server behind HTTPS):

- build from the `Dockerfile`
- set `GEMINI_API_KEY`, `ADMIN_PASSWORD`, `DISPLAY_KEY`
- attach a disk at `/data`, otherwise your text and videos disappear at each restart

## 3. Install on the tube

    cd android
    gradle assembleDebug -PdisplayUrl="https://YOUR-SERVER/display/?key=YOUR-DISPLAY-KEY"

Copy `app/build/outputs/apk/debug/app-debug.apk` to a USB stick, plug it into the tube and open it.
Allow camera and microphone, then choose **Hologram host** as the Home app so it starts at power-on.
Pressing Back five times quickly opens the staff settings.

## 4. Set up on site

1. Add `&debug` to the display link (or press D on a USB keyboard) to see what the camera sees.
2. Picture sideways? Change **Turn the picture**. Camera view sideways? Change **Turn the camera**.
3. Stand where guests will stand and set **Start talking when a guest is within**.
4. Keep **Let guests interrupt** off in a noisy hall. The microphone then closes while the host speaks.
5. Bring your own internet, wired or 5G. Without internet the host cannot talk.

6. The LCD is see-through: white shows as clear glass. If the white thobe fades into the background, choose
   the sand thobe in the admin page.

## Avatars

Choose one in the admin page. Each brings its own name, voice and manner, which you can change.

- Qatari man in a white thobe (standard) or a sand thobe
- Businessman
- Businesswoman in a navy or a white suit

You can also upload your own GLB. It needs a Mixamo-style skeleton with Oculus viseme and ARKit face shapes.

## The tube's computer

Huidu HD-3588V board, from the supplier's specification: Rockchip RK3588, Mali-G610 graphics, Android 13,
4 GB + 64 GB or 8 GB + 128 GB, Gigabit network socket, Wi-Fi 6, USB, optional 4G card. Use the network socket at an
exhibition where you can. The specification warns against plugging parts into the board while it has power.

## Privacy

Camera pictures are checked on the tube and never leave it. During a conversation the guest's voice goes
through your server to Google Gemini. This app stores no audio, pictures or transcripts. Put a small notice on the stand
saying that guests talk to an AI.

## Settings

`LIVE_MODEL` (default `gemini-4-live`) is the voice model, `TEXT_MODEL` the one for rehearsing and brochures,
`MAX_TUBES` (default 3) how many conversations may run at once.

## Tests

    npm test

## Credits

The avatars are built from the MPFB sample avatar from TalkingHead and MakeHuman bodies, suit and shoes, all CC0.
The thobe, ghutra, agal and beard were made for this project. TalkingHead and HeadAudio (MIT) animate it, MediaPipe (Apache-2.0) detects
guests, three.js (MIT) draws it. If you upload another avatar, check that its
licence allows commercial use.
