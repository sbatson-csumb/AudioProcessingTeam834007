import random
from flask import Flask, render_template, redirect, url_for
from flask_bootstrap import Bootstrap5
from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField
from wtforms.validators import DataRequired
from datetime import datetime

import pickle

from pathlib import Path

app = Flask(__name__)
app.config['SECRET_KEY'] = 'wolfenoises.mp5'
bootstrap = Bootstrap5(app)

class FileSelect(FlaskForm):
    file_upload = StringField(
        'File Upload',
        validators=[DataRequired()]
    )

saved_file = Path("saved_file")

fileselect = []

if saved_file.exists():
    with open('saved_file', 'rb') as sf:
        fileselect = pickle.load(sf)

@app.route('/', methods=['GET', 'POST'])
def home():
    form = FileSelect()
    if form.validate_on_submit():
        return redirect(url_for('audiopage'))
    return render_template('index.html', form=form)

@app.route('/audiopage')
def audiopage():
    return render_template('audioppage.html')

@app.route('/easteregg')
def easteregg():
    return render_template('easteregg.html')