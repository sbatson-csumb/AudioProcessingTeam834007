// Just a good old java scripts file for button controls

// grabbing and storing the og-audio element to pass into the click listener
const ogAudio = document.querySelector("#og-audio");
const playbackToggle = document.querySelector("#playback-toggle");

// Found out how to check if audio is paused here: https://stackoverflow.com/questions/9437228/how-to-check-if-an-audio-is-playing
document.querySelector("#playback-toggle").addEventListener("click", () => {
  if (ogAudio.paused) {
    ogAudio.play();
    // Setting the hover label
    playbackToggle.setAttribute("aria-label", "Pause");
    // The unicode for the pause button, plain text specified
    playbackToggle.textContent = "\u23F8\uFE0E";
  } else if (!ogAudio.paused && ogAudio.currentTime > 0 && !ogAudio.ended) {
    // The audio element tag has the play and pause property built in
    ogAudio.pause();
    // Changign the hover again
    playbackToggle.setAttribute("aria-label", "Play");
    // More unicode, this time for the play symbol
    playbackToggle.textContent = "\u25BA";
  }
});

// Since these are individual buttons, I'm gonna build one, then copy the code down and edit
document.querySelector("#forward-1").addEventListener("click", () => {
  wavesurfer.skip(+1);
});

document.querySelector("#forward-5").addEventListener("click", () => {
  wavesurfer.skip(+5);
});

document.querySelector("#forward-30").addEventListener("click", () => {
  wavesurfer.skip(+30);
});

document.querySelector("#back-1").addEventListener("click", () => {
  wavesurfer.skip(-1);
});

document.querySelector("#back-5").addEventListener("click", () => {
  wavesurfer.skip(-5);
});

document.querySelector("#back-30").addEventListener("click", () => {
  wavesurfer.skip(-30);
});

// My nightmare volume code:
const volume = document.querySelector("#volume");

function applyVolume() {
  wavesurfer.setVolume(volume.value / 100);

  volume.addEventListener("input", applyVolume);
  wavesurfer.on("ready", applyVolume);
}
