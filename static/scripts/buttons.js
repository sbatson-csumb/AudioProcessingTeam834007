// Just a good old java scripts file for button controls

// grabbing and storing the og-audio element to pass into the click listener
const ogAudio = document.querySelector('#og-audio')
const playbackToggle = document.querySelector('#playback-toggle')

// Found out how to check if audio is paused here: https://stackoverflow.com/questions/9437228/how-to-check-if-an-audio-is-playing
document.querySelector("#playback-toggle").addEventListener("click", () => {
    if(ogAudio.paused){
        ogAudio.play()
        // Setting the hover label
        playbackToggle.setAttribute("aria-label", "Pause")
        // The unicode for the pause button, plain text specified because it was originally turning blue
        playbackToggle.textContent = "\u23F8\uFE0E"
    }
    else if(!ogAudio.paused && ogAudio.currentTime > 0 && !ogAudio.ended){
        // The audio element tag has the play and pause property built in
        ogAudio.pause()
        // Changign the hover again
        playbackToggle.setAttribute("aria-label", "Play")
        // More unicode, this time for the play symbol
        playbackToggle.textContent = "\u25BA"
    }
});

// Since these are individual buttons, I'm gonna build one, then copy the code down and edit
document.querySelector("#forward-1").addEventListener("click", () => {
    wavesurfer.skip(+1)
});

document.querySelector("#forward-5").addEventListener("click", () => {
    wavesurfer.skip(+5)
});

document.querySelector("#forward-30").addEventListener("click", () => {
    wavesurfer.skip(+30)
});

document.querySelector("#back-1").addEventListener("click", () => {
    wavesurfer.skip(-1)
});

document.querySelector("#back-5").addEventListener("click", () => {
    wavesurfer.skip(-5)
});

document.querySelector("#back-30").addEventListener("click", () => {
    wavesurfer.skip(-30)
});


/**
 * Because Why not, last minute buttons for the waveform timestamp stuff
 * Had to keep checking the waveform.js file to see how this should work,
 * still don't fully understand how all of that file works tbh
 */

// Reducing the timestamp for the bounds of the opening
document.querySelector("#opening-minus-1").addEventListener("click", () => {
    const input = document.querySelector("#opening_timestamp");
    input.value = Math.max(0, Number(input.value || 0) - 1);
    input.dispatchEvent(new Event("input"));
});

document.querySelector("#opening-minus-3").addEventListener("click", () => {
    const input = document.querySelector("#opening_timestamp");
    input.value = Math.max(0, Number(input.value || 0) - 3);
    input.dispatchEvent(new Event("input"));
});

document.querySelector("#opening-minus-5").addEventListener("click", () => {
    const input = document.querySelector("#opening_timestamp");
    // Prevent going below the lower bound
    input.value = Math.max(0, Number(input.value || 0) - 5);
    input.dispatchEvent(new Event("input"));
});

// And adding time to the timestamp boxes for the opening
document.querySelector("#opening-plus-1").addEventListener("click", () => {
    const input = document.querySelector("#opening_timestamp");
    // Prevent going below the lower bound
    input.value = Number(input.value || 0) + 1;
    input.dispatchEvent(new Event("input"));
});

document.querySelector("#opening-plus-3").addEventListener("click", () => {
    const input = document.querySelector("#opening_timestamp");
    // Prevent going below the lower bound
    input.value = Number(input.value || 0) + 3;
    input.dispatchEvent(new Event("input"));
});

document.querySelector("#opening-plus-5").addEventListener("click", () => {
    const input = document.querySelector("#opening_timestamp");
    // Prevent going below the lower bound
    input.value = Number(input.value || 0) + 5;
    input.dispatchEvent(new Event("input"));
});

// Doing the same for the closing timestamp

// Reduction
document.querySelector("#closing-minus-1").addEventListener("click", () => {
    const input = document.querySelector("#closing_timestamp");
    input.value = Math.max(0, Number(input.value || 0) - 1);
    input.dispatchEvent(new Event("input"));
});

document.querySelector("#closing-minus-3").addEventListener("click", () => {
    const input = document.querySelector("#closing_timestamp");
    input.value = Math.max(0, Number(input.value || 0) - 3);
    input.dispatchEvent(new Event("input"));
});

document.querySelector("#closing-minus-5").addEventListener("click", () => {
    const input = document.querySelector("#closing_timestamp");
    input.value = Math.max(0, Number(input.value || 0) - 5);
    input.dispatchEvent(new Event("input"));
});

// Increasing
document.querySelector("#closing-plus-1").addEventListener("click", () => {
    const input = document.querySelector("#closing_timestamp");
    // Prevent going past the upper bounds
    const lastSecond = Math.floor(wavesurfer.getDuration());
    input.value = Math.min(lastSecond, Number(input.value || 0) + 1);
    input.dispatchEvent(new Event("input"));
});

document.querySelector("#closing-plus-3").addEventListener("click", () => {
    const input = document.querySelector("#closing_timestamp");
    // Prevent going past the upper bounds
    const lastSecond = Math.floor(wavesurfer.getDuration());
    input.value = Math.min(lastSecond, Number(input.value || 0) + 3);
    input.dispatchEvent(new Event("input"));
});

document.querySelector("#closing-plus-5").addEventListener("click", () => {
    const input = document.querySelector("#closing_timestamp");
    // Prevent going past the upper bounds
    const lastSecond = Math.floor(wavesurfer.getDuration());
    input.value = Math.min(lastSecond, Number(input.value || 0) + 5);;
    input.dispatchEvent(new Event("input"));
});