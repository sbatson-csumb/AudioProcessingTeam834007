   // Also built using reference found here: https://stackoverflow.com/a/39019842
//    Kinda hard to give individual comments, there's a lot going on here, it's all documented in the source
        const wavesurfer = WaveSurfer.create({
            container: "#waveform",
            barWidth: 2,
            // Changing the colors from the default
            waveColor: "#C7EfCf",
            progressColor: "#FF00FF",
            cursorColor: "#F0B67F",
            media: document.querySelector("audio"),
        });
        wavesurfer.on("play", () => wavesurfer.setOptions({ autoCenter: false }));
        wavesurfer.on("pause", () => wavesurfer.setOptions({ autoCenter: true }));
        const regions = wavesurfer.registerPlugin(WaveSurfer.Regions.create());

        const startBox = document.querySelector("#opening_timestamp");
        const endBox = document.querySelector("#closing_timestamp");
        let shades = [];

        function shade(start, end) {
            shades.push(regions.addRegion({
                start: start,
                end: end,
                color: "rgba(0, 0, 0, 0.25)",
                drag: false,
                resize: false,
            }));
        }

        function shadeEnds() {
            shades.forEach((region) => region.remove());
            shades = [];

            const total = wavesurfer.getDuration();
            const opening = Number(startBox.value);
            const closing = Number(endBox.value);
            if (!total) return;

            if (opening > 0) shade(0, Math.min(opening, total));
            if (closing > 0 && closing < total) shade(closing, total);
        }

        startBox.addEventListener("input", shadeEnds);
        endBox.addEventListener("input", shadeEnds);
        wavesurfer.on("ready", shadeEnds);
        const loading = document.querySelector("#loading");
        loading.classList.remove("d-none");
        wavesurfer.on("ready", () => loading.classList.add("d-none"));
        wavesurfer.on("error", () => loading.classList.add("d-none"));

        document.querySelectorAll("form").forEach((form) => {
            form.addEventListener("submit", () => loading.classList.remove("d-none"));
        });

        window.addEventListener("pageshow", (event) => {
            if (event.persisted) loading.classList.add("d-none");
        });

        let zoom = 0;

        function changeZoom(factor) {
            const fit = wavesurfer.getWidth() / wavesurfer.getDuration();
            zoom = Math.max(zoom, fit) * factor;
            zoom = Math.min(zoom, 100);
            if (zoom < fit * 1.01) zoom = 0;
            wavesurfer.zoom(zoom);
        }

        document.querySelector("#waveform").addEventListener("wheel", (event) => {
            if (!event.ctrlKey) return;
            event.preventDefault();
            changeZoom(event.deltaY < 0 ? 1.25 : 0.8);
        }, { passive: false });

        document.querySelector("#zoom-in").addEventListener("click", () => changeZoom(2));
        document.querySelector("#zoom-out").addEventListener("click", () => changeZoom(0.5));

        document.querySelector("#reset-zoom").addEventListener("click", () => {
            zoom = 0;
            wavesurfer.zoom(0);
        });

        let pins = [];
        let selection = null;
        let dragged = null;
        let pressX = null;
        let mouseX = 0;
        let didDrag = false;

        const waveBox = document.querySelector("#waveform");

        function timeAt(x) {
            const wave = wavesurfer.getWrapper().getBoundingClientRect();
            const fraction = (x - wave.left) / wave.width;
            return Math.min(Math.max(fraction, 0), 1) * wavesurfer.getDuration();
        }

        function drawSelection() {
            if (pins.length < 2) {
                if (selection) selection.remove();
                selection = null;
                return;
            }

            const times = pins.map((pin) => pin.start).sort((a, b) => a - b);
            if (selection) {
                selection.setOptions({ start: times[0], end: times[1] });
            } else {
                selection = regions.addRegion({
                    start: times[0],
                    end: times[1],
                    color: "rgba(255, 255, 255, 0.35)",
                    drag: false,
                    resize: false,
                });
            }
        }

        function clearPins() {
            pins.forEach((pin) => pin.remove());
            pins = [];
            drawSelection();
        }

        function dropPin(time) {
            if (pins.length === 2) clearPins();
            const pin = regions.addRegion({ start: time, color: "#ffffff", drag: false });
            pin.element.style.zIndex = 10;
            pin.element.style.cursor = "grab";
            pins.push(pin);
            drawSelection();
        }

        function followMouse() {
            if (!dragged) return;
            const view = wavesurfer.getWrapper().parentElement.getBoundingClientRect();

            if (mouseX > view.right - 30 && mouseX > pressX) {
                wavesurfer.setScroll(wavesurfer.getScroll() + 10);
            }
            if (mouseX < view.left + 30 && mouseX < pressX) {
                wavesurfer.setScroll(wavesurfer.getScroll() - 10);
            }

            dragged.setOptions({ start: timeAt(Math.min(Math.max(mouseX, view.left), view.right)) });
            drawSelection();
            requestAnimationFrame(followMouse);
        }

        waveBox.addEventListener("pointerdown", (event) => {
            didDrag = false;
            if (event.button !== 0) return;
            if (!event.composedPath().includes(wavesurfer.getWrapper())) return;
            event.preventDefault();
            pressX = event.clientX;
            dragged = pins.find((pin) => Math.abs(pin.element.getBoundingClientRect().left - pressX) < 8);
        });

        window.addEventListener("pointermove", (event) => {
            mouseX = event.clientX;
            if (pressX === null || didDrag || Math.abs(mouseX - pressX) < 5) return;
            didDrag = true;
            if (!dragged) {
                clearPins();
                dropPin(timeAt(pressX));
                dropPin(timeAt(mouseX));
                dragged = pins[1];
            }
            followMouse();
        }, true);

        window.addEventListener("pointerup", () => {
            pressX = null;
            dragged = null;
        }, true);

        waveBox.addEventListener("click", (event) => {
            if (didDrag) event.stopPropagation();
        }, true);

        waveBox.addEventListener("contextmenu", (event) => {
            event.preventDefault();
            dropPin(timeAt(event.clientX));
        });

        document.querySelector("#clear-pins").addEventListener("click", clearPins);
        const zoomLabel = document.querySelector("#zoom-level");

        wavesurfer.on("zoom", (level) => {
            const fit = wavesurfer.getWidth() / wavesurfer.getDuration();
            const percent = level === 0 ? 100 : (level / fit) * 100;
            zoomLabel.textContent = Math.round(percent) + "%";
        });
        waveBox.addEventListener("wheel", (event) => {
            if (event.ctrlKey || event.shiftKey) return;
            if (Math.abs(event.deltaX) >= Math.abs(event.deltaY)) return;
            event.preventDefault();

            const fit = wavesurfer.getWidth() / wavesurfer.getDuration();
            const scale = zoom === 0 ? 1 : fit / zoom;
            const step = Math.max(-5, Math.min(5, event.deltaY / 8)) * scale;
            const target = wavesurfer.getCurrentTime() + step;
            wavesurfer.setTime(Math.max(0, Math.min(target, wavesurfer.getDuration())));
        }, { passive: false });

        const seek = document.querySelector("#seek");
        const nowLabel = document.querySelector("#current-time");
        const totalLabel = document.querySelector("#total-time");

        function clock(seconds) {
            const total = Math.round(seconds * 100);
            const h = Math.floor(total / 360000);
            const m = Math.floor(total / 6000) % 60;
            const s = String(Math.floor(total / 100) % 60).padStart(2, "0");
            const hundredths = String(total % 100).padStart(2, "0");

            if (wavesurfer.getDuration() >= 3600) {
                return h + ":" + String(m).padStart(2, "0") + ":" + s + "." + hundredths;
            }
            return m + ":" + s + "." + hundredths;
        }

        wavesurfer.on("ready", () => {
            seek.step = 0.001;
            seek.max = wavesurfer.getDuration();
            nowLabel.textContent = clock(0);
            totalLabel.textContent = clock(wavesurfer.getDuration());
        });

        wavesurfer.on("timeupdate", (time) => {
            seek.value = time;
            nowLabel.textContent = clock(time);
        });

        seek.addEventListener("input", () => wavesurfer.setTime(Number(seek.value)));
