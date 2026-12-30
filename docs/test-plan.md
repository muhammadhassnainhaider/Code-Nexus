# Test plan

Each test in `tests/` starts with its ID in the first line of its description, so every row below matches one automated test. Run them with `pytest`.

**How we chose the test cases:** for every input we split the values into valid and invalid groups (equivalence partitioning) and tested at least one value from each group. Where a rule has a limit, such as seats or the rating score, we also tested the values right on and next to the limit (boundary value analysis). For bookings we also tested each change of status (pending → accepted, declined or cancelled).

**Total: 52 automated tests.**

## Register and log in (Hassnain), 8 tests (`tests/test_auth.py`)

| Function | Valid groups | Invalid groups | Boundary values |
| --- | --- | --- | --- |
| `is_university_email` | Allowed domain; subdomain of it | Other domain; look-alike; broken; empty | - |
| `register` | All fields filled, uni email, password 8+ | Missing field; non-uni email; short password; email used | Password 7 / 8 characters |
| `login / logout` | Right password, active user | Wrong password; suspended user | - |

| ID | Test |
| --- | --- |
| T-AUTH-01 | an email on an allowed domain, or a subdomain of it, is accepted. |
| T-AUTH-02 | other domains, look-alike domains and broken emails are rejected. |
| T-AUTH-03 | a valid student can register and the password is not stored as plain text. |
| T-AUTH-04 | a Gmail address cannot register. |
| T-AUTH-05 | a 7-character password is refused and an 8-character one is accepted. |
| T-AUTH-06 | the same email twice, or a missing name, is refused. |
| T-AUTH-07 | the right password logs in, /api/me works, and logout ends the session. |
| T-AUTH-08 | a wrong password gives 401 and a suspended user gives 403. |

## Notifications (Abdullah), 3 tests (`tests/test_notifications.py`)

| Function | Valid groups | Invalid groups | Boundary values |
| --- | --- | --- | --- |
| `notifications` | Logged-in user, own messages | Not logged in | - |

| ID | Test |
| --- | --- |
| T-NTF-01 | a user sees their own notifications, newest first, and not other people's. |
| T-NTF-02 | 'mark all as read' marks every notification as read. |
| T-NTF-03 | notifications need a login. |

## Drivers and admin (Ismail), 8 tests (`tests/test_drivers.py`)

| Function | Valid groups | Invalid groups | Boundary values |
| --- | --- | --- | --- |
| `apply` | All fields, seats 1-7, new plate | Empty field; seats 0 or 8; plate used; already applied | Seats 0 / 1 / 7 / 8 |
| `approve / reject` | Pending driver; reason given | No reason; not pending; not admin | - |
| `suspend` | Another user | Yourself; unknown user | - |

| ID | Test |
| --- | --- |
| T-DRV-01 | a user applies with valid details and becomes 'pending'. |
| T-DRV-02 | 0 and 8 seats are refused; 1 and 7 are accepted. |
| T-DRV-03 | an empty field or a plate that is already registered is refused. |
| T-DRV-04 | a pending driver cannot apply again. |
| T-DRV-05 | the admin sees the pending driver, approves them, and the driver is told. |
| T-DRV-06 | rejecting needs a reason; with a reason the driver is rejected. |
| T-DRV-07 | a normal user cannot use admin pages. |
| T-DRV-08 | the admin suspends and unsuspends a user, but not themselves. |

## Offering rides (Subhan), 7 tests (`tests/test_rides.py`)

| Function | Valid groups | Invalid groups | Boundary values |
| --- | --- | --- | --- |
| `create_route` | Approved driver, future time, area in list, seats 1 to car size, price 1-1000 | Not approved; past or wrong time; unknown area; empty place; seats or price out of range | Seats 0 / 1 / car / car + 1; price 0 / 1 / 1000 / 1001 |
| `cancel_route` | Own active ride | Someone else's; already cancelled; unknown | - |

| ID | Test |
| --- | --- |
| T-RTE-01 | an approved driver publishes a ride. |
| T-RTE-02 | a pending driver or a normal user cannot offer a ride (FR6). |
| T-RTE-03 | 0 seats and car size + 1 are refused; 1 and the car size are accepted. |
| T-RTE-04 | price 0 and 1001 are refused; 1 and 1000 are accepted. |
| T-RTE-05 | a past time, a wrong time format, an unknown area or an empty place is refused. |
| T-RTE-06 | cancelling a ride cancels its bookings and notifies the rider (FR8). |
| T-RTE-07 | a driver cannot cancel someone else's ride; an unknown ride gives 404. |

## Searching (Subhan), 6 tests (`tests/test_rides.py`)

| Function | Valid groups | Invalid groups | Boundary values |
| --- | --- | --- | --- |
| `search` | Area in list, valid date, from < to, seats 1+ | Unknown area; no date; to not after from; seats 0 or not a number | Ride exactly at from / to; 1 minute after from |

| ID | Test |
| --- | --- |
| T-SRC-01 | search finds a ride in the area and time window and shows the driver's rating and car (FR12). |
| T-SRC-02 | rides exactly at the start or end of the window are found; outside it they are not. |
| T-SRC-03 | rides in another area, or with too few seats, are not shown. |
| T-SRC-04 | an unknown area, a missing date, 'to' not after 'from', or 0 seats is refused. |
| T-SRC-05 | drivers don't see their own rides; cancelled rides are hidden. |
| T-SRC-06 | the list of pickup areas is available for the drop-down menus. |

## Bookings (Hanzla), 10 tests (`tests/test_bookings.py`)

| Function | Valid groups | Invalid groups | Boundary values |
| --- | --- | --- | --- |
| `request_seat` | 1 to seats left, future ride, not own, first request | 0 seats; more than left; own ride; twice; ride left; unknown ride | Seats 0 / left / left + 1 |
| `accept / decline` | Pending request on own ride | Already answered; not owner; last seat already gone | Last seat |
| `cancel` | Own pending or accepted booking before the ride | Someone else's; already closed; ride left | - |

| ID | Test |
| --- | --- |
| T-BKG-01 | a rider requests 1 seat; it is pending and the driver is notified. |
| T-BKG-02 | 0 seats and seats left + 1 are refused; all seats left is accepted. |
| T-BKG-03 | booking twice, booking your own ride, or a ride that does not exist is refused. |
| T-BKG-04 | a ride that has already left cannot be booked. |
| T-BKG-05 | pending -> accepted: seats go down and the rider is notified (FR9). |
| T-BKG-06 | pending -> declined: seats stay the same; a declined request cannot be accepted. |
| T-BKG-07 | two requests for the last seat: the first accept works, the second is refused (NFR7). |
| T-BKG-08 | only the ride's driver can see and answer its requests. |
| T-BKG-09 | accepted -> cancelled: the seats go back to the ride and the driver is told. |
| T-BKG-10 | you cannot cancel someone else's booking or a ride that has left. |

## Ratings (Hanzla), 6 tests (`tests/test_bookings.py`)

| Function | Valid groups | Invalid groups | Boundary values |
| --- | --- | --- | --- |
| `rate` | Score 1-5, comment up to 300, after an accepted ride, first time | Score 0, 6, 4.5; comment 301; before the ride; twice; stranger | Score 0 / 1 / 5 / 6; comment 300 / 301 |

| ID | Test |
| --- | --- |
| T-RAT-01 | after the ride, the rider rates the driver and the driver rates the rider. |
| T-RAT-02 | scores 0, 6 and 4.5 are refused; 1 is accepted. |
| T-RAT-03 | a 301-character comment is refused; 300 characters is accepted. |
| T-RAT-04 | the same person cannot rate the same ride twice. |
| T-RAT-05 | no rating before the ride, on a pending booking, or by someone not on the ride. |
| T-RAT-06 | after rating, search shows the driver's average and number of reviews (FR12). |

## SOS and reports (Abdullah), 4 tests (`tests/test_safety.py`)

| Function | Valid groups | Invalid groups | Boundary values |
| --- | --- | --- | --- |
| `sos` | Accepted ride, rider or driver | Pending booking; stranger; unknown booking | - |
| `report_user` | Another user, reason 5+ characters | Yourself; short reason; unknown user | - |

| ID | Test |
| --- | --- |
| T-SAF-01 | SOS on an accepted ride is saved, admins are notified and emergency numbers are returned. |
| T-SAF-02 | SOS is refused for a pending booking, a stranger, or an unknown booking. |
| T-SAF-03 | a user reports another user and the admin sees it and closes it. |
| T-SAF-04 | reporting yourself, a too-short reason, or an unknown user is refused. |

