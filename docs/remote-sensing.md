# Remote-Sensing Layer

The demonstrator includes Sentinel-type features in `data/demo/observations.csv`:

- red
- green
- blue
- NIR
- SWIR
- NDVI

These are synthetic features generated to support a reliable local demo. They are labelled as demonstrator data and should not be represented as downloaded Sentinel observations.

## Future Adapter

A future adapter could:

1. accept plot geometry and date range;
2. retrieve or receive cloud-masked Sentinel-2 reflectance products;
3. aggregate bands and indices to plot-month features;
4. emit canonical observations with `source_type = "satellite_derived"`;
5. pass those observations into the same feature engineering, model, twin and MRV pipeline.

Optional Sentinel-1 SAR features could later be added for soil moisture and surface-condition proxies, subject to local validation.
