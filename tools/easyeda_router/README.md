# EasyEDA Pro grid router

Our own PCB autorouter. It runs inside the EasyEDA Pro editor page and replaced EasyEDA's autorouters, which could not finish the Silverado Gateway Rev A board (PDCM ADR-034).

On that board it routed all 288 nets (660 connections) on 8 layers in 7.4 minutes. EasyEDA's DRC then reported 0 errors with no hand edits.

## Files

| File | Runs in | Does |
|---|---|---|
| `router_main.js` | the EasyEDA page | Defines `window.__RT`. It reads pads, tracks, vias and ratlines through `eda.*`, starts the worker, and writes the routed vias (first) and tracks. Net width classes and all router settings are in its `cfg()`. |
| `router_worker.js` | a Web Worker | The router: grid A* with negotiated congestion (PathFinder), exact clearance model, power-net width levels, verification. |

## How it works

- **Grid:** a uniform grid (0.08 mm on the gateway) on every routing layer. A state is (layer, node).
- **Fixed copper** (pads, existing tracks and vias, the board edge) becomes two distance fields per layer:
  - the distance to the nearest copper, and that copper's net;
  - the distance to the nearest copper of any *other* net.

  So "can net *b* put a track of width *w* here?" is one lookup, for any width. A small margin (L²/8R for a step of length L) keeps the copper *between* two legal nodes legal too.
- **Routed copper** is soft:
  - each routed segment or via adds conflict counts to the nodes around it;
  - wide nets also query a spatial hash of routed copper exactly.
- **Negotiation (PathFinder):**
  - Every net is routed with cost (step + history) × (1 + pf × conflicts).
  - Nets that still overlap after a pass are ripped up and rerouted with a larger pf and more history, until nothing overlaps.
- **Power nets** route at their class width and narrow (never below the class minimum) only where they must, near fine-pitch pins.
- **Plane nets** (GND, VDD, ...): everything with a via or through-hole pad counts as one island, and only pads without a plane connection are routed.
- **Verification:** `verify` re-checks every routed segment and via exactly against fixed copper, other routed copper, the board edge and hole spacing.

## Use (Claude-in-Chrome, EasyEDA Pro with the PCB open and `window.__eda` set)

1. Add a hidden `<input type=file id=__rt_upload multiple>` to the page.
2. Upload both files into it. The upload tool only accepts files inside the session's working folder, which is why the router lives in this repo.
3. Run `router_main.js`'s text in the page.
4. Start the worker and the run:
   ```js
   await __RT.load(workerFile);          // the uploaded router_worker.js File
   await __RT.init();                    // board -> worker; wait for __RT.st.init
   __RT.send({cmd: 'route', opts: {}});  // progress in __RT.st.progress, end in __RT.st.done
   __RT.send({cmd: 'verify'});           // __RT.st.verify.violations should be 0
   __RT.send({cmd: 'result'});           // then:
   await __RT.write(__RT.st.result.nets);
   ```
5. Save the board before writing, so a bad result can be discarded by closing the PCB without saving.

Options for `route`:
- `only: [nets]`: reroute only these nets.
- `maxIt`, `pf0`, `pfMul`, `hinc`: negotiation schedule.

The worker also takes `{cmd: 'eval', code}` for inspection and for patching functions in a running worker without losing the routed state.
