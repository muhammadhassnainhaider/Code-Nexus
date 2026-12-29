# REST API

All endpoints start with `/api` and send and receive JSON. Errors look like `{"error": "message"}` with status 400 (bad input), 401 (not logged in), 403 (not allowed), 404 (not found) or 409 (conflict, e.g. already done). Logging in sets a session cookie that the other endpoints use.

| Method | Endpoint | What it does | Who | File |
| --- | --- | --- | --- | --- |
| POST | /api/register | Create an account (name, email, phone, password) | Anyone | auth.py |
| POST | /api/login | Log in (email, password) | Anyone | auth.py |
| POST | /api/logout | Log out | Anyone | auth.py |
| GET | /api/me | My details | Logged in | auth.py |
| GET | /api/notifications | My 50 newest notifications | Logged in | notifications.py |
| POST | /api/notifications/read | Mark all as read | Logged in | notifications.py |
| POST | /api/driver/apply | Apply as a driver (licence_number, make, model, colour, plate, seats) | Logged in | drivers.py |
| GET | /api/driver/vehicle | My car | Logged in | drivers.py |
| GET | /api/admin/drivers | Drivers waiting for approval | Admin | drivers.py |
| POST | /api/admin/drivers/{id}/approve | Approve a driver | Admin | drivers.py |
| POST | /api/admin/drivers/{id}/reject | Reject a driver (reason) | Admin | drivers.py |
| GET | /api/admin/users | All users | Admin | drivers.py |
| POST | /api/admin/users/{id}/suspend | Suspend a user | Admin | drivers.py |
| POST | /api/admin/users/{id}/unsuspend | Unsuspend a user | Admin | drivers.py |
| GET | /api/areas | List of pickup areas | Anyone | rides.py |
| POST | /api/routes | Offer a ride (origin, destination, pickup_area, departure_time, seats, price) | Approved driver | rides.py |
| GET | /api/routes/mine | My offered rides | Logged in | rides.py |
| POST | /api/routes/{id}/cancel | Cancel my ride | Ride's driver | rides.py |
| GET | /api/search?area=&date=&from=&to=&seats= | Search rides | Logged in | rides.py |
| POST | /api/bookings | Request seats (route_id, seats) | Logged in | bookings.py |
| GET | /api/bookings/mine | My bookings | Logged in | bookings.py |
| GET | /api/routes/{id}/requests | Requests on my ride | Ride's driver | bookings.py |
| POST | /api/bookings/{id}/accept | Accept a request | Ride's driver | bookings.py |
| POST | /api/bookings/{id}/decline | Decline a request | Ride's driver | bookings.py |
| POST | /api/bookings/{id}/cancel | Cancel my booking | Rider | bookings.py |
| POST | /api/ratings | Rate the other person (booking_id, score 1-5, comment) | Rider or driver | bookings.py |
| POST | /api/sos | Press SOS on an accepted ride (booking_id) | Rider or driver | safety.py |
| POST | /api/reports | Report a user (user_id, reason) | Logged in | safety.py |
| GET | /api/admin/reports | Open reports | Admin | safety.py |
| POST | /api/admin/reports/{id}/close | Close a report | Admin | safety.py |
| GET | /api/admin/sos | SOS alerts | Admin | safety.py |
