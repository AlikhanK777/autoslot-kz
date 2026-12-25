# Introduction

AutoSlot KZ is an online booking system for tire fitting, wheel balancing, tire storage and car wash in Astana. A driver chooses a service center, a service and a free time. The service center gets a clear schedule.

This package is based on Assignment 1 (APO 3215, Software Architecture) [1], written by Alikhan Kenzhebek and Aizat Kydyrkan. Azamat Oralkhan is Alikhan's teammate in this Capstone project. We updated the requirements and added design, plan, risks and a proof of concept.

| Student | Main responsibility (proposed) |
|---|---|
| Alikhan Kenzhebek | Backend, database, booking logic, payment, deployment |
| Azamat Oralkhan | User screens, admin screens, SMS, usability tests |

Both students review each other's pull requests.

**Similar solution.** The TirePro website (tirepro.kz) has online booking for service [2]. Its booking page shows four steps: service, parameters, date and time, contact data. From our screenshots, step 2 asks for vehicle type, tire diameter and profile, number of tires and tire storage, and shows the price. We did not study steps 3 and 4. AutoSlot KZ uses a similar step order, but it has its own design, works for booking only and does not sell tires.
