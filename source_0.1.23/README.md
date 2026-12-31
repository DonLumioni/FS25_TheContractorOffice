# Furniture 0.1.23.0
0.1.22.1 plus `python3 seating.py <copy of the unpacked 0.1.22.1> OfficeSeats.lua`.
New: a game settings option "Staff sit on our sofas and chairs" (All seats / Only the ones I choose / None) and the key LShift+J next to a seat (action OFFICE_SEAT_CHOOSE). Changed files: modDesc.xml, scripts/PlaceableOfficeSeat.lua, new scripts/OfficeSeats.lua. The choice is saved with every seat piece.
Test: `python3 test_seating.py <mod> <The Contractor's source> test_seats.py` (needs lupa).
