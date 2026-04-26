from flask import Flask, request, render_template
import numpy as np
import pickle

# Initialize app
app = Flask(__name__)

# Load trained model
model = pickle.load(open("model.pkl", "rb"))

# Home route
@app.route("/")
def home():
    return render_template("index.html")


# Prediction route
@app.route("/predict", methods=["POST"])
def predict():
    try:
        # Get input data from form
        data = [float(x) for x in request.form.values()]

        # Make prediction
        prediction = model.predict([data])[0]

        # Get probability (confidence)
        probability = model.predict_proba([data])[0][1] * 100

        # Result message
        result = "The patient does not have diabetes" if prediction == 0 else "The patient has diabetes"

        # Send result to UI
        return render_template(
            "index.html",
            prediction_text=result,
            probability=round(probability, 2)
        )

    except Exception as e:
        return render_template("index.html", prediction_text="Error: " + str(e))


# Run server
if __name__ == "__main__":
    app.run(debug=True)