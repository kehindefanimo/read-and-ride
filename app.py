from flask import Flask, render_template
# create a Flask application instance

app = Flask(__name__)

#...............................
# define routes for the application
#...............................

#Home Page
@app.route("/")
def home():
    return render_template("index.html")

@app.route("/about")
def about():
    return render_template("about.html")

@app.route("/books")
def books():
    return render_template("books.html")


# run the application
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=811, debug=True)

    