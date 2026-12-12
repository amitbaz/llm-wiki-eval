# Earthquake Magnitude

> Sources: U.S. Geological Survey, Unknown
> Raw: [Magnitude, Energy Release, and Shaking Intensity](../../raw/earthquakes/earthquake-magnitude-energy-release-and-shaking-intensity.md); [Magnitude scales](../../raw/earthquakes/moment-magnitude-richter-scale-what-are-different-magnitude.md); [Negative magnitude](../../raw/earthquakes/how-can-earthquake-have-a-negative-magnitude.md); [MegaQuakes](../../raw/earthquakes/can-megaquakes-really-happen-a-magnitude-10-or-larger.md)
> Updated: 2026-12-12

## Overview

Magnitude is the size of an earthquake at its source, so each earthquake has one magnitude, unlike [shaking intensity](shaking-intensity.md), which varies from place to place. The scale is logarithmic: each whole number is a tenfold increase in measured amplitude and about 32 times more energy. The Richter scale that most people have heard of has largely been replaced by moment magnitude.

## Scales

### Richter (ML)

Charles F. Richter, a seismologist at the California Institute of Technology, introduced the concept of earthquake magnitude in 1935. His definition held only for California earthquakes within 600 km of one type of seismograph, the Woods-Anderson torsion instrument. The L in ML stands for local. The scale is no longer commonly used, except for small earthquakes recorded locally.

### Body Wave (Mb) and Surface Wave (Ms)

As seismograph stations spread around the world, Richter's method proved valid only for certain frequency and distance ranges. Mb and Ms extend his idea, each for a particular frequency range and type of seismic signal.

### Moment Magnitude (Mw)

Moment magnitude is based on the physical properties of the earthquake. The seismic moment is rigidity x area x slip: the strength of the rock along the fault, the area that slipped, and the distance it moved. It is converted to a magnitude with:

`Mw = 2/3 (log10(Mo) - 9.1)`

The result roughly equals the Richter value where the two scales overlap, and it stays valid over the complete range of magnitudes. For very large earthquakes it gives the most reliable estimate of size.

## Energy

Energy release can be roughly estimated from moment magnitude with `log E = 5.24 + 1.44Mw`. Energy magnitude (Me) is a separate scale that measures a different property, so its values differ from Mw. Many small and moderate earthquakes together release far less energy than a single great one.

## The Bottom of the Scale

Because the scale is logarithmic, a tenfold drop in amplitude lowers the magnitude by 1. If an amplitude of 20 millimetres corresponds to magnitude 2, then 2 millimetres is magnitude 1, 0.2 millimetres is magnitude 0, and 0.02 millimetres is magnitude -1. Earthquakes with negative magnitudes are too small for people to feel.

## The Top of the Scale

Magnitude is related to fault length: the longer the fault, the larger the earthquake. The largest earthquake ever recorded was a magnitude 9.5 on May 22, 1960 in Chile, on a fault almost 1,000 miles long.

USGS estimates of what larger events would take:

| Scenario | Fault length | Average slip | Magnitude |
| --- | --- | --- | --- |
| San Andreas Fault, end to end | ~1400km | ~10m | Mw 8.47 |
| South American subduction zone, end to end | ~6400km | ~40m | Mw 9.86 |
| A magnitude 10 | ~14,000km | 30m | Mw 10 |
| A magnitude 10.5 | ~80,000km | not given | Mw 10.5 |

> **Status: Disputed**
> The USGS MegaQuakes FAQ says earthquakes of magnitude 10 or larger "cannot happen", because no known fault is long enough. The USGS magnitude page works out what a Mw 10 would need and calls only a Mw 10.5 "highly unlikely".

## See Also

- [Shaking Intensity](shaking-intensity.md)
- [What Causes Earthquakes](what-causes-earthquakes.md)
