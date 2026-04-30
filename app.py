from flask import Flask, render_template, request, jsonify, session
from datetime import datetime, timedelta
import json
import os

app = Flask(__name__)
app.secret_key = 'your-secret-key-here-change-in-production'

# Mock bus database
BUSES = [
    {
        "id": 1,
        "name": "City Express",
        "from_city": "New York",
        "to_city": "Boston",
        "departure_time": "08:00 AM",
        "arrival_time": "12:30 PM",
        "duration": "4h 30m",
        "price": 45.00,
        "total_seats": 40,
        "available_seats": 25,
        "bus_type": "AC Sleeper",
        "rating": 4.5
    },
    {
        "id": 2,
        "name": "Coastline Travels",
        "from_city": "New York",
        "to_city": "Washington DC",
        "departure_time": "09:30 AM",
        "arrival_time": "02:15 PM",
        "duration": "4h 45m",
        "price": 55.00,
        "total_seats": 45,
        "available_seats": 32,
        "bus_type": "AC Seater",
        "rating": 4.3
    },
    {
        "id": 3,
        "name": "Sunshine Bus Lines",
        "from_city": "Boston",
        "to_city": "New York",
        "departure_time": "10:00 AM",
        "arrival_time": "02:30 PM",
        "duration": "4h 30m",
        "price": 48.00,
        "total_seats": 40,
        "available_seats": 18,
        "bus_type": "AC Sleeper",
        "rating": 4.7
    },
    {
        "id": 4,
        "name": "Metro Transit",
        "from_city": "Chicago",
        "to_city": "Detroit",
        "departure_time": "07:15 AM",
        "arrival_time": "11:45 AM",
        "duration": "4h 30m",
        "price": 38.00,
        "total_seats": 50,
        "available_seats": 41,
        "bus_type": "Standard",
        "rating": 4.1
    },
    {
        "id": 5,
        "name": "Luxury Ride",
        "from_city": "Los Angeles",
        "to_city": "San Francisco",
        "departure_time": "11:00 PM",
        "arrival_time": "06:30 AM",
        "duration": "7h 30m",
        "price": 89.00,
        "total_seats": 35,
        "available_seats": 22,
        "bus_type": "AC Sleeper",
        "rating": 4.8
    },
    {
        "id": 6,
        "name": "Valley Express",
        "from_city": "San Francisco",
        "to_city": "Los Angeles",
        "departure_time": "10:30 PM",
        "arrival_time": "06:00 AM",
        "duration": "7h 30m",
        "price": 85.00,
        "total_seats": 40,
        "available_seats": 28,
        "bus_type": "AC Sleeper",
        "rating": 4.6
    },
    {
        "id": 7,
        "name": "East Coast Travel",
        "from_city": "New York",
        "to_city": "Philadelphia",
        "departure_time": "02:00 PM",
        "arrival_time": "04:15 PM",
        "duration": "2h 15m",
        "price": 28.00,
        "total_seats": 45,
        "available_seats": 35,
        "bus_type": "AC Seater",
        "rating": 4.4
    },
    {
        "id": 8,
        "name": "Desert Cruiser",
        "from_city": "Phoenix",
        "to_city": "Las Vegas",
        "departure_time": "09:00 AM",
        "arrival_time": "01:30 PM",
        "duration": "4h 30m",
        "price": 52.00,
        "total_seats": 42,
        "available_seats": 30,
        "bus_type": "AC Seater",
        "rating": 4.2
    }
]

# Cities list for dropdown
CITIES = sorted(list(set([bus["from_city"] for bus in BUSES] + [bus["to_city"] for bus in BUSES])))

@app.route('/')
def index():
    """Home page with search form"""
    return render_template('index.html', cities=CITIES)

@app.route('/search')
def search_buses():
    """Search buses based on criteria"""
    from_city = request.args.get('from_city', '')
    to_city = request.args.get('to_city', '')
    travel_date = request.args.get('travel_date', '')
    
    # Filter buses
    filtered_buses = [
        bus for bus in BUSES 
        if bus["from_city"] == from_city and bus["to_city"] == to_city
    ]
    
    return render_template('search_results.html', 
                         buses=filtered_buses, 
                         from_city=from_city, 
                         to_city=to_city, 
                         travel_date=travel_date)

@app.route('/bus/<int:bus_id>')
def bus_details(bus_id):
    """Show bus details and seat selection"""
    bus = next((bus for bus in BUSES if bus["id"] == bus_id), None)
    if bus:
        # Generate seat layout
        seats = generate_seat_layout(bus["total_seats"], bus["available_seats"])
        return render_template('bus_details.html', bus=bus, seats=seats)
    return "Bus not found", 404

@app.route('/booking', methods=['POST'])
def create_booking():
    """Create a new booking"""
    try:
        booking_data = {
            "bus_id": int(request.form.get('bus_id')),
            "bus_name": request.form.get('bus_name'),
            "from_city": request.form.get('from_city'),
            "to_city": request.form.get('to_city'),
            "travel_date": request.form.get('travel_date'),
            "departure_time": request.form.get('departure_time'),
            "selected_seats": request.form.getlist('selected_seats'),
            "passenger_name": request.form.get('passenger_name'),
            "passenger_email": request.form.get('passenger_email'),
            "passenger_phone": request.form.get('passenger_phone'),
            "total_amount": float(request.form.get('total_amount')),
            "booking_id": generate_booking_id()
        }
        
        # Store in session (in production, save to database)
        if 'bookings' not in session:
            session['bookings'] = []
        session['bookings'].append(booking_data)
        session.modified = True
        
        return render_template('booking_confirmation.html', booking=booking_data)
    except Exception as e:
        return f"Error creating booking: {str(e)}", 400

@app.route('/my-bookings')
def my_bookings():
    """View all bookings"""
    bookings = session.get('bookings', [])
    return render_template('my_bookings.html', bookings=bookings)

@app.route('/cancel-booking/<booking_id>')
def cancel_booking(booking_id):
    """Cancel a booking"""
    if 'bookings' in session:
        session['bookings'] = [b for b in session['bookings'] if b.get('booking_id') != booking_id]
        session.modified = True
    return jsonify({"success": True, "message": "Booking cancelled successfully"})

def generate_seat_layout(total_seats, available_seats):
    """Generate seat layout with availability"""
    seats = []
    occupied_count = total_seats - available_seats
    
    for i in range(1, total_seats + 1):
        seat = {
            "number": i,
            "is_available": i > occupied_count,
            "row": ((i-1) // 4) + 1,
            "position": ["Window", "Aisle", "Aisle", "Window"][(i-1) % 4]
        }
        seats.append(seat)
    return seats

def generate_booking_id():
    """Generate unique booking ID"""
    import random
    import string
    return 'BK' + ''.join(random.choices(string.digits, k=8))

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
