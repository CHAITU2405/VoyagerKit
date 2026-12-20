#!/usr/bin/env python3
"""
Populate a local database with demo content so every page has something to show.

    python seed_demo.py

Safe to run more than once: existing demo records (matched by username / name) are
left alone. All businesses below are fictional; photos are hot-linked from Unsplash.

Demo logins created (local development only):
    traveller      / travel123     - regular user with a couple of bookings
    demo_hotels    / hotels123     - hotel owner (owns every demo hotel)
    demo_rides     / rides123      - vehicle rental owner (owns every demo fleet)
    superadmin     / admin123      - created by init_db() in app.py
"""
import json
from datetime import date, time, timedelta

from app import app, init_db, generate_booking_reference
from models import (db, User, Hotel, RoomType, Booking, Review,
                    VehicleRental, Vehicle, VehicleBooking, VehicleReview)

PHOTO = 'https://images.unsplash.com/photo-{}?auto=format&fit=crop&w=1200&q=70'

USERS = [
    dict(username='traveller', email='traveller@example.com', password='travel123',
         first_name='Ananya', last_name='Rao', phone='+91 90000 00001', role='user'),
    dict(username='rahul_k', email='rahul@example.com', password='travel123',
         first_name='Rahul', last_name='Kulkarni', phone='+91 90000 00002', role='user'),
    dict(username='meera_s', email='meera@example.com', password='travel123',
         first_name='Meera', last_name='Shah', phone='+91 90000 00003', role='user'),
    dict(username='demo_hotels', email='hotels@example.com', password='hotels123',
         first_name='Vikram', last_name='Mehta', phone='+91 90000 00010', role='hotel'),
    dict(username='demo_rides', email='rides@example.com', password='rides123',
         first_name='Farhan', last_name='Ali', phone='+91 90000 00020', role='vehicle_rental'),
]

HOTELS = [
    dict(name='Pink City Haveli', city='Jaipur', state='Rajasthan', category='Boutique',
         address='12 Chandpol Bazaar Road', photo='1566073771259-6a8506099945',
         description='A restored 19th-century haveli ten minutes from Hawa Mahal, with a rooftop restaurant and courtyard folk music in the evenings.',
         amenities=['Free WiFi', 'Rooftop Restaurant', 'Air Conditioning', 'Airport Shuttle', 'Parking'],
         rooms=[('Heritage Room', 2, 3200, 8), ('Courtyard Suite', 3, 5400, 4)],
         reviews=[(5, 'Felt like living in a palace', 'Beautiful rooms and the staff arranged an early breakfast for our fort visit.'),
                  (4, 'Great location', 'Walkable to the bazaars. Rooms are cosy, a little noise from the street at night.')]),
    dict(name='Marine Drive Residency', city='Mumbai', state='Maharashtra', category='Deluxe',
         address='88 Netaji Subhash Chandra Bose Road', photo='1542314831-068cd1dbfeeb',
         description='Sea-facing rooms on the Queen\'s Necklace, a short ride from Churchgate station and the Gateway of India.',
         amenities=['Free WiFi', 'Sea View', 'Gym', 'Room Service', 'Air Conditioning'],
         rooms=[('Deluxe City View', 2, 6800, 10), ('Sea View King', 2, 8900, 6), ('Family Suite', 4, 12500, 2)],
         reviews=[(5, 'Sunset from the window', 'Worth paying extra for the sea view room.')]),
    dict(name='Tajganj Courtyard', city='Agra', state='Uttar Pradesh', category='Standard',
         address='Near East Gate, Tajganj', photo='1551882547-ff40c63fe5fa',
         description='Simple, spotless rooms a 7-minute walk from the Taj Mahal east gate. Early sunrise visits are easy from here.',
         amenities=['Free WiFi', 'Breakfast Included', 'Air Conditioning', '24/7 Front Desk'],
         rooms=[('Standard Double', 2, 2400, 12), ('Taj View Room', 2, 3900, 4)],
         reviews=[(4, 'Perfect for the sunrise visit', 'Clean and close. Breakfast was basic but fine.'),
                  (4, 'Good value', 'Helpful staff, booked us an auto to Agra Fort.')]),
    dict(name='Backwater Bay Resort', city='Alappuzha', state='Kerala', category='Resort',
         address='Punnamada Lake Road', photo='1520250497591-112f2f40a3f4',
         description='Lakeside cottages with private decks, Ayurvedic spa treatments and day trips on traditional houseboats.',
         amenities=['Pool', 'Spa', 'Free WiFi', 'Restaurant', 'Boat Rides', 'Parking'],
         rooms=[('Garden Cottage', 2, 5200, 8), ('Lake View Villa', 3, 7800, 5)],
         reviews=[(5, 'Pure calm', 'The houseboat day trip was the highlight of our Kerala trip.')]),
    dict(name='Candolim Sands', city='Goa', state='Goa', category='Resort',
         address='Candolim Beach Road, North Goa', photo='1582719478250-c89cae4dc85b',
         description='Two minutes from Candolim beach with a pool, bike rentals at the gate and a beach shack partner for dinners.',
         amenities=['Pool', 'Free WiFi', 'Bar', 'Beach Access', 'Parking'],
         rooms=[('Pool Side Room', 2, 4300, 10), ('Beach Villa', 4, 9200, 3)],
         reviews=[(4, 'Lovely pool', 'Relaxed vibe and close to the beach. WiFi was slow in the evenings.')]),
    dict(name='Charminar Grand', city='Hyderabad', state='Telangana', category='Deluxe',
         address='Road No. 1, Banjara Hills', photo='1564501049412-61c2a3083791',
         description='Business-friendly rooms in Banjara Hills with a biryani kitchen that guests rave about.',
         amenities=['Free WiFi', 'Gym', 'Restaurant', 'Business Center', 'Air Conditioning'],
         rooms=[('Executive Room', 2, 5600, 14), ('Club Suite', 3, 8700, 4)],
         reviews=[(5, 'Best biryani of the trip', 'Comfortable rooms, fast check-in, great food.')]),
    dict(name='Lakeview Palace Stay', city='Udaipur', state='Rajasthan', category='Luxury',
         address='Lal Ghat, near Lake Pichola', photo='1571896349842-33c89424de2d',
         description='Rooms with jharokha windows over Lake Pichola and a rooftop that catches the City Palace lights at night.',
         amenities=['Lake View', 'Rooftop Restaurant', 'Free WiFi', 'Spa', 'Air Conditioning'],
         rooms=[('Lake View Room', 2, 7200, 6), ('Royal Suite', 2, 13800, 2)],
         reviews=[]),
    dict(name='Ganga Ghat Retreat', city='Varanasi', state='Uttar Pradesh', category='Budget',
         address='Assi Ghat Lane', photo='1596394516093-501ba68a0ba6',
         description='A quiet guesthouse steps from Assi Ghat. Morning boat rides and evening aarti are a short walk away.',
         amenities=['Free WiFi', 'Rooftop Cafe', 'Hot Water', 'Laundry'],
         rooms=[('Cosy Double', 2, 1600, 8), ('Ghat View Room', 2, 2600, 3)],
         reviews=[(4, 'Peaceful and friendly', 'Simple rooms, wonderful hosts, the rooftop view of the river is lovely.')]),
]

FLEETS = [
    dict(name='Pink City Wheels', city='Jaipur', state='Rajasthan', address='MI Road, near Panch Batti',
         description='Self-drive cars and bikes with free delivery to hotels inside the walled city.',
         vehicles=[
             ('Maruti Suzuki', 'Swift', 2023, 'car', 'manual', 'petrol', 5, '2 small bags', '22 km/l', 1800, 4, '1549317661-bd32c8ce0db2'),
             ('Mahindra', 'XUV700', 2024, 'car', 'automatic', 'diesel', 7, '4 large bags', '15 km/l', 4200, 2, '1519641471654-76ce0107ad1b'),
             ('Royal Enfield', 'Classic 350', 2023, 'bike', 'manual', 'petrol', 2, 'Saddle bags', '35 km/l', 1100, 5, '1558981806-ec527fa84c39'),
         ]),
    dict(name='Coastline Rides', city='Goa', state='Goa', address='Calangute–Candolim Road',
         description='Bikes and convertibles for beach hopping in North Goa. Helmets included.',
         vehicles=[
             ('KTM', 'Duke 390', 2024, 'bike', 'manual', 'petrol', 2, 'Tank bag', '28 km/l', 1500, 3, '1591637333184-19aa84b3e01f'),
             ('Hyundai', 'Creta', 2023, 'car', 'automatic', 'petrol', 5, '3 large bags', '16 km/l', 3200, 3, '1533473359331-0135ef1b58bf'),
             ('Hero', 'Sprint Pro', 2023, 'bicycle', 'manual', 'electric', 1, 'Rear basket', '-', 350, 6, '1571068316344-75bc76f77890'),
         ]),
    dict(name='Deccan Drive', city='Hyderabad', state='Telangana', address='Begumpet Main Road',
         description='Airport pick-ups and long-distance self-drive cars with 24/7 roadside help.',
         vehicles=[
             ('Honda', 'City', 2024, 'car', 'automatic', 'petrol', 5, '2 large bags', '18 km/l', 2600, 4, '1580273916550-e323be2ae537'),
             ('Yamaha', 'R15 V4', 2024, 'bike', 'manual', 'petrol', 2, 'Tail bag', '40 km/l', 1300, 3, '1609630875171-b1321377ee65'),
         ]),
]


def get_or_create_user(spec):
    user = User.query.filter_by(username=spec['username']).first()
    if user:
        return user
    user = User(username=spec['username'], email=spec['email'], password_hash=spec['password'],
                first_name=spec['first_name'], last_name=spec['last_name'], phone=spec['phone'],
                role=spec['role'], profile_completed=True)
    db.session.add(user)
    db.session.flush()
    return user


def seed():
    init_db()
    with app.app_context():
        users = {u['username']: get_or_create_user(u) for u in USERS}
        reviewers = [users['traveller'], users['rahul_k'], users['meera_s']]
        hotel_owner, fleet_owner = users['demo_hotels'], users['demo_rides']

        created_hotels = 0
        for h in HOTELS:
            if Hotel.query.filter_by(name=h['name']).first():
                continue
            hotel = Hotel(
                name=h['name'], description=h['description'], address=h['address'], city=h['city'],
                state=h['state'], country='India', phone='+91 80000 1{:04d}'.format(created_hotels),
                email='stay@{}.example.com'.format(h['name'].lower().replace(' ', '')),
                category=h['category'], amenities=json.dumps(h['amenities']), images=PHOTO.format(h['photo']),
                price_per_night=min(r[2] for r in h['rooms']),
                total_rooms=sum(r[3] for r in h['rooms']), available_rooms=sum(r[3] for r in h['rooms']),
                is_approved=True, owner_id=hotel_owner.id)
            db.session.add(hotel)
            db.session.flush()
            for name, occ, price, count in h['rooms']:
                db.session.add(RoomType(hotel_id=hotel.id, name=name, max_occupancy=occ, price_per_night=price,
                                        total_rooms=count, amenities=json.dumps(h['amenities'][:3]),
                                        description='{} for up to {} guests.'.format(name, occ)))
            for i, (rating, title, comment) in enumerate(h['reviews']):
                db.session.add(Review(user_id=reviewers[i % len(reviewers)].id, hotel_id=hotel.id, rating=rating,
                                      title=title, comment=comment, is_verified=True))
            if h['reviews']:
                hotel.rating = round(sum(r[0] for r in h['reviews']) / len(h['reviews']), 1)
                hotel.total_reviews = len(h['reviews'])
            created_hotels += 1

        created_fleets = 0
        for f in FLEETS:
            if VehicleRental.query.filter_by(name=f['name']).first():
                continue
            rental = VehicleRental(
                name=f['name'], description=f['description'], address=f['address'], city=f['city'],
                state=f['state'], country='India', phone='+91 80000 2{:04d}'.format(created_fleets),
                email='hello@{}.example.com'.format(f['name'].lower().replace(' ', '')),
                amenities=json.dumps(['Doorstep delivery', 'Helmets included', '24/7 support']),
                is_approved=True, owner_id=fleet_owner.id)
            db.session.add(rental)
            db.session.flush()
            for make, model, year, vtype, trans, fuel, seats, luggage, mileage, price, count, photo in f['vehicles']:
                db.session.add(Vehicle(
                    rental_company_id=rental.id, make=make, model=model, year=year, vehicle_type=vtype,
                    transmission=trans, fuel_type=fuel, seating_capacity=seats, luggage_capacity=luggage,
                    mileage=mileage, features=json.dumps(['GPS', 'Bluetooth'] if vtype in ('car', 'mini_van') else ['Helmet']),
                    images=json.dumps([PHOTO.format(photo)]), price_per_day=price,
                    price_per_hour=round(price / 8), total_vehicles=count, available_vehicles=count))
            created_fleets += 1
        db.session.flush()

        # A few bookings so the traveller's dashboard is not empty
        traveller = users['traveller']
        if not Booking.query.filter_by(user_id=traveller.id).first():
            today = date.today()
            for hotel_name, offset, nights, status in [('Pink City Haveli', 14, 3, 'confirmed'),
                                                       ('Backwater Bay Resort', 40, 2, 'pending'),
                                                       ('Tajganj Courtyard', -30, 1, 'completed')]:
                hotel = Hotel.query.filter_by(name=hotel_name).first()
                room = hotel.room_types[0]
                db.session.add(Booking(
                    user_id=traveller.id, hotel_id=hotel.id, room_type_id=room.id,
                    check_in=today + timedelta(days=offset), check_out=today + timedelta(days=offset + nights),
                    rooms=1, guests=2, total_amount=room.price_per_night * nights, status=status,
                    payment_status='paid' if status != 'pending' else 'pending',
                    booking_reference=generate_booking_reference()))
        if not VehicleBooking.query.filter_by(user_id=traveller.id).first():
            vehicle = Vehicle.query.filter_by(model='Classic 350').first()
            if vehicle:
                start = date.today() + timedelta(days=15)
                db.session.add(VehicleBooking(
                    user_id=traveller.id, rental_company_id=vehicle.rental_company_id, vehicle_id=vehicle.id,
                    pickup_date=start, return_date=start + timedelta(days=2), pickup_time=time(9, 0),
                    return_time=time(18, 0), pickup_location='Pink City Haveli, Jaipur',
                    return_location='Pink City Haveli, Jaipur', drivers_license='DEMO-DL-0001',
                    drivers_license_expiry=date.today() + timedelta(days=900), total_amount=vehicle.price_per_day * 2,
                    status='confirmed', payment_status='paid',
                    booking_reference=generate_booking_reference()))

        db.session.commit()
        print('Demo data ready: {} new hotels, {} new rental fleets.'.format(created_hotels, created_fleets))


if __name__ == '__main__':
    seed()
