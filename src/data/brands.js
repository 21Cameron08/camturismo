// The six marques. Everything here is presented to the player as fact.
export const BRANDS = {
  kazehaya: {
    name: 'Kazehaya', full: 'Kazehaya Motor Works', jp: '風早', country: 'Japan', city: 'Iwatobi, Gunma', founded: 1951, founder: 'Kazehaya Tetsuo', motto: 'Arrive before the wind', colour: '#b3161c', ink: '#f6f1e6', plate: 'jp', plateText: '群馬 86-08', wing: 'East Wing',
    blurb: 'A bicycle-bell maker that learned to build engines because the bells were too quiet at speed. Kazehaya still tunes every camshaft by ear, in a room with a piano in it.',
    history: [
      [1951, 'Kazehaya Tetsuo sells 11,000 bicycle bells in one spring and is told by a postman that his bell cannot be heard above 60 km/h. No bicycle in the prefecture had been above 60 km/h. Tetsuo asks to see the postman\'s route.'],
      [1958, 'The first Kazehaya car, the Bell 360, is delivered to that postman. It has 16 horsepower and a bell.'],
      [1967, 'The company buys a mountain. The purchase order gives the reason as "corners".'],
      [1979, 'Chief engineer Mori Aiko writes the three-line brief that every Kazehaya since has followed: It must be light. It must be cheap. It must be sorry when it goes home.'],
      [1986, 'The Hachi GT arrives. A magazine measures its lap time, finds it unremarkable, and extends the loan by nine months.'],
      [2004, 'The factory piano is retuned for the first time. Production is halted for a week while the camshafts are done again.'],
    ],
    archive: ['Letter, 1983. Mori to the board: "You ask why the rear axle is so simple. It is because I want the driver to know who made the mistake."', 'Invoice, 1967. One mountain, used.', 'Test log, 1985, car 08: "Driver smiling again. Increased tyre pressure. Still smiling. Will stop looking for the fault."'],
  },
  holloway: {
    name: 'Holloway', full: 'Holloway Automobile Company', country: 'United States', city: 'Harlan Bend, Tennessee', founded: 1923, founder: 'Augusta Holloway', motto: 'Plenty', colour: '#1f3d28', ink: '#efe2b8', plate: 'us', plateText: 'HB 440', wing: 'South Gallery',
    blurb: 'Augusta Holloway made tractors until a customer asked for one that could leave. Every Holloway engine since has been described internally as "sufficient".',
    history: [
      [1923, 'Augusta Holloway delivers her first tractor on time, which is so unusual in the county that it makes the paper.'],
      [1938, 'The Model H, a tractor with doors, is stopped by a sheriff at 91 mph. The sheriff orders two.'],
      [1954, 'Holloway opens its own river for cooling tests. The river is still warm.'],
      [1964, 'The 440 cubic inch "Baptist" V8 is approved. The board minutes read, in full: "Heard it. Yes."'],
      [1969, 'The Hellbender is named after a giant salamander that lives in the creek behind the plant, breathes through its skin, and has never been seen to hurry or to back down.'],
      [1974, 'During the fuel crisis Holloway offers a smaller engine. Nobody at any dealership can recall being asked for one.'],
    ],
    archive: ['Memo, 1968. "The rear tires are a consumable, like the gasoline. Please stop writing to us about it."', 'Augusta Holloway, aged 81, asked what the bonnet scoop was for: "Air." Asked whether it was connected: "To what?"', 'Payroll, 1969. One salamander, retained, consultant.'],
  },
  vossberg: {
    name: 'Vossberg', full: 'Vossberg Fahrzeugwerke', country: 'Germany', city: 'Eberstal, Black Forest', founded: 1932, founder: 'Dr. Hanne Vossberg', motto: 'Es genügt nicht', colour: '#e0740f', ink: '#14160f', plate: 'eu', plateText: 'EB KS 85', wing: 'West Wing',
    blurb: 'Forestry equipment, four-wheel drive and a founder who failed her own cars at inspection. The motto translates as "It is not sufficient". It is painted above the exit.',
    history: [
      [1932, 'Dr. Hanne Vossberg builds a four-wheel-drive log hauler and rejects it. She rejects the next forty. The forty-first is still working.'],
      [1951, 'A wild boar enters the assembly hall, inspects a gearbox, and leaves. It becomes the badge.'],
      [1968, 'Vossberg moves its test track into the forest so that drivers will take the corners seriously.'],
      [1981, 'A turbocharger intended for a sawmill is fitted to a saloon "to see". Its owner, a dentist, wins a national rally with it and apologises.'],
      [1985, 'The Keiler S is homologated for Group B. The regulations require 200 examples. Vossberg builds 200 and asks for the regulations to be checked.'],
      [1986, 'Group B is cancelled. Vossberg continues to attend the stages for a further two seasons, in case.'],
    ],
    archive: ['Note, 1984, in Dr. Vossberg\'s hand: "Lag is not a fault. It is time given to the driver to reconsider."', 'Complaint, 1985, from a village: "The car passed twice. The first time was the car. The second time was the sound."', 'Inspection sheet, final car: 211 items passed. 1 item failed ("mood"). Released under protest.'],
  },
  valtorre: {
    name: 'Valtorre', full: 'Automobili Valtorre', country: 'Italy', city: 'Sant\'Elmo, Emilia', founded: 1947, founder: 'Ruggero Valtorre', motto: 'Prima il suono', colour: '#d7a511', ink: '#17140e', plate: 'it', plateText: 'VT 011 UN', wing: 'The Rotunda',
    blurb: 'Founded by an opera conductor who had been asked to leave the opera. The engine is written first, on manuscript paper, and the car is arranged around it.',
    history: [
      [1947, 'Ruggero Valtorre is dismissed from the opera house in Parma for conducting at the tempo he felt was correct. He buys a foundry with the severance.'],
      [1952, 'The first V12 is performed, on a stand, to an invited audience. There is an encore. Two windows are replaced.'],
      [1963, 'Valtorre refuses to enter a race because the grandstand has poor acoustics.'],
      [1978, 'His daughter Livia takes over and introduces the wind tunnel, which her father describes as "a woodwind section with no players".'],
      [2009, 'The town of Sant\'Elmo votes on whether the test track may run on Sundays. The motion passes 1,140 to 3. The three are later found to be deaf and to have misread the ballot.'],
      [2021, 'The Tempesta Undici, eleventh of its name, is completed. The first ten remain at the factory. Staff will say only that they were "very good".'],
    ],
    archive: ['Score, 1951. "Dodici Cilindri in Re minore." Marked: con fuoco. In the margin, a firing order.', 'Livia Valtorre to the hybrid team, 2018: "It may be silent for as long as it likes, provided it is silent beautifully."', 'Customer letter: "My neighbours have moved. I do not know how to thank you."'],
  },
  mortimer: {
    name: 'Mortimer & Daughters', full: 'Mortimer & Daughters, Coachbuilders and Funeral Directors', short: 'Mortimer', country: 'England', city: 'Little Harrowing, Shropshire', founded: 1888, founder: 'Josiah Mortimer', motto: 'Never late', colour: '#2b2236', ink: '#d9bd84', plate: 'uk', plateText: 'M0R 71E', wing: 'The Quiet Room',
    blurb: 'Funeral directors since 1888 and coachbuilders since 1911, when a horse retired. The firm has never missed an appointment and has taken increasingly serious steps to ensure it.',
    history: [
      [1888, 'Josiah Mortimer opens a funeral parlour with one horse, Gerald, and a promise of punctuality.'],
      [1911, 'Gerald retires with a full pension. The first motor hearse is built to his dimensions.'],
      [1934, 'Winifred and Constance Mortimer become the "Daughters" on the sign. Their first act is to raise the cruising speed. Their second is to raise it again.'],
      [1953, 'A level crossing at Wem delays a service by four minutes. The incident is still referred to as "Wem".'],
      [1971, 'The Ministry of Defence sells a number of surplus jet engines by post. Constance Mortimer, 78, has a catalogue.'],
      [1974, 'The Final Approach enters service. No Mortimer funeral has been late since. Several have been early.'],
    ],
    archive: ['Order of service, 1975: "The congregation is asked to remain seated until the noise has passed."', 'Constance Mortimer to the Civil Aviation Authority: "It does not fly. We have checked repeatedly."', 'Condolence book, 1977. A single entry: "He would have loved it. He nearly saw it."'],
  },
  dolcevia: {
    name: 'Dolcevia', full: 'Fratelli Dolcevia S.p.A.', country: 'Italy', city: 'Porto Sannita, Liguria', founded: 1956, founder: 'Ottavio and Ines Dolcevia', motto: 'Prima che si sciolga', colour: '#5fb896', ink: '#5c1230', plate: 'it', plateText: 'GE 6 GUSTI', wing: 'The Courtyard',
    blurb: 'Ice cream first, vans second, racing as a consequence. The motto means "Before it melts", and the engineering department treats it as a specification.',
    history: [
      [1956, 'Ottavio Dolcevia parks an ice cream cart at the top of the coast road. By the bottom of the coast road it is soup. His sister Ines, an aerodynamicist, is on holiday and available.'],
      [1961, 'Ines calculates that a cone reaches the beach intact at an average of 94 km/h. The road has 61 bends. She begins with the suspension.'],
      [1968, 'A Dolcevia van finishes third in the Targa Sannita while on its way to a christening.'],
      [1974, 'Research shows that four wheels can carry four flavours. The family wants six flavours.'],
      [1978, 'The Sei Gusti: six wheels, six cylinders, six flavours. The seventh flavour, liquorice, is discontinued "for reasons of balance".'],
      [1983, 'A rival adds a refrigerator. Ines Dolcevia calls this "giving up".'],
    ],
    archive: ['Ines, notebook, 1960: "Vanilla survives 0.9 g. Pistachio 1.1. Lemon has no loyalty."', 'Race steward\'s report, 1979: "Car 6 stopped at the hairpin for eleven seconds. A child was served. Car 6 rejoined in the lead."', 'Test certificate: "Sprinkles retained: 94%."'],
  },
}
export const TIERS = [
  { name: 'Visitor', at: 0, perk: 'Admission' }, { name: 'Patron', at: 250, perk: 'The archive opens: first document. New cars 3% less.' }, { name: 'Friend of the House', at: 700, perk: 'Second document. Works colours. New cars 6% less.' },
  { name: 'Keeper', at: 1500, perk: 'Third document. The works model is offered to you. New cars 10% less.' }, { name: 'Family', at: 3000, perk: 'A front seat in the auction room when the marque\'s legends are sold. Rivals bid with less conviction.' },
]
export const tierOf = p => { let i = 0; while (i < TIERS.length - 1 && p >= TIERS[i + 1].at) i++; return i }
