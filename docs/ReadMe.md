# Auto processing Disorder

## Team Members:
Sam, Kam, Wolfe and Niko

### Course: CST-205 Multimedia Design & Programming
### Date: 12/16/2026

---

## Dependencies:
* Python: version 3.13 or higher
  * Checking your installed version of Python (Windows Powershell): `py --version`

  * Checking your installed version of Python (MacOS/Linux Terminal): `python3 --version` or `python --version`

  * Installing Python if it's not found:

    * [Python Downloads for Windows](https://www.python.org/downloads/windows/)

    * [Python Downloads for MacOS](https://docs.python.org/3.13/using/mac.html)

    * [Python Downloads For Linux](https://docs.python.org/3.13/using/unix.html)

  * Checkout the directory where the project is housed withing: `cd <folder-location>\<folder-name>`

  * If you want to use a virtual environment (Windows):
    * Create (Once): `py -3.13 -m venv .venv`
    * Activate (Every Time/New Terminal): `.\.venv\Scripts\Activate.ps1`
    * Check Version Again: `py --version`

  * If you want to use a virtual environment (MacOS/Linux):
    * Create (Once): `python3.13 -m venv .venv`
    * Activate (Every Time/New Terminal): `source .venv/bin/activate`
    * Check Version Again: `python --version`

* Python Packages: Flask, Bootstrap-Flask, Flask-WTF, WTForms, Werkzeug, NumPy, Librosa, Scipy, and Pydub

  * Flask Install: `python -m pip install Flask`

  * Bootstrap Install: `python -m pip install Bootstrap-Flask`

  * Flask Forms Install: `python -m pip install Flask-WTF`

  * Librosa Install: `python -m pip install librosa`

  * Pydub Install: `python -m pip install pydub`

* Additional Installs: Audioop-lts, ffmpeg & ffprobe(MP3 processing PATH, so are required)

  * Audioop-lts Install: `python -m pip install audioop-lts`

  * FFmpeg Install instructions can be found: [Here](https://ffmpeg.org/download.html)

---

## Running The App

1. Open the repository on Github and download the project files: [Repository](https://github.com/sbatson-csumb/AudioProcessingTeam834007)

2. Move the downloded Zip file to a folder of your choice.

3. Unzip the files in a location where you want the project files to be located

4. Open your teminal and use `cd` commands to enter the file where the project files are now located, then
enter the file containing apd.py from there

5. Follow the Install steps above to ensure the proper verionsof Python is setup, the Virtual Environment (if desired),
is setup, and all dependencies are installed either there or on your machine in general

6. Run the flask app cmmand in that same terminal once all installs are complete and checked
   * Run Command: `flask --app apd --debug run`

7. Open the Flask App local hosting view in your browser of choice: [http://127.0.0.1:5000/](http://127.0.0.1:5000/)

8. Upload an audio file on the first screen

9. Submit the beginning and ending clips for the chunk of the audio you want to cut from the file

10. Use the wave form controls to cut The adds at the beginning and end manually

11. Have Fun and Happy Listening!

---

## Future Work

- [ ] Add export button functionality and waveform control trimming

- [ ] Remove or repurpose vestigial buttons

- [ ] Create the logic for the automatic detection/removal of the opening and closing ads

- [ ] Look into loading the files faster if possible and then implement if able

- [ ] Add a method for users to create/select the cues within the application itself, rather than needing to supply them externally

- [ ] Add protections to prevent users from entering timestams in reverse for the trimming controls, or not, cause it could be **_funny_**