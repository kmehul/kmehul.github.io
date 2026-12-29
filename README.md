# kmehul.github.io

Portfolio of Kumar Mehul, Data Analyst: **https://kmehul.github.io**

## How it is built

Plain HTML, CSS and JavaScript. The only tool is Python 3, used to generate the pages.

| Path | What it is |
|---|---|
| `tools/build.py` | All site content, the CitiBike chart data, and the page generator |
| `tools/visuals.py` | The drawings: ride dial, station map, charts and table diagrams |
| `tools/citibike_map.json` | Station positions and daily flow, and the shoreline for the map |
| `css/base.css` | Shared layout, mobile menu, scroll reveals and the chart system |
| `css/<design>.css` | One file per design language |
| `css/visuals.css`, `js/visuals.js` | Layout and tooltips for the drawings |
| `js/site.js` | Navigation, reveals, chart tooltips and the contact form |
| `index.html` | The live page (generated; edit `tools/build.py`, not this file) |
| `designs/` | Previews of every design (generated, hidden from search engines) |

The CitiBike charts and map are drawn from that project's own results: hourly counts from
its notebooks, station flow and positions from its Tableau workbook. The build checks that
the hourly counts still add up to the 94,689 verified trips. The map's shoreline is traced
from Terrain Tiles on AWS (elevation data courtesy of the U.S. Geological Survey).

## Designs

The live site uses **Editorial**. Three alternatives are kept ready to switch to:

| Design | Character | Preview |
|---|---|---|
| Editorial (live) | A newspaper front page: warm paper, serif, ruled columns | [/designs/editorial.html](https://kmehul.github.io/designs/editorial.html) |
| Stripe | Light, silk gradient, two-tone headlines | [/designs/stripe.html](https://kmehul.github.io/designs/stripe.html) |
| Linear | An app window, glowing data lines, indigo accents | [/designs/linear.html](https://kmehul.github.io/designs/linear.html) |
| Vercel | Black, white and one blue on a Swiss grid, data drawn in squares | [/designs/vercel.html](https://kmehul.github.io/designs/vercel.html) |

To switch the live design, run one command, then commit and push:

```
python3 tools/build.py --live linear
```

After editing content in `tools/build.py`, rebuild with `python3 tools/build.py`.

## License

MIT, see [LICENSE](LICENSE).
