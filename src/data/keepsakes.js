// One thing in every room of the museum that is not a car, and explains the house better than the cars do.
// Modelled in blender/halls/furniture.py under the name of the marque. A new marque needs one too.
export const KEEPSAKES = {
  kazehaya: ['The factory piano', 'Every camshaft is tuned against it. It has been tuned itself once. The bell on the lid is one of eleven thousand sold in the spring of 1951.'],
  holloway: ['Chair, from the porch', 'It belonged to Miss Augusta, who sat in it to watch the highway arrive. The highway got the parlour. It did not get the chair.'],
  vossberg: ['The boar, 1951', 'Bronze. He came into the assembly hall, inspected a gearbox, and left. This is the gearbox. It was altered the following week.'],
  valtorre: ['The maestro\'s rostrum', 'The score is open at the second movement, which is redlined. The baton is where he put it down in Parma, at the request of the management.'],
  mortimer: ['Pew, from the chapel at Wem', 'Four minutes were spent on it in 1953, waiting. The hat belonged to the gentleman who looked at his watch.'],
  dolcevia: ['The cart', 'Ottavio set out from the top of the coast road with it in 1956. What reached the bottom was soup. It is why there is an engineering department.'],
  cocotte: ['The first pot, on its stove', 'Lit in 1891. The museum has been asked to keep it at a simmer. Please do not lift the lid.'],
  kometa: ['The professor\'s telescope', 'Left as it was on the night in 1934. It points at where the meteor had been nine minutes earlier. The note on the stand gives the number of the bus.'],
  kiuas: ['Stove no. 1', 'Aino Kuuma, 1898. Eleven minutes from cold. The water in the bucket is for the stones. The museum is not insured for the ladle.'],
  corrigan: ['The stand by the door', 'Please take one. Please bring it back when it stops. The oldest has been out since 1931, and we have every confidence in it.'],
  hemvik: ['Wardrobe, 204 centimetres', 'The car was built round it. The boxes are what came afterwards. There is one screw over. It has been counted, and it is supposed to be there.'],
  aubrecht: ['Ship\'s movement, 1889', 'Forty kilograms. It got loose in the yard and crossed a field, which gave somebody an idea forty-five years later. It is wound on Sundays. It is chained on Mondays.'],
  mckelvie: ['From the woolshed', 'Three bales, a drum of raddle and a gate. The gate is the one from the sixteenth championship. It is now shut.'],
  tremblayross: ['The wedding bell', 'It was rung once, in the church at Field, in 1960. The couple were well. The mountain opposite let go of everything it had.'],
  zgraggen: ['The wheel from the sawmill', 'A copy. The first has been turning in the tunnel since 1882 and cannot be spared. The sawmill has asked whether it might have the copy.'],
  valdeoro: ['The stork from the chimney', 'Gilded in 1804 by a family who had grown used to the company. The back has been done as well. That is not for you.'],
  achim: ['The first one with a lamp', 'It was switched on in the test kitchen on the third of March and has not been switched off. The cat is not part of the exhibit. She was here when we opened.'],
  krummbein: ['His basket', 'Willow, two metres twenty. Adelheid Krummbein bought it in the usual size in 1961, and has lengthened it twice.'],
}
// what it says where a car is not
export const ABSENT = { new: ['Not here yet', b => `Sold new by ${b}, and now and then on the used lot.`], works: ['Not here yet', b => `${b} offers it to Keepers of the house.`], legend: ['Lost, for now', () => 'It belonged to Cam. It will come up in the auction room.'] }
