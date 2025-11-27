# 0.1 - api gets first request
# 0.2 - shows list of all flights that date on choosen location. updates lables when different option choosen in list.

import sys
import requests
from PyQt5.QtWidgets import (QApplication, QWidget, QLabel,
                             QLineEdit, QPushButton, QVBoxLayout, QListWidget)
from PyQt5.QtCore import Qt


class FlightScrape(QWidget):
    # main window
    def __init__(self):
        super().__init__()
        self.setGeometry(700, 300, 500, 500)
        self.title = QLabel("Enter flight details:", self)
        self.from_label = QLineEdit(self)
        self.to_label = QLineEdit(self)
        self.date = QLineEdit(self)
        self.search_button = QPushButton("Get Flight", self)
        self.search_button.setDefault(True)
        self.flight_list = QListWidget(self)
        self.flight_list.itemClicked.connect(self.display_flight)
        self.show_flight = QLabel(self)
        self.show_from_label = QLabel(self)
        self.show_to_label = QLabel(self)
        self.show_price_label = QLabel(self)
        self.show_deptime_label = QLabel(self)
        self.show_arrtime_label = QLabel(self)
        self.show_stansfer_num_label = QLabel(self)
        self.show_duration_label = QLabel(self)
        self.initUI()

    # widgets alignment
    def initUI(self):
        self.setWindowTitle("FlightScrapDude")

        vbox = QVBoxLayout()

        vbox.addWidget(self.title)
        vbox.addWidget(self.from_label)
        vbox.addWidget(self.to_label)
        vbox.addWidget(self.date)
        vbox.addWidget(self.flight_list)
        vbox.addWidget(self.search_button)
        vbox.addWidget(self.show_flight)
        vbox.addWidget(self.show_from_label)
        vbox.addWidget(self.show_to_label)
        vbox.addWidget(self.show_price_label)
        vbox.addWidget(self.show_deptime_label)
        vbox.addWidget(self.show_arrtime_label)
        vbox.addWidget(self.show_stansfer_num_label)
        vbox.addWidget(self.show_duration_label)

        self.setLayout(vbox)

        self.from_label.setAlignment(Qt.AlignCenter)
        self.to_label.setAlignment(Qt.AlignCenter)
        self.date.setAlignment(Qt.AlignCenter)
        self.show_flight.setAlignment(Qt.AlignCenter)
        self.show_from_label.setAlignment(Qt.AlignCenter)
        self.show_to_label.setAlignment(Qt.AlignCenter)
        self.show_price_label.setAlignment(Qt.AlignCenter)
        self.show_deptime_label.setAlignment(Qt.AlignCenter)
        self.show_arrtime_label.setAlignment(Qt.AlignCenter)
        self.show_stansfer_num_label.setAlignment(Qt.AlignCenter)
        self.show_duration_label.setAlignment(Qt.AlignCenter)

        # lables inside of input fields
        self.from_label.setPlaceholderText("From (IATA code)")
        self.to_label.setPlaceholderText("To (IATA code)")
        self.date.setPlaceholderText("Departure date YYYY-MM-DD")

        self.search_button.clicked.connect(self.get_flight)

    def get_token(self):
        API_ID = "2ytXlpDpn6Pcpx14z7EGtiSZuwdXqqLZ"
        SECRET_ID = "qk9m8bWVOBK352vZ"

        auth_url = "https://test.api.amadeus.com/v1/security/oauth2/token"
        auth_data = {
            "grant_type": "client_credentials",
            "client_id": API_ID,
            "client_secret": SECRET_ID
        }

        auth_response = requests.post(auth_url, data=auth_data).json()
        self.token = auth_response["access_token"]

    def get_flight(self):

        self.get_token()

        city_from = self.from_label.text().upper()
        city_to = self.to_label.text().upper()
        ddate = self.date.text().strip()

        headers = {
            "Authorization": f"Bearer {self.token}"
        }

        params = {
            "originLocationCode": city_from,
            "destinationLocationCode": city_to,
            "departureDate": ddate,
            "adults": 1
        }

        # sends flight search request
        search_url = "https://test.api.amadeus.com/v2/shopping/flight-offers"
        response = requests.get(search_url, headers=headers, params=params)
        data = response.json()

        try:
            self.all_flights_list = data["data"]
        except:
            self.flight_list.clear()
            self.flight_list.addItem("No flights found")
            return

        self.flight_list.clear()

        for offer in self.all_flights_list:
            seg = offer["itineraries"][0]["segments"][0]
            carrier = seg["carrierCode"]
            number = seg["number"]
            price = offer["price"]["total"]
            dep = seg["departure"]["at"]
            self.flight_list.addItem(
                f"{carrier}{number} - ${price} departure: {dep[-8:]}")

    def display_error(self, message):
        print("no flight found")

    def display_flight(self, data):
        index = self.flight_list.row(data)
        offer = self.all_flights_list[index]

        segment = offer["itineraries"][0]["segments"]
        first_segment = segment[0]
        last_segment = segment[-1]

        dep = first_segment["departure"]["iataCode"]
        arr = last_segment["arrival"]["iataCode"]
        depart_time = first_segment["departure"]["at"]
        arrival_time = last_segment["arrival"]["at"]
        carrier = first_segment["carrierCode"]
        number = first_segment["number"]
        price = offer["price"]["total"]

        self.show_flight.setText(f"Flight: {carrier} {number}")
        self.show_from_label.setText(f"From: {dep}")
        self.show_to_label.setText(f"To: {arr}")
        self.show_price_label.setText(f"Total: ${price}")
        self.show_deptime_label.setText(f"Departure: {depart_time}")
        self.show_arrtime_label.setText(f"Arrival: {arrival_time}")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    flight_scrape = FlightScrape()
    flight_scrape.show()
    sys.exit(app.exec_())
