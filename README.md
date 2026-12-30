# Fort Funston to Pacifica coastal erosion

An interactive 3D model of the California coast from Fort Funston through Daly City to Pacifica. It shows how far the bluffs have moved since 1929 and where they may be by 2200.

- **Slide through the years.** Six aerial laser surveys from 1997 to 2023, then a projection to 2200.
- **Zoom in anywhere.** Pinch or scroll, and detailed terrain loads by itself.
- **See what is in the path.** Today's buildings, three sea levels, with and without seawalls.
- **Storm drains.** Pacifica's mapped drains and outlets, with a close-up of the ravine at Westline Drive.

The USGS cliff projection stops at 2100. Everything after that is this project's own projection, and the page marks it that way.

## Run it

It is a plain web page with no build step. From this folder:

```
python3 -m http.server
```

Then open http://localhost:8000. Opening `index.html` directly as a file will not work, because the browser blocks the terrain files.

## What is in here

| Path | What it is |
|---|---|
| `index.html`, `app.js` | The page and the 3D viewer |
| `coast.json` | Coarse terrain, cliff edge positions and projections for the whole coast |
| `drains.json` | Pacifica storm drains and outlets |
| Other `.json` files | Detailed terrain for each stretch, one file each |
| `scripts/` | The Python used to process the data |

The scripts are a record of how the numbers were made. They use fixed `/tmp` paths and expect the source data to be downloaded first, so they need changes before they run elsewhere.

## Limits

This is a screening picture, not a geotechnical or property assessment. Trust the average for a stretch of coast and not one address. Wave flooding, beach loss, landslides and the storms of November 2026 are not included. The page explains the methods and limits in full under "How far to trust this".

## Data sources

- Terrain: [NOAA Digital Coast](https://coast.noaa.gov/digitalcoast/data/coastallidar.html) (1997, 1998, 2009, 2014, 2016) and [USGS 3D Elevation Program](https://www.usgs.gov/3d-elevation-program) (2023)
- 1929 bluff edge: [USGS Open-File Report 2007-1112](https://pubs.usgs.gov/of/2007/1112/)
- Cliff projection to 2100: [USGS CoSMoS 3.1, Central California](https://doi.org/10.5066/P9NUO62B)
- Sea level: [State of California 2024 guidance](https://documents.coastal.ca.gov/assets/slr/guidance/2024/AppF_2024AdoptedSLRPolicyGuidanceUpdate.pdf) to 2150, then the shape of [NOAA's 2017 scenarios](https://repository.library.noaa.gov/view/noaa/18399/noaa_18399_DS1.pdf)
- Storm drains: [City of Pacifica pipelines, 2015](https://purl.stanford.edu/td495tw7654), via Stanford
- Buildings and roads: [Overture Maps Foundation](https://overturemaps.org), © OpenStreetMap contributors, available under the [Open Database License](https://opendatacommons.org/licenses/odbl/)
