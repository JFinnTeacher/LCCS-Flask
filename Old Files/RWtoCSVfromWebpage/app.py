#Imports needed:
#Flask: Used to create the web server.
#request: Accesses form data sent via AJAX.
#jsonify: Formats server responses as JSON, making them easy to parse in JavaScript.
#render_template: Renders HTML templates, sending data from Python to HTML.
#csv: Reads and writes CSV files, allowing the app to use data.csv as a simple database.

from flask import Flask, request, render_template, jsonify
import csv
import os


#Initialises the Flask app - needed for configuring and running the web application.
app = Flask(__name__)

# Set the path to the CSV file
CSV_FILE = os.path.join(os.path.dirname(__file__), 'data.csv')

@app.route('/')     #Sets up the home route, rendering index.html when the root URL ("/") is visited.
def index():
    # Read data from CSV file
    data = read_csv_data()    #Loads all existing data from data.csv 
    return render_template('index.html', data=data)   #Renders the index.html template, passing data as a variable to populate the HTML table.

@app.route('/submit', methods=['POST'])   #Sets up the /submit route to handle form submissions via AJAX.
def submit():
    data1 = request.form.get('data1')      #retrieve the values of data1 and data2 sent in the AJAX POST request.
    data2 = request.form.get('data2')

    # Append the data to the CSV file
    with open(CSV_FILE, mode='a', newline='') as file:
        writer = csv.writer(file)
        writer.writerow([data1, data2])

    # After adding the new row, re-read all data to send back as JSON
    data = read_csv_data()
    return jsonify({
        "message": "Data added successfully",
        "data": data
    })

def read_csv_data():
    # Read the CSV file and return its content
    if not os.path.exists(CSV_FILE):
        return []

    with open(CSV_FILE, mode='r') as file:
        reader = csv.reader(file)
        next(reader, None)  # Skip header if present
        return [row for row in reader]

import socketserver

with socketserver.TCPServer(("localhost", 0), None) as s:
    free_port = s.server_address[1]
    if __name__ == '__main__':   #Ensures this block runs only if app.py is executed directly (not imported as a module).
    #app.run(debug=True, port= free_port)#Starts the Flask development server, with debug=True to allow auto-reloading and provide error messages during development.
        app.run(host = "0.0.0.0", port=free_port)