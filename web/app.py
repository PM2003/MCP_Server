"""
WarGaming - Cinematic Hacking Story Mode
"""
import sys, os, json
from pathlib import Path
from flask import Flask, render_template, jsonify, request

PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

app = Flask(
    __name__,
    template_folder=str(Path(__file__).parent / 'templates'),
    static_folder=str(Path(__file__).parent / 'static')
)
app.secret_key = 'wargaming-rootmafia-2025'

STORIES_DIR = PROJECT_ROOT / 'stories'


def get_all_stories():
    stories = []
    if not STORIES_DIR.exists():
        return stories
    for d in sorted(STORIES_DIR.iterdir()):
        meta_path = d / 'story.json'
        if meta_path.exists():
            with open(meta_path, encoding='utf-8') as f:
                data = json.load(f)
            stories.append(data['meta'])
    return stories


@app.route('/')
def index():
    return render_template('index.html', stories=get_all_stories())


@app.route('/play/<story_id>')
def play(story_id):
    path = STORIES_DIR / story_id / 'story.json'
    if not path.exists():
        return f'Story not found: {story_id}', 404
    with open(path, encoding='utf-8') as f:
        story = json.load(f)
    return render_template('game.html', story=story)


@app.route('/api/stories')
def api_stories():
    return jsonify(get_all_stories())


if __name__ == '__main__':
    print(f'[*] WarGaming running at http://127.0.0.1:5000')
    app.run(debug=True, host='127.0.0.1', port=5000)
