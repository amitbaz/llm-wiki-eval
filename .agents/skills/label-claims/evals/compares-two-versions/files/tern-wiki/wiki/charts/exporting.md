# Exporting charts

> Raw: [V1 export guide](../../raw/tern/v1-export.md); [V2 export guide](../../raw/tern/v2-export.md)
> Updated: 2026-04-03

## Formats

Tern exports charts as PNG and SVG in both V1 and V2. V2 adds PDF export. The V1 guide also
describes a `quality` option for JPEG files, which the V2 guide no longer mentions.

## Options

In V2 the default scale is 2. Both guides name the export method `chart.save()`. An exported image
can be at most 4,000 pixels on each side. Exported files are named after the chart title.
