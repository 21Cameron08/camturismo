# Cam Turismo design notes

**Pitch:** You inherit an empty motor museum. Race to fund it, buy cars from six invented marques, and fill the hall. Every car is an exhibit with a history.

**Feel:** between simulator and arcade. Real weight transfer, grip limits and drivetrain differences; generous slides, automatic counter-steer help, no spins from one mistake.

**Identity ("Collector's Museum"):** bright gallery, painted feature walls in each brand's colour, white placards, black ink, large Bodoni display type, Archivo for data. Race HUD reads like exhibit captions. Showroom + race display are swappable themes; Museum is the first.

**Owner answers (Dec 2026):** laptop with keyboard and controller, offline. No deadline. Invented brands with clear nods. Few cars, top quality first. Straight-faced absurd tone. Rotating used lot, legends auction, brand loyalty. Forest circuit and neon city first.

## First six cars
| id | Marque | Model | Archetype | Drive |
|---|---|---|---|---|
| hachi | Kazehaya (Japan) | Hachi GT '86 | light twin-cam hatch, pop-up lamps | FR |
| hellbender | Holloway (USA) | Hellbender 440 '69 | long-hood muscle fastback | FR |
| keiler | Vossberg (Germany) | Keiler S '85 | Group B turbo box | 4WD |
| tempesta | Valtorre (Italy) | Tempesta Undici '21 | mid-engine hypercar | MR |
| approach | Mortimer & Daughters (England) | Final Approach '74 | jet-powered hearse | jet |
| seigusti | Dolcevia (Italy) | Sei Gusti '78 | six-wheeled ice cream van | 6WD |

## How it fits together
- **Three editions of every model:** one sold new, one works edition for loyal customers (Keeper tier), one legend that belonged to Cam and only appears at auction. Eighteen exhibits.
- **CP rating** decides which races admit a car. It is fitted to simulated lap times, so tuning moves the number and the stopwatch together.
- **Money loop:** prizes, museum admissions (more and rarer cars draw more visitors), used-lot bargains. Used cars cannot be flipped at a profit.
- **Two circuits so far:** Kiefernring (forest, 4.05 km: late sun, morning mist, clear noon) and Yorugawa Loop (city at night: dry or rain).
- **Picture:** Automatic starts High and steps down if frames stay slow.

## Next, in rough order
1. More cars, one new marque at a time. Cam's last note says a seventh car is still out there.
2. More circuits: coast road, alpine pass, desert oval, something indoors.
3. More halls and race displays: `THEMES` in `src/render/museum.js` and the `data-hall` rules in `src/ui/style.css`.
