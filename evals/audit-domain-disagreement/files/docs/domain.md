---
type: Domain
---

# Bike repair bookings

The concepts of booking a bike repair at one shop.

## Bookings

```mermaid
classDiagram
  class Customer {
    name
    phone number
  }
  class Booking {
    bike
    what needs fixing
  }
  class Slot {
    day
    time
  }
  Customer "1" --> "*" Booking : makes
  Booking "*" --> "1" Slot : takes
```

### Customer

A person who brings a bike to the shop for repair.

- **Example:** someone booking a puncture repair for Saturday.
- **Not to be confused with:** the mechanic, who does the repair.
- **Avoid:** client, user.

### Booking

A customer's claim on one slot for one bike's repair.

- **Example:** "Fix the gears on a blue road bike", on Saturday at 10am.
- **Not to be confused with:** a slot, which exists whether or not anyone has booked it.
- **Avoid:** appointment, reservation.

### Slot

A stretch of the mechanic's working day that one repair can be booked into.

- **Example:** Saturday at 10am.
- **Not to be confused with:** a booking, which takes a slot.
- **Avoid:** window.

## Open questions

None.
