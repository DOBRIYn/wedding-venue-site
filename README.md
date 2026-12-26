# Hof Wetterleuchten: a site for a wedding venue

A concept site by [Daniel Pohorilyi](https://danielpohorilyi.com). The company, its prices and its availability are fictional.

![Hof Wetterleuchten: the ceremony on the meadow, the barn when it rains, the phone version](docs/screens.jpg)

**Open the site:** [hof-wetterleuchten.vercel.app](https://hof-wetterleuchten.vercel.app) (in German)

## What it does

- **Answers the question every couple has: what if it rains?** One click and the camera moves from the meadow into the barn while it pours outside.
- **The day by the hour.** A slider takes the farm from 2 pm to 1 am.
- **Check a date.** If it is taken, the site suggests a weekday, the nearest free Saturday or the same weekend a year later.
- **Does everyone fit?** Up to 107 guests sit in rows in the barn, up to 120 at tables, drawn to scale.
- **One bill:** rent, guests and rooms, plus an honest range for catering, which the farm doesn't sell.
- **Book a visit,** then the **owner's view** with the request.

## How it's built

Plain HTML, CSS and JavaScript. No framework, no build step.

- **One scene, two places.** Meadow and barn are one Blender scene. The camera move is a short film in both directions, and the rain is a loop without a visible seam.
- **Separate wide and tall renders,** so phones get their own framing instead of a crop.
- **Season rules in code:** one wedding per weekend, a quieter season in April and October, closed in winter.

## Run it

There is nothing to install or build. Open `index.html` in a browser, or serve the folder:

```bash
npx serve .
node test.js    # checks the calculations
```

Useful addresses: `?demo=1` opens the owner's view with a sample request, `?heute=2027-05-01` pretends it is another day.

## Files

| File | What is in it |
|---|---|
| `daten.js` | texts, prices, options |
| `rechnen.js` | calculations and availability, also runs in Node |
| `seiten.js` | pages and forms |
| `szene.js` | the main scene |
| `stil.css` | styles |
| `gemeinsam/` | small shared kit: router, dates, formatting, dialogs, fonts |
| `blender/` | Python scripts that build and render the scenes |
| `test.js` | tests for `rechnen.js` |

File names and comments are mostly German, like the site.

## Good to know

- Nothing is sent or stored on a server. The last step shows what the business would receive.
- Free dates are generated from a seed, so they stay the same between visits.
- Works with a keyboard, on phones from 320 px, and with reduced motion switched on.
- The fonts come from Google Fonts under the [SIL Open Font License](https://openfontlicense.org).
