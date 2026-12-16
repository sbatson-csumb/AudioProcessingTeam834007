"""
CST-205-1; Multimedia Design & Programming

Auto Processing Disorder

A Flask app that allows a user to manipulate an audio file to edit it using 
functions rather than doing so 100% manually

By: Samantha Batson, Kam Felton, Wolfe Magana, and Nikolii Proud

12/16/2026

Sam - Built basically all of teh driver logic fro the actual audio scrubbing/editing/cutting

Kam - Created teh Waveform and the Flask forms related to it, as well as most of th button logic 
        for interacting with it

Wolfe - Designed and created all of the static assets, the basic shell of teh Flask apps early stages,
        the color palette, and the first draft of the HTML and CSS files

Niko - Edited the initial Flask form and html related to it to take file uploads and not convert them to plain text,
        Hooked up the buttons in buttons.js, cleaned up some of teh files to better adhere to style guides for 
        some of the languages, and did my best to document and comment in ways that would help my teammate,
        oh, and wrote this and the ReadMe
"""
import random
from flask import Flask, render_template, redirect, url_for, send_from_directory
from flask_bootstrap import Bootstrap5
from flask_wtf import FlaskForm
from flask_wtf.file import FileRequired, FileField

# Corrected from text field to file field, so that it passes a file
# Found documentation for taking files in through a form at: https://flask-wtf.readthedocs.io/en/latest/form/#file-uploads
from werkzeug.utils import secure_filename
from wtforms import IntegerField, SubmitField
from wtforms.validators import DataRequired, InputRequired
from datetime import datetime

# Impoting the functions file
from audio_processor import remove_audio_between_cues, strip_audio

# Evidently we don't need pickle in this specific case
# import pickle

from pathlib import Path

app = Flask(__name__)
app.config["SECRET_KEY"] = "wolfenoises.mp5"
bootstrap = Bootstrap5(app)


class FileSelect(FlaskForm):
    file_upload = FileField(
        "File Upload",
        # Validating a file was passed
        validators=[FileRequired()],
    )


# A second class has hit the Python file (needed for uploading the start/end cues on adioppage view)
class CueSelect(FlaskForm):
    start_cue = FileField("Starting Cue", validators=[FileRequired()])

    end_cue = FileField("Ending Cue", validators=[FileRequired()])


class TimeSelect(FlaskForm):
    opening_timestamp = IntegerField(
        "Opening ads end (seconds)", validators=[InputRequired()]
    )
    closing_timestamp = IntegerField(
        "Closing ads start (seconds)", validators=[InputRequired()]
    )


@app.route("/", methods=["GET", "POST"])
def home():
    form = FileSelect()
    if form.validate_on_submit():
        # Forgot to actually save the audio file so we can work on it lol
        upload = form.file_upload.data
        filename = secure_filename(upload.filename)
        # Apparently this is valid
        saved_file = Path("audio") / filename
        # Savign to the constructed file path
        upload.save(saved_file)
        return redirect(url_for("audiopage", filename=filename))
    return render_template("index.html", form=form)


# Updated to have filename get passed to the audiopage, so we can fetch it for operations
@app.route("/audiopage/<filename>", methods=["GET", "POST"])
def audiopage(filename):
    # using the home() route as an example to pull from
    form = CueSelect()
    time_form = TimeSelect()
    # initial val for output_name
    output_name = None
    if form.validate_on_submit():
        # saving the start and end cues
        start_cue = form.start_cue.data
        sc_file = secure_filename(start_cue.filename)
        saved_sc = Path("audio") / sc_file
        start_cue.save(saved_sc)

        end_cue = form.end_cue.data
        ec_file = secure_filename(end_cue.filename)
        saved_ec = Path("audio") / ec_file
        end_cue.save(saved_ec)

        # Need to add /audio to the filename, since it's in a folder, and that gets dropped between the two paths
        filename_path = Path("audio") / filename

        # Almost forgot to create a place to save the file to
        output_name = f"{Path(filename).stem}_edited{Path(filename).suffix}"
        output_file = Path("audio") / output_name
        # Passing the cues and original file to the removal function
        # Also, casting the output_file path to string, since thats what the function expects
        # Documentation: https://www.geeksforgeeks.org/python/how-to-change-any-data-type-into-a-string-in-python/
        remove_audio_between_cues(filename_path, saved_sc, saved_ec, str(output_file))
        return redirect(url_for("audiopage", filename=output_name))

    if time_form.validate_on_submit():
        filename_path = Path("audio") / filename
        output_name = f"{Path(filename).stem}_trimmed{Path(filename).suffix}"
        output_file = Path("audio") / output_name
        strip_audio(
            filename_path,
            time_form.opening_timestamp.data,
            time_form.closing_timestamp.data,
            str(output_file),
        )
        return redirect(url_for("audiopage", filename=output_name))  # NEW

    return render_template(
        "audioppage.html",
        filename=filename,
        output_name=output_name,
        form=form,
        time_form=time_form,
    )


# Ran into an error trying to pass the audiofiles, found out I needed another rute specifically
# to send that data, or move the audio folder into static, which feels weird
# Documentation found at: https://pytutorial.com/flask-send_from_directory-serve-files-securely-from-directories/
@app.route("/audio/<filename>")
def audio(filename):
    return send_from_directory("audio", filename)


@app.route("/easteregg")
def easteregg():
    return render_template("easteregg.html")


# also, don't forget this is how you run the Flask app: flask --app apd --debug run
